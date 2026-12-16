"""CLAIMS S1–S3: tách claim theo đoạn, triple theo claim, rồi vector bge-m3 và điểm reranker claim–câu hỏi.

Đặc tả: docs/giai_doan_2/README.md (pipeline S1–S3, quyết định 1–4, "Định dạng đầu ra"). Chạy trên Kaggle (GPU):
    python -m scripts.run_claims --split val --limit 20 --steps s1 s2          # vLLM
    python -m scripts.run_claims --split val --limit 20 --steps s3             # bge-m3 + reranker, tiến trình riêng
    python -m scripts.run_claims --split val --limit 20 --top 10 --steps s1 s2 # top-10 (Full-10); đoạn chung dùng lại cache

S3 phải chạy ở tiến trình riêng: vLLM giữ khoảng 90% VRAM tới khi tiến trình kết thúc.

Nhiều GPU (--gpus auto, mặc định): S1, S2 chia việc cho mỗi GPU một tiến trình vLLM (CUDA_VISIBLE_DEVICES riêng).
Chạy cả s1 s2: chia theo đoạn, mỗi worker làm S1 rồi S2 trên claim của các đoạn của nó, để mỗi GPU chỉ khởi động vLLM
một lần (khoảng 2–3,5 phút trên T4). Chỉ s1: chia theo đoạn; chỉ s2: chia theo claim. Worker chỉ sinh output và ghi vào cache SQLite dùng chung (chế độ WAL); sau đó
tiến trình chính đọc lại toàn bộ từ cache (cache_only) để dựng kết quả, ghi file và báo cáo. Vì vậy chỉ một nơi ghi
file, và output là đúng nội dung cache, như mọi lượt chạy khác. Một GPU hoặc không có GPU: chạy trong tiến trình chính.

Đoạn đầu vào (bắt buộc dùng chung với baseline, để so sánh công bằng):
    --top 5:  <data-dir>/retrieved_<split>.jsonl           (B2)
    --top 10: 10 đoạn đầu của <data-dir>/runs/rerank_<split>.jsonl  (B2-10)
    multihop: chép retrieved_multihop.jsonl, runs/rerank_multihop.jsonl từ Drive outputs/multihop_baselines/ vào data/.

Ghi ra <out-dir>/claims/ (gộp với file đã có, khóa theo chunk_id hoặc văn bản claim, nên chạy nhiều lượt dồn vào cùng file):
    claims_<T|noT>.jsonl        S1: chunk_id, claims (Prompt 1 + Prompt 2), n_p1, truncated_p1, truncated_p2
    triples.jsonl               S2: claim, subject, predicate, object, source (p6 / 6a / 6b / rule)
    emb/{claims,entities}.npy   S3: vector bge-m3 đã chuẩn hóa (float16), cùng thứ tự với emb/{claims,entities}.json
    question_claims_<T|noT>_<split>_k<top>[_n<limit>].jsonl
                                S3: mỗi câu hỏi: question_idx, question, chunk_ids,
                                    claims [{text, chunk_id, score}] theo hạng đoạn rồi thứ tự trong đoạn (chưa gộp trùng)
    report_<split>_k<top>[_n<limit>].json   số liệu cho mốc 17/12: số claim, tỉ lệ nêu keyword, nguồn triple, tốc độ
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from src.claims.pipeline import (
    TRIPLE_SOURCES,
    VARIANTS,
    extract_claims,
    extract_triples,
    keyword_rate,
    question_claims,
)
from src.data import load_multihop, read_jsonl, write_jsonl
from src.llm import CJK_TEXT

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

SPLIT_FILES = {"val": "val_100.jsonl", "test": "test_400.jsonl", "multihop": None}  # multihop: load_multihop
RANKINGS = {5: "retrieved_{split}.jsonl", 10: "runs/rerank_{split}.jsonl"}
MAX_MODEL_LEN = 8192  # Prompt 2 gồm cả đoạn lẫn danh sách claim lượt 1; giống baseline
EMB_MODEL = "BAAI/bge-m3"  # cùng model và cách nạp với scripts/run_retrieval.py
RERANK_MODEL = "BAAI/bge-reranker-v2-m3"


def load_questions(data_dir: Path, split: str, limit: int | None) -> list[dict]:
    """Giống hệt scripts/run_baseline.py, để --limit 20 ra đúng 20 câu đã chạy baseline."""
    questions = load_multihop(data_dir) if split == "multihop" else read_jsonl(data_dir / SPLIT_FILES[split])
    if limit:
        keep = set(random.Random(42).sample(range(len(questions)), limit))
        questions = [q for i, q in enumerate(questions) if i in keep]  # giữ thứ tự gốc
    return questions


def load_ranking(data_dir: Path, split: str, top: int, questions: list[dict]) -> dict[str, list[str]]:
    path = data_dir / RANKINGS[top].format(split=split)
    run = {r["question_idx"]: r["chunk_ids"][:top] for r in read_jsonl(path)}
    missing = [q["question_idx"] for q in questions if q["question_idx"] not in run]
    if missing:
        raise SystemExit(f"{path} thiếu {len(missing)} câu hỏi, ví dụ {missing[:3]}")
    short = [q["question_idx"] for q in questions if len(run[q["question_idx"]]) < top]
    if short:
        log.warning("%d câu có ít hơn %d đoạn trong %s", len(short), top, path)
    return {q["question_idx"]: run[q["question_idx"]] for q in questions}


def upsert(path: Path, rows: list[dict], key: str) -> int:
    """Gộp vào file JSONL đã có (bản mới thay bản cũ cùng khóa, thứ tự cũ giữ nguyên). Trả về số dòng của file."""
    merged = {r[key]: r for r in (read_jsonl(path) if path.exists() else [])}
    merged.update({r[key]: r for r in rows})
    return write_jsonl(merged.values(), path)


def detect_gpus() -> list[str]:
    """Mã các GPU dùng được: theo CUDA_VISIBLE_DEVICES nếu đã đặt, không thì theo nvidia-smi. Không gọi torch, để tiến
    trình chính không chiếm bộ nhớ GPU của worker."""
    vis = os.environ.get("CUDA_VISIBLE_DEVICES")
    if vis is not None:
        return [x.strip() for x in vis.split(",") if x.strip() and x.strip() != "-1"]
    try:
        out = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    return [str(i) for i, line in enumerate(l for l in out.splitlines() if l.startswith("GPU "))]


def shard(items: list, n: int) -> list[list]:
    """Chia đều theo kiểu xen kẽ (phần tử i vào phần i mod n), bỏ phần rỗng."""
    return [part for part in (items[i::n] for i in range(n)) if part]


def _launch_workers(jobs: list[dict], gpus: list[str], log_prefix: Path) -> None:
    """Chạy mỗi việc ở một tiến trình riêng trên một GPU, chờ tất cả; tiến trình nào lỗi thì dừng, in cuối log của nó."""
    log_prefix.parent.mkdir(parents=True, exist_ok=True)
    procs = []
    for i, (job, gpu) in enumerate(zip(jobs, gpus)):
        job_path, log_path = Path(f"{log_prefix}_w{i}.json"), Path(f"{log_prefix}_w{i}.log")
        job_path.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
        log_f = log_path.open("w", encoding="utf-8")
        env = os.environ | {"CUDA_VISIBLE_DEVICES": gpu}
        cmd = [sys.executable, "-m", "scripts.run_claims", "--worker", str(job_path)]
        procs.append((subprocess.Popen(cmd, env=env, stdout=log_f, stderr=subprocess.STDOUT), log_f, log_path))
        log.info("Worker %d trên GPU %s: %d việc, log ở %s", i, gpu, len(job["items"]), log_path)
    failed = []
    for proc, log_f, log_path in procs:
        rc = proc.wait()
        log_f.close()
        if rc:
            failed.append((rc, log_path))
    for rc, log_path in failed:
        tail = log_path.read_text(encoding="utf-8", errors="replace")[-4000:]
        log.error("Worker lỗi (mã %d), cuối %s:\n%s", rc, log_path, tail)
    if failed:
        raise SystemExit(f"{len(failed)}/{len(procs)} worker lỗi; phần đã sinh vẫn nằm trong cache, chạy lại để tiếp")


def run_worker(job_path: Path) -> None:
    """Một worker: sinh output cho phần việc của mình bằng vLLM, ghi vào cache chung. Không ghi file kết quả."""
    from src.llm import LLM

    job = json.loads(job_path.read_text(encoding="utf-8"))
    llm = LLM(cache_path=job["cache"], max_model_len=MAX_MODEL_LEN)
    if job["step"] in ("s1", "s12"):
        chunk_of = {c["chunk_id"]: c for c in read_jsonl(Path(job["data_dir"]) / "chunks.jsonl")}
        chunks = [chunk_of[c] for c in job["items"]]
        res = extract_claims(llm, chunks, tuple(job["variants"]))
        if job["step"] == "s12":
            # Sinh output cho claim của các đoạn của worker; tiến trình chính dựng triple (cả luật cuối) từ cache
            keyword_of: dict[str, str] = {}
            for v in job["variants"]:
                for c in chunks:
                    for t in res[v][c["chunk_id"]]["claims"]:
                        keyword_of.setdefault(t, c["keyword"])
            extract_triples(llm, list(keyword_of), keyword_of)
    else:
        keyword_of = dict(job["items"])
        extract_triples(llm, list(keyword_of), keyword_of)
    log.info("Worker xong %s: %d việc. Cache: %s", job["step"], len(job["items"]), llm.usage())


def measure(llm, step: str, fn, warm=None):
    """Chạy fn, trả về (kết quả, số đo tốc độ). Token tính trên các lời gọi mới sinh (không tính phần lấy từ cache).
    warm: nếu có, chạy trước fn để sinh output song song (worker); thời gian và token tính cả phần này."""
    before, t0 = llm.usage(), time.time()
    if warm:
        warm()
    res = fn()
    sec, after = time.time() - t0, llm.usage()
    new = {k: after[k] - before[k] for k in after}
    speed = {"seconds": round(sec, 1), "new_calls": new["calls"], "in_tokens": new["in_tokens"],
             "out_tokens": new["out_tokens"],
             "in_tok_per_s": round(new["in_tokens"] / sec, 1) if new["calls"] else None,
             "out_tok_per_s": round(new["out_tokens"] / sec, 1) if new["calls"] else None}
    log.info("%s: %s", step, speed)
    return res, speed


def run_s1(llm, chunks: list[dict], variants: list[str], claims_dir: Path, parallel=None) -> dict:
    """parallel: None (một tiến trình) hoặc hàm (step, items) -> None chạy worker trên nhiều GPU trước khi đọc cache."""
    warm = parallel and (lambda: parallel("s1", [c["chunk_id"] for c in chunks]))
    res, speed = measure(llm, "S1", lambda: extract_claims(llm, chunks, tuple(variants)), warm)
    kw_of = {c["chunk_id"]: c["keyword"] for c in chunks}
    report = {"speed": speed}
    for v in variants:
        recs = list(res[v].values())
        n = [len(r["claims"]) for r in recs]
        claims = [t for r in recs for t in r["claims"]]
        rates = [x for x in (keyword_rate(r["claims"], kw_of[r["chunk_id"]]) for r in recs) if x is not None]
        report[v] = {
            "chunks": len(recs), "claims": sum(n), "claims_per_chunk_mean": round(statistics.mean(n), 2),
            "claims_per_chunk_max": max(n), "chunks_without_claims": sum(x == 0 for x in n),
            "claims_from_gleaning": sum(len(r["claims"]) - r["n_p1"] for r in recs),
            "truncated_p1": sum(r["truncated_p1"] for r in recs), "truncated_p2": sum(r["truncated_p2"] for r in recs),
            "keyword_rate_mean_over_chunks": round(statistics.mean(rates), 3) if rates else None,
            "claims_with_cjk": sum(bool(CJK_TEXT.search(t)) for t in claims),
        }
        rows = upsert(claims_dir / f"claims_{v}.jsonl", recs, "chunk_id")
        log.info("S1 %s: %s (file có %d đoạn)", v, report[v], rows)
    return report


def run_s2(llm, chunks: list[dict], variants: list[str], claims_dir: Path, parallel=None) -> dict:
    keyword_of: dict[str, str] = {}
    for v in variants:
        claims_of = load_claims(claims_dir, v, [c["chunk_id"] for c in chunks])
        for c in chunks:  # keyword của đoạn nguồn đầu tiên (thứ tự đoạn của lượt chạy, rồi T trước không-T)
            for t in claims_of[c["chunk_id"]]["claims"]:
                keyword_of.setdefault(t, c["keyword"])
    warm = parallel and (lambda: parallel("s2", list(keyword_of.items())))
    res, speed = measure(llm, "S2", lambda: extract_triples(llm, list(keyword_of), keyword_of), warm)
    by_source = {s: sum(r["source"] == s for r in res.values()) for s in TRIPLE_SOURCES}
    report = {"speed": speed, "claims": len(res), "by_source": by_source,
              "fallback_share": round(1 - by_source["p6"] / len(res), 4) if res else None}
    rows = upsert(claims_dir / "triples.jsonl", list(res.values()), "claim")
    log.info("S2: %s (file có %d claim)", report, rows)
    if report["fallback_share"] and report["fallback_share"] > 0.10:
        log.warning("Hơn 10% claim phải xuống fallback: xem lại Prompt 6 trên val (README GĐ2, mục Rủi ro)")
    return report


def load_claims(claims_dir: Path, variant: str, chunk_ids: list[str]) -> dict[str, dict]:
    path = claims_dir / f"claims_{variant}.jsonl"
    have = {r["chunk_id"]: r for r in read_jsonl(path)} if path.exists() else {}
    missing = [c for c in chunk_ids if c not in have]
    if missing:
        raise SystemExit(f"{path}: thiếu claim của {len(missing)} đoạn (chạy --steps s1 trước), ví dụ {missing[:3]}")
    return have


class EmbStore:
    """Vector bge-m3 theo văn bản, lưu dồn qua các lượt chạy: chỉ mã hóa văn bản chưa có."""

    def __init__(self, base: Path):
        self.npy, self.idx = base.with_suffix(".npy"), base.with_suffix(".json")
        self.texts: list[str] = json.loads(self.idx.read_text(encoding="utf-8")) if self.idx.exists() else []
        self.emb = np.load(self.npy) if self.npy.exists() else None
        assert self.emb is None or len(self.emb) == len(self.texts), f"{self.npy} lệch với {self.idx}"

    def add(self, texts: list[str], encode) -> int:
        have = set(self.texts)
        new = [t for t in dict.fromkeys(texts) if t not in have]
        if new:
            vec = encode(new).astype(np.float16)
            self.emb = vec if self.emb is None else np.concatenate([self.emb, vec])
            self.texts += new
            self.npy.parent.mkdir(parents=True, exist_ok=True)
            np.save(self.npy, self.emb)
            self.idx.write_text(json.dumps(self.texts, ensure_ascii=False), encoding="utf-8")
        return len(new)


def run_s3(questions, ranking, variants, claims_dir: Path, split: str, top: int, suffix: str, batch_size: int) -> dict:
    import torch
    from sentence_transformers import CrossEncoder, SentenceTransformer

    assert torch.cuda.is_available(), "Cần GPU cho bge-m3 và reranker"
    chunk_ids = list(dict.fromkeys(c for q in questions for c in ranking[q["question_idx"]]))
    triples = {r["claim"]: r for r in read_jsonl(claims_dir / "triples.jsonl")} if (claims_dir / "triples.jsonl").exists() else {}
    per_variant = {}
    for v in variants:
        claims_of = load_claims(claims_dir, v, chunk_ids)
        per_variant[v] = {q["question_idx"]: question_claims(ranking[q["question_idx"]], claims_of) for q in questions}
    all_claims = list(dict.fromkeys(c["text"] for qc in per_variant.values() for cl in qc.values() for c in cl))
    missing = [c for c in all_claims if c not in triples]
    if missing:
        raise SystemExit(f"triples.jsonl thiếu {len(missing)} claim (chạy --steps s2 trước), ví dụ {missing[:2]}")
    entities = list(dict.fromkeys(e for c in all_claims for e in (triples[c]["subject"], triples[c]["object"])))

    t0 = time.time()
    embedder = SentenceTransformer(EMB_MODEL, device="cuda").half()
    embedder.max_seq_length = 512

    def encode(texts):
        return embedder.encode(texts, batch_size=batch_size, normalize_embeddings=True, convert_to_numpy=True,
                               show_progress_bar=False)

    new_claims = EmbStore(claims_dir / "emb" / "claims").add(all_claims, encode)
    new_ents = EmbStore(claims_dir / "emb" / "entities").add(entities, encode)
    t_emb = time.time() - t0
    del embedder
    torch.cuda.empty_cache()

    t0 = time.time()
    reranker = CrossEncoder(RERANK_MODEL, device="cuda", max_length=1024)
    reranker.model.half()
    q_text = {q["question_idx"]: q["question"] for q in questions}
    pairs = list(dict.fromkeys((qi, c["text"]) for qc in per_variant.values() for qi, cl in qc.items() for c in cl))
    scores = reranker.predict([(q_text[qi], t) for qi, t in pairs], batch_size=batch_size, show_progress_bar=False)
    score_of = {p: round(float(s), 6) for p, s in zip(pairs, scores)}
    t_rerank = time.time() - t0

    report = {"seconds_embed": round(t_emb, 1), "seconds_rerank": round(t_rerank, 1), "new_claim_vectors": new_claims,
              "new_entity_vectors": new_ents, "rerank_pairs": len(pairs)}
    for v in variants:
        rows = [{"question_idx": q["question_idx"], "question": q["question"], "chunk_ids": ranking[q["question_idx"]],
                 "claims": [c | {"score": score_of[(q["question_idx"], c["text"])]}
                            for c in per_variant[v][q["question_idx"]]]}
                for q in questions]
        path = claims_dir / f"question_claims_{v}_{split}_k{top}{suffix}.jsonl"
        write_jsonl(rows, path)
        n = [len(r["claims"]) for r in rows]
        report[v] = {"claims_per_question_mean": round(statistics.mean(n), 1), "claims_per_question_max": max(n),
                     "unique_claims_per_question_mean": round(statistics.mean(len({c["text"] for c in r["claims"]})
                                                                              for r in rows), 1)}
        log.info("S3 %s -> %s: %s", v, path, report[v])
    log.info("S3: %s", {k: x for k, x in report.items() if k not in variants})
    return report


def main() -> None:
    p = argparse.ArgumentParser(description="CLAIMS S1–S3.", formatter_class=argparse.RawDescriptionHelpFormatter,
                                epilog=__doc__)
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    p.add_argument("--out-dir", type=Path, default=Path("outputs"))
    p.add_argument("--cache", type=Path, default=Path("outputs/llm_cache.sqlite"))
    p.add_argument("--split", choices=list(SPLIT_FILES), default="val")
    p.add_argument("--top", type=int, choices=sorted(RANKINGS), default=5)
    p.add_argument("--variants", nargs="+", choices=VARIANTS, default=list(VARIANTS),
                   help="Bản Prompt 1/2: T (neo tiêu đề) và noT (ablation, chỉ chạy trên val).")
    p.add_argument("--steps", nargs="+", choices=("s1", "s2", "s3"), default=["s1", "s2"])
    p.add_argument("--limit", type=int, help="Chỉ chạy N câu lấy ngẫu nhiên (seed 42, giống run_baseline).")
    p.add_argument("--cache-only", action="store_true", help="Không gọi model; thiếu cache thì báo lỗi (dùng ở local).")
    p.add_argument("--batch-size", type=int, default=64, help="Cỡ lô của bge-m3 và reranker (S3).")
    p.add_argument("--gpus", default="auto",
                   help="Số GPU cho S1, S2: auto (mọi GPU thấy được) hoặc một số; 1 = chạy trong tiến trình chính.")
    p.add_argument("--worker", type=Path, help=argparse.SUPPRESS)  # nội bộ: một worker của --gpus
    args = p.parse_args()
    if args.worker:
        run_worker(args.worker)
        return
    if "s3" in args.steps and len(args.steps) > 1:
        p.error("s3 chạy ở tiến trình riêng (vLLM giữ VRAM tới khi tiến trình kết thúc): gọi lại với --steps s3")

    questions = load_questions(args.data_dir, args.split, args.limit)
    ranking = load_ranking(args.data_dir, args.split, args.top, questions)
    chunk_ids = list(dict.fromkeys(c for q in questions for c in ranking[q["question_idx"]]))
    claims_dir = args.out_dir / "claims"
    suffix = f"_n{args.limit}" if args.limit else ""
    log.info("%s, top-%d: %d câu, %d đoạn khác nhau, bản %s, bước %s", args.split, args.top, len(questions),
             len(chunk_ids), args.variants, args.steps)

    report_path = claims_dir / f"report_{args.split}_k{args.top}{suffix}.json"
    report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else {}
    report |= {"split": args.split, "top": args.top, "questions": len(questions), "chunks": len(chunk_ids)}

    if "s3" in args.steps:
        report["s3"] = run_s3(questions, ranking, args.variants, claims_dir, args.split, args.top, suffix,
                              args.batch_size)
    else:
        from src.llm import LLM

        chunk_of = {c["chunk_id"]: c for c in read_jsonl(args.data_dir / "chunks.jsonl")}
        chunks = [chunk_of[c] for c in chunk_ids]
        gpus = [] if args.cache_only else detect_gpus()
        if args.gpus != "auto":
            if not args.gpus.isdigit() or int(args.gpus) < 1:
                p.error("--gpus phải là auto hoặc số nguyên >= 1")
            gpus = gpus[: int(args.gpus)]
        parallel = None
        if len(gpus) > 1:
            def parallel(step, items):  # noqa: E306
                parts = shard(items, len(gpus))
                jobs = [{"step": step, "items": part, "variants": args.variants, "cache": str(args.cache),
                         "data_dir": str(args.data_dir)} for part in parts]
                _launch_workers(jobs, gpus[: len(parts)],
                                claims_dir / "workers" / f"{step}_{args.split}_k{args.top}{suffix}")
        log.info("GPU thấy được: %s -> %s", gpus or "không có",
                 f"chia {len(gpus)} worker" if parallel else "chạy trong tiến trình chính")
        # Có worker thì tiến trình chính chỉ đọc cache: mọi output đều do worker sinh
        llm = LLM(cache_path=args.cache, cache_only=args.cache_only or parallel is not None, max_model_len=MAX_MODEL_LEN)
        if parallel and {"s1", "s2"} <= set(args.steps):
            # Một lượt worker cho cả S1 và S2; tốc độ ghi ở s12_speed, S1 và S2 sau đó chỉ đọc cache
            _, report["s12_speed"] = measure(llm, "S1+S2 (worker)", lambda: parallel("s12", chunk_ids))
            parallel = None
        if "s1" in args.steps:
            report["s1"] = run_s1(llm, chunks, args.variants, claims_dir, parallel)
        if "s2" in args.steps:
            report["s2"] = run_s2(llm, chunks, args.variants, claims_dir, parallel)
        report["gpus"] = len(gpus)
        log.info("Cache: %s", llm.usage())

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    log.info("Báo cáo: %s", report_path)


if __name__ == "__main__":
    main()
