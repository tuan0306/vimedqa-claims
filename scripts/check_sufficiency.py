"""GĐ5 S4: chấm tay mù 40 mục dev để kiểm bộ chấm đủ / không đủ (docs/giai_doan_5/README.md, 3.3).

    python -m scripts.check_sufficiency make v2     # outputs/human_check/suff_sheet_v2.csv (người chấm), suff_key_v2.json (giữ riêng)
    python -m scripts.check_sufficiency score v2    # đọc outputs/human_check/da_cham/suff_v2.xlsx, in đồng ý và kappa

    python -m scripts.check_sufficiency make test   # GĐ6 W3: 40 mục test cho người chấm thứ hai

Vòng v2 bỏ các câu hỏi đã có ở vòng v1 (README 3.3: chấm lại 40 mục dev mới).

Mỗi loại ngữ cảnh (đoạn thô, tóm tắt) 20 mục: 10 KHONG_DU + 10 DU theo bộ chấm, thiếu thì bù ô kia. Mỗi câu hỏi chỉ xuất
hiện một lần, để người chấm không so hai ngữ cảnh của cùng một câu.

Vòng test (docs/giai_doan_7/README.md, mục 11): B2, A1, A2, Full mỗi cấu hình 5 KHONG_DU + 5 DU; bỏ câu đã nêu trong tài
liệu GĐ5, GĐ6 vì người chấm có thể đã đọc nhãn.

Vòng lost (mục 12): chỉ ngữ cảnh Full, 40 câu bộ chấm nói đoạn thô đủ mà tóm tắt không đủ + 12 câu cả hai đều đủ.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import re
from pathlib import Path

from scripts.analyze_human_check import read_xlsx
from scripts.analyze_sufficiency import load
from scripts.run_sufficiency import OUT, SETS, SPLIT, load_items
from src.data import load_multihop
from src.evaluate import cohen_kappa

HC = OUT / "human_check"
KIND = {"B2": "đoạn thô", "B2g": "đoạn thô", "Full": "tóm tắt", "Fullg": "tóm tắt"}
PER_CELL = 10
THRESHOLD = 0.6
KINDS = ("đoạn thô", "tóm tắt")
TEST_KINDS = ("B2", "A1", "A2", "Full")
DOCS = [Path(f"docs/giai_doan_{i}/README.md") for i in (5, 7)]  # dàn ý báo cáo (gồm W3, W3b) chuyển từ giai_doan_6 sang giai_doan_7 ngày 24/12


def pick(rows: list[dict], rng: random.Random, kinds: tuple = KINDS, per_cell: int = PER_CELL,
         n_du: int | None = None) -> list[dict]:
    rows = list(rows)
    rng.shuffle(rows)
    out, used = [], set()
    total = per_cell + (per_cell if n_du is None else n_du)

    def take(kind: str, label: str, n: int) -> int:
        got = 0
        for r in rows:
            if got < n and r["kind"] == kind and r["label"] == label and r["question_idx"] not in used:
                used.add(r["question_idx"])
                out.append(r)
                got += 1
        return got

    got = {k: take(k, "KHONG_DU", per_cell) for k in kinds}  # nhãn hiếm lấy trước
    for k in kinds:
        n = take(k, "DU", total - got[k])
        take(k, "KHONG_DU", total - got[k] - n)
    rng.shuffle(out)
    return out


def make(tag: str) -> None:
    split = json.loads(SPLIT.read_text(encoding="utf-8"))
    hidden = {q["question_idx"]: q["hidden_entity"] for q in load_multihop("data")}
    test, rows = tag in ("test", "lost"), []
    sources = [s for s in SETS["confirm"] + SETS["steps"] if s[1] is None] if test else SETS["dev"]
    for src, sub, name in sources:
        lab = load(name)
        rows += [it | {"file": name, "kind": it["config"] if test else KIND[it["config"]], "label": lab[it["question_idx"]]["label"],
                       "loai": lab[it["question_idx"]]["loai"]}
                 for it in load_items(OUT / f"{src}.jsonl", set(split[sub]) if sub else None, hidden if sub else None)]
    seen = {k["question_idx"] for f in HC.glob("suff_key_*.json") if f.stem != f"suff_key_{tag}"
            for k in json.loads(f.read_text(encoding="utf-8")).values()}
    if test:
        seen |= {q for d in DOCS for q in re.findall(r"\w+_\d+", d.read_text(encoding="utf-8"))}
    if tag == "lost":
        b2 = load("B2_test")
        rows = [r for r in rows if r["kind"] == "Full" and b2[r["question_idx"]]["label"] == "DU"]
    rows = [r for r in rows if r["question_idx"] not in seen]
    sample, key = pick(rows, random.Random(42), *{"test": (TEST_KINDS, 5), "lost": (("Full",), 40, 12)}.get(tag, ())), {}
    HC.mkdir(parents=True, exist_ok=True)
    cols = ["id", "cau_hoi", "thuc_the_an", "dap_an_mau", "ngu_canh", "du", "loai", "ly_do"]
    with open(HC / f"suff_sheet_{tag}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, cols)
        w.writeheader()
        for i, r in enumerate(sample, 1):
            key[f"s{i:02d}"] = {k: r[k] for k in ("file", "kind", "question_idx", "label", "loai")}
            w.writerow({"id": f"s{i:02d}", "cau_hoi": r["question"], "thuc_the_an": r.get("hidden_entity", ""),
                        "dap_an_mau": r["reference"], "ngu_canh": r["prediction"]})
    (HC / f"suff_key_{tag}.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(sample)} mục, {len({r['question_idx'] for r in sample})} câu hỏi khác nhau")


def score(human: list[tuple[str, str]], rater: list[tuple[str, str]]) -> dict:
    """human, rater: (du, loai) từng mục. loai chỉ so ở các mục cả hai cùng KHONG_DU."""
    h, r = [x for x, _ in human], [x for x, _ in rater]
    both = [(a, b) for (x, a), (y, b) in zip(human, rater) if x == y == "KHONG_DU"]
    return {"n": len(h), "dong_y": sum(a == b for a, b in zip(h, r)) / len(h), "kappa": cohen_kappa(h, r),
            "loai": (sum(a == b for a, b in both), len(both))}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return mid - half, mid + half


def report(tag: str) -> None:
    key = json.loads((HC / f"suff_key_{tag}.json").read_text(encoding="utf-8"))
    with open(HC / f"suff_sheet_{tag}.csv", encoding="utf-8-sig", newline="") as f:
        orig = {r["id"]: r for r in csv.DictReader(f)}
    graded = read_xlsx(HC / "da_cham" / f"suff_{tag}.xlsx")
    assert [g["id"] for g in graded] == list(orig), "id khác sheet gốc"
    for g in graded:
        assert all(" ".join(g[c].split()) == " ".join(orig[g["id"]][c].split()) for c in ("cau_hoi", "ngu_canh")), g["id"]
        g["loai"] = g["loai"] or "KHONG"
        assert g["du"] in ("DU", "KHONG_DU") and (g["du"] == "DU") == (g["loai"] == "KHONG"), (g["id"], "nhãn thiếu hoặc lệch")
    if tag == "lost":  # mẫu lệch nhãn nên kappa không có nghĩa; đo tỉ lệ người xác nhận nhãn máy
        for lab in ("KHONG_DU", "DU"):
            sub = [g for g in graded if key[g["id"]]["label"] == lab]
            k = sum(g["du"] == lab for g in sub)
            lo, hi = wilson(k, len(sub))
            print(f"máy {lab:<9} người xác nhận {k}/{len(sub)} = {k / len(sub):.3f}  KTC 95% Wilson [{lo:.3f}, {hi:.3f}]")
            if lab == "KHONG_DU":
                print(f"  -> {'ĐẠT' if lo > 0.5 else 'DƯỚI'} ngưỡng: cận dưới > 0,5")
    for name, sub in () if tag == "lost" else (("tất cả", graded), *((k, [g for g in graded if key[g["id"]]["kind"] == k]) for k in (TEST_KINDS if tag == "test" else KINDS))):
        s = score([(g["du"], g["loai"]) for g in sub], [(key[g["id"]]["label"], key[g["id"]]["loai"]) for g in sub])
        print(f"{name:9} n {s['n']:>2}  đồng ý {s['dong_y']:.3f}  kappa {s['kappa']:.3f}  loai trùng {s['loai'][0]}/{s['loai'][1]}")
        if name == "tất cả":
            print(f"  -> {'ĐẠT' if s['kappa'] >= THRESHOLD else 'DƯỚI'} ngưỡng kappa {THRESHOLD}")
    print("Mục lệch du (id, nguồn, câu, người, bộ chấm):")
    for g in graded:
        k = key[g["id"]]
        if g["du"] != k["label"]:
            print(f"  {g['id']} {k['file']:<20}{k['question_idx']:<18}{g['du']}/{g['loai']:<10}{k['label']}/{k['loai']}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", choices=("make", "score"))
    p.add_argument("tag", help="Vòng chấm: v1, v2, test, lost")
    args = p.parse_args()
    (make if args.action == "make" else report)(args.tag)


if __name__ == "__main__":
    main()
