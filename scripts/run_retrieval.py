"""Bước 3: chạy truy xuất cho val và test, ghi danh sách xếp hạng và file truy xuất dùng chung.

Chạy (sau scripts/prepare_data.py):
    python -m scripts.run_retrieval --bm25-only     # local, không cần GPU
    python -m scripts.run_retrieval                 # Kaggle GPU: BM25, dense, RRF, rerank

Ghi ra:
    <data-dir>/runs/{bm25,dense,rrf,rerank}_{val,test}.jsonl   top-20 mỗi cách, để tính bảng so sánh
    <data-dir>/retrieved_{val,test}.jsonl                       top-5 sau rerank; B2, A1, A2, Full bắt buộc đọc file này
    <data-dir>/index/chunk_emb.npy, chunk_ids.txt               vector bge-m3 của kho (float16), dùng lại cho HyDE
Bảng độ đo: python -m scripts.eval_retrieval
"""

from __future__ import annotations

import argparse
import json
import logging
import time
from pathlib import Path

import numpy as np

from src.data import load_multihop, read_jsonl, write_jsonl
from src.retrieval import BM25, dense_search, rrf, tokenize

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

SPLITS = {"val": "val_100.jsonl", "test": "test_400.jsonl"}
EMB_MODEL = "BAAI/bge-m3"
RERANK_MODEL = "BAAI/bge-reranker-v2-m3"


def write_run(path: Path, questions: list[dict], hits: list[list[tuple]], chunk_ids: list[str] | None) -> None:
    """hits: mỗi câu một danh sách (đoạn, điểm); đoạn là chỉ số (cần chunk_ids) hoặc chunk_id."""
    rows = []
    for q, h in zip(questions, hits):
        ids = [chunk_ids[i] if chunk_ids else i for i, _ in h]
        rows.append({"question_idx": q["question_idx"], "chunk_ids": ids, "scores": [round(s, 6) for _, s in h]})
    write_jsonl(rows, path)


def encode_chunks(model, texts: list[str], index_dir: Path, chunk_ids: list[str], batch_size: int) -> np.ndarray:
    emb_path, ids_path = index_dir / "chunk_emb.npy", index_dir / "chunk_ids.txt"
    if emb_path.exists() and ids_path.exists():
        assert ids_path.read_text(encoding="utf-8").split("\n") == chunk_ids, "chunk_ids.txt lệch với chunks.jsonl"
        log.info("Dùng lại vector đã lưu ở %s", emb_path)
        return np.load(emb_path)
    t0 = time.time()
    emb = model.encode(texts, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=True,
                       convert_to_numpy=True)
    log.info("Mã hóa %d đoạn mất %.0f giây", len(texts), time.time() - t0)
    index_dir.mkdir(parents=True, exist_ok=True)
    np.save(emb_path, emb.astype(np.float16))
    ids_path.write_text("\n".join(chunk_ids), encoding="utf-8")
    return emb


