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

Thực nghiệm bổ sung GĐ6 (docs/giai_doan_6/README.md, 4.5), ghi thẳng phiếu suff_<vòng>.xlsx có sheet hướng dẫn:
    python -m scripts.check_sufficiency make h2                            # multi-hop: B2g đủ, Fullg không đủ: 40 + 12
    python -m scripts.check_sufficiency make h3 --step LayerCut A2         # test + 200 câu mới: 30 + 10
    python -m scripts.check_sufficiency make h4                            # ViHERMES, kiểm cả judge: B2, B2cut, Full mỗi loại 10

Vòng lost2 (docs/giai_doan_6(3)/README.md, mục 4), chấm nốt các câu của vòng lost, chia hai người:
    python -m scripts.check_sufficiency make lost2     # suff_lost2a.xlsx, suff_lost2b.xlsx, mỗi phiếu 50 mục
    python -m scripts.check_sufficiency score lost2    # đọc da_cham/ hai phiếu, gộp với 43 câu đã chấm
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import re
from pathlib import Path

from scripts.analyze_human_check import agreement, read_xlsx
from scripts.analyze_sufficiency import groups, load
from scripts.run_sufficiency import OUT, SETS, SPLIT, load_items
from scripts.sheets import write_sheet
from src.data import load_multihop, read_jsonl
from src.evaluate import cohen_kappa
from src.prompts import JUDGE_LABELS

HC = OUT / "human_check"
KIND = {"B2": "đoạn thô", "B2g": "đoạn thô", "Full": "tóm tắt", "Fullg": "tóm tắt"}
PER_CELL = 10
THRESHOLD = 0.6
KINDS = ("đoạn thô", "tóm tắt")
TEST_KINDS = ("B2", "A1", "A2", "Full")
CONFIRM = ("lost", "h2", "h3")  # vòng xác nhận nhãn "mất bằng chứng": báo tỉ lệ xác nhận, không báo kappa
COLS = ["id", "cau_hoi", "thuc_the_an", "dap_an_mau", "ngu_canh", "du", "loai", "ly_do"]
JUDGE_COLS = ["cau_tra_loi", "nhan"]  # chỉ vòng h4
DOCS = [Path(f"docs/giai_doan_{i}/README.md") for i in (5, 7)]  # dàn ý báo cáo (gồm W3, W3b) chuyển từ giai_doan_6 sang giai_doan_7 ngày 24/12


