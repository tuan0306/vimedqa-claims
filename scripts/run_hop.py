"""CLAIMS-Hop T4: chấm reranker cho mọi đoạn ứng viên của bước nhảy (docs/giai_doan_3/README.md, 3.2).

Chạy (GPU, Kaggle; cần claim S1 của đoạn B2, tức question_claims_T_<split>_k5.jsonl của run_claims --steps s3):
    python -m scripts.run_hop --split val --qc outputs/claims/question_claims_T_val_k5.jsonl
    python -m scripts.run_hop --split multihop --qc .../question_claims_T_multihop_k5.jsonl --limit 20   # chạy thử

Ghi outputs/hop/hop_<split>[_n<limit>].jsonl, mỗi câu: question_idx, docs (bài ứng viên đã xếp, tối đa --max-docs:
doc_id, n_claims, best_score, bridge), cands ([chunk_id, hạng bài, logit với câu hỏi, logit với câu hỏi + claim cầu
nối]). Chọn (M, N, truy vấn) sau đó ở local bằng src.hop.choose_hop, không cần GPU.
"""

from __future__ import annotations

import argparse
import logging
import statistics
import time
from collections import defaultdict
from pathlib import Path

from scripts.run_claims import RERANK_MODEL, Reranker, load_questions
from src.data import read_jsonl, write_jsonl
from src.hop import candidate_chunks, keyword_index, link_docs

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)


def build_rows(questions: list[dict], qc: dict[str, dict], chunks: list[dict], max_docs: int,
               min_syllables: int) -> tuple[list[dict], list[tuple[str, str]]]:
    """Bài ứng viên và đoạn ứng viên của từng câu; trả về (dòng chưa có điểm, các cặp cần chấm theo thứ tự)."""
    index = keyword_index(chunks, min_syllables)
    doc_of = {c["chunk_id"]: c["doc_id"] for c in chunks}
    chunks_of_doc: dict[str, list[str]] = defaultdict(list)
    for c in chunks:
        chunks_of_doc[c["doc_id"]].append(c["chunk_id"])
    text_of = {c["chunk_id"]: c["text"] for c in chunks}
    rows, pairs = [], []
    for q in questions:
        r = qc[q["question_idx"]]
        docs = link_docs(r["claims"], r["question"], {doc_of[c] for c in r["chunk_ids"]}, index)[:max_docs]
        cands = candidate_chunks(r["question"], docs, chunks_of_doc, max_docs)
        rows.append({"question_idx": q["question_idx"], "docs": docs, "cands": [[c[0], c[1]] for c in cands]})
        pairs += [p for cid, _, q1, q2 in cands for p in ((q1, text_of[cid]), (q2, text_of[cid]))]
    return rows, pairs


def main() -> None:
    p = argparse.ArgumentParser(description="CLAIMS-Hop: chấm đoạn ứng viên của bước nhảy.")
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    p.add_argument("--out-dir", type=Path, default=Path("outputs"))
    p.add_argument("--split", choices=("val", "test", "multihop"), required=True)
    p.add_argument("--qc", type=Path, required=True, help="question_claims_T_<split>_k5.jsonl (claim S1 của đoạn B2)")
    p.add_argument("--max-docs", type=int, default=10, help="Số bài ứng viên tối đa được chấm (M lớn nhất của lưới).")
    p.add_argument("--min-syllables", type=int, default=2, help="Độ dài keyword tối thiểu (chọn 18/12 trên dev).")
    p.add_argument("--limit", type=int, help="Chỉ chạy N câu lấy ngẫu nhiên (seed 42, giống run_claims).")
    p.add_argument("--batch-size", type=int, default=64)
    p.add_argument("--shard", default="0/1", help="i/n: chỉ chạy câu thứ i, i+n, ... (mỗi GPU một phần); ghi hậu tố _s<i>")
    args = p.parse_args()

    questions = load_questions(args.data_dir, args.split, args.limit)
    shard, n_shards = map(int, args.shard.split("/"))
    questions = questions[shard::n_shards]
    qc = {r["question_idx"]: r for r in read_jsonl(args.qc)}
    missing = [q["question_idx"] for q in questions if q["question_idx"] not in qc]
    if missing:
        raise SystemExit(f"{args.qc} thiếu {len(missing)} câu, ví dụ {missing[:3]}")
    rows, pairs = build_rows(questions, qc, list(read_jsonl(args.data_dir / "chunks.jsonl")), args.max_docs,
                             args.min_syllables)
    n_docs = [len(r["docs"]) for r in rows]
    log.info("%s: %d câu, bài ứng viên/câu trung vị %s (0 bài: %d câu), %d cặp cần chấm bằng %s", args.split,
             len(rows), statistics.median(n_docs), n_docs.count(0), len(pairs), RERANK_MODEL)

    import torch

    t0 = time.time()
    scores = iter(Reranker("cuda" if torch.cuda.is_available() else "cpu", args.batch_size)(pairs))
    for r in rows:
        r["cands"] = [[cid, rank, round(next(scores), 4), round(next(scores), 4)] for cid, rank in r["cands"]]
    log.info("Chấm xong trong %.0f giây", time.time() - t0)

    out = args.out_dir / "hop" / (f"hop_{args.split}{f'_n{args.limit}' if args.limit else ''}"
                                   f"{f'_s{shard}' if n_shards > 1 else ''}.jsonl")
    write_jsonl(rows, out)
    log.info("Ghi %s", out)


if __name__ == "__main__":
    main()
