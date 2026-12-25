"""GĐ6 khối F: 200 câu mới từ split test của ViMedAQA (docs/giai_doan_6/README.md, 4.1).

    python -m scripts.prepare_fresh      # ghi data/fresh_200.jsonl

50 câu mỗi chủ đề, seed 2026, tối đa một câu mỗi bài. Bỏ câu trùng test 400, val 100 (theo question_idx hoặc văn bản câu
hỏi). Ưu tiên bài chưa dùng; chủ đề không đủ bài (body-part) lấy thêm câu từ bài đã dùng, đoạn context khác câu cũ.
"""

from __future__ import annotations

import argparse
import random
from collections import Counter
from pathlib import Path

from src.data import QUESTION_FILES, normalize_qa_row, normalize_text, read_jsonl, write_jsonl

SEED, PER_TOPIC = 2026, 50


def _key(text: str) -> str:
    return " ".join(normalize_text(text).lower().split())


def sample_fresh(rows: list[dict], old: list[dict], per_topic: int = PER_TOPIC, seed: int = SEED) -> list[dict]:
    """rows, old: câu đã qua normalize_qa_row. Trả về mẫu xếp theo chủ đề."""
    ids, texts = {r["question_idx"] for r in old}, {_key(r["question"]) for r in old}
    used, contexts = {r["article_url"] for r in old}, {_key(r["context"]) for r in old}
    rows = [r for r in rows if r["question_idx"] not in ids and _key(r["question"]) not in texts]
    rng, out = random.Random(seed), []
    for topic in sorted({r["topic"] for r in rows}):
        new, again = {}, {}  # bài -> các câu
        for r in sorted((r for r in rows if r["topic"] == topic), key=lambda r: r["question_idx"]):
            if r["article_url"] not in used:
                new.setdefault(r["article_url"], []).append(r)
            elif _key(r["context"]) not in contexts:
                again.setdefault(r["article_url"], []).append(r)
        urls = [rng.sample(sorted(group), len(group)) for group in (new, again)]
        chosen = [rng.choice((new | again)[u]) for u in (urls[0] + urls[1])[:per_topic]]
        if len(chosen) < per_topic:
            raise ValueError(f"{topic}: chỉ có {len(chosen)} bài dùng được, cần {per_topic}")
        out += chosen
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    data = p.parse_args().data_dir
    from datasets import load_dataset

    qa = load_dataset("tmnam20/ViMedAQA", "all", split="test")
    names = tuple(qa.features["topic"].names)
    old = [r for s in ("test", "val") for r in read_jsonl(data / QUESTION_FILES[s])]
    sample = sample_fresh([normalize_qa_row(r, names) for r in qa], old)
    used = {r["article_url"] for r in old}
    assert len({r["question_idx"] for r in sample}) == len({r["article_url"] for r in sample}) == len(sample) == 200
    write_jsonl(sample, data / QUESTION_FILES["fresh"])
    print("Câu mỗi chủ đề:", dict(Counter(r["topic"] for r in sample)))
    print("Trong đó từ bài đã dùng:", dict(Counter(r["topic"] for r in sample if r["article_url"] in used)))


if __name__ == "__main__":
    main()
