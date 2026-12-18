"""Phân tích multi-hop 180: bảng điểm judge, 4 phép so chính (hiệu chỉnh Holm), các phép so khám phá, R(H), theo loại.

    python -m scripts.analyze_multihop    # đọc outputs/judge/*_multihop.jsonl, outputs/claims_multihop/r_signals_Full_multihop.jsonl

- Độ đo như scripts/analyze_val.py: số chính = tỉ lệ ĐÚNG (MỘT PHẦN tính 0), McNemar trên ĐÚNG/không ĐÚNG; số phụ = điểm
  mềm. CI 95% bootstrap, ghép cặp theo câu cho chênh lệch.
- Phép so chính và R(H) khóa ngày 17/12 trước khi chạy test (experiment_plan.md, mục Mốc quyết định, điểm 4–5):
  B2 với Full, B2 với H, A2 với Full, Full với Full-q, hiệu chỉnh Holm; R(H) lấy H khi full_score - top1_score > 1,332,
  không thì B2 (câu không có tóm tắt lấy B2). Các phép khác là khám phá, không hiệu chỉnh.
- Ngoài 180 câu, báo thêm 160 câu chưa xem (bỏ 20 câu của lượt thử outputs/B2_multihop_n20.jsonl).
"""

from __future__ import annotations

from pathlib import Path

from scripts.analyze_val import STRICT, VALUE, score
from src.data import load_multihop, read_jsonl
from src.evaluate import bootstrap_ci, mcnemar

OUT = Path("outputs")
CONFIGS = ["B0", "B1", "B2", "B2-10", "Bstar", "B2g", "A1", "A2", "Full", "Full-q", "H", "Fullg"]
MAIN_PAIRS = [("B2", "Full"), ("B2", "H"), ("A2", "Full"), ("Full", "Full-q")]
EXPLORE_PAIRS = [("B2g", "Fullg"), ("B2", "A1"), ("A1", "A2"), ("Full", "H"), ("B2", "R(H)"), ("B2", "B2-10"),
                 ("B2", "B2g"), ("Full", "Fullg")]
R_THRESHOLD = 1.332  # khóa 17/12 trên val
BY_TYPE = ["B2", "Bstar", "B2g", "A1", "Full", "H", "Fullg"]


def labels(config: str, split: str = "multihop") -> dict[str, str]:
    return {r["question_idx"]: r["label"] for r in read_jsonl(OUT / "judge" / f"{config}_{split}.jsonl")}


def holm(pvalues: list[float]) -> list[float]:
    """p đã hiệu chỉnh Holm–Bonferroni, cùng thứ tự với đầu vào."""
    m = len(pvalues)
    adjusted, running = [0.0] * m, 0.0
    for rank, i in enumerate(sorted(range(m), key=pvalues.__getitem__)):
        running = max(running, min(1.0, (m - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def r_pick(claims: dict[str, str], b2: dict[str, str], signal: dict[str, float | None], t: float) -> dict[str, str]:
    """Nhãn của R: câu trả lời CLAIMS khi tín hiệu > t, không thì B2; câu không có tóm tắt (None) lấy B2."""
    return {q: claims[q] if signal[q] is not None and signal[q] > t else b2[q] for q in b2}


def compare(a: dict[str, str], b: dict[str, str], ids: list[str]) -> dict:
    """Chênh lệch tỉ lệ ĐÚNG b - a, CI bootstrap ghép cặp, McNemar, số câu chỉ a đúng / chỉ b đúng."""
    x = [a[q] == "DUNG" for q in ids]
    y = [b[q] == "DUNG" for q in ids]
    d, lo, hi = bootstrap_ci([float(yy) - float(xx) for xx, yy in zip(x, y)])
    return {"diff": d, "lo": lo, "hi": hi, "p": mcnemar(x, y),
            "only_a": sum(xx and not yy for xx, yy in zip(x, y)), "only_b": sum(yy and not xx for xx, yy in zip(x, y))}


def main() -> None:
    lab = {c: labels(c) for c in CONFIGS}
    ids = list(lab["B2"])
    seen = {r["question_idx"] for r in read_jsonl(OUT / "B2_multihop_n20.jsonl")}
    unseen = [q for q in ids if q not in seen]
    sig = {r["question_idx"]: None if r["full_score"] is None else r["full_score"] - r["top1_score"]
           for r in read_jsonl(OUT / "claims_multihop" / "r_signals_Full_multihop.jsonl")}
    lab["R(H)"] = r_pick(lab["H"], lab["B2"], sig, R_THRESHOLD)
    n_h = sum(sig[q] is not None and sig[q] > R_THRESHOLD for q in ids)
    print(f"multi-hop: {len(ids)} câu, chưa xem {len(unseen)}; R(H) chọn H ở {n_h}/{len(ids)} câu\n")

    print(f"{'cấu hình':9} {'ĐÚNG':>4} {'MP':>3} {'SAI':>4}  tỉ lệ ĐÚNG [CI 95%]   chưa xem | điểm mềm")
    for c in [*CONFIGS, "R(H)"]:
        m, lo, hi = bootstrap_ci([STRICT[lab[c][q]] for q in ids])
        n = [list(lab[c].values()).count(k) for k in VALUE]
        print(f"{c:9} {n[0]:>4} {n[1]:>3} {n[2]:>4}  {m:.3f} [{lo:.2f}, {hi:.2f}]   {score(lab[c], unseen):.3f}    "
              f"| {score(lab[c], ids, VALUE):.3f}")

    def line(a, b, r):
        return (f"  {a:5} -> {b:7} {r['diff']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}]  p = {r['p']:.3f}  "
                f"(chỉ {a} đúng {r['only_a']} / chỉ {b} đúng {r['only_b']})")

    print("\n4 phép so chính (đặt trước 17/12), tỉ lệ ĐÚNG, b - a [CI bootstrap ghép cặp], McNemar, Holm:")
    for part_name, part in ((f"{len(ids)} câu", ids), (f"{len(unseen)} câu chưa xem", unseen)):
        res = [compare(lab[a], lab[b], part) for a, b in MAIN_PAIRS]
        print(f" {part_name}:")
        for (a, b), r, h in zip(MAIN_PAIRS, res, holm([r["p"] for r in res])):
            print(line(a, b, r) + f"  p Holm = {h:.3f}")

    print("\nKhám phá (không hiệu chỉnh):")
    for a, b in EXPLORE_PAIRS:
        r, u = compare(lab[a], lab[b], ids), compare(lab[a], lab[b], unseen)
        print(line(a, b, r) + f" | chưa xem {u['diff']:+.3f}, p = {u['p']:.3f}")

    link = {q["question_idx"]: q["topic"] for q in load_multihop("data")}
    types = sorted(set(link.values()))
    print("\nTỉ lệ ĐÚNG theo loại liên kết:")
    print(f"{'':9}" + "".join(f"{t + f' (n={sum(link[q] == t for q in ids)})':>26}" for t in types))
    for c in BY_TYPE:
        print(f"{c:9}" + "".join(f"{score(lab[c], [q for q in ids if link[q] == t]):>26.3f}" for t in types))


if __name__ == "__main__":
    main()
