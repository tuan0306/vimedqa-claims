"""Phân tích val 100 cho quyết định ngày 20/12: bảng điểm judge, Full so với Full-q, quy tắc R.

    python -m scripts.analyze_val                 # đọc outputs/judge/*_val.jsonl, outputs/claims_val/r_signals_*_val.jsonl

- Độ đo chốt từ 09/12 (experiment_plan.md, mục Đánh giá), không đổi sau khi thấy kết quả: **số chính = tỉ lệ ĐÚNG**
  (MỘT PHẦN tính 0), dùng cho McNemar; số phụ = điểm mềm (ĐÚNG 1, MỘT PHẦN 0,5, SAI 0). Khoảng tin cậy 95% bootstrap
  (src/evaluate.py), cho từng cấu hình và cho chênh lệch từng cặp (bootstrap ghép cặp theo câu). Báo trên 100 câu, tập
  sạch (bỏ câu trong outputs/qa_errors_final.json) và 80 câu chưa xem.
- Full so với Full-q (và H so với H-q): tách 20 câu đã dùng để chẩn đoán ở mốc 17/12 (outputs/judge/*_val_n20.jsonl)
  khỏi 80 câu chưa xem; quyết định dựa trên 80 câu. McNemar trên nhãn ĐÚNG/không ĐÚNG.
- R (README GĐ2, bảng cấu hình): mỗi câu chọn câu trả lời của cấu hình CLAIMS nếu full_score - top1_score > t, không
  thì của B2. Quét t trên các giá trị tín hiệu, chọn t cho tỉ lệ ĐÚNG cao nhất (hòa: t lớn hơn, tức nghiêng về B2).
  Tín hiệu lấy từ r_signals của cấu hình Full tương ứng (Full cho Full/H, Full-q cho Full-q/H-q).
"""

from __future__ import annotations

import json
from pathlib import Path

from src.data import read_jsonl
from src.evaluate import bootstrap_ci, mcnemar

OUT = Path("outputs")
VALUE = {"DUNG": 1.0, "MOT_PHAN": 0.5, "SAI": 0.0}  # điểm mềm (số phụ)
STRICT = {"DUNG": 1.0, "MOT_PHAN": 0.0, "SAI": 0.0}  # tỉ lệ ĐÚNG (số chính)
PAIRS = [("Full", "Full-q"), ("H", "H-q"), ("B2", "H"), ("B2", "Full"), ("B2", "A1"), ("A1", "A2"), ("A2", "Full"),
         ("Full", "H"), ("Full", "Full-noT"), ("Full", "Full-10"), ("B2", "B2-10")]
CONFIGS = ["B0", "B1", "B2", "B2-10", "Bstar", "A1", "A2", "Full", "Full-q", "H", "H-q", "Full-noT", "Full-10"]


def labels(config: str, split: str = "val") -> dict[str, str]:
    return {r["question_idx"]: r["label"] for r in read_jsonl(OUT / "judge" / f"{config}_{split}.jsonl")}


def score(lab: dict[str, str], ids, value: dict[str, float] = STRICT) -> float:
    ids = list(ids)
    return sum(value[lab[q]] for q in ids) / len(ids)


def r_rule(claims: dict[str, str], b2: dict[str, str], signal: dict[str, float | None], ids: list[str]):
    """Trả về (t tốt nhất, điểm, số câu chọn CLAIMS). Câu không có tóm tắt (full_score None) luôn lấy B2."""
    def run(t):
        pick = {q: claims[q] if signal[q] is not None and signal[q] > t else b2[q] for q in ids}
        return score(pick, ids), sum(signal[q] is not None and signal[q] > t for q in ids)
    grid = sorted({s for s in signal.values() if s is not None} | {float("-inf"), float("inf")})
    best = max(grid, key=lambda t: (run(t)[0], t))  # tỉ lệ ĐÚNG cao nhất; hòa thì nghiêng về B2
    return best, *run(best)


def main() -> None:
    lab = {c: labels(c) for c in CONFIGS}
    ids = list(lab["B2"])
    bad = set(json.load(open(OUT / "qa_errors_final.json", encoding="utf-8")))
    clean = [q for q in ids if q not in bad]
    seen = set(labels("Full", "val_n20"))
    unseen = [q for q in ids if q not in seen]
    print(f"val: {len(ids)} câu, sạch {len(clean)}, chưa xem {len(unseen)}\n")

    print(f"{'cấu hình':9} {'ĐÚNG':>4} {'MP':>3} {'SAI':>4}  tỉ lệ ĐÚNG [CI 95%]   sạch   chưa xem | điểm mềm")
    for c in CONFIGS:
        m, lo, hi = bootstrap_ci([STRICT[lab[c][q]] for q in ids])
        n = [list(lab[c].values()).count(k) for k in VALUE]
        print(f"{c:9} {n[0]:>4} {n[1]:>3} {n[2]:>4}  {m:.2f} [{lo:.2f}, {hi:.2f}]     {score(lab[c], clean):.3f}  "
              f"{score(lab[c], unseen):.3f}  | {score(lab[c], ids, VALUE):.3f}")

    print("\nSo cặp trên tỉ lệ ĐÚNG: chênh lệch b - a [CI 95% bootstrap ghép cặp], McNemar")
    for a, b in PAIRS:
        for name, part in (("chưa xem", unseen), ("100 câu", ids)):
            x = [lab[a][q] == "DUNG" for q in part]
            y = [lab[b][q] == "DUNG" for q in part]
            d, lo, hi = bootstrap_ci([float(yy) - float(xx) for xx, yy in zip(x, y)])
            print(f"  {a:6} {sum(x) / len(x):.3f} -> {b:8} {sum(y) / len(y):.3f}  ({name:8}) "
                  f"chênh {d:+.3f} [{lo:+.3f}, {hi:+.3f}]  p = {mcnemar(x, y):.3f}")

    print("\nQuy tắc R (chọn CLAIMS khi full_score - top1_score > t, không thì B2), chốt trên 100 câu val:")
    for full, configs in (("Full", ["Full", "H"]), ("Full-q", ["Full-q", "H-q"])):
        sig = {r["question_idx"]: (None if r["full_score"] is None else r["full_score"] - r["top1_score"])
               for r in read_jsonl(OUT / "claims_val" / f"r_signals_{full}_val.jsonl")}
        for c in configs:
            t, s, n = r_rule(lab[c], lab["B2"], sig, ids)
            oracle = score({q: max(lab[c][q], lab["B2"][q], key=STRICT.get) for q in ids}, ids)
            print(f"  R({c:6}): t = {t:.3f}, tỉ lệ ĐÚNG {s:.3f} (B2 {score(lab['B2'], ids):.3f}, {c} "
                  f"{score(lab[c], ids):.3f}), chọn {c} ở {n}/100 câu; trần chọn tốt nhất {oracle:.3f}")


if __name__ == "__main__":
    main()
