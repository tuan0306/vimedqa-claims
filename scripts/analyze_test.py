"""Bảng kết quả trên tập đánh giá (test 400; GĐ3 thêm multi-hop eval 120), đúng các phép so đã khóa trước:

    python -m scripts.analyze_test

1. CLAIMS gốc trên test (experiment_plan.md, Quyết định 17/12): bảng tỉ lệ ĐÚNG (tập đủ và sạch), R(H) với t = 1,332,
   4 phép so chính có hiệu chỉnh Holm: B2 vs Full, B2 vs H, A2 vs Full, Full vs Full-q.
2. GĐ3 (Chốt GĐ3 18/12): 3 phép so chính có Holm: Ours vs B2-gd3 (test 400), Ours vs B2-gd3 (multi-hop eval 120),
   Ours vs Full (multi-hop eval 120). Phụ (B2+hop+S) là khám phá. Chỉ in khi đã có nhãn judge.
"""

from __future__ import annotations

import json
from pathlib import Path

from scripts.analyze_multihop import compare, holm, labels, r_pick
from src.data import read_jsonl
from src.evaluate import bootstrap_ci

OUT = Path("outputs")
R_THRESHOLD = 1.332
CONFIGS = ["B0", "B1", "B2", "B2-10", "Bstar", "A1", "A2", "Full", "Full-q", "H"]
MAIN = [("B2", "Full"), ("B2", "H"), ("A2", "Full"), ("Full", "Full-q")]
OURS, SIDE, BASE = "B2+hop-m10n3", "B2+hop+S-m10n3", "B2-gd3"


def rate(lab: dict[str, str], ids: list[str]) -> tuple[float, float, float]:
    return bootstrap_ci([float(lab[q] == "DUNG") for q in ids])


def print_pairs(pairs: list[tuple[str, dict, dict, list[str]]]) -> None:
    """pairs: (tên, nhãn a, nhãn b, ids). In Δ = b - a, CI ghép cặp, chỉ a / chỉ b đúng, p McNemar và p Holm."""
    res = [compare(a, b, ids) for _, a, b, ids in pairs]
    for (name, *_), r, ph in zip(pairs, res, holm([r["p"] for r in res])):
        print(f"  {name:34} Δ {r['diff']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}]  {r['only_a']:>3}/{r['only_b']:<3} "
              f"p {r['p']:.4f}  Holm {ph:.4f}")


def main() -> None:
    lab = {c: labels(c, "test") for c in CONFIGS}
    ids = list(lab["B2"])
    bad = set(json.load(open(OUT / "qa_errors_final.json", encoding="utf-8")))
    clean = [q for q in ids if q not in bad]
    sig = {r["question_idx"]: None if r["full_score"] is None else r["full_score"] - r["top1_score"]
           for r in read_jsonl(OUT / "claims_test" / "r_signals_Full_test.jsonl")}
    lab["R(H)"] = r_pick(lab["H"], lab["B2"], sig, R_THRESHOLD)
    n_h = sum(sig.get(q) is not None and sig[q] > R_THRESHOLD for q in ids)
    print(f"1. Test: {len(ids)} câu, sạch {len(clean)}; R(H) chọn H ở {n_h}/{len(ids)} câu\n")
    print(f"{'cấu hình':9} {'ĐÚNG':>5} {'MP':>4} {'SAI':>4}   tỉ lệ ĐÚNG [CI 95%]   sạch")
    for c in [*CONFIGS, "R(H)"]:
        v = list(lab[c][q] for q in ids)
        m, lo, hi = rate(lab[c], ids)
        print(f"{c:9} {v.count('DUNG'):>5} {v.count('MOT_PHAN'):>4} {v.count('SAI'):>4}   {m:.3f} [{lo:.3f}, {hi:.3f}]"
              f"   {rate(lab[c], clean)[0]:.3f}")
    for name, sub in (("tập đủ", ids), ("tập sạch", clean)):
        print(f"\nSo sánh chính ({name}, Holm cho 4 phép; Δ = sau - trước, a/b = chỉ trước đúng / chỉ sau đúng)")
        print_pairs([(f"{a} -> {b}", lab[a], lab[b], sub) for a, b in MAIN])
    print("\nKhám phá: B2 -> R(H), H -> R(H)")
    print_pairs([("B2 -> R(H)", lab["B2"], lab["R(H)"], ids), ("H -> R(H)", lab["H"], lab["R(H)"], ids)])

    need = [OUT / "judge" / f for f in (f"{OURS}_test.jsonl", f"{BASE}_test.jsonl", f"{OURS}_multihop_eval.jsonl",
                                        f"{BASE}_multihop_eval.jsonl")]
    if not all(p.exists() for p in need):
        print("\n2. GĐ3: chưa có nhãn judge của tập đánh giá")
        return
    t = {c: labels(c, "test") for c in (OURS, SIDE, BASE)}
    m = {c: labels(c, "multihop_eval") for c in (OURS, SIDE, BASE)}
    ev = list(m[BASE])
    full = {q: v for q, v in labels("Full", "multihop").items() if q in m[BASE]}
    print(f"\n2. GĐ3 trên tập đánh giá: test {len(t[BASE])} câu, multi-hop eval {len(ev)} câu")
    for name, lb, sub in (("test", t, list(t[BASE])), ("multi-hop eval", m | {"Full": full}, ev)):
        print(f"  {name}: " + ", ".join(f"{c} {rate(v, sub)[0]:.3f}" for c, v in lb.items()))
    print("So sánh chính (Holm cho 3 phép)")
    print_pairs([("test: B2-gd3 -> Ours", t[BASE], t[OURS], list(t[BASE])),
                 ("multi-hop eval: B2-gd3 -> Ours", m[BASE], m[OURS], ev),
                 ("multi-hop eval: Full -> Ours", full, m[OURS], ev)])
    print("Khám phá: Ours -> phụ (B2+hop+S)")
    print_pairs([("test: Ours -> phụ", t[OURS], t[SIDE], list(t[BASE])),
                 ("multi-hop eval: Ours -> phụ", m[OURS], m[SIDE], ev)])


if __name__ == "__main__":
    main()
