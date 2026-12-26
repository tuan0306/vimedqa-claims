"""Bước 5: sinh câu trả lời cho các baseline B0, B1, B2, B2-10, Bstar.

Chạy (sau scripts/run_retrieval.py; cần GPU, trừ khi mọi prompt đã có trong cache):
    python -m scripts.run_baseline --split val --limit 20     # chạy thử 20 câu
    python -m scripts.run_baseline --split val
    python -m scripts.run_baseline --split test --configs B0 B2
    python -m scripts.run_baseline --split val --configs B2+hop B2+S B2+hop+S --hop-file outputs/hop/hop_val.jsonl \
        --hop-m 5 --hop-n 2 --hop-query q --summaries outputs/graphs/Full_val.jsonl     # CLAIMS-Hop (GĐ3)

Ghi ra <out-dir>/<config>_<split>.jsonl (thêm hậu tố _n<limit> khi chạy thử), mỗi dòng: question_idx, topic,
question, reference, config, chunk_ids, context, prediction. Mọi prompt của một lần chạy gom vào MỘT lần generate().
"""

from __future__ import annotations

import argparse
import json
import logging
import random
import statistics
from pathlib import Path

from src.baselines import CONFIGS, HOP_CONFIGS, MULTIHOP_CONFIGS, RUN_SOURCES, load_run, select_passages
from src.data import QUESTION_FILES, load_split, read_jsonl, write_jsonl
from src.hop import QUERIES, choose_hop
from src.llm import CJK_TEXT, DEFAULT_MODEL, LLM
from src.prompts import ANSWER_MAX_TOKENS, answer_prompt, format_context

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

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
    p.add_argument("--split", choices=list(QUESTION_FILES), default="val")
    p.add_argument("--model", default=DEFAULT_MODEL, help="Model vLLM (GĐ6 khối M); model khác thì đặt --out-dir, --cache riêng")
    p.add_argument("--configs", nargs="+", choices=(*MULTIHOP_CONFIGS, *HOP_CONFIGS),
                   help="Mặc định: B0 B1 B2 B2-10 Bstar; thêm B2g khi --split multihop.")
    p.add_argument("--limit", type=int, help="Chỉ chạy N câu lấy ngẫu nhiên (seed 42), để chạy thử.")
    p.add_argument("--cache-only", action="store_true", help="Không gọi model; thiếu cache thì báo lỗi (dùng ở local).")
    p.add_argument("--hop-file", type=Path, help="B2+hop*: outputs/hop/hop_<split>.jsonl của scripts/run_hop.py")
    p.add_argument("--hop-m", type=int, default=5, help="B2+hop*: số bài ứng viên đầu được xét (M)")
    p.add_argument("--hop-n", type=int, default=2, help="B2+hop*: số đoạn bước nhảy thêm vào (N)")
    p.add_argument("--hop-query", choices=QUERIES, default="q", help="B2+hop*: truy vấn chấm đoạn")
    p.add_argument("--summaries", type=Path, help="B2+S, B2+hop+S: file đồ thị Full (outputs/graphs/Full_<split>.jsonl)")
    p.add_argument("--subset", help="Chỉ chạy các câu trong FILE.json:KHÓA, vd docs/giai_doan_3/multihop_split.json:dev; "
                   "thêm hậu tố _<KHÓA> vào tên file")
    p.add_argument("--tag", default="", help="Thêm vào tên cấu hình và tên file, vd -m5n2q khi thử nhiều tham số")
    args = p.parse_args()

    multihop = args.split == "multihop"
    args.configs = args.configs or list(MULTIHOP_CONFIGS if multihop else CONFIGS)
    if "B2g" in args.configs and not multihop:
        p.error("B2g chỉ chạy được với --split multihop")
    questions = load_split(args.data_dir, args.split)
    if args.limit:
        keep = set(random.Random(42).sample(range(len(questions)), args.limit))
        questions = [q for i, q in enumerate(questions) if i in keep]  # giữ thứ tự gốc
    if args.subset:
        path, key = args.subset.rsplit(":", 1)
        keep = set(json.load(open(path, encoding="utf-8"))[key])
        questions = [q for q in questions if q["question_idx"] in keep]
    if any("hop" in c for c in args.configs):
        if not args.hop_file:
            p.error("B2+hop* cần --hop-file")
        hop = {r["question_idx"]: choose_hop(r["cands"], args.hop_m, args.hop_n, args.hop_query)
               for r in read_jsonl(args.hop_file)}
        questions = [q | {"hop_chunk_ids": hop[q["question_idx"]]} for q in questions]
    if any(c.endswith("+S") for c in args.configs):
        if not args.summaries:
            p.error("B2+S, B2+hop+S cần --summaries")
        summ = {r["question_idx"]: [r["summaries"][k] for k in r["claims_of_interest"]]
                for r in read_jsonl(args.summaries)}  # cùng thứ tự với ngữ cảnh Full
        questions = [q | {"summaries": summ[q["question_idx"]]} for q in questions]
    rows = build_rows(args.configs, questions, args.data_dir, args.split)
    log.info("%d câu × %d cấu hình = %d prompt", len(questions), len(args.configs), len(rows))

    llm = LLM(args.model, cache_path=args.cache, cache_only=args.cache_only, max_model_len=MAX_MODEL_LEN)
    preds = llm.generate([answer_prompt(r["question"], r["context"]) for r in rows], max_tokens=ANSWER_MAX_TOKENS)

    suffix = (f"_n{args.limit}" if args.limit else "") + (f"_{args.subset.rsplit(':', 1)[1]}" if args.subset else "")
    for config in args.configs:
        out = [r | {"config": config + args.tag, "prediction": pr.strip()}
               for r, pr in zip(rows, preds) if r["config"] == config]
        path = args.out_dir / f"{config}{args.tag}_{args.split}{suffix}.jsonl"
        write_jsonl(out, path)
        lens = [len(r["prediction"]) for r in out]
        log.info("%-6s -> %s | độ dài trả lời trung vị %d ký tự, dài nhất %d, rỗng %d, có chữ CJK %d",
                 config, path, statistics.median(lens), max(lens), sum(n == 0 for n in lens),
                 sum(bool(CJK_TEXT.search(r["prediction"])) for r in out))
    log.info("Cache: %s", llm.usage())


if __name__ == "__main__":
    main()
