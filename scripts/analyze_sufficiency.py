"""GĐ5 S7: tóm tắt làm ngữ cảnh thành không đủ bao nhiêu, và ngữ cảnh không đủ có hại hơn không có ngữ cảnh không.

    python -m scripts.analyze_sufficiency --set confirm   # test 400 + multi-hop eval 120 (số báo cáo)
    python -m scripts.analyze_sufficiency --set dev       # chạy thử, không dùng để kết luận

Phép so và luật đặt trước: docs/giai_doan_5/README.md, 3.4–3.5. C1: P(đủ) B2 -> Full. C2: tỉ lệ ĐÚNG B0 -> Full trên S = câu
ngữ cảnh Full không đủ. C3: P(đủ) B2g -> Fullg. Holm trong nhóm 3. Phần còn lại là mô tả, p chưa hiệu chỉnh.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from scripts.analyze_multihop import compare, holm, labels
from src.data import read_jsonl
from src.evaluate import bootstrap_ci
from src.prompts import SUFF_TYPES

OUT = Path("outputs")
MIN_S = 40  # dưới ngưỡng này C2 chỉ báo mô tả
SOURCES = ("lỗi dữ liệu", "truy xuất không đủ", *(f"nén: {t}" for t in SUFF_TYPES), "sinh / suy luận")

Suff = dict[str, dict]  # question_idx -> {label: DU | KHONG_DU, loai, ...}


def as_bool(s: Suff) -> dict[str, str]:
    """Nhãn đủ dưới dạng compare() đọc được (DUNG = đủ)."""
    return {q: "DUNG" if r["label"] == "DU" else "SAI" for q, r in s.items()}


def groups(raw: Suff, summ: Suff, ids: list[str]) -> dict[str, list[str]]:
    """S = tóm tắt không đủ; S' = không đủ do nén (đoạn thô đủ); S-S' = truy xuất đã không đủ sẵn."""
    du = lambda s, q: s[q]["label"] == "DU"  # noqa: E731
    return {"S": [q for q in ids if not du(summ, q)],
            "S'": [q for q in ids if not du(summ, q) and du(raw, q)],
            "S-S'": [q for q in ids if not du(summ, q) and not du(raw, q)],
            "cả hai đủ": [q for q in ids if du(summ, q) and du(raw, q)],
            "B2 không đủ": [q for q in ids if not du(raw, q)]}


def attribute(lab: dict[str, str], raw: Suff, ctx: Suff, bad: set[str]) -> dict[str, str]:
    """Mỗi câu không ĐÚNG một nguồn lỗi, theo thứ tự ở README 3.5. ctx = ngữ cảnh cấu hình đang xét (B2: ctx = raw)."""
    out = {}
    for q, label in lab.items():
        if label == "DUNG":
            continue
        out[q] = ("lỗi dữ liệu" if q in bad else "truy xuất không đủ" if raw[q]["label"] != "DU"
                  else f"nén: {ctx[q]['loai']}" if ctx[q]["label"] != "DU" else "sinh / suy luận")
    return out


def decompose(raw: Suff, summ: Suff, raw_lab: dict, sum_lab: dict, ids: list[str]) -> dict[str, tuple[int, int]]:
    """Khoảng cách số câu ĐÚNG (tóm tắt - đoạn thô) chia theo nhóm đủ / không đủ: nhóm -> (số câu, đóng góp). Tổng các
    đóng góp bằng đúng khoảng cách chung. Thêm sau khi xem kết quả test: mô tả."""
    g = groups(raw, summ, ids)
    parts = {"nén (S')": g["S'"], "cả hai đủ": g["cả hai đủ"], "cả hai không đủ": g["S-S'"],
             "chỉ tóm tắt đủ": [q for q in g["B2 không đủ"] if q not in set(g["S"])]}
    return {k: (len(v), sum((sum_lab[q] == "DUNG") - (raw_lab[q] == "DUNG") for q in v)) for k, v in parts.items()}


def main_tests(b2: Suff, full: Suff, b0_lab: dict, full_lab: dict, ids: list[str],
               b2g: Suff, fullg: Suff, mh_ids: list[str]) -> list[dict]:
    s = groups(b2, full, ids)["S"]
    res = [compare(as_bool(b2), as_bool(full), ids) | {"n": len(ids)},
           compare(b0_lab, full_lab, s) | {"n": len(s)},
           compare(as_bool(b2g), as_bool(fullg), mh_ids) | {"n": len(mh_ids)}]
    return [r | {"holm": h} for r, h in zip(res, holm([r["p"] for r in res]))]


def show(name: str, a: dict, b: dict, ids: list[str]) -> None:
    if not ids:
        print(f"  {name:44}   0 câu")
        return
    r = compare(a, b, ids)
    pa, pb = (sum(x[q] == "DUNG" for q in ids) / len(ids) for x in (a, b))
    print(f"  {name:44} {len(ids):>3} câu  {pa:.3f} -> {pb:.3f}  Δ {r['diff']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}]  "
          f"{r['only_a']:>3}/{r['only_b']:<3} p {r['p']:.4f}")


def types(name: str, s: Suff, ids: list[str]) -> None:
    ins = [s[q]["loai"] for q in ids if s[q]["label"] != "DU"]
    cells = []
    for t in SUFF_TYPES:
        if ins:
            m, lo, hi = bootstrap_ci([float(x == t) for x in ins])
            cells.append(f"{t} {ins.count(t)} ({m:.2f} [{lo:.2f}, {hi:.2f}])")
    print(f"  {name:6} không đủ {len(ins):>3}/{len(ids)}: " + ", ".join(cells))


def report(split: str, raw_name: str, sum_name: str, raw: Suff, summ: Suff, lab: dict[str, dict], ids: list[str]) -> None:
    """Phần mô tả cho một tập: S', đối chứng, H3, H4, tỉ lệ ĐÚNG theo loại."""
    g = groups(raw, summ, ids)
    print(f"\n{split} ({len(ids)} câu), mô tả; tỉ lệ ĐÚNG trước -> sau, a/b = chỉ trước đúng / chỉ sau đúng, p chưa hiệu chỉnh")
    print(f"  {sum_name} không đủ {len(g['S'])}: do nén (S') {len(g["S'"])}, truy xuất đã không đủ {len(g["S-S'"])}; "
          f"{raw_name} không đủ {len(g['B2 không đủ'])}; cả hai đủ {len(g['cả hai đủ'])}")
    show(f"B0 -> {sum_name} | S ({sum_name} không đủ)", lab["B0"], lab[sum_name], g["S"])
    show(f"B0 -> {sum_name} | S' (không đủ do nén)", lab["B0"], lab[sum_name], g["S'"])
    show(f"B0 -> {sum_name} | S-S' (truy xuất không đủ)", lab["B0"], lab[sum_name], g["S-S'"])
    show(f"{raw_name} -> {sum_name} | S'", lab[raw_name], lab[sum_name], g["S'"])
    show(f"Đối chứng B0 -> {raw_name} | {raw_name} không đủ", lab["B0"], lab[raw_name], g["B2 không đủ"])
    show(f"H3 {raw_name} -> {sum_name} | cả hai đủ", lab[raw_name], lab[sum_name], g["cả hai đủ"])
    show(f"B0 -> {sum_name} | {sum_name} đủ", lab["B0"], lab[sum_name], [q for q in ids if q not in set(g["S"])])
    parts = decompose(raw, summ, lab[raw_name], lab[sum_name], ids)
    print(f"  Phân rã {raw_name} -> {sum_name} ({100 * sum(d for _, d in parts.values()) / len(ids):+.1f} điểm): "
          + "; ".join(f"{k} {100 * d / len(ids):+.1f} ({n} câu)" for k, (n, d) in parts.items()))
    print("  H4, kiểu thiếu [CI bootstrap]:")
    types(raw_name, raw, ids)
    types(sum_name, summ, ids)
    for t in SUFF_TYPES:
        show(f"B0 -> {sum_name} | {sum_name} {t}", lab["B0"], lab[sum_name], [q for q in ids if summ[q]["loai"] == t])


