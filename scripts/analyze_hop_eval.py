"""Kiểm tra phụ GĐ3: mức tăng của Ours (B2+hop M10 N3) trên multi-hop eval 120 phụ thuộc cầu nối nguyên văn đến đâu.

    python -m scripts.analyze_hop_eval

Tập multi-hop dựng từ cặp bài mà thực thể ẩn trùng keyword bài ẩn, còn bước nhảy liên kết claim với keyword,
nên đo: thực thể ẩn có nguyên văn trong claim không, bài ẩn có trong 10 bài ứng viên không, đoạn ẩn có trong 3 đoạn
hop không; theo nhóm thắng/thua so với B2-gd3, và tỉ lệ ĐÚNG theo từng điều kiện và theo link_type.
Claim đọc từ outputs/kaggle05_v2_full/claims_outputs.zip.
"""

from __future__ import annotations

import json
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path

from src.data import load_multihop, read_jsonl
from src.hop import choose_hop

OUT = Path("outputs")


def norm(s: str) -> str:
    return unicodedata.normalize("NFC", s).lower()


def main() -> None:
    z = zipfile.ZipFile(OUT / "kaggle05_v2_full" / "claims_outputs.zip")
    claims = {d["question_idx"]: " ".join(c["text"] for c in d["claims"])
              for d in map(json.loads, z.open("claims/question_claims_T_multihop_k5.jsonl"))}
    ev = json.load(open("docs/giai_doan_3/multihop_split.json", encoding="utf-8"))["eval"]
    q_of = {q["question_idx"]: q for q in load_multihop("data")}
    hop = {r["question_idx"]: r for r in read_jsonl(OUT / "hop" / "hop_multihop.jsonl")}
    lab = {c: {r["question_idx"]: r["label"] == "DUNG" for r in read_jsonl(OUT / "judge" / f"{c}_multihop_eval.jsonl")}
           for c in ("B2-gd3", "B2+hop-m10n3")}
    b2, ours = lab["B2-gd3"], lab["B2+hop-m10n3"]
    feat = {q: (norm(q_of[q]["hidden_entity"]) in norm(claims[q]),
                q_of[q]["hidden_doc_id"] in [d["doc_id"] for d in hop[q]["docs"][:10]],
                q_of[q]["hidden_chunk_id"] in choose_hop(hop[q]["cands"], 10, 3, "q")) for q in ev}

    def row(name: str, s: list[str]) -> str:
        n = len(s)
        return (f"  {name:24} {n:3} câu: B2 {sum(b2[q] for q in s) / n:.3f}  Ours {sum(ours[q] for q in s) / n:.3f}  "
                f"thắng/thua {sum(ours[q] and not b2[q] for q in s)}/{sum(b2[q] and not ours[q] for q in s)}")

    print(f"multi-hop eval {len(ev)} câu. Cột: thực thể ẩn nguyên văn trong claim | bài ẩn trong 10 bài ứng viên | "
          "đoạn ẩn trong 3 đoạn hop")
    groups = {"Ours thắng": [q for q in ev if ours[q] and not b2[q]], "Ours thua": [q for q in ev if b2[q] and not ours[q]],
              "cả hai đúng": [q for q in ev if ours[q] and b2[q]], "cả hai sai": [q for q in ev if not ours[q] and not b2[q]],
              "tất cả": ev}
    for g, s in groups.items():
        print(f"  {g:12} {len(s):3} câu | " + " | ".join(f"{sum(feat[q][i] for q in s):3} ({sum(feat[q][i] for q in s) / len(s):.0%})"
                                                       for i in range(3)))
    print("\nTheo điều kiện")
    for i, name in ((2, "đoạn ẩn"), (0, "thực thể nguyên văn")):
        for v in (True, False):
            s = [q for q in ev if feat[q][i] == v]
            if s:
                print(row(f"{name}: {'có' if v else 'không'}", s))
    print("\nTheo link_type")
    for t, _ in Counter(q_of[q]["link_type"] for q in ev).most_common():
        print(row(t, [q for q in ev if q_of[q]["link_type"] == t]))


if __name__ == "__main__":
    main()
