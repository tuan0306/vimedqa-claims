"""GĐ6(3) khối R: câu mới có đoạn đúng ở hạng 2–5 (docs/giai_doan_6(3)/README.md, mục 3.1).

    python -m scripts.prepare_hard candidates   # data/hard_cand{0,1}.jsonl: mọi câu chưa dùng của split test, validation
    python -m scripts.run_retrieval --splits hardcand0          # Kaggle, mỗi GPU một nửa (hardcand0, hardcand1)
    python -m scripts.prepare_hard select       # data/hard_500.jsonl, data/retrieved_hard.jsonl

Chọn chỉ theo hạng của đoạn đúng, không xem câu trả lời nào.
"""

from __future__ import annotations

import argparse
import random
from collections import Counter, defaultdict
from itertools import zip_longest
from pathlib import Path

from scripts.analyze_loss import gold_rank
from scripts.prepare_fresh import _key
from src.data import QUESTION_FILES, normalize_qa_row, read_jsonl, write_jsonl
from src.retrieval import gold_chunk_ids

SEED, TARGET, MIN_SINGLE = 2027, 500, 300


def candidates(rows: list[dict], old: list[dict]) -> list[dict]:
    """Câu không trùng câu cũ (theo mã, câu hỏi, đoạn context), xếp theo mã."""
    ids, texts, contexts = ({f(r) for r in old} for f in (lambda r: r["question_idx"], lambda r: _key(r["question"]),
                                                          lambda r: _key(r["context"])))
    return sorted((r for r in rows if r["question_idx"] not in ids and _key(r["question"]) not in texts
                   and _key(r["context"]) not in contexts), key=lambda r: r["question_idx"])


def pick(rows: list[dict], target: int = TARGET, min_single: int = MIN_SINGLE, seed: int = SEED) -> list[dict]:
    """Tối đa một câu mỗi bài (hai câu nếu dưới min_single bài), lần lượt mỗi chủ đề một câu tới khi đủ target hoặc hết."""
    rng, by_url = random.Random(seed), defaultdict(list)
    for r in sorted(rows, key=lambda r: r["question_idx"]):
        by_url[r["article_url"]].append(r)
    per_url = 1 if len(by_url) >= min_single else 2
    by_topic = defaultdict(list)
    for url in sorted(by_url):
        for r in rng.sample(by_url[url], min(per_url, len(by_url[url]))):
            by_topic[r["topic"]].append(r)
    queues = [rng.sample(by_topic[t], len(by_topic[t])) for t in sorted(by_topic)]
    return [r for turn in zip_longest(*queues) for r in turn if r is not None][:target]


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", choices=("candidates", "select"))
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    args = p.parse_args()
    data, halves = args.data_dir, ("hardcand0", "hardcand1")
    if args.action == "candidates":
        from datasets import load_dataset

        qa = load_dataset("tmnam20/ViMedAQA", "all")
        names = tuple(qa["test"].features["topic"].names)
        old = [r for s in ("test", "val", "fresh") for r in read_jsonl(data / QUESTION_FILES[s])]
        rows = candidates([normalize_qa_row(r, names) for s in ("test", "validation") for r in qa[s]], old)
        for i, s in enumerate(halves):
            print(s, write_jsonl(rows[i::2], data / QUESTION_FILES[s]), "câu")
        return

    if (data / QUESTION_FILES["hard"]).exists():
        p.error(f"{QUESTION_FILES['hard']} đã có; xóa bằng tay nếu thật sự muốn chọn lại")
    chunks = defaultdict(list)
    for c in read_jsonl(data / "chunks.jsonl"):
        chunks[c["url"]].append(c)
    rows = [r for s in halves for r in read_jsonl(data / QUESTION_FILES[s])]
    runs = {r["question_idx"]: r for s in halves for r in read_jsonl(data / f"retrieved_{s}.jsonl")}
    assert set(runs) == {r["question_idx"] for r in rows} and all(len(r["chunk_ids"]) == 5 for r in runs.values())
    rank = {r["question_idx"]: gold_rank(runs[r["question_idx"]]["chunk_ids"], gold_chunk_ids(r, chunks[r["article_url"]]))
            for r in rows}
    print("Hạng đoạn đúng của ứng viên:", sorted(Counter(rank.values()).items(), key=str))
    hard = [r for r in rows if rank[r["question_idx"]] in (2, 3, 4, 5)]
    sample = pick(hard)
    print(f"{len(hard)} câu hạng 2–5 từ {len({r['article_url'] for r in hard})} bài; chọn {len(sample)} câu từ "
          f"{len({r['article_url'] for r in sample})} bài")
    print("Chủ đề:", dict(Counter(r["topic"] for r in sample)), "| hạng:", dict(sorted(Counter(rank[r["question_idx"]] for r in sample).items())))
    write_jsonl(sample, data / QUESTION_FILES["hard"])
    write_jsonl([runs[r["question_idx"]] for r in sample], data / "retrieved_hard.jsonl")


if __name__ == "__main__":
    main()
