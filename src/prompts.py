"""Toàn bộ prompt của dự án, một chỗ duy nhất.

Prompt trả lời dùng chung cho mọi cấu hình (B0, B1, B2, B2-10, B*, A1, A2, Full, H): chỉ khác phần ngữ cảnh.
Đổi prompt thì cache LLM cũ không dùng lại được (khóa cache gồm cả prompt); chốt trên val rồi mới chạy test.
"""

from __future__ import annotations

ANSWER_MAX_TOKENS = 256  # đáp án mẫu trung vị 97 ký tự; 1–3 câu tiếng Việt dưới khoảng 150 token

_ANSWER_RULES = """Yêu cầu:
- Trả lời ngắn gọn trong 1–3 câu, đi thẳng vào nội dung được hỏi.
- Không thêm lời khuyên chung chung (như đi khám bác sĩ) nếu câu hỏi không hỏi."""

_ANSWER_WITH_CONTEXT = """Dựa vào các tài liệu dưới đây, trả lời câu hỏi y khoa bằng tiếng Việt.

Tài liệu:
{context}

Câu hỏi: {question}

{rules}
- Ưu tiên thông tin trong tài liệu; nếu tài liệu không đủ thì trả lời bằng hiểu biết của bạn.
- Không nhắc đến "tài liệu" trong câu trả lời.

Trả lời:"""

_ANSWER_NO_CONTEXT = """Trả lời câu hỏi y khoa sau bằng tiếng Việt.

Câu hỏi: {question}

{rules}

Trả lời:"""


def format_context(passages: list[str]) -> str:
    """Đánh số các đoạn: [1] ..., [2] ... theo thứ tự xếp hạng."""
    return "\n\n".join(f"[{i}] {p.strip()}" for i, p in enumerate(passages, 1))


def answer_prompt(question: str, context: str | None) -> str:
    """Prompt trả lời dùng chung. context=None (B0) thì không có phần tài liệu."""
    if context is None:
        return _ANSWER_NO_CONTEXT.format(question=question.strip(), rules=_ANSWER_RULES)
    return _ANSWER_WITH_CONTEXT.format(context=context, question=question.strip(), rules=_ANSWER_RULES)


# --- LLM-judge (Gemini 3.5 Flash-Lite). Tiêu chí và lý do: docs/judge.md. Đổi bất kỳ chữ nào dưới đây thì tăng
# JUDGE_VERSION, vì khóa cache của nhãn gồm phiên bản này.
JUDGE_VERSION = "judge-v2"
JUDGE_LABELS = ("DUNG", "MOT_PHAN", "SAI")  # ĐÚNG / MỘT PHẦN / SAI; mã ASCII để đọc JSON không lệch dấu
ENTITY_VALUES = ("DUNG", "SAI", "KHONG_NEU")

