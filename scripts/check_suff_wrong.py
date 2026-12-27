"""GĐ6(2) khối P: người kiểm các câu PassagesCut và CLAIMS cùng đủ bằng chứng (nhãn máy) mà CLAIMS vẫn trả lời không đúng.

    python -m scripts.check_suff_wrong make p1     # suff_p1.xlsx (60 mục), suff_p1b.xlsx (20 mục cho người 2), khóa
    python -m scripts.check_suff_wrong score p1    # đọc da_cham/suff_p1.xlsx, và suff_p1b.xlsx nếu đã có
    python -m scripts.check_suff_wrong make p2     # chỉ chạy được khi P1 đã nộp đủ nhãn: phiếu này cho thấy câu trả lời
    python -m scripts.check_suff_wrong score p2

Nhóm, ngưỡng và công thức hiệu chỉnh chốt trước ở docs/giai_doan_6(2)/README.md, mục 2.
"""

from __future__ import annotations

import argparse
import json
import random
import re
from collections import Counter
from pathlib import Path

from scripts.analyze_human_check import read_xlsx
from scripts.check_sufficiency import COLS, GUIDE, GUIDE_JUDGE, HC, used_before, wilson
from scripts.sheets import write_sheet
from src.data import read_jsonl
from src.evaluate import cohen_kappa
from src.prompts import JUDGE_LABELS

OUT = Path("outputs")
DOCS = [Path(f"docs/giai_doan_{i}/README.md") for i in (5, 6, 7)]
N_A, N_C, N_SECOND, N_C_P2 = 40, 20, 20, 8
KEEP, DESCRIBE = 27, 19  # số câu nhóm A được xác nhận đủ: từ 27 giữ trong Abstract, 19–26 chỉ mô tả, ít hơn thì bỏ
REASONS = ("MAU_THUAN", "LAN", "MO_HO", "DOC_SOT")
P2_COLS = ["id", "cau_hoi", "dap_an_mau", "ngu_canh", "cau_tra_loi", "nhan", "vi_sao", "ly_do"]
WIDTHS = {"cau_hoi": 40, "dap_an_mau": 40, "ngu_canh": 90, "cau_tra_loi": 50, "ly_do": 30, "id": 7}
GUIDE_P1 = re.sub(r"(BẮT ĐẦU|KẾT THÚC) \(ngày, giờ\):\n", "", GUIDE)
GUIDE_P2 = """Chấm tay: câu trả lời đúng chưa, và vì sao sai

NGƯỜI CHẤM (tên):

Tự đọc và tự quyết định từng mục. Không dùng ChatGPT, Gemini, Claude hay script để chấm hoặc viết lý do. Không hỏi người khác. Không mở suff_key_*.json, outputs/sufficiency/, outputs/judge/ trước khi chấm xong.
Mọi ngữ cảnh ở đây đã được xác nhận là ĐỦ để trả lời. Điền nhan trước, rồi mới tới vi_sao.
""" + GUIDE_JUDGE.replace(", sau khi đã điền du (hai cột độc lập: ngữ cảnh đủ mà trả lời sai, và ngược lại, đều có thể xảy ra)", "") + """
Cột vi_sao: chỉ điền khi nhan KHÔNG phải DUNG, lấy loại đầu tiên khớp
1. MAU_THUAN: ngữ cảnh có câu khác nói ngược với đáp án mẫu, và câu trả lời theo câu đó.
2. LAN: đáp án nằm giữa các ý gần giống (liều khác, bệnh khác, đối tượng khác), câu trả lời lấy nhầm ý bên cạnh.
3. MO_HO: ý đúng có trong ngữ cảnh nhưng viết chung chung hoặc rời nhau, phải ghép lại mới ra.
4. DOC_SOT: ý đúng viết rõ, không có gì gây nhiễu, câu trả lời vẫn bỏ sót.

Cột ly_do: một câu ngắn, tùy chọn. Không sửa cột khác, không đổi thứ tự dòng. Xong thì gửi lại file này cho Tuấn.
"""


