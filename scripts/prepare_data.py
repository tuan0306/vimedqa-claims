"""Sinh các file dữ liệu chuẩn cho Giai đoạn 1 (P1).

Chạy:
    python scripts/prepare_data.py
    python scripts/prepare_data.py --out-dir data --seed 42
"""

from __future__ import annotations

import argparse
import logging
from collections import Counter
from pathlib import Path

from datasets import load_dataset

from src.data import DEFAULT_TOPICS, build_chunks, stratified_sample, write_jsonl

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def _get_topic_names(dataset) -> tuple[str, ...]:
    feat = dataset.features.get("topic")
    if feat is not None and hasattr(feat, "names") and feat.names:
        return tuple(feat.names)
    return DEFAULT_TOPICS


def main() -> None:
    parser = argparse.ArgumentParser(description="Chuẩn bị dữ liệu ViMedAQA và kho chia đoạn.")
    parser.add_argument("--out-dir", type=Path, default=Path("data"), help="Thư mục lưu file JSONL.")
    parser.add_argument("--seed", type=int, default=42, help="Seed lấy mẫu.")
    parser.add_argument("--test-per-topic", type=int, default=100, help="Số câu test mỗi chủ đề.")
    parser.add_argument("--val-per-topic", type=int, default=25, help="Số câu val mỗi chủ đề.")
    parser.add_argument("--max-chars", type=int, default=1200, help="Độ dài tối đa mỗi đoạn (ký tự).")
    parser.add_argument("--overlap", type=int, default=200, help="Độ chồng lấn giữa hai đoạn liên tiếp (ký tự).")
    args = parser.parse_args()

    logger.info("Đang tải tmnam20/ViMedAQA (config 'all')...")
    qa = load_dataset("tmnam20/ViMedAQA", "all")
    topic_names = _get_topic_names(qa["test"])
    logger.info("Các chủ đề: %s", topic_names)

    test_rows = stratified_sample(
        qa["test"],
        per_topic=args.test_per_topic,
        seed=args.seed,
        max_per_article=1,
        topic_names=topic_names,
    )
    val_rows = stratified_sample(
        qa["validation"],
        per_topic=args.val_per_topic,
        seed=args.seed,
        max_per_article=1,
        topic_names=topic_names,
    )

    test_path = args.out_dir / f"test_{len(test_rows)}.jsonl"
    val_path = args.out_dir / f"val_{len(val_rows)}.jsonl"
    write_jsonl(test_rows, test_path)
    write_jsonl(val_rows, val_path)
    logger.info("Đã ghi %s: %s", test_path, dict(Counter(r["topic"] for r in test_rows)))
    logger.info("Đã ghi %s: %s", val_path, dict(Counter(r["topic"] for r in val_rows)))

    logger.info("Đang tải tmnam20/ViMedAQA-database (config 'all')...")
    db = load_dataset("tmnam20/ViMedAQA-database", "all", split="train")
    chunks = build_chunks(db, max_chars=args.max_chars, overlap=args.overlap)
    chunks_path = args.out_dir / "chunks.jsonl"
    write_jsonl(chunks, chunks_path)
    logger.info(
        "Đã ghi %s: %d đoạn từ %d bài (%s)",
        chunks_path,
        len(chunks),
        len(db),
        dict(Counter(c["topic"] for c in chunks)),
    )


if __name__ == "__main__":
    main()