def main() -> None:
    p = argparse.ArgumentParser(description="Bước 3: truy xuất.")
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    p.add_argument("--splits", nargs="+", choices=[*SPLITS, "multihop"], default=list(SPLITS),
                   help="Tập câu hỏi cần truy xuất (multihop: data/multihop_final.jsonl).")
    p.add_argument("--bm25-only", action="store_true", help="Chỉ chạy BM25 (local, không cần GPU).")
    p.add_argument("--top-each", type=int, default=20, help="Số đoạn lấy từ mỗi nguồn và số đoạn đưa vào rerank.")
    p.add_argument("--keep", type=int, default=5, help="Số đoạn giữ lại sau rerank.")
    p.add_argument("--rrf-k", type=int, default=60)
    p.add_argument("--batch-size", type=int, default=32)
    args = p.parse_args()

    chunks = read_jsonl(args.data_dir / "chunks.jsonl")
    chunk_ids = [c["chunk_id"] for c in chunks]
    texts = [c["text"] for c in chunks]
    text_of = dict(zip(chunk_ids, texts))
    splits = {n: load_multihop(args.data_dir) if n == "multihop" else read_jsonl(args.data_dir / SPLITS[n])
              for n in args.splits}
    runs_dir = args.data_dir / "runs"
    log.info("Kho %d đoạn; %s", len(chunks), {n: len(q) for n, q in splits.items()})

    t0 = time.time()
    bm25 = BM25([tokenize(t) for t in texts])
    log.info("Dựng BM25 mất %.0f giây", time.time() - t0)
    bm25_hits = {n: bm25.search([tokenize(q["question"]) for q in qs], k=args.top_each) for n, qs in splits.items()}
    for n, qs in splits.items():
        write_run(runs_dir / f"bm25_{n}.jsonl", qs, bm25_hits[n], chunk_ids)
    if args.bm25_only:
        log.info("Xong BM25, ghi ở %s", runs_dir)
        return

    import torch
    from sentence_transformers import CrossEncoder, SentenceTransformer

    assert torch.cuda.is_available(), "Cần GPU cho bge-m3 và reranker"
    embedder = SentenceTransformer(EMB_MODEL, device="cuda").half()  # .half() chạy được ở mọi phiên bản sentence-transformers
    embedder.max_seq_length = 512
    n_long = sum(len(ids) > 512 for ids in embedder.tokenizer(texts, add_special_tokens=True)["input_ids"])
    log.info("Đoạn dài hơn 512 token (bị cắt khi mã hóa): %d/%d", n_long, len(texts))
    chunk_emb = encode_chunks(embedder, texts, args.data_dir / "index", chunk_ids, args.batch_size)

    reranker = CrossEncoder(RERANK_MODEL, device="cuda", max_length=1024)
    reranker.model.half()
    for n, qs in splits.items():
        q_emb = embedder.encode([q["question"] for q in qs], normalize_embeddings=True, convert_to_numpy=True)
        dense_hits = dense_search(q_emb, chunk_emb, k=args.top_each)
        write_run(runs_dir / f"dense_{n}.jsonl", qs, dense_hits, chunk_ids)

        fused = [rrf([[i for i, _ in b], [i for i, _ in d]], k=args.rrf_k, top=args.top_each)
                 for b, d in zip(bm25_hits[n], dense_hits)]
        write_run(runs_dir / f"rrf_{n}.jsonl", qs, fused, chunk_ids)

        t0 = time.time()
        pairs = [(q["question"], text_of[chunk_ids[i]]) for q, f in zip(qs, fused) for i, _ in f]
        scores = reranker.predict(pairs, batch_size=args.batch_size, show_progress_bar=True)
        log.info("Rerank %d cặp (%s) mất %.0f giây", len(pairs), n, time.time() - t0)
        reranked, pos = [], 0
        for f in fused:
            s = [float(x) for x in scores[pos : pos + len(f)]]
            pos += len(f)
            reranked.append(sorted(((i, si) for (i, _), si in zip(f, s)), key=lambda x: -x[1]))
        write_run(runs_dir / f"rerank_{n}.jsonl", qs, reranked, chunk_ids)
        write_run(args.data_dir / f"retrieved_{n}.jsonl", qs, [r[: args.keep] for r in reranked], chunk_ids)

    config = {"emb_model": EMB_MODEL, "rerank_model": RERANK_MODEL, "query": "question only",
              "tokenize": "syllable, lowercase, \\w+", "top_each": args.top_each, "rrf_k": args.rrf_k,
              "keep": args.keep, "emb_max_seq_length": 512, "rerank_max_length": 1024, "chunks_truncated": n_long}
    (runs_dir / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=1), encoding="utf-8")
    log.info("Xong. File dùng chung: %s", [str(args.data_dir / f"retrieved_{n}.jsonl") for n in splits])


if __name__ == "__main__":
    main()