GD6_TAGS = ("h2", "h3", "h4")
H4_KINDS = ("B2", "B2cut", "Full")
GUIDE = """Chấm tay: ngữ cảnh có ĐỦ để trả lời không

NGƯỜI CHẤM (tên):
BẮT ĐẦU (ngày, giờ):
KẾT THÚC (ngày, giờ):

Tự đọc và tự quyết định từng mục. Không dùng ChatGPT, Gemini, Claude hay script để chấm hoặc viết lý do. Không hỏi người khác. Không mở suff_key_*.json, outputs/sufficiency/, outputs/judge/, tài liệu GĐ5, GĐ6, GĐ7 trước khi chấm xong.
Câu hỏi cần trả lời ở mỗi dòng: một người KHÔNG có kiến thức y khoa, chỉ đọc ngữ cảnh, có rút ra được ĐÁP ÁN MẪU không?

Cột du: DU hoặc KHONG_DU
1. Đáp án mẫu là chuẩn. Không dùng hiểu biết riêng để bù phần ngữ cảnh không nói.
2. Chỉ cần ý chính (tên chất, tên bệnh, nguyên nhân, cách xử trí, thời điểm, con số). Lời giải thích thêm và ví dụ trong đáp án mẫu không bắt buộc. Đọc hết ngữ cảnh, ý chính nằm ở đoạn nào cũng tính.
3. Chấp nhận diễn đạt khác, từ đồng nghĩa, cách nói cụ thể hơn nhưng phù hợp.
4. Câu hỏi danh sách: đủ nếu ngữ cảnh có ít nhất một nửa số mục (5 mục thì cần 3).
5. Thông tin phải gắn với đúng đối tượng của câu hỏi. Nói về đối tượng khác, hoặc không rõ nói về cái gì, thì không tính.
6. Thông tin thừa, lạc đề, dài dòng không làm ngữ cảnh thành không đủ.
7. Có câu mâu thuẫn trực tiếp với đáp án mẫu về chính điều được hỏi, của chính đối tượng đó: KHONG_DU.

Cột loai: chỉ điền khi KHONG_DU, lấy loại đầu tiên khớp
1. SAI_LECH: ngữ cảnh nói ngược với đáp án mẫu về chính điều được hỏi.
2. ROI_RAC: ý chính có xuất hiện, nhưng không được gắn với đối tượng của câu hỏi, phải đoán mới nối được.
3. THIEU: ý chính không có trong ngữ cảnh.

Cột ly_do: một câu ngắn, tùy chọn. Mỗi dòng phải có du. Không sửa cột khác, không đổi thứ tự dòng. Xong thì gửi lại file này cho Tuấn.
"""
GUIDE_MULTIHOP = """
Câu hỏi hai bước: câu hỏi nói tới một thực thể mà không gọi tên (cột thuc_the_an). Ngữ cảnh chỉ DU khi có cả hai: câu cho biết thực thể ẩn là gì (nối từ đối tượng được nêu tên trong câu hỏi), và thông tin được hỏi về thực thể đó. Có thông tin nhưng không có câu nối: KHONG_DU, loai ROI_RAC.
"""
GUIDE_JUDGE = """
Cột nhan: chấm cột cau_tra_loi so với dap_an_mau, sau khi đã điền du (hai cột độc lập: ngữ cảnh đủ mà trả lời sai, và ngược lại, đều có thể xảy ra)
DUNG: có đủ ý chính của đáp án mẫu. Câu hỏi gồm nhiều ý hoặc danh sách: đúng ít nhất một nửa số ý thì DUNG.
MOT_PHAN: có ý đúng nhưng dưới một nửa, hoặc nêu đúng kèm một đối tượng khác như cũng là đáp án.
SAI: không có ý chính nào, hoặc mâu thuẫn với đáp án mẫu.
Không xét độ dài, văn phong, chính tả. Thông tin thêm không bị trừ, trừ khi mâu thuẫn với đáp án mẫu.
"""
# Bản không hỏi giờ chấm, dùng từ GĐ6(2)
GUIDE_SHORT = re.sub(r"(BẮT ĐẦU|KẾT THÚC) \(ngày, giờ\):\n", "", GUIDE)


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


def used_before(tag: str) -> set[str]:
    """Câu đã có trong phiếu của vòng khác."""
    return {k["question_idx"] for f in HC.glob("suff_key_*.json") if f.stem != f"suff_key_{tag}"
            for k in json.loads(f.read_text(encoding="utf-8")).values()}


def lost_rows(pairs: list[tuple[str, str, str]], hidden: dict[str, str] | None = None) -> list[dict]:
    """pairs: (nhãn trước, nhãn sau, file câu trả lời của cấu hình sau). Các mục của cấu hình sau mà cấu hình trước đủ."""
    rows = []
    for before, after, answers in pairs:
        a, b = load(before), load(after)
        rows += [it | {"file": after, "kind": "sau", "label": b[it["question_idx"]]["label"], "loai": b[it["question_idx"]]["loai"]}
                 for it in load_items(OUT / f"{answers}.jsonl", set(a), hidden) if a[it["question_idx"]]["label"] == "DU"]
    return rows