_JUDGE_RULES = """Bạn chấm câu trả lời cho câu hỏi y khoa tiếng Việt. Với mỗi mục, so CÂU TRẢ LỜI với ĐÁP ÁN MẪU.

Nguyên tắc:
1. Đáp án mẫu là chuẩn. Không dùng hiểu biết riêng để chấm đúng một câu trả lời khác đáp án mẫu, kể cả khi nó có thể đúng về y khoa.
2. Ý chính là thông tin trực tiếp trả lời câu hỏi (tên chất, tên bệnh, nguyên nhân, cách xử trí, thời điểm, con số). Lời giải thích thêm và ví dụ minh họa trong đáp án mẫu không phải ý chính. Đọc hết câu trả lời: ý chính đúng nằm ở câu nào cũng được tính, kể cả khi câu đầu nói ý khác.
3. Chấp nhận diễn đạt khác, từ đồng nghĩa, tên tương đương (tên thông dụng, tên khoa học, viết tắt), và cách nói cụ thể hơn nhưng phù hợp với đáp án mẫu.
4. Không xét độ dài, văn phong, chính tả. Thông tin thêm không bị trừ, kể cả khi bạn cho là nó sai về y khoa; chỉ trừ khi nó mâu thuẫn trực tiếp với đáp án mẫu.
5. Câu hỏi hỏi một danh sách (các triệu chứng, các nguyên nhân...): đếm số mục n của đáp án mẫu và số mục k của câu trả lời khớp với chúng. DUNG nếu k ≥ n/2 (ví dụ n = 5 thì cần k ≥ 3), vì câu trả lời bị giới hạn 1–3 câu; MOT_PHAN nếu k ≥ 1 nhưng k < n/2; SAI nếu k = 0. Mục thêm không có trong đáp án mẫu không bị trừ và không được đếm vào k. Với câu hỏi danh sách, ly_do ghi rõ k/n.
6. Câu hỏi hỏi một đối tượng cụ thể (một thành phần, một bệnh, một chất): nếu câu trả lời nêu đối tượng đúng kèm thêm đối tượng khác như cũng là đáp án, thì là MOT_PHAN.
7. Chấm từng mục độc lập, không so các câu trả lời với nhau.

Nhãn:
- DUNG: có đủ ý chính của đáp án mẫu (danh sách: theo nguyên tắc 5) và không có thông tin mâu thuẫn với đáp án mẫu.
- MOT_PHAN: có ít nhất một ý chính đúng nhưng thiếu ý chính khác; hoặc ý chính đúng nhưng ở chính phần được hỏi có thông tin mâu thuẫn với đáp án mẫu (gồm nguyên tắc 6).
- SAI: không có ý chính nào đúng; mâu thuẫn với đáp án mẫu; trả lời ý khác; chỉ nói chung chung; hoặc nói không có thông tin, không trả lời được."""

_JUDGE_EXAMPLES = """Ví dụ minh họa (không thuộc dữ liệu cần chấm):
- Câu hỏi: Paracetamol thuộc nhóm thuốc nào? | Đáp án mẫu: Thuốc giảm đau, hạ sốt. | Câu trả lời: Đây là thuốc hạ sốt và giảm đau thông dụng. -> DUNG (diễn đạt khác, đủ ý).
- Câu hỏi: Thiếu sắt kéo dài gây ra điều gì? | Đáp án mẫu: Gây thiếu máu. | Câu trả lời: Gây thiếu máu thiếu sắt, khiến mệt mỏi, da xanh. -> DUNG (cụ thể hơn nhưng phù hợp).
- Câu hỏi: Ai có nguy cơ cao bị loãng xương? | Đáp án mẫu: Phụ nữ sau mãn kinh, người cao tuổi, người hút thuốc, người ít vận động. | Câu trả lời: Người cao tuổi và người bị bệnh thận. -> MOT_PHAN (khớp 1/4 mục, dưới một nửa).
- Câu hỏi: Thành phần nào trong thuốc cảm X gây buồn ngủ? | Đáp án mẫu: Chlorpheniramin. | Câu trả lời: Chlorpheniramin và paracetamol gây buồn ngủ. -> MOT_PHAN (nguyên tắc 6).
- Câu hỏi: Nên làm gì trước khi dùng thực phẩm chức năng Y để giảm cân? | Đáp án mẫu: Hỏi ý kiến bác sĩ hoặc chuyên gia dinh dưỡng. | Câu trả lời: Nên tìm hiểu kỹ tác dụng phụ của Y. -> SAI (ý chính khác).
- Câu hỏi: Vitamin D giúp hấp thu chất gì? | Đáp án mẫu: Canxi. | Câu trả lời: Không có thông tin để trả lời. -> SAI."""

