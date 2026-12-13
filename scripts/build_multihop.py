"""Ghép và kiểm tra câu hỏi multi-hop đã sinh (bước 8, tiêu chí ở docs/multihop_generation.md).

Mỗi lô sinh là một file JSON (danh sách bản ghi) trong data/multihop_gen/. Script kiểm tra rồi ghi
data/multihop_raw.jsonl (câu đạt) và data/multihop_skipped.jsonl (cặp bỏ, kèm lý do).

Chạy:
    python -m scripts.build_multihop --show 0 25     # in cặp thứ 0..24 để đọc khi sinh
    python -m scripts.build_multihop                 # ghép, kiểm tra, ghi file
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from src.data import normalize_text, read_jsonl, write_jsonl

_WS_RE = re.compile(r"\s+")
OK_FIELDS = ("named_entity", "hidden_entity", "question", "answer", "evidence_a", "evidence_b")


def _norm(text: str) -> str:
    return _WS_RE.sub(" ", normalize_text(text)).lower()


def check(pairs: list[dict], gen: list[dict]) -> list[str]:
    """Trả về danh sách lỗi; rỗng nghĩa là đạt."""
    by_id = {p["pair_id"]: p for p in pairs}
    errors = []
    seen = Counter(g.get("pair_id") for g in gen)
    errors += [f"{pid}: trùng {n} bản ghi" for pid, n in seen.items() if n > 1]
    errors += [f"{pid}: chưa sinh" for pid in by_id if pid not in seen]
    for g in gen:
        pid = g.get("pair_id")
        if pid not in by_id:
            errors.append(f"{pid}: không có trong file cặp")
            continue
        if g.get("status") == "skip":
            if not g.get("skip_reason"):
                errors.append(f"{pid}: bỏ mà không có lý do")
            continue
        if g.get("status") != "ok":
            errors.append(f"{pid}: status phải là ok hoặc skip")
            continue
        missing = [f for f in OK_FIELDS if not g.get(f)]
        if missing:
            errors.append(f"{pid}: thiếu {missing}")
            continue
        p = by_id[pid]
        if _norm(g["hidden_entity"]) in _norm(g["question"]):
            errors.append(f"{pid}: câu hỏi lộ thực thể ẩn '{g['hidden_entity']}'")
        for side in ("a", "b"):
            if _norm(g[f"evidence_{side}"]) not in _norm(p[f"chunk_{side}"]):
                errors.append(f"{pid}: evidence_{side} không nằm nguyên văn trong chunk_{side}")
    return errors


def build(pairs: list[dict], gen: list[dict]) -> tuple[list[dict], list[dict]]:
    by_id = {g["pair_id"]: g for g in gen}
    raw, skipped = [], []
    for p in pairs:  # giữ thứ tự file cặp
        g = by_id[p["pair_id"]]
        meta = {k: p[k] for k in ("pair_id", "link_type", "bridge_entity", "doc_id_a", "doc_id_b", "chunk_id_a", "chunk_id_b")}
        if g["status"] == "skip":
            skipped.append({**meta, "skip_reason": g["skip_reason"]})
        else:
            raw.append({"question_id": f"mh_{len(raw) + 1:04d}", **meta, **{f: g[f] for f in OK_FIELDS}})
    return raw, skipped


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", default="data/multihop_pairs.jsonl")
    ap.add_argument("--gen-dir", default="data/multihop_gen")
    ap.add_argument("--out", default="data/multihop_raw.jsonl")
    ap.add_argument("--skipped-out", default="data/multihop_skipped.jsonl")
    ap.add_argument("--show", nargs=2, type=int, metavar=("START", "END"))
    ap.add_argument("--partial", action="store_true", help="chỉ kiểm tra các lô đã sinh")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    pairs = read_jsonl(args.pairs)

    if args.show:
        for p in pairs[args.show[0]:args.show[1]]:
            print(f"\n##### {p['pair_id']} [{p['link_type']}] cầu nối: {p['bridge_entity']}"
                  f" | A={p['keyword_a']} | B={p['keyword_b']}\n[A] {p['chunk_a']}\n[B] {p['chunk_b']}")
        return

    gen = [g for f in sorted(Path(args.gen_dir).glob("*.json")) for g in json.loads(f.read_text(encoding="utf-8"))]
    errors = check(pairs, gen)
    if args.partial:  # kiểm tra các lô đã sinh, chưa ghi file
        errors = [e for e in errors if not e.endswith("chưa sinh")]
        print("\n".join(errors) or f"{len(gen)} bản ghi đã sinh, không lỗi")
        sys.exit(1 if errors else 0)
    if errors:
        print("\n".join(errors))
        sys.exit(f"{len(errors)} lỗi, chưa ghi file")
    raw, skipped = build(pairs, gen)
    write_jsonl(raw, args.out)
    write_jsonl(skipped, args.skipped_out)
    print(f"Đạt {len(raw)}, bỏ {len(skipped)} / {len(pairs)} cặp")
    print("Đạt theo loại:", dict(Counter(r["link_type"] for r in raw)))
    print("Bỏ theo loại:", dict(Counter(s["link_type"] for s in skipped)))


if __name__ == "__main__":
    main()
