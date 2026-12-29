"""GĐ6(3) mục 12: lượt chạy lại trọn CLAIMS trên test 400 so với lượt chính thức.

    python -m scripts.analyze_rerun
"""

from pathlib import Path

from scripts.analyze_multihop import compare
from scripts.analyze_val import labels
from src.data import read_jsonl

OUT = Path("outputs")
CASES = ("drug_5630", "body-part_1114", "drug_8906", "medicine_7754", "medicine_5992", "drug_9595", "medicine_3101")


def column(path: Path, field: str) -> dict[str, str]:
    return {r["question_idx"]: r[field] for r in read_jsonl(path)}


def line(name: str, a: dict, b: dict, good: str) -> None:
    ids = list(a)
    a, b = ({q: "DUNG" if x[q] == good else "SAI" for q in ids} for x in (a, b))  # compare đếm nhãn DUNG
    r = compare(a, b, ids)
    rate = [sum(x[q] == "DUNG" for q in ids) / len(ids) for x in (a, b)]
    print(f"  {name:42} {rate[0]:.4f} → {rate[1]:.4f}  Δ {r['diff']:+.4f} [{r['lo']:+.3f}, {r['hi']:+.3f}]  "
          f"mất {r['only_a']} / được {r['only_b']}  p {r['p']:.5f}")


def main() -> None:
    old, new = labels("Full", "test"), labels("Full-rerun", "test")
    print("1. Tỉ lệ ĐÚNG, test 400")
    line("CLAIMS lượt chính thức → chạy lại", old, new, "DUNG")
    for name, lab in (("lượt chính thức", old), ("chạy lại", new)):
        for config in ("B2-gd6", "B2cut"):
            line(f"CLAIMS {name} → {config}", lab, labels(config, "test"), "DUNG")
    suff = {c: column(OUT / "sufficiency" / f"{c}_test.jsonl", "label") for c in ("B2", "Full", "Full-rerun")}
    print("2. P(đủ), test 400")
    line("CLAIMS lượt chính thức → chạy lại", suff["Full"], suff["Full-rerun"], "DU")
    line("CLAIMS chạy lại → Passages", suff["Full-rerun"], suff["B2"], "DU")
    text = {c: column(OUT / f"{c}_test.jsonl", "prediction") for c in ("Full", "Full-rerun")}
    ctx = {c: column(OUT / f"{c}_test.jsonl", "context") for c in ("Full", "Full-rerun")}
    print(f"3. Trùng từng chữ: ngữ cảnh {sum(ctx['Full'][q] == ctx['Full-rerun'][q] for q in old)}, "
          f"câu trả lời {sum(text['Full'][q] == text['Full-rerun'][q] for q in old)} / {len(old)}")
    print("4. Các ca trong dàn ý (nhãn đúng, nhãn đủ: chính thức → chạy lại)")
    for q in CASES:
        print(f"  {q:15} {old[q]} {suff['Full'][q]} → {new[q]} {suff['Full-rerun'][q]} | {text['Full-rerun'][q][:260]}")


if __name__ == "__main__":
    main()