def group(cut_ok: bool, full_ok: bool) -> str:
    return "ABCD"[(0 if cut_ok else 3) if not full_ok else (2 if cut_ok else 1)]


def load_groups() -> list[dict]:
    """375 câu mà ngữ cảnh PassagesCut và CLAIMS cùng được máy chấm là đủ, kèm nhóm A/B/C/D."""
    rows = []
    lab = lambda folder, name: {r["question_idx"]: r["label"] for r in read_jsonl(OUT / folder / f"{name}.jsonl")}  # noqa: E731
    for split, full in (("test", "Full-gd6_test"), ("fresh", "Full_fresh")):
        sc, sf = lab("sufficiency", f"B2cut_{split}"), lab("sufficiency", f"Full_{split}")
        jc, jf = lab("judge", f"B2cut_{split}"), lab("judge", full)
        for r in read_jsonl(OUT / f"{full}.jsonl"):
            q = r["question_idx"]
            if sc[q] == sf[q] == "DU":
                rows.append(r | {"file": full, "kind": group(jc[q] == "DUNG", jf[q] == "DUNG"), "nhan": jf[q]})
    return rows


def write(tag: str, cols: list[str], items: list[tuple[str, dict]], choices: dict, guide: str) -> None:
    out = [{"id": i, "cau_hoi": r["question"], "dap_an_mau": r["reference"], "ngu_canh": r["context"],
            "cau_tra_loi": r["prediction"]} for i, r in items]
    write_sheet(HC / f"suff_{tag}.xlsx", cols, out, choices, guide, WIDTHS)
    key = {i: {k: r[k] for k in ("file", "kind", "question_idx", "nhan")} for i, r in items}
    (HC / f"suff_key_{tag}.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"suff_{tag}.xlsx: {len(items)} mục")


def make_p1(rng: random.Random) -> None:
    seen = {q for d in DOCS for q in re.findall(r"\w+_\d+", d.read_text(encoding="utf-8"))}
    seen |= used_before("p1")
    rows = load_groups()
    print("nhóm:", dict(sorted(Counter(r["kind"] for r in rows).items())))
    pool = {k: [r for r in rows if r["kind"] == k and r["question_idx"] not in seen] for k in "AC"}
    sample = rng.sample(pool["A"], N_A) + rng.sample(pool["C"], N_C)
    rng.shuffle(sample)
    items = [(f"p{i:02d}", r) for i, r in enumerate(sample, 1)]
    cols, choices = [c for c in COLS if c != "thuc_the_an"], {"du": ["DU", "KHONG_DU"], "loai": ["THIEU", "ROI_RAC", "SAI_LECH"]}
    write("p1", cols, items, choices, GUIDE_P1)
    write("p1b", cols, sorted(rng.sample(items, N_SECOND), key=lambda x: x[0]), choices, GUIDE_P1)


def make_p2(rng: random.Random) -> None:
    graded, key = read_graded("p1"), read_key("p1")
    by_q = {r["question_idx"]: r for r in load_groups()}
    ok = {k: [g["id"] for g in graded if g["du"] == "DU" and key[g["id"]]["kind"] == k] for k in "AC"}
    ids = ok["A"] + rng.sample(ok["C"], min(N_C_P2, len(ok["C"])))
    rng.shuffle(ids)
    write("p2", P2_COLS, [(f"r{i:02d}", by_q[key[x]["question_idx"]] | {"kind": key[x]["kind"]}) for i, x in enumerate(ids, 1)],
          {"nhan": list(JUDGE_LABELS), "vi_sao": list(REASONS)}, GUIDE_P2)


def read_key(tag: str) -> dict:
    path = HC / f"suff_key_{tag}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def read_graded(tag: str) -> list[dict]:
    """Phiếu đã chấm; dừng nếu lệch phiếu gốc hoặc còn thiếu nhãn."""
    graded, orig = read_xlsx(HC / "da_cham" / f"suff_{tag}.xlsx"), read_xlsx(HC / f"suff_{tag}.xlsx")
    assert [g["id"] for g in graded] == [o["id"] for o in orig], "id khác phiếu gốc"
    for g, o in zip(graded, orig):
        assert all(" ".join(g[c].split()) == " ".join(o[c].split()) for c in ("cau_hoi", "dap_an_mau", "ngu_canh")), g["id"]
        if tag == "p2":
            assert g["nhan"] in JUDGE_LABELS and (g["nhan"] == "DUNG") == (not g["vi_sao"]), (g["id"], "nhãn thiếu hoặc lệch")
            assert g["vi_sao"] in ("", None, *REASONS), (g["id"], g["vi_sao"])
        else:
            assert g["du"] in ("DU", "KHONG_DU") and (g["du"] == "DU") == (not g["loai"]), (g["id"], "nhãn thiếu hoặc lệch")
    return graded


def verdict(k: int) -> str:
    return "GIỮ trong Abstract" if k >= KEEP else "CHỈ MÔ TẢ" if k >= DESCRIBE else "BỎ"


def adjusted_gap(a: float, c: float, n: tuple[int, int, int, int] = (67, 18, 276, 14)) -> float:
    """Khoảng cách PassagesCut − CLAIMS trên các câu thật sự cùng đủ. a, c: tỉ lệ nhóm A, C còn lại sau khi người kiểm;
    giữ trọn nhóm B nên là ước lượng thận trọng."""
    na, nb, nc, nd = n
    return (na * a - nb) / (na * a + nb + nc * c + nd)


def score_p1() -> dict[str, int]:
    graded, key = read_graded("p1"), read_key("p1")
    ok = {k: sum(g["du"] == "DU" for g in graded if key[g["id"]]["kind"] == k) for k in "AC"}
    for k, n in (("A", N_A), ("C", N_C)):
        print(f"nhóm {k}: người xác nhận đủ {ok[k]}/{n}, Wilson 95% [{wilson(ok[k], n)[0]:.3f}, {wilson(ok[k], n)[1]:.3f}]")
    print("  loại không đủ:", dict(Counter((key[g["id"]]["kind"], g["loai"]) for g in graded if g["loai"])))
    print("  ->", verdict(ok["A"]))
    if (HC / "da_cham" / "suff_p1b.xlsx").exists():
        first = {g["id"]: g["du"] for g in graded}
        pair = [(first[g["id"]], g["du"]) for g in read_graded("p1b")]
        print(f"hai người: đồng ý {sum(x == y for x, y in pair)}/{len(pair)}, kappa {cohen_kappa(*map(list, zip(*pair))):.3f}")
    return ok


def score_p2() -> None:
    ok, graded, key = score_p1(), read_graded("p2"), read_key("p2")
    a = [g for g in graded if key[g["id"]]["kind"] == "A"]
    wrong = [g for g in a if g["nhan"] != "DUNG"]
    print(f"nhóm A: người cũng chấm không đúng {len(wrong)}/{len(a)}; vì sao:", dict(Counter(g["vi_sao"] for g in wrong)))
    print("nhóm C:", dict(Counter(g["nhan"] for g in graded if key[g["id"]]["kind"] == "C")))
    n = tuple(Counter(r["kind"] for r in load_groups())[k] for k in "ABCD")
    print(f"khoảng cách máy {100 * adjusted_gap(1, 1, n):.1f} điểm; hiệu chỉnh "
          f"{100 * adjusted_gap(len(wrong) / N_A, ok['C'] / N_C, n):.1f} điểm")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", choices=("make", "score"))
    p.add_argument("tag", choices=("p1", "p2"))
    args = p.parse_args()
    if args.action == "make" and (HC / f"suff_{args.tag}.xlsx").exists():
        p.error(f"suff_{args.tag}.xlsx đã có; tạo lại sẽ làm lệch phiếu đã gửi")
    if args.action == "make":
        {"p1": make_p1, "p2": make_p2}[args.tag](random.Random(42))
    else:
        {"p1": score_p1, "p2": score_p2}[args.tag]()


if __name__ == "__main__":
    main()
