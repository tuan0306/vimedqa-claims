"""R1: đồng ý giữa người chấm tay (Nhật) và judge (docs/judge.md, mục "Chấm tay (P4/N2)").

    python -m scripts.analyze_human_check

Đọc hai file Excel đã chấm ở outputs/human_check/da_cham/{don_buoc,multihop}.xlsx (tải từ Drive cham_tay/), kiểm từng
dòng khớp sheet gốc sheet_*.csv (id, câu hỏi, câu trả lời), ghép với key.json. In: tỉ lệ đồng ý và kappa ở 3 nhãn và ở
nhị phân ĐÚNG/không (độ đo chính là tỉ lệ ĐÚNG), ma trận nhầm, tỉ lệ ĐÚNG của người và judge theo cấu hình, các câu
lệch. Multi-hop: thêm từng trường thuc_the, noi_dung; nhãn cuối của người tính bằng multihop_label như judge.
"""

from __future__ import annotations

import csv
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

from src.evaluate import cohen_kappa
from src.prompts import multihop_label

HC = Path("outputs/human_check")
_M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def read_xlsx(path: str | Path) -> list[dict]:
    """Sheet đầu của file xlsx thành list dict theo dòng tiêu đề (venv không có openpyxl)."""
    z = zipfile.ZipFile(path)
    text = lambda el: "".join(t.text or "" for t in el.iter(f"{_M}t"))  # noqa: E731
    shared = [text(si) for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(f"{_M}si")] \
        if "xl/sharedStrings.xml" in z.namelist() else []
    rows = []
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(f"{_M}row"):
        row = {}
        for c in r.findall(f"{_M}c"):
            v, inline = c.find(f"{_M}v"), c.find(f"{_M}is")
            val = shared[int(v.text)] if c.get("t") == "s" else text(inline) if inline is not None \
                else v.text if v is not None else None
            row[re.match(r"[A-Z]+", c.get("r")).group()] = (val or "").strip()
        rows.append(row)
    head = rows[0]
    return [{name: r.get(col, "") for col, name in head.items()} for r in rows[1:] if any(r.values())]


def agreement(human: list[str], judge: list[str]) -> dict:
    """Đồng ý và kappa ở nhãn gốc và ở nhị phân DUNG/không."""
    bh, bj = [h == "DUNG" for h in human], [j == "DUNG" for j in judge]
    n = len(human)
    return {"n": n, "dong_y": sum(h == j for h, j in zip(human, judge)) / n, "kappa": cohen_kappa(human, judge),
            "dong_y_nhi_phan": sum(h == j for h, j in zip(bh, bj)) / n,
            "kappa_nhi_phan": cohen_kappa([str(x) for x in bh], [str(x) for x in bj]),
            "dung_nguoi": sum(bh) / n, "dung_judge": sum(bj) / n}


def load(kind: str) -> list[dict]:
    """Dòng đã chấm ghép key; dừng nếu dòng nào lệch sheet gốc hoặc thiếu nhãn."""
    graded = read_xlsx(HC / "da_cham" / f"{kind}.xlsx")
    with open(HC / f"sheet_{kind}.csv", encoding="utf-8-sig", newline="") as f:
        orig = {r["id"]: r for r in csv.DictReader(f)}
    key = json.loads((HC / "key.json").read_text(encoding="utf-8"))
    assert [g["id"] for g in graded] == list(orig), f"{kind}: id khác sheet gốc"
    fields = ("thuc_the", "noi_dung") if kind == "multihop" else ("nhan",)
    out = []
    for g in graded:
        o = orig[g["id"]]
        for c in ("cau_hoi", "cau_tra_loi"):
            assert " ".join(g[c].split()) == " ".join(o[c].split()), (g["id"], c)
        assert all(g[f] for f in fields), (g["id"], "thiếu nhãn")
        human = multihop_label(g["thuc_the"], g["noi_dung"]) if kind == "multihop" else g["nhan"]
        k = key[g["id"]]
        out.append(g | {"split": k["split"], "config": k["config"], "question_idx": k["question_idx"],
                        "judge": k["judge"], "human": human}
                   | {f"{f}_judge": k[f] for f in ("thuc_the", "noi_dung") if f in k})
    return out


def report(kind: str, rows: list[dict]) -> None:
    labels = ["DUNG", "MOT_PHAN", "SAI"]
    a = agreement([r["human"] for r in rows], [r["judge"] for r in rows])
    print(f"\n=== {kind}: {a['n']} câu ===")
    print(f"Nhãn cuối 3 lớp: đồng ý {a['dong_y']:.3f}, kappa {a['kappa']:.3f}")
    print(f"ĐÚNG/không: đồng ý {a['dong_y_nhi_phan']:.3f}, kappa {a['kappa_nhi_phan']:.3f}; "
          f"tỉ lệ ĐÚNG người {a['dung_nguoi']:.3f}, judge {a['dung_judge']:.3f}")
    if kind == "multihop":
        for f, labs in (("thuc_the", ["DUNG", "SAI", "KHONG_NEU"]), ("noi_dung", labels)):
            h, j = [r[f] for r in rows], [r[f"{f}_judge"] for r in rows]
            print(f"  trường {f}: đồng ý {sum(x == y for x, y in zip(h, j)) / len(h):.3f}, kappa {cohen_kappa(h, j):.3f}")
    print("Ma trận (dòng người, cột judge):")
    cm = Counter((r["human"], r["judge"]) for r in rows)
    print("            " + "".join(f"{lab:>10}" for lab in labels))
    for h in labels:
        print(f"  {h:<10}" + "".join(f"{cm[h, j]:>10}" for j in labels))
    print("Theo (tập, cấu hình): n, ĐÚNG người, ĐÚNG judge, đồng ý ĐÚNG/không")
    by = defaultdict(list)
    for r in rows:
        by[(r["split"], r["config"])].append(r)
    for k in sorted(by):
        g = by[k]
        print(f"  {k[0]:<14}{k[1]:<16}{len(g):>3}  {sum(r['human'] == 'DUNG' for r in g) / len(g):.2f}  "
              f"{sum(r['judge'] == 'DUNG' for r in g) / len(g):.2f}  "
              f"{sum((r['human'] == 'DUNG') == (r['judge'] == 'DUNG') for r in g) / len(g):.2f}")
    print("Câu lệch ĐÚNG/không (id, cấu hình, question_idx, người, judge):")
    for r in rows:
        if (r["human"] == "DUNG") != (r["judge"] == "DUNG"):
            print(f"  {r['id']} {r['config']:<14}{r['question_idx']:<20}{r['human']:<9}{r['judge']}")


def main() -> None:
    for kind in ("don_buoc", "multihop"):
        report(kind, load(kind))


if __name__ == "__main__":
    main()