def load(name: str) -> Suff:
    return {r["question_idx"]: r for r in read_jsonl(OUT / "sufficiency" / f"{name}.jsonl")}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--set", choices=("dev", "confirm"), required=True)
    split, mh = {"dev": ("val", "multihop_dev"), "confirm": ("test", "multihop_eval")}[p.parse_args().set]
    b2, full, b2g, fullg = (load(n) for n in (f"B2_{split}", f"Full_{split}", f"B2g_{mh}", f"Fullg_{mh}"))
    assert set(b2) == set(full) and set(b2g) == set(fullg)
    lab = {c: labels(c, split) for c in ("B0", "B2", "Full")}
    lab_mh = {c: {q: v for q, v in labels(c).items() if q in b2g} for c in ("B0", "B2g", "Fullg")}
    assert all(set(x) == set(b2) for x in lab.values()) and all(set(x) == set(b2g) for x in lab_mh.values())
    ids, mh_ids = list(b2), list(b2g)
    bad = set(json.loads((OUT / "qa_errors_final.json").read_text(encoding="utf-8")))

    names = (f"C1 P(đủ) B2 -> Full, {split}", f"C2 ĐÚNG B0 -> Full trên S, {split}", f"C3 P(đủ) B2g -> Fullg, {mh}")
    for part, sub in (("tập đủ (số chính)", ids), ("tập sạch", [q for q in ids if q not in bad])):
        print(f"\nPhép so chính, {part}; Δ = sau - trước [CI ghép cặp], a/b = chỉ trước / chỉ sau, Holm cho 3 phép")
        for name, r in zip(names, main_tests(b2, full, lab["B0"], lab["Full"], sub, b2g, fullg, mh_ids)):
            note = f"  S < {MIN_S}: chỉ mô tả" if r["n"] < MIN_S else ""
            print(f"  {name:40} n {r['n']:>3}  Δ {r['diff']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}]  "
                  f"{r['only_a']:>3}/{r['only_b']:<3} p {r['p']:.4f}  Holm {r['holm']:.4f}{note}")
        print(f"    P(đủ): B2 {sum(b2[q]['label'] == 'DU' for q in sub) / len(sub):.3f}, "
              f"Full {sum(full[q]['label'] == 'DU' for q in sub) / len(sub):.3f}; "
              f"B2g {sum(r['label'] == 'DU' for r in b2g.values()) / len(b2g):.3f}, "
              f"Fullg {sum(r['label'] == 'DU' for r in fullg.values()) / len(fullg):.3f}")

    report(split, "B2", "Full", b2, full, lab, ids)
    report(f"{split}, tập sạch", "B2", "Full", b2, full, lab, [q for q in ids if q not in bad])
    report(mh, "B2g", "Fullg", b2g, fullg, lab_mh, mh_ids)

    print(f"\nQuy lỗi (P3), {split}: mỗi câu không ĐÚNG một nguồn, xét theo thứ tự trong bảng")
    tables = {"B2": Counter(attribute(lab["B2"], b2, b2, bad).values()),
              "Full": Counter(attribute(lab["Full"], b2, full, bad).values())}
    print(f"  {'nguồn':22}" + "".join(f"{f'{c} ({sum(t.values())} câu)':>18}" for c, t in tables.items()))
    for src in SOURCES:
        print(f"  {src:22}" + "".join(f"{f'{t[src]} ({t[src] / sum(t.values()):.0%})':>18}" for t in tables.values()))


if __name__ == "__main__":
    main()
