"""Bước 3: bảng so sánh các cách truy xuất (Markdown, tiếng Anh, đưa thẳng vào báo cáo).

Chạy (sau scripts/run_retrieval.py):
    python -m scripts.eval_retrieval
    python -m scripts.eval_retrieval --split test
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

from src.data import read_jsonl
from src.retrieval import gold_chunk_ids, retrieval_metrics

METHODS = {"bm25": "BM25", "dense": "Dense (bge-m3)", "rrf": "Hybrid RRF", "rerank": "Hybrid RRF + rerank"}
SPLIT_FILES = {"val": "val_100.jsonl", "test": "test_400.jsonl"}


def main() -> None:
    p = argparse.ArgumentParser(description="Bảng độ đo truy xuất.")
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    p.add_argument("--split", choices=list(SPLIT_FILES), default="val")
    args = p.parse_args()

    chunks = read_jsonl(args.data_dir / "chunks.jsonl")
    url_of = {c["chunk_id"]: c["url"] for c in chunks}
    by_url = defaultdict(list)
    for c in chunks:
        by_url[c["url"]].append(c)
    questions = read_jsonl(args.data_dir / SPLIT_FILES[args.split])
    gold = {q["question_idx"]: gold_chunk_ids(q, by_url[q["article_url"]]) for q in questions}
    assert all(gold.values()), "Có câu không xác định được đoạn đúng"

    n = len(questions)
    print(f"**Retrieval on {args.split} ({n} questions), query = question only.** "
          "R@k and MRR: article level (gold `article_url`). Hit@k: chunk level (chunk containing the gold context). "
          "R@k and Hit@k in %.\n")
    print("| Method | R@1 | R@5 | R@10 | MRR@20 | Hit@1 | Hit@5 | Hit@10 |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for key, name in METHODS.items():
        path = args.data_dir / "runs" / f"{key}_{args.split}.jsonl"
        if not path.exists():
            continue
        rows = read_jsonl(path)
        runs = {r["question_idx"]: r["chunk_ids"] for r in rows}
        assert len(runs) == n and set(runs) == set(gold), f"{path} không khớp tập câu hỏi"
        m = retrieval_metrics(questions, runs, url_of, gold)
        cells = [f"{100 * m[c]:.1f}" for c in ("R@1", "R@5", "R@10")] + [f"{m['MRR']:.3f}"]
        cells += [f"{100 * m[c]:.1f}" for c in ("Hit@1", "Hit@5", "Hit@10")]
        print(f"| {name} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