_JUDGE_MULTIHOP = """Câu hỏi ở đây có hai bước: xác định một THỰC THỂ ẨN không được nêu tên trong câu hỏi (ghi kèm mỗi mục), rồi hỏi một thông tin về thực thể đó. Đáp án mẫu thường mở đầu bằng "Đó là <thực thể ẩn>", phần sau là thông tin được hỏi.

Cho hai trường:
- thuc_the: DUNG nếu câu trả lời nêu đúng thực thể ẩn (chấp nhận tên đồng nghĩa). SAI nếu câu trả lời coi một thực thể khác là đối tượng được hỏi, kể cả thực thể đã có trong câu hỏi. KHONG_NEU nếu không nói rõ thực thể là gì, hoặc nêu nhiều khả năng mà không chọn.
- noi_dung: chấm riêng phần thông tin được hỏi (bỏ câu "Đó là ..." của đáp án mẫu) bằng nhãn DUNG / MOT_PHAN / SAI theo các nguyên tắc trên. Nếu thuc_the là SAI thì ghi SAI.

Ví dụ minh họa (không thuộc dữ liệu cần chấm). Câu hỏi: Thuốc X điều trị viêm khớp dạng thấp và một bệnh được nêu ngay sau; bệnh này do tinh thể gì lắng đọng? | Thực thể ẩn: Gút | Đáp án mẫu: Đó là bệnh gút, do tinh thể urat (acid uric) lắng đọng ở khớp.
- "Bệnh đó là gút, do lắng đọng tinh thể acid uric." -> thuc_the DUNG, noi_dung DUNG.
- "Đó là bệnh gút, do lắng đọng canxi." -> thuc_the DUNG, noi_dung SAI.
- "Đó là thoái hóa khớp, do sụn khớp bị mòn." -> thuc_the SAI, noi_dung SAI.
- "Không có thông tin về bệnh này." -> thuc_the KHONG_NEU, noi_dung SAI."""

_JUDGE_OUTPUT = """Trả về DUY NHẤT một mảng JSON, mỗi mục một phần tử, đúng thứ tự, không thêm chữ nào khác:
[{"id": "1", "ly_do": "<tối đa 20 từ, tiếng Việt>", %s}, ...]"""


def judge_prompt(items: list[dict], multihop: bool) -> str:
    """Prompt chấm một lô. items: dict có question, reference, prediction (multi-hop thêm hidden_entity).

    id trong prompt là số thứ tự 1..n của lô, không lộ question_idx hay tên cấu hình (chấm mù). Một lô không được có
    hai câu trả lời cho cùng một câu hỏi, để judge không so chúng với nhau (docs/judge.md).
    """
    questions = [it["question"].strip() for it in items]
    assert len(set(questions)) == len(questions), "một lô có hai câu trả lời cho cùng một câu hỏi"
    blocks = []
    for i, it in enumerate(items, 1):
        lines = [f"### Mục {i}", f"Câu hỏi: {it['question'].strip()}"]
        if multihop:
            lines.append(f"Thực thể ẩn: {it['hidden_entity'].strip()}")
        lines += [f"Đáp án mẫu: {it['reference'].strip()}", f"Câu trả lời: {it['prediction'].strip()}"]
        blocks.append("\n".join(lines))
    if multihop:
        fields = '"thuc_the": "DUNG|SAI|KHONG_NEU", "noi_dung": "DUNG|MOT_PHAN|SAI"'
        head = f"{_JUDGE_RULES}\n\n{_JUDGE_EXAMPLES}\n\n{_JUDGE_MULTIHOP}"
    else:
        fields = '"nhan": "DUNG|MOT_PHAN|SAI"'
        head = f"{_JUDGE_RULES}\n\n{_JUDGE_EXAMPLES}"
    return f"{head}\n\nCác mục cần chấm:\n\n" + "\n\n".join(blocks) + "\n\n" + _JUDGE_OUTPUT % fields


def multihop_label(thuc_the: str, noi_dung: str) -> str:
    """Nhãn cuối của câu multi-hop từ hai trường judge trả về (bảng ở docs/judge.md).

    Nhận sai thực thể thì SAI. Không nêu thực thể thì chấm theo nội dung. Đúng thực thể nhưng nội dung sai vẫn được
    MOT_PHAN, vì đã làm đúng một trong hai bước.
    """
    assert thuc_the in ENTITY_VALUES and noi_dung in JUDGE_LABELS, (thuc_the, noi_dung)
    if thuc_the == "SAI":
        return "SAI"
    if noi_dung == "SAI" and thuc_the == "DUNG":
        return "MOT_PHAN"
    return noi_dung
