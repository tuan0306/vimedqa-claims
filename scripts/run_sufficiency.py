"""GĐ5: chấm ngữ cảnh đưa vào LLM là đủ hay không đủ để trả lời (docs/giai_doan_5/README.md, 3.2).

Chạy (GEMINI_API_KEY trong biến môi trường, như scripts/run_judge.py):
    python -m scripts.run_sufficiency --model gemini-3.5-flash-lite --set dev       # val 100 + multi-hop dev 60
    python -m scripts.run_sufficiency --model gemini-3.5-flash-lite --set confirm   # test 400 + multi-hop eval 120, MỘT LẦN

Dùng lại bộ chạy của judge (lô, gọi lại, cache); trường `prediction` của mỗi mục là văn bản ngữ cảnh, không phải câu trả
lời. Ghi outputs/sufficiency/<cấu hình>_<tập>.jsonl khi mọi câu của file đã có nhãn; chạy lại lệnh để chấm tiếp.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from scripts.run_judge import Task, cache_key, gemini_call, judge_items, log, parse_rows
from src.data import load_multihop, read_jsonl, write_jsonl
from src.prompts import SUFF_LABELS, SUFF_TYPES, SUFF_VERSION, sufficiency_prompt

OUT = Path("outputs")
SPLIT = Path("docs/giai_doan_3/multihop_split.json")
# tập -> (file cấu hình_split trong outputs/, tập con multi-hop hoặc None, tên file ra)
SETS = {
    "dev": [("B2_val", None, "B2_val"), ("Full_val", None, "Full_val"),
            ("B2g_multihop", "dev", "B2g_multihop_dev"), ("Fullg_multihop", "dev", "Fullg_multihop_dev")],
    "confirm": [("B2_test", None, "B2_test"), ("Full_test", None, "Full_test"),
                ("B2g_multihop", "eval", "B2g_multihop_eval"), ("Fullg_multihop", "eval", "Fullg_multihop_eval")],
}


def parse_sufficiency(raw: str | None, n: int, multihop: bool) -> list[dict] | None:
    """Như parse_output của judge; thêm ràng buộc: loai là KHONG khi và chỉ khi DU."""
    rows = parse_rows(raw, n, {"du": SUFF_LABELS, "loai": ("KHONG", *SUFF_TYPES)})
    return None if rows is None or any((r["du"] == "DU") != (r["loai"] == "KHONG") for r in rows) else rows


SUFFICIENCY = Task(
    SUFF_VERSION, sufficiency_prompt, parse_sufficiency,
    lambda r, multihop: {"ly_do": r["ly_do"], "label": r["du"], "loai": r["loai"]},
    {"ly_do": "ngữ cảnh rỗng", "du": "KHONG_DU", "loai": "THIEU"},
)


def select(rows: list[dict], ids: set[str]) -> list[dict]:
    out = [r for r in rows if r["question_idx"] in ids]
    assert {r["question_idx"] for r in out} == ids, "thiếu câu của tập con"
    return out


def load_items(path: Path, ids: set[str] | None, hidden: dict[str, str] | None) -> list[dict]:
    """Các mục cần chấm của một file câu trả lời; không mang theo câu trả lời của model."""
    rows = read_jsonl(path)
    return [{k: r[k] for k in ("question_idx", "question", "reference", "config")} | {"prediction": r["context"]}
            | ({"hidden_entity": hidden[r["question_idx"]]} if hidden else {})
            for r in (select(rows, ids) if ids else rows)]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", required=True)
    p.add_argument("--set", choices=SETS, required=True)
    p.add_argument("--batch-size", type=int, default=5)
    p.add_argument("--max-calls", type=int, default=450)
    args = p.parse_args()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        p.error("chưa đặt biến môi trường GEMINI_API_KEY")

    split = json.loads(SPLIT.read_text(encoding="utf-8"))
    hidden = {q["question_idx"]: q["hidden_entity"] for q in load_multihop("data")}
    files = [(out, load_items(OUT / f"{src}.jsonl", set(split[sub]) if sub else None, hidden if sub else None))
             for src, sub, out in SETS[args.set]]
    results = judge_items([it for _, items in files for it in items], gemini_call(args.model, api_key), args.batch_size,
                          args.max_calls, OUT / "sufficiency_cache.sqlite", model=args.model, task=SUFFICIENCY)
    for name, items in files:
        rows = [results.get(cache_key(it["question_idx"], it["prediction"], SUFF_VERSION)) for it in items]
        if None in rows:
            log.warning("%s: còn %d/%d câu chưa chấm, chưa ghi file (chạy lại lệnh)", name, rows.count(None), len(rows))
            continue
        n = write_jsonl([{"question_idx": it["question_idx"], "config": it["config"], **r, "suff_version": SUFF_VERSION}
                         for it, r in zip(items, rows)], OUT / "sufficiency" / f"{name}.jsonl")
        log.info("Ghi %s (%d dòng)", name, n)


if __name__ == "__main__":
    main()
