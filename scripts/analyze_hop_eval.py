"""Kiểm tra phụ GĐ3: mức tăng của Ours (B2+hop M10 N3) trên multi-hop eval 120 phụ thuộc cầu nối nguyên văn đến đâu.

    python -m scripts.analyze_hop_eval

Tập multi-hop dựng từ cặp bài mà thực thể ẩn trùng keyword bài ẩn, còn bước nhảy liên kết claim với keyword,
nên đo: thực thể ẩn có nguyên văn trong claim không, bài ẩn có trong 10 bài ứng viên không, đoạn ẩn có trong 3 đoạn
hop không; theo nhóm thắng/thua so với B2-gd3, và tỉ lệ ĐÚNG theo từng điều kiện và theo link_type.
Claim đọc từ outputs/kaggle05_v2_full/claims_outputs.zip.

GĐ4 (docs/giai_doan_4/README.md, 2.1–2.2), phân tích quy công sau khóa, không tốn GPU:
- Bảng 2.1 trên dev 60 và eval 120: bài ẩn có trong 10 (và 3) bài ứng viên đầu khi liên kết bằng claim (Ours, đọc từ
  hop_multihop.jsonl), bằng 5 đoạn B2 (P-hop, cùng link_docs, điểm = điểm rerank của đoạn), bằng tên nút đồ thị
  (đồ thị Full_multihop, dựng trên đúng 5 đoạn B2); kèm phần giao, phần riêng của claim và đoạn gốc.
- Chẩn đoán 2.2 trên dev: bài ẩn trong 10 ứng viên, đoạn ẩn trong 3 đoạn hop, và tỉ lệ ĐÚNG của Ours, B2g, B* trên
  các câu có đoạn ẩn (B2g, B* lấy từ lượt sinh 180 câu, khác lượt vLLM với Ours: chỉ để chẩn đoán).
"""

from __future__ import annotations

import json
import statistics
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path

from src.data import load_multihop, read_jsonl
from src.hop import choose_hop, keyword_index, link_docs, link_docs_by_nodes, passages_as_claims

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

    attribution(q_of, hop)


def link_rankings(ids: list[str], q_of: dict[str, dict], hop: dict[str, dict]) -> dict[str, dict[str, list[str]]]:
    """Bài ứng viên đã xếp hạng của từng câu theo ba nguồn liên kết: claim (Ours), đoạn gốc (P-hop), tên nút."""
    chunks = list(read_jsonl(Path("data") / "chunks.jsonl"))
    index = keyword_index(chunks)  # min_syllables mặc định 2, như lượt chạy hop (run_hop.py)
    doc_of = {c["chunk_id"]: c["doc_id"] for c in chunks}
    text_of = {c["chunk_id"]: c["text"] for c in chunks}
    ret = {r["question_idx"]: r for r in read_jsonl(Path("data") / "retrieved_multihop.jsonl")}
    graph = {g["question_idx"]: g for g in read_jsonl(OUT / "graphs" / "Full_multihop.jsonl")}

    ranked: dict[str, dict[str, list[str]]] = {}
    for q in ids:
        r, question = ret[q], q_of[q]["question"]
        assert graph[q]["chunk_ids"] == r["chunk_ids"], f"{q}: đồ thị Full không dựng trên đúng 5 đoạn B2"
        exclude = {doc_of[c] for c in r["chunk_ids"]}
        ranked[q] = {
            "claim": [d["doc_id"] for d in hop[q]["docs"]],
            "đoạn gốc": [d["doc_id"] for d in link_docs(passages_as_claims(r["chunk_ids"], r["scores"], text_of),
                                                        question, exclude, index)],
            "tên nút": [d["doc_id"] for d in link_docs_by_nodes(graph[q], question, exclude, index)],
        }
    return ranked


def attribution(q_of: dict[str, dict], hop: dict[str, dict]) -> None:
    """Bảng 2.1 và chẩn đoán 2.2 của GĐ4."""
    split = json.load(open("docs/giai_doan_3/multihop_split.json", encoding="utf-8"))
    ranked = link_rankings(split["dev"] + split["eval"], q_of, hop)

    print("\nGĐ4 bảng 2.1: bài ẩn trong 10 bài ứng viên đầu (trong ngoặc: trong 3 bài đầu)")
    cols = ("claim", "đoạn gốc", "tên nút", "claim ∩ đoạn gốc", "chỉ claim", "chỉ đoạn gốc", "không cái nào")
    print(f"  {'':10}" + "".join(f"{c:>18}" for c in cols) + f"{'tên nút: ứng viên/câu':>24}")
    for name in ("dev", "eval"):
        ids = split[name]
        hit = {q: {m: q_of[q]["hidden_doc_id"] in ranked[q][m][:10] for m in ranked[q]} for q in ids}
        top3 = {m: sum(q_of[q]["hidden_doc_id"] in ranked[q][m][:3] for q in ids) for m in ("claim", "đoạn gốc", "tên nút")}
        cells = [f"{sum(hit[q][m] for q in ids)} ({top3[m]})" for m in ("claim", "đoạn gốc", "tên nút")]
        for want in ((True, True), (True, False), (False, True), (False, False)):
            cells.append(str(sum((hit[q]["claim"], hit[q]["đoạn gốc"]) == want for q in ids)))
        n_node = statistics.mean(len(ranked[q]["tên nút"]) for q in ids)
        print(f"  {f'{name} {len(ids)}':10}" + "".join(f"{c:>18}" for c in cells) + f"{n_node:>24.1f}")

    dev = split["dev"]
    lab = {c: {r["question_idx"]: r["label"] == "DUNG" for r in read_jsonl(OUT / "judge" / f"{c}.jsonl")}
           for c in ("B2+hop-m10n3_multihop_dev", "B2g_multihop", "Bstar_multihop")}
    has_doc = [q for q in dev if q_of[q]["hidden_doc_id"] in ranked[q]["claim"][:10]]
    has_chunk = [q for q in dev if q_of[q]["hidden_chunk_id"] in choose_hop(hop[q]["cands"], 10, 3, "q")]
    print(f"\nGĐ4 chẩn đoán 2.2 (dev {len(dev)}): bài ẩn trong 10 ứng viên {len(has_doc)} câu, "
          f"đoạn ẩn trong 3 đoạn hop {len(has_chunk)} câu")
    print("  Tỉ lệ ĐÚNG trên các câu có đoạn ẩn: " + "  ".join(
        f"{name} {sum(lab[c][q] for q in has_chunk) / len(has_chunk):.3f}"
        for name, c in (("Ours", "B2+hop-m10n3_multihop_dev"), ("B2g", "B2g_multihop"), ("B*", "Bstar_multihop"))))


if __name__ == "__main__":
    main()
