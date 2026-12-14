"""Bước 5: sinh câu trả lời cho các baseline B0, B1, B2, B2-10, Bstar.

Chạy (sau scripts/run_retrieval.py; cần GPU, trừ khi mọi prompt đã có trong cache):
    python -m scripts.run_baseline --split val --limit 20     # chạy thử 20 câu
    python -m scripts.run_baseline --split val
    python -m scripts.run_baseline --split test --configs B0 B2

Ghi ra <out-dir>/<config>_<split>.jsonl (thêm hậu tố _n<limit> khi chạy thử), mỗi dòng: question_idx, topic,
question, reference, config, chunk_ids, context, prediction. Mọi prompt của một lần chạy gom vào MỘT lần generate().
"""

from __future__ import annotations

import argparse
import logging
import random
import statistics
from pathlib import Path

from src.baselines import CONFIGS, MULTIHOP_CONFIGS, RUN_SOURCES, load_run, select_passages
from src.data import load_multihop, read_jsonl, write_jsonl
from src.llm import CJK_TEXT, LLM
from src.prompts import ANSWER_MAX_TOKENS, answer_prompt, format_context

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

SPLIT_FILES = {"val": "val_100.jsonl", "test": "test_400.jsonl", "multihop": None}  # multihop: load_multihop
MAX_MODEL_LEN = 8192  # top-10 dài nhất khoảng 4,2–4,8k token, không vừa 4096 mặc định của src/llm.py


def build_rows(configs, questions, data_dir: Path, split: str) -> list[dict]:
    chunks = read_jsonl(data_dir / "chunks.jsonl")
    text_of = {c["chunk_id"]: c["text"] for c in chunks}
    heading_of_url = {c["url"]: c["heading"] for c in chunks}
    rows = []
    for config in configs:
        run = load_run(data_dir, config, split) if config in RUN_SOURCES else None
        for q in questions:
            sel = select_passages(config, q, run, text_of, heading_of_url)
            ids, context = ([], None) if sel is None else (sel[0], format_context(sel[1]))
            rows.append({"question_idx": q["question_idx"], "topic": q["topic"], "question": q["question"],
                         "reference": q["answer"], "config": config, "chunk_ids": ids, "context": context})
    return rows


def main() -> None:
    p = argparse.ArgumentParser(description="Bước 5: chạy baseline.")
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    p.add_argument("--out-dir", type=Path, default=Path("outputs"))
    p.add_argument("--cache", type=Path, default=Path("outputs/llm_cache.sqlite"))
    p.add_argument("--split", choices=list(SPLIT_FILES), default="val")
    p.add_argument("--configs", nargs="+", choices=MULTIHOP_CONFIGS,
                   help="Mặc định: B0 B1 B2 B2-10 Bstar; thêm B2g khi --split multihop.")
    p.add_argument("--limit", type=int, help="Chỉ chạy N câu lấy ngẫu nhiên (seed 42), để chạy thử.")
    p.add_argument("--cache-only", action="store_true", help="Không gọi model; thiếu cache thì báo lỗi (dùng ở local).")
    args = p.parse_args()

    multihop = args.split == "multihop"
    args.configs = args.configs or list(MULTIHOP_CONFIGS if multihop else CONFIGS)
    if "B2g" in args.configs and not multihop:
        p.error("B2g chỉ chạy được với --split multihop")
    questions = load_multihop(args.data_dir) if multihop else read_jsonl(args.data_dir / SPLIT_FILES[args.split])
    if args.limit:
        keep = set(random.Random(42).sample(range(len(questions)), args.limit))
        questions = [q for i, q in enumerate(questions) if i in keep]  # giữ thứ tự gốc
    rows = build_rows(args.configs, questions, args.data_dir, args.split)
    log.info("%d câu × %d cấu hình = %d prompt", len(questions), len(args.configs), len(rows))

    llm = LLM(cache_path=args.cache, cache_only=args.cache_only, max_model_len=MAX_MODEL_LEN)
    preds = llm.generate([answer_prompt(r["question"], r["context"]) for r in rows], max_tokens=ANSWER_MAX_TOKENS)

    suffix = f"_n{args.limit}" if args.limit else ""
    for config in args.configs:
        out = [r | {"prediction": pr.strip()} for r, pr in zip(rows, preds) if r["config"] == config]
        path = args.out_dir / f"{config}_{args.split}{suffix}.jsonl"
        write_jsonl(out, path)
        lens = [len(r["prediction"]) for r in out]
        log.info("%-6s -> %s | độ dài trả lời trung vị %d ký tự, dài nhất %d, rỗng %d, có chữ CJK %d",
                 config, path, statistics.median(lens), max(lens), sum(n == 0 for n in lens),
                 sum(bool(CJK_TEXT.search(r["prediction"])) for r in out))
    log.info("Cache: %s", llm.usage())


if __name__ == "__main__":
    main()