def make_gd6(tag: str, step: list[str]) -> None:
    """Phiếu H2, H3, H4. Người chấm không thấy tên cấu hình, nhãn máy hay số câu mỗi loại."""
    if tag == "h2":
        hidden = {q["question_idx"]: q["hidden_entity"] for q in load_multihop("data")}
        rows = lost_rows([("B2g_multihop_eval", "Fullg_multihop_eval", "Fullg_multihop")], hidden)
        plan = (("sau",), 40, 12)
    elif tag == "h3":
        rows = lost_rows([(f"{step[0]}_{s}", f"{step[1]}_{s}", f"{step[1]}_{s}") for s in ("test", "fresh")])
        plan = (("sau",), 30, 10)
    else:
        rows = []
        for c in H4_KINDS:
            suff, judge = load(f"{c}_vihermes"), {r["question_idx"]: r["label"] for r in read_jsonl(OUT / "judge" / f"{c}_vihermes.jsonl")}
            for r in read_jsonl(OUT / f"{c}_vihermes.jsonl"):
                q = r["question_idx"]
                rows.append({"question_idx": q, "question": r["question"], "reference": r["reference"], "prediction": r["context"] or "",
                             "answer": r["prediction"], "file": f"{c}_vihermes", "kind": c, "label": suff[q]["label"],
                             "loai": suff[q]["loai"], "nhan": judge[q]})
        plan = (H4_KINDS, 5)
    seen = used_before(tag) | {q for d in DOCS for q in re.findall(r"\w+_\d+", d.read_text(encoding="utf-8"))}
    sample = pick([r for r in rows if r["question_idx"] not in seen], random.Random(42), *plan)
    cols = COLS[:5] + JUDGE_COLS[:1] + COLS[5:7] + JUDGE_COLS[1:] + COLS[7:] if tag == "h4" else COLS
    out = [{"id": f"s{i:02d}", "cau_hoi": r["question"], "thuc_the_an": r.get("hidden_entity", ""), "dap_an_mau": r["reference"],
            "ngu_canh": r["prediction"], "cau_tra_loi": r.get("answer", "")} for i, r in enumerate(sample, 1)]
    choices = {"du": ["DU", "KHONG_DU"], "loai": ["THIEU", "ROI_RAC", "SAI_LECH"]}
    if tag == "h4":
        choices["nhan"] = list(JUDGE_LABELS)
    key = {o["id"]: {k: r[k] for k in ("file", "kind", "question_idx", "label", "loai", "nhan") if k in r} for o, r in zip(out, sample)}
    (HC / f"suff_key_{tag}.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    write_sheet(HC / f"suff_{tag}.xlsx", cols, out, choices, GUIDE + (GUIDE_MULTIHOP if tag == "h2" else GUIDE_JUDGE if tag == "h4" else ""),
                {"cau_hoi": 40, "dap_an_mau": 40, "ngu_canh": 90, "cau_tra_loi": 50, "ly_do": 30, "id": 7})
    print(f"suff_{tag}.xlsx: {len(sample)} mục trong {len(rows)} mục thỏa điều kiện")


def lost_graded() -> dict[str, str]:
    """Nhãn người đã có ở ngữ cảnh Full test của các câu máy nói mất bằng chứng (vòng test, lost)."""
    b2, out = load("B2_test"), {}
    lost = set(groups(b2, load("Full_test"), list(b2))["S'"])
    for tag in ("test", "lost"):
        key = json.loads((HC / f"suff_key_{tag}.json").read_text(encoding="utf-8"))
        for g in read_xlsx(HC / "da_cham" / f"suff_{tag}.xlsx"):
            k = key[g["id"]]
            if k["file"] == "Full_test" and k["question_idx"] in lost:
                assert k["question_idx"] not in out
                out[k["question_idx"]] = g["du"]
    return out


