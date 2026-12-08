"""P2: bảng thống kê dữ liệu cho báo cáo (tiếng Anh), in ra dạng Markdown.

Chạy (sau scripts/prepare_data.py):
    python scripts/data_stats.py
    python scripts/data_stats.py --data-dir data
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median

from src.data import DEFAULT_TOPICS, read_jsonl


def _squash(text: str) -> str:
    return " ".join(text.split())


def gold_coverage(questions: list[dict], chunks: list[dict]) -> tuple[int, int]:
    """(số câu có bài gốc trong kho, số câu có context gốc nằm trọn trong một đoạn của đúng bài đó)."""
    by_url = defaultdict(list)
    for c in chunks:
        by_url[c["url"]].append(_squash(c["text"]))
    in_corpus = sum(q["article_url"] in by_url for q in questions)
    in_one_chunk = sum(any(_squash(q["context"]) in t for t in by_url.get(q["article_url"], [])) for q in questions)
    return in_corpus, in_one_chunk


def _len_stats(values: list[int]) -> str:
    return f"{mean(values):.0f} / {median(values):.0f} / {max(values)}"


def _pct(k: int, n: int) -> str:
    return f"{k} ({k / n:.1%})"


def main() -> None:
    parser = argparse.ArgumentParser(description="Thống kê dữ liệu cho báo cáo.")
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    args = parser.parse_args()

    chunks = read_jsonl(args.data_dir / "chunks.jsonl")
    splits = {"Test": read_jsonl(args.data_dir / "test_400.jsonl"), "Val": read_jsonl(args.data_dir / "val_100.jsonl")}
    topics = [t for t in DEFAULT_TOPICS if any(c["topic"] == t for c in chunks)]

    docs = {c["doc_id"]: c["topic"] for c in chunks}
    doc_topic = Counter(docs.values())
    chunk_topic = Counter(c["topic"] for c in chunks)
    split_topic = {name: Counter(q["topic"] for q in qs) for name, qs in splits.items()}

    print("**Table 1: Corpus and question sets by topic.**\n")
    print("| Topic | Articles | Chunks | " + " | ".join(f"{n} questions" for n in splits) + " |")
    print("|---|---:|---:|" + "---:|" * len(splits))
    for t in topics:
        print(f"| {t} | {doc_topic[t]:,} | {chunk_topic[t]:,} | " + " | ".join(str(split_topic[n][t]) for n in splits) + " |")
    print(f"| **Total** | {len(docs):,} | {len(chunks):,} | " + " | ".join(str(len(qs)) for qs in splits.values()) + " |")

    per_doc = list(Counter(c["doc_id"] for c in chunks).values())
    print("\n**Table 2: Lengths (mean / median / max).** Words = whitespace-separated syllables.\n")
    print("| Item | Characters | Words |")
    print("|---|---:|---:|")
    print(f"| Chunk text | {_len_stats([len(c['text']) for c in chunks])} | {_len_stats([len(c['text'].split()) for c in chunks])} |")
    qs = splits["Test"]
    for field in ("question", "answer", "context"):
        print(f"| Test {field} | {_len_stats([len(q[field]) for q in qs])} | {_len_stats([len(q[field].split()) for q in qs])} |")
    print(f"| Chunks per article | {_len_stats(per_doc)} | |")

    print("\n**Table 3: Gold context coverage.** Upper bound of chunk-level Recall@k.\n")
    print("| Split | Gold article in corpus | Gold context inside one chunk |")
    print("|---|---:|---:|")
    for name, qs in splits.items():
        in_corpus, in_one = gold_coverage(qs, chunks)
        print(f"| {name} | {_pct(in_corpus, len(qs))} | {_pct(in_one, len(qs))} |")


if __name__ == "__main__":
    main()
