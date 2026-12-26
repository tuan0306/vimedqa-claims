"""GĐ6 khối V: mẫu ViHERMES và đoạn ngữ cảnh (docs/giai_doan_6/README.md, 4.3).

    python -m scripts.prepare_vihermes --source <repo ViHERMES>/dataset/dataset.jsonl    # local, ghi data/vihermes/
    python -m scripts.prepare_vihermes --rerank --shard 0/2                              # GPU: xếp đoạn theo reranker

Dữ liệu: Nguyen et al., ACIIDS 2026, https://github.com/ura-hcmut/ViHERMES. 80 câu 2 bước và 80 câu 3 bước, seed 42, mỗi
bộ văn bản (source_tuple_id) một câu; chỉ lấy câu có đoạn bằng chứng chia ra không quá 6 đoạn và đáp án không quá 800 ký
tự. Lượt thử: 14 câu của các bộ còn lại. Ngữ cảnh: mọi đoạn bằng chứng, thêm ít nhất 2 đoạn nhiễu do BM25 chọn từ văn bản
khác, tổng tối thiểu 5 đoạn.
Thư mục riêng data/vihermes/ có cùng cấu trúc với data/ nên các script khác chỉ cần --data-dir data/vihermes --split
vihermes --top 10: chunks.jsonl, vihermes_160.jsonl, vihermes_pilot.jsonl, candidates.jsonl, runs/rerank_vihermes.jsonl.
"""

from __future__ import annotations

import argparse
import random
import re
from collections import Counter
from pathlib import Path

from src.data import QUESTION_FILES, _format_chunk_text, chunk_section, normalize_text, read_jsonl, write_jsonl
from src.retrieval import BM25, tokenize

SEED, PER_HOP, HOPS, PILOT = 42, 80, (2, 3), 14
MAX_EVIDENCE_CHUNKS, MAX_ANSWER_CHARS, MIN_NOISE, MIN_CHUNKS = 6, 800, 2, 5
_CONTEXT = re.compile(r"\[CONTEXT \d+\]\nID: (.*?)\nTitle: (.*?)\nBody:\n(.*?)(?=\n\n\[CONTEXT \d+\]\nID: |\Z)", re.S)


def contexts(block: str) -> dict[str, tuple[str, str]]:
    """context_block -> {mã đoạn văn bản: (tên văn bản, nội dung)}."""
    return {m[1].strip(): (normalize_text(m[2]), normalize_text(m[3])) for m in _CONTEXT.finditer(block)}


def passage_chunks(cid: str, title: str, body: str) -> list[dict]:
    """Chia như kho chính (1.200/200). Tên văn bản thay cho cả tiêu đề bài lẫn chủ thể chính của Prompt 1."""
    return [{"chunk_id": f"{cid}_c{i:02d}", "doc_id": cid, "url": cid, "topic": "regulation", "heading": title,
             "keyword": title, "section_title": "", "text": _format_chunk_text(title, "", piece)}
            for i, piece in enumerate(chunk_section(body))]


def sample_questions(rows: list[dict], chunks_of: dict[str, list[dict]]) -> tuple[list[dict], list[dict]]:
    """(mẫu chính, mẫu chạy thử): mỗi bộ văn bản một câu, hai mẫu không chung bộ."""
    rng, main_, rest = random.Random(SEED), [], []
    for hop in HOPS:
        tuples: dict[str, list[dict]] = {}
        for i, r in enumerate(rows):
            n = sum(len(chunks_of[c]) for c in r["used_context_ids"])
            if r["hop_level"] == hop and n <= MAX_EVIDENCE_CHUNKS and len(r["answer"]) <= MAX_ANSWER_CHARS:
                tuples.setdefault(r["source_tuple_id"], []).append(r | {"row": i})
        order = rng.sample(sorted(tuples), len(tuples))
        picked = [rng.choice(tuples[t]) for t in order]
        main_ += picked[:PER_HOP]
        rest += picked[PER_HOP:]
    pilot = rng.sample(rest, PILOT)

    def question(r: dict) -> dict:  # id của ViHERMES chỉ duy nhất trong một lượt sinh, nên mã câu dùng số dòng file gốc
        return {"question_idx": f"vh_{r['row']:04d}", "topic": f"hop{r['hop_level']}",
                "question": normalize_text(r["question"]), "answer": normalize_text(r["answer"]),
                "source_tuple_id": r["source_tuple_id"],
                "evidence_chunk_ids": [c["chunk_id"] for d in r["used_context_ids"] for c in chunks_of[d]]}

    return [question(r) for r in main_], [question(r) for r in pilot]


