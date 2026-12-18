"""GĐ4 R8 (Q14): CLAIMS có giúp khi đoạn đúng không đứng đầu không? Phân tích sau khóa, khám phá.

    python -m scripts.analyze_gold_rank

Chia câu test 400 theo hạng của đoạn đúng (src.retrieval.gold_chunk_ids) trong 5 đoạn B2: hạng 1, hạng 2–5, không có.
Trong từng nhóm so B2 -> Full (phép đặt ra ở Q14) và B2 -> H (thêm để đọc, H = tóm tắt + đoạn hạng 1): tỉ lệ ĐÚNG,
Δ với CI bootstrap ghép cặp, số câu chỉ trước đúng / chỉ sau đúng, p McNemar chưa hiệu chỉnh. Tập đủ và tập sạch.
Không chọn hay sửa gì của các cấu hình; kết quả nào cũng báo.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from scripts.analyze_loss import gold_rank
from scripts.analyze_multihop import compare, labels
from src.data import read_jsonl
from src.retrieval import gold_chunk_ids

OUT = Path("outputs")
GROUPS = ("hạng 1", "hạng 2–5", "không có")
PAIRS = (("B2", "Full"), ("B2", "H"))


def rank_group(rank: int | None) -> str:
    return "không có" if rank is None else "hạng 1" if rank == 1 else "hạng 2–5"


def main() -> None:
    b2 = {r["question_idx"]: r for r in read_jsonl(OUT / "B2_test.jsonl")}
    for g in read_jsonl(OUT / "graphs" / "Full_test.jsonl"):
        assert g["chunk_ids"] == b2[g["question_idx"]]["chunk_ids"], f"{g['question_idx']}: Full không dùng đúng đoạn B2"
    by_url: dict[str, list[dict]] = defaultdict(list)
    for c in read_jsonl(Path("data") / "chunks.jsonl"):
        by_url[c["url"]].append(c)
    questions = {q["question_idx"]: q for q in read_jsonl(Path("data") / "test_400.jsonl")}
    assert set(questions) == set(b2), "B2_test và test_400 khác tập câu"
    group = {q: rank_group(gold_rank(b2[q]["chunk_ids"], gold_chunk_ids(questions[q], by_url[questions[q]["article_url"]])))
             for q in b2}
    lab = {c: labels(c, "test") for c in ("B2", "Full", "H")}
    bad = set(json.load(open(OUT / "qa_errors_final.json", encoding="utf-8")))

    for name, keep in (("tập đủ", lambda q: True), ("tập sạch", lambda q: q not in bad)):
        ids = [q for q in b2 if keep(q)]
        print(f"\nTest 400, {name} ({len(ids)} câu). Hạng đoạn đúng trong 5 đoạn B2; Δ = sau - trước, "
              "a/b = chỉ trước đúng / chỉ sau đúng, p McNemar chưa hiệu chỉnh")
        for gname in GROUPS:
            sub = [q for q in ids if group[q] == gname]
            rates = "  ".join(f"{c} {sum(lab[c][q] == 'DUNG' for q in sub) / len(sub):.3f}" for c in ("B2", "Full", "H"))
            print(f"  {gname:9} {len(sub):3} câu: {rates}")
            for a, b in PAIRS:
                r = compare(lab[a], lab[b], sub)
                print(f"    {a} -> {b:5} Δ {r['diff']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}]  "
                      f"{r['only_a']:>3}/{r['only_b']:<3} p {r['p']:.4f}")


if __name__ == "__main__":
    main()
