"""GĐ6 H1: người kiểm 120 câu multi-hop eval (docs/giai_doan_6/README.md, 4.5).

    python -m scripts.check_multihop make     # outputs/human_check/h1.xlsx (người 1, 120 câu), h1b.xlsx (người 2, 40 câu)
    python -m scripts.check_multihop score    # đọc outputs/human_check/da_cham/h1.xlsx, h1b.xlsx; ghi multihop_sach.json

Hai người không dựng tập, chấm độc lập, không dùng AI. Tập sạch = câu người 1 cho DAT cả hai cột cau_hoi_dat, dap_an_dat.
h1_key.json (mã phiếu -> mã câu) không gửi cho người chấm.
"""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter

from scripts.analyze_human_check import HC, read_xlsx
from scripts.sheets import write_sheet
from src.data import load_multihop, read_jsonl
from src.evaluate import cohen_kappa

CHOICES = {"cau_hoi_dat": ["DAT", "KHONG_DAT"], "dap_an_dat": ["DAT", "KHONG_DAT"],
           "loai_chi_dan": ["VI_TRI", "LOAI_TRU", "NOI_DUNG"]}
COLS = ["id", "cau_hoi", "doan_1", "doan_2", "thuc_the_an", "dap_an_mau", *CHOICES, "ly_do"]
GUIDE = """GĐ6 H1: kiểm câu hỏi hai bước

NGƯỜI CHẤM (tên):
BẮT ĐẦU (ngày, giờ):
KẾT THÚC (ngày, giờ):

Tự đọc và tự quyết định từng câu. Không dùng ChatGPT, Gemini, Claude hay script để chấm hoặc viết lý do. Không trao đổi với người chấm kia trước khi cả hai nộp.
Mỗi câu hỏi có hai bước: đoạn 1 cho biết THỰC THỂ ẨN (thứ câu hỏi nói tới mà không gọi tên), đoạn 2 cho câu trả lời về thực thể đó. Cột thuc_the_an là đáp án của người dựng câu hỏi; hãy tự tìm trong đoạn 1 trước rồi mới so.

Cột cau_hoi_dat: DAT khi cả hai điều sau đúng, còn lại KHONG_DAT (ghi ly_do)
1. Đọc câu hỏi hiểu được đang hỏi gì.
2. Dựa vào đoạn 1, câu hỏi chỉ ra đúng MỘT thực thể, và đó là thuc_the_an. Có hai thực thể cùng khớp, hoặc khớp thực thể khác: KHONG_DAT.

Cột dap_an_dat: DAT khi ý chính của dap_an_mau đúng theo hai đoạn; ý chính sai, hoặc không có trong hai đoạn: KHONG_DAT (ghi ly_do). Diễn đạt khác hay thiếu chi tiết phụ vẫn là DAT. Không dùng hiểu biết y khoa riêng.

Cột loai_chi_dan: câu hỏi chỉ ra thực thể ẩn bằng cách nào? Lấy loại đầu tiên khớp.
1. VI_TRI: bằng vị trí trong một danh sách ("được nêu cuối", "ngay trước đau khớp", "giữa X và Y", "đầu tiên").
2. LOAI_TRU: là mục còn lại của một danh sách sau khi kể các mục khác, không nói vị trí ("X, Y và một bệnh khác").
3. NOI_DUNG: bằng nội dung hoặc quan hệ ("một bệnh lý tim mạch gây chóng mặt được thuốc này điều trị").

Cột ly_do: bắt buộc khi có KHONG_DAT, tùy chọn ở các câu khác. Không sửa cột khác, không đổi thứ tự dòng. Xong thì gửi lại file này cho Tuấn.
"""


def make() -> None:
    ev = set(json.load(open("docs/giai_doan_3/multihop_split.json", encoding="utf-8"))["eval"])
    qs = [q for q in load_multihop("data") if q["question_idx"] in ev]
    need = {q[k] for q in qs for k in ("named_chunk_id", "hidden_chunk_id")}
    text = {c["chunk_id"]: c["text"] for c in read_jsonl("data/chunks.jsonl") if c["chunk_id"] in need}
    rng = random.Random(42)
    rng.shuffle(qs)
    rows = [{"id": f"h{i:03d}", "cau_hoi": q["question"], "doan_1": text[q["named_chunk_id"]],
             "doan_2": text[q["hidden_chunk_id"]], "thuc_the_an": q["hidden_entity"], "dap_an_mau": q["answer"]}
            for i, q in enumerate(qs, 1)]
    (HC / "h1_key.json").write_text(json.dumps({r["id"]: q["question_idx"] for r, q in zip(rows, qs)}, indent=1), encoding="utf-8")
    widths = {"id": 7, "cau_hoi": 45, "doan_1": 60, "doan_2": 60, "thuc_the_an": 18, "dap_an_mau": 45, "ly_do": 30}
    second = sorted(rng.sample(rows, 40), key=lambda r: r["id"])
    for name, part in (("h1", rows), ("h1b", second)):
        write_sheet(HC / f"{name}.xlsx", COLS, part, CHOICES, GUIDE, widths)
        print(f"{HC / name}.xlsx: {len(part)} câu")


def read_graded(name: str) -> dict[str, dict]:
    """Phiếu đã chấm, dừng nếu dòng nào bị sửa so với phiếu gốc hoặc thiếu nhãn."""
    orig, graded = read_xlsx(HC / f"{name}.xlsx"), read_xlsx(HC / "da_cham" / f"{name}.xlsx")
    assert [r["id"] for r in orig] == [r["id"] for r in graded], f"{name}: thứ tự hoặc số dòng khác phiếu gốc"
    for o, g in zip(orig, graded):
        assert all(" ".join(o[c].split()) == " ".join(g[c].split()) for c in COLS[:6]), (name, g["id"], "nội dung bị sửa")
        assert all(g[c] in v for c, v in CHOICES.items()), (name, g["id"], "thiếu nhãn")
    return {r["id"]: r for r in graded}


def score() -> None:
    key = json.loads((HC / "h1_key.json").read_text(encoding="utf-8"))
    first = read_graded("h1")
    clean = [key[i] for i, r in first.items() if r["cau_hoi_dat"] == r["dap_an_dat"] == "DAT"]
    (HC / "multihop_sach.json").write_text(json.dumps(sorted(clean), indent=1), encoding="utf-8")
    for c in CHOICES:
        print(f"{c:13} {dict(Counter(r[c] for r in first.values()))}")
    print(f"Tập multi-hop sạch: {len(clean)}/{len(first)} câu -> {HC / 'multihop_sach.json'}")
    if (HC / "da_cham" / "h1b.xlsx").exists():
        second = read_graded("h1b")
        for c in CHOICES:
            a, b = [first[i][c] for i in second], [r[c] for r in second.values()]
            print(f"{c:13} n {len(b)}  đồng ý {sum(x == y for x, y in zip(a, b)) / len(b):.3f}  kappa {cohen_kappa(a, b):.3f}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", choices=("make", "score"))
    (make if p.parse_args().action == "make" else score)()


if __name__ == "__main__":
    main()