def add_noise(question: dict, hits: list[str], title_of: dict[str, str]) -> list[str]:
    """Đoạn bằng chứng rồi đoạn nhiễu theo hạng BM25, bỏ mọi đoạn cùng tên văn bản với bằng chứng (một văn bản có thể
    bị ViHERMES tách thành nhiều đoạn mã khác nhau)."""
    gold = question["evidence_chunk_ids"]
    titles = {title_of[c] for c in gold}
    need = max(MIN_NOISE, MIN_CHUNKS - len(gold))
    noise = [c for c in hits if title_of[c] not in titles][:need]
    assert len(noise) == need, question["question_idx"]
    return gold + noise


def prepare(source: Path, out: Path) -> None:
    rows = read_jsonl(source)
    passages: dict[str, tuple[str, str]] = {}
    for r in rows:
        ctx = contexts(r["context_block"])
        assert set(r["used_context_ids"]) <= set(ctx), r["source_tuple_id"]
        for cid, x in ctx.items():
            assert passages.setdefault(cid, x) == x, f"{cid} có hai nội dung"
    chunks_of = {cid: passage_chunks(cid, *x) for cid, x in passages.items()}
    chunks = [c for cs in chunks_of.values() for c in cs]
    main_, pilot = sample_questions(rows, chunks_of)
    ids, title_of = [c["chunk_id"] for c in chunks], {c["chunk_id"]: c["heading"] for c in chunks}
    bm25 = BM25([tokenize(c["text"]) for c in chunks])
    questions = main_ + pilot
    hits = bm25.search([tokenize(q["question"]) for q in questions], k=100)
    cands = [{"question_idx": q["question_idx"], "chunk_ids": add_noise(q, [ids[i] for i, _ in h], title_of)}
             for q, h in zip(questions, hits)]
    write_jsonl(chunks, out / "chunks.jsonl")
    write_jsonl(main_, out / QUESTION_FILES["vihermes"])
    write_jsonl(pilot, out / "vihermes_pilot.jsonl")
    write_jsonl(cands, out / "candidates.jsonl")
    n = [len(c["chunk_ids"]) for c in cands]
    print(f"{len(passages)} đoạn văn bản, {len(chunks)} đoạn sau khi chia; mẫu {dict(Counter(q['topic'] for q in main_))}, "
          f"{len({q['source_tuple_id'] for q in main_})} bộ; thử {len(pilot)}")
    print(f"Số đoạn mỗi câu: {dict(sorted(Counter(n).items()))}")


def rerank(out: Path, shard: str) -> None:
    from scripts.run_claims import Reranker

    i, n = map(int, shard.split("/"))
    text_of = {c["chunk_id"]: c["text"] for c in read_jsonl(out / "chunks.jsonl")}
    q_of = {q["question_idx"]: q["question"] for f in (QUESTION_FILES["vihermes"], "vihermes_pilot.jsonl")
            for q in read_jsonl(out / f)}
    cands = read_jsonl(out / "candidates.jsonl")[i::n]
    scores = iter(Reranker("cuda", 32)([(q_of[c["question_idx"]], text_of[k]) for c in cands for k in c["chunk_ids"]]))
    rows = []
    for c in cands:
        ranked = sorted(((k, next(scores)) for k in c["chunk_ids"]), key=lambda x: -x[1])
        rows.append({"question_idx": c["question_idx"], "chunk_ids": [k for k, _ in ranked],
                     "scores": [round(s, 6) for _, s in ranked]})
    write_jsonl(rows, out / "runs" / f"rerank_vihermes{f'_s{i}' if n > 1 else ''}.jsonl")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--source", type=Path, help="dataset.jsonl của repo ViHERMES")
    p.add_argument("--out-dir", type=Path, default=Path("data/vihermes"))
    p.add_argument("--rerank", action="store_true")
    p.add_argument("--shard", default="0/1")
    args = p.parse_args()
    if args.rerank:
        rerank(args.out_dir, args.shard)
    elif args.source:
        prepare(args.source, args.out_dir)
    else:
        p.error("cần --source hoặc --rerank")


if __name__ == "__main__":
    main()
