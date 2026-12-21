"""LLM-judge (Gemini 3.5 Flash-Lite) chấm ĐÚNG / MỘT PHẦN / SAI. Đặc tả: docs/giai_doan_2/judge_runner.md, tiêu chí: docs/judge.md.

Chạy:
    set GEMINI_API_KEY=...          # Windows; KHÔNG ghi key vào file nào trong repo
    python -m scripts.run_judge --model <tên model> --files outputs/B2_val.jsonl outputs/B0_val.jsonl --batch-size 10 --max-calls 450

Chạy lại cùng lệnh thì chỉ chấm câu chưa có trong cache. Ghi outputs/judge/<cấu hình>_<split>.jsonl, chỉ khi mọi dòng của
file đầu vào đã có nhãn (không ghi nhãn giả cho câu chưa chấm).
Hạn mức gói miễn phí: 15 RPM, 250k TPM, 500 RPD. RPM: giãn cách 4,1 giây. TPM: lô 10 câu khoảng 5k token, 15 lô/phút
còn xa 250k; nếu vẫn bị 429 theo phút thì chờ đúng retryDelay Google trả về. RPD: --max-calls, và dừng ngay khi Google báo
hết hạn mức ngày. Mọi lần gọi (kể cả lỗi, gọi lại) đều tính vào --max-calls.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import os
import random
import re
import sqlite3
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from src.data import load_multihop, read_jsonl, write_jsonl
from src.prompts import ENTITY_VALUES, JUDGE_LABELS, JUDGE_VERSION, judge_prompt, multihop_label

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

MIN_INTERVAL = 60 / 15 + 0.1  # 15 RPM; dư 0,1 giây để mọi cửa sổ 60 giây có tối đa 15 lần gọi
MAX_TRANSIENT = 10  # một prompt lỗi tạm thời liên tiếp chừng này lần thì dừng lượt chạy; 503 khoảng 1/3 lần gọi (16/12), với 5 thì chấm 360 lô dễ bị dừng giữa chừng
EMPTY = {"ly_do": "câu trả lời rỗng", "nhan": "SAI", "thuc_the": "KHONG_NEU", "noi_dung": "SAI"}


class Retry(Exception):
    """Lỗi tạm thời (429 theo phút, 5xx, mạng): gọi lại sau `wait` giây."""

    def __init__(self, wait: float, msg: str = ""):
        super().__init__(msg)
        self.wait = wait


class Stop(Exception):
    """Dừng lượt chạy, giữ những gì đã chấm trong cache: hết --max-calls, hết hạn mức ngày, API lỗi liên tục."""


def cache_key(question_idx: str, prediction: str, version: str = JUDGE_VERSION) -> str:
    return hashlib.sha256(f"{question_idx}\n{prediction}\n{version}".encode("utf-8")).hexdigest()


def make_batches(items: list[dict], batch_size: int) -> list[list[dict]]:
    """Trộn (seed 42) rồi xếp first-fit: không lô nào có hai câu trả lời cho cùng một câu hỏi (so theo văn bản câu hỏi,
    giống phép kiểm trong judge_prompt)."""
    items = list(items)
    random.Random(42).shuffle(items)
    batches: list[list[dict]] = []
    open_: list[tuple[list[dict], set[str]]] = []  # lô chưa đầy và tập câu hỏi của nó
    for it in items:
        q = it["question"].strip()
        for i, (b, qs) in enumerate(open_):
            if q not in qs:
                b.append(it)
                qs.add(q)
                if len(b) >= batch_size:
                    open_.pop(i)
                break
        else:
            batches.append([it])
            if batch_size > 1:
                open_.append((batches[-1], {q}))
    return batches


def parse_rows(raw: str | None, n: int, read: Callable[[dict], dict | None]) -> list[dict] | None:
    """Kết quả theo thứ tự id 1..n, mỗi mục qua `read` (None nếu mục sai); None nếu sai định dạng (không phải mảng JSON,
    thiếu/trùng id, mục sai)."""
    try:
        data = json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", (raw or "").strip()))
    except ValueError:
        return None
    if not isinstance(data, list) or len(data) != n:
        return None
    out: dict[str, dict] = {}
    for d in data:
        r = read(d) if isinstance(d, dict) else None
        if r is None or str(d.get("id")) in out:
            return None
        out[str(d.get("id"))] = r
    ids = [str(k) for k in range(1, n + 1)]
    return [out[i] for i in ids] if set(out) == set(ids) else None


def parse_output(raw: str | None, n: int, multihop: bool) -> list[dict] | None:
    """parse_rows với các trường của judge; nhãn lạ hoặc thiếu ly_do là sai định dạng."""
    fields = {"thuc_the": ENTITY_VALUES, "noi_dung": JUDGE_LABELS} if multihop else {"nhan": JUDGE_LABELS}

    def read(d: dict) -> dict | None:
        ok = isinstance(d.get("ly_do"), str) and all(d.get(f) in allowed for f, allowed in fields.items())
        return {"ly_do": d["ly_do"], **{f: d[f] for f in fields}} if ok else None

    return parse_rows(raw, n, read)


def final(result: dict, multihop: bool) -> dict:
    """Thêm nhãn cuối: câu một bước lấy nhan, multi-hop theo bảng multihop_label."""
    if multihop:
        r = {k: result[k] for k in ("ly_do", "thuc_the", "noi_dung")}
        return r | {"label": multihop_label(r["thuc_the"], r["noi_dung"])}
    return {"ly_do": result["ly_do"], "label": result["nhan"]}


@dataclass(frozen=True)
class Task:
    """Một nhiệm vụ chấm bằng judge_items. Mặc định là judge câu trả lời; GĐ5 chấm ngữ cảnh (scripts/run_sufficiency.py)."""

    version: str
    prompt: Callable[..., str]  # (items, multihop) -> prompt
    parse: Callable[[str | None, int, bool], list[dict] | None]
    final: Callable[[dict, bool], dict]
    empty: dict  # kết quả cho văn bản rỗng, không gọi API


JUDGE = Task(JUDGE_VERSION, judge_prompt, parse_output, final, EMPTY)


def judge_items(
    items: list[dict],
    call: Callable[[str], str],
    batch_size: int,
    max_calls: int,
    cache_path: str | Path,
    model: str = "",
    task: Task = JUDGE,
) -> dict[str, dict]:
    """Chấm các câu chưa có trong cache. items: question_idx, question, reference, prediction (+ hidden_entity nếu
    multi-hop). Trả về {cache_key: {label, ly_do, (thuc_the, noi_dung)}} cho mọi câu đã có nhãn; câu chưa chấm được
    (hết lượt gọi) không có trong kết quả."""
    Path(cache_path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(cache_path, timeout=60)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute(
        "CREATE TABLE IF NOT EXISTS judge (key TEXT PRIMARY KEY, question_idx TEXT, judge_version TEXT, model TEXT, "
        "result TEXT, raw TEXT, batch_n INTEGER)"
    )
    cached = {k: json.loads(r) for k, r in db.execute("SELECT key, result FROM judge WHERE judge_version = ?", (task.version,))}

    keyed = {}  # câu trả lời trùng (khác cấu hình) chỉ chấm một lần
    for it in items:
        k = cache_key(it["question_idx"], it["prediction"], task.version)
        if it["prediction"].strip() and k not in cached:
            keyed.setdefault(k, it | {"_key": k})
    pending = list(keyed.values())
    batches = make_batches([it for it in pending if "hidden_entity" not in it], batch_size) + make_batches(
        [it for it in pending if "hidden_entity" in it], batch_size
    )
    log.info("Cần chấm %d câu trả lời (%d lô); đã có trong cache %d", len(pending), len(batches), len(cached))

    calls = 0

    def ask(prompt: str) -> str:
        nonlocal calls
        for _ in range(MAX_TRANSIENT):
            if calls >= max_calls:
                raise Stop(f"đạt --max-calls {max_calls}")
            calls += 1
            try:
                return call(prompt)
            except Retry as e:
                log.warning("Lỗi tạm thời, chờ %.0f giây: %s", e.wait, str(e)[:300])
                time.sleep(e.wait)
        raise Stop(f"API lỗi tạm thời {MAX_TRANSIENT} lần liên tiếp")

    def try_once(batch: list[dict]) -> bool:
        mh = "hidden_entity" in batch[0]
        raw = ask(task.prompt(batch, multihop=mh))
        parsed = task.parse(raw, len(batch), mh)
        if parsed is None:
            log.warning("Output sai định dạng (lô %d câu): %r", len(batch), (raw or "")[:300])
            return False
        rows = [
            (it["_key"], it["question_idx"], task.version, model, json.dumps(r, ensure_ascii=False), raw, len(batch))
            for it, r in zip(batch, parsed)
        ]
        with db:
            db.executemany("INSERT OR REPLACE INTO judge VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
        cached.update({it["_key"]: r for it, r in zip(batch, parsed)})
        return True

    try:
        for i, batch in enumerate(batches, 1):
            # Sai định dạng: gọi lại cả lô một lần, vẫn sai thì chấm từng câu (mỗi câu một lần)
            if not try_once(batch) and not try_once(batch) and len(batch) > 1:
                for it in batch:
                    try_once([it])
            log.info("Lô %d/%d xong, đã gọi %d/%d lần", i, len(batches), calls, max_calls)
    except Stop as e:
        log.warning("Dừng: %s", e)
    finally:
        db.close()
    left = sum(it["_key"] not in cached for it in pending)
    log.info("Lượt này gọi %d lần; còn %d câu trả lời chưa chấm", calls, left)

    out = {}
    for it in items:
        k = cache_key(it["question_idx"], it["prediction"], task.version)
        mh = "hidden_entity" in it
        if not it["prediction"].strip():
            out[k] = task.final(task.empty, mh)  # rỗng: SAI, không gọi judge
        elif k in cached:
            out[k] = task.final(cached[k], mh)
    return out


def _try_import(name: str):
    try:
        return __import__(name)
    except ImportError:
        return None


def gemini_call(model: str, api_key: str) -> Callable[[str], str]:
    """Một lần gọi Gemini, giãn cách MIN_INTERVAL. 429 hết hạn mức ngày thì Stop; 429 theo phút, 5xx, lỗi mạng thì Retry.
    SDK không tự gọi lại khi không truyền retry_options, nên mọi lần gọi lại đều đi qua đây và được đếm."""
    from google import genai
    from google.genai import errors, types

    # SDK gửi bằng httpx2, hoặc httpx nếu có cài; lỗi mạng và timeout của cả hai đều là TransportError
    net_errors = tuple(m.TransportError for m in map(_try_import, ("httpx2", "httpx")) if m)

    client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=180_000))  # ms
    config = types.GenerateContentConfig(temperature=0, response_mime_type="application/json")
    last = [-math.inf]

    def call(prompt: str) -> str:
        time.sleep(max(0.0, last[0] + MIN_INTERVAL - time.monotonic()))
        last[0] = time.monotonic()
        try:
            resp = client.models.generate_content(model=model, contents=prompt, config=config)
        except errors.APIError as e:
            msg = str(e)
            if e.code == 429:
                if "PerDay" in msg:  # quotaId GenerateRequestsPerDayPerProjectPerModel-FreeTier
                    raise Stop(f"hết hạn mức ngày: {msg[:300]}") from e
                m = re.search(r"retryDelay['\"]?:\s*['\"](\d+(?:\.\d+)?)s", msg)
                raise Retry(math.ceil(float(m.group(1))) + 1 if m else 60, msg) from e
            if e.code >= 500:
                raise Retry(30, msg) from e
            raise  # 400 (sai tên model...), 403 (key): lỗi cấu hình, dừng hẳn
        except net_errors as e:  # gồm cả timeout
            raise Retry(30, repr(e)) from e
        return resp.text or ""  # None khi bị chặn an toàn: coi như sai định dạng

    return call


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", required=True, help="Tên model đúng như API yêu cầu (kiểm tra ở lần gọi đầu)")
    p.add_argument("--files", nargs="+", type=Path, required=True, help="outputs/<cấu hình>_<split>.jsonl")
    p.add_argument("--batch-size", type=int, default=10)
    p.add_argument("--max-calls", type=int, default=450, help="Tối đa số lần gọi API trong lượt chạy (hạn mức 500/ngày)")
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    p.add_argument("--cache", type=Path, default=Path("outputs/judge_cache.sqlite"),
                   help="Đổi file cache khi thử cỡ lô 1 và 10 trên cùng câu, để lượt sau không đọc cache của lượt trước")
    p.add_argument("--out-dir", type=Path, default=Path("outputs/judge"))
    args = p.parse_args()
    if args.batch_size < 1 or args.max_calls < 1:
        p.error("--batch-size và --max-calls phải >= 1")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        p.error("chưa đặt biến môi trường GEMINI_API_KEY")

    hidden = None
    per_file: list[tuple[Path, list[dict]]] = []
    for path in args.files:
        if "_" not in path.stem:
            p.error(f"{path}: tên file phải là <cấu hình>_<split>.jsonl")
        multihop = path.stem.split("_", 1)[1].startswith("multihop")
        if multihop and hidden is None:
            hidden = {q["question_idx"]: q["hidden_entity"] for q in load_multihop(args.data_dir)}
        items = []
        for r in read_jsonl(path):
            it = {k: r[k] for k in ("question_idx", "question", "reference", "config")} | {"prediction": r.get("prediction") or ""}
            if multihop:
                it["hidden_entity"] = hidden[r["question_idx"]]
            items.append(it)
        per_file.append((path, items))

    results = judge_items([it for _, items in per_file for it in items], gemini_call(args.model, api_key),
                          args.batch_size, args.max_calls, args.cache, model=args.model)

    for path, items in per_file:
        rows = [results.get(cache_key(it["question_idx"], it["prediction"])) for it in items]
        missing = sum(r is None for r in rows)
        if missing:
            log.warning("%s: còn %d/%d câu chưa chấm, chưa ghi file kết quả (chạy lại lệnh để chấm tiếp)", path, missing, len(rows))
            continue
        out = [{"question_idx": it["question_idx"], "config": it["config"], **r, "judge_version": JUDGE_VERSION}
               for it, r in zip(items, rows)]
        n = write_jsonl(out, args.out_dir / path.name)
        dist = {lab: sum(o["label"] == lab for o in out) for lab in JUDGE_LABELS}
        log.info("Ghi %s (%d dòng): %s", args.out_dir / path.name, n, dist)


if __name__ == "__main__":
    main()