def make_lost2(n_du: int = 30) -> None:
    """Mọi câu máy nói mất mà người chưa chấm + n_du câu cả hai đều đủ, trộn rồi chia đôi."""
    b2, full, done = load("B2_test"), load("Full_test"), lost_graded()
    g = groups(b2, full, list(b2))
    seen = used_before("lost2") | {q for d in Path("docs").glob("giai_doan_*/README.md") for q in re.findall(r"\w+_\d+", d.read_text(encoding="utf-8"))}
    rng, left = random.Random(42), [q for q in g["S'"] if q not in done]
    print(f"máy nói mất {len(g["S'"])}, người đã chấm {len(done)} (xác nhận {sum(x == 'KHONG_DU' for x in done.values())}), còn {len(left)}")
    ids = left + rng.sample([q for q in g["cả hai đủ"] if q not in seen], n_du)
    rng.shuffle(ids)
    items = {r["question_idx"]: r for r in load_items(OUT / "Full_test.jsonl", None, None)}
    out = [{"id": f"n{i:03d}", "cau_hoi": items[q]["question"], "dap_an_mau": items[q]["reference"], "ngu_canh": items[q]["prediction"]}
           for i, q in enumerate(ids, 1)]
    key = {o["id"]: {"file": "Full_test", "kind": "Full", "question_idx": q, "label": full[q]["label"], "loai": full[q]["loai"]}
           for o, q in zip(out, ids)}
    (HC / "suff_key_lost2.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    half = len(out) // 2
    for part, rows in (("a", out[:half]), ("b", out[half:])):
        write_sheet(HC / f"suff_lost2{part}.xlsx", [c for c in COLS if c != "thuc_the_an"], rows,
                    {"du": ["DU", "KHONG_DU"], "loai": ["THIEU", "ROI_RAC", "SAI_LECH"]}, GUIDE_SHORT,
                    {"cau_hoi": 40, "dap_an_mau": 40, "ngu_canh": 90, "ly_do": 30, "id": 7})
        print(f"suff_lost2{part}.xlsx: {len(rows)} mục")


def report_lost2() -> None:
    """Tỉ lệ người xác nhận trên MỌI câu máy nói mất, và phần khoảng cách B2 - Full nằm ở các câu người xác nhận."""
    key, graded = json.loads((HC / "suff_key_lost2.json").read_text(encoding="utf-8")), {}
    for part in "ab":
        orig, rows = read_xlsx(HC / f"suff_lost2{part}.xlsx"), read_xlsx(HC / "da_cham" / f"suff_lost2{part}.xlsx")
        assert [r["id"] for r in rows] == [o["id"] for o in orig], f"phiếu {part}: id khác phiếu gốc"
        for r, o in zip(rows, orig):
            assert all(" ".join(r[c].split()) == " ".join(o[c].split()) for c in ("cau_hoi", "dap_an_mau", "ngu_canh")), r["id"]
            assert r["du"] in ("DU", "KHONG_DU") and (r["du"] == "DU") == (not r["loai"]), (r["id"], "nhãn thiếu hoặc lệch")
            graded[key[r["id"]]["question_idx"]] = r["du"]
        print(f"phiếu {part}: máy KHONG_DU, người xác nhận "
              f"{sum(r['du'] == 'KHONG_DU' == key[r['id']]['label'] for r in rows)}/{sum(key[r['id']]['label'] == 'KHONG_DU' for r in rows)}")
    b2, full = load("B2_test"), load("Full_test")
    g, human = groups(b2, full, list(b2)), graded | lost_graded()
    lost = g["S'"]
    assert set(lost) <= set(human), "còn câu mất bằng chứng chưa chấm"
    confirmed = [q for q in lost if human[q] == "KHONG_DU"]
    extra = [q for q in graded if q not in set(lost)]
    n_ok, missed = sum(r["label"] == "DU" for r in b2.values()), sum(graded[q] == "KHONG_DU" for q in extra)
    print(f"người xác nhận mất bằng chứng: {len(confirmed)}/{len(lost)} = {len(confirmed) / len(lost):.3f} "
          f"-> {'GIỮ L3, L4' if 2 * len(confirmed) >= len(lost) else 'L3, L4 CHỈ MÔ TẢ'} (ngưỡng 50%)")
    print(f"tức {len(confirmed)}/{n_ok} = {len(confirmed) / n_ok:.3f} ngữ cảnh đủ bị hỏng")
    print(f"câu máy nói cả hai đủ mà người chấm Full KHONG_DU: {missed}/{len(extra)}")
    right = {c: {r["question_idx"]: r["label"] == "DUNG" for r in read_jsonl(OUT / "judge" / f"{c}_test.jsonl")} for c in ("B2", "Full")}
    gap = lambda ids: 100 * sum(right["B2"][q] - right["Full"][q] for q in ids) / len(b2)  # noqa: E731
    print(f"khoảng cách B2 - Full {gap(b2):.2f} điểm: câu máy nói mất {gap(lost):.2f}, trong đó người xác nhận {gap(confirmed):.2f}")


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
    if tag in GD6_TAGS:
        orig = {r["id"]: r for r in read_xlsx(HC / f"suff_{tag}.xlsx")}
    else:
        with open(HC / f"suff_sheet_{tag}.csv", encoding="utf-8-sig", newline="") as f:
            orig = {r["id"]: r for r in csv.DictReader(f)}
    graded = read_xlsx(HC / "da_cham" / f"suff_{tag}.xlsx")
    assert [g["id"] for g in graded] == list(orig), "id khác sheet gốc"
    for g in graded:
        assert all(" ".join(g[c].split()) == " ".join(orig[g["id"]][c].split()) for c in ("cau_hoi", "ngu_canh")), g["id"]
        g["loai"] = g["loai"] or "KHONG"
        assert g["du"] in ("DU", "KHONG_DU") and (g["du"] == "DU") == (g["loai"] == "KHONG"), (g["id"], "nhãn thiếu hoặc lệch")
    if tag in CONFIRM:  # mẫu lệch nhãn nên kappa không có nghĩa; đo tỉ lệ người xác nhận nhãn máy
        for lab in ("KHONG_DU", "DU"):
            sub = [g for g in graded if key[g["id"]]["label"] == lab]
            k = sum(g["du"] == lab for g in sub)
            lo, hi = wilson(k, len(sub))
            print(f"máy {lab:<9} người xác nhận {k}/{len(sub)} = {k / len(sub):.3f}  KTC 95% Wilson [{lo:.3f}, {hi:.3f}]")
            if lab == "KHONG_DU":
                print(f"  -> {'ĐẠT' if lo > 0.5 else 'DƯỚI'} ngưỡng: cận dưới > 0,5")
    for name, sub in () if tag in CONFIRM else (("tất cả", graded), *((k, [g for g in graded if key[g["id"]]["kind"] == k]) for k in {"test": TEST_KINDS, "h4": H4_KINDS}.get(tag, KINDS))):
        s = score([(g["du"], g["loai"]) for g in sub], [(key[g["id"]]["label"], key[g["id"]]["loai"]) for g in sub])
        print(f"{name:9} n {s['n']:>2}  đồng ý {s['dong_y']:.3f}  kappa {s['kappa']:.3f}  loai trùng {s['loai'][0]}/{s['loai'][1]}")
        if name == "tất cả":
            print(f"  -> {'ĐẠT' if s['kappa'] >= THRESHOLD else 'DƯỚI'} ngưỡng kappa {THRESHOLD}")
    if tag == "h4":
        human, machine = [g["nhan"] for g in graded], [key[g["id"]]["nhan"] for g in graded]
        assert all(h in JUDGE_LABELS for h in human), "thiếu nhãn ở cột nhan"
        a = agreement(human, machine)
        print(f"judge     n {a['n']:>2}  đồng ý {a['dong_y']:.3f}  kappa {a['kappa']:.3f}  "
              f"nhị phân ĐÚNG/không: đồng ý {a['dong_y_nhi_phan']:.3f}, kappa {a['kappa_nhi_phan']:.3f}")
    print("Mục lệch du (id, nguồn, câu, người, bộ chấm):")
    for g in graded:
        k = key[g["id"]]
        if g["du"] != k["label"]:
            print(f"  {g['id']} {k['file']:<20}{k['question_idx']:<18}{g['du']}/{g['loai']:<10}{k['label']}/{k['loai']}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", choices=("make", "score"))
    p.add_argument("tag", help="Vòng chấm: v1, v2, test, lost, h2, h3, h4, lost2")
    p.add_argument("--step", nargs=2, default=["LayerCut", "A2"], help="h3: cấu hình trước và sau của bước cần xác nhận")
    args = p.parse_args()
    if args.tag == "lost2":
        if args.action == "make" and (HC / "suff_key_lost2.json").exists():
            p.error("phiếu lost2 đã có; tạo lại sẽ làm lệch phiếu đã gửi")
        make_lost2() if args.action == "make" else report_lost2()
    elif args.action == "score":
        report(args.tag)
    elif args.tag in GD6_TAGS:
        make_gd6(args.tag, args.step)
    else:
        make(args.tag)


if __name__ == "__main__":
    main()
