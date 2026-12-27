"""Toàn bộ prompt của dự án, một chỗ duy nhất.

Prompt trả lời dùng chung cho mọi cấu hình (B0, B1, B2, B2-10, B*, A1, A2, Full, H): chỉ khác phần ngữ cảnh.
Đổi prompt thì cache LLM cũ không dùng lại được (khóa cache gồm cả prompt); chốt trên val rồi mới chạy test.
"""

from __future__ import annotations

from src.claims.parse import chunk_body

ANSWER_MAX_TOKENS = 256  # đáp án mẫu trung vị 97 ký tự; 1–3 câu tiếng Việt dưới khoảng 150 token

_ANSWER_RULES = """Yêu cầu:
- Trả lời ngắn gọn trong 1–3 câu, đi thẳng vào nội dung được hỏi.
- Không thêm lời khuyên chung chung (như đi khám bác sĩ) nếu câu hỏi không hỏi."""
# ViHERMES (GĐ6 4.3): câu hỏi gồm nhiều ý từ nhiều văn bản, nên bỏ giới hạn 1–3 câu; mọi cấu hình của tập này dùng chung
FULL_ANSWER_MAX_TOKENS = 512
_FULL_ANSWER_RULES = _ANSWER_RULES.replace("- Trả lời ngắn gọn trong 1–3 câu, đi thẳng vào nội dung được hỏi.",
                                           "- Trả lời đủ từng ý được hỏi, đi thẳng vào nội dung được hỏi.")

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


def answer_prompt(question: str, context: str | None, full: bool = False) -> str:
    """Prompt trả lời dùng chung. context=None (B0) thì không có phần tài liệu. full=True: bản của ViHERMES."""
    rules = _FULL_ANSWER_RULES if full else _ANSWER_RULES
    if context is None:
        return _ANSWER_NO_CONTEXT.format(question=question.strip(), rules=rules)
    return _ANSWER_WITH_CONTEXT.format(context=context, question=question.strip(), rules=rules)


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


# --- Bộ chấm ngữ cảnh đủ / không đủ (GĐ5, docs/giai_doan_5/README.md, 3.2). Đổi bất kỳ chữ nào dưới đây thì tăng SUFF_VERSION.
# v2 (21/12): v1 cho model tự ra nhãn, kappa với người 0,51 (bỏ sót câu có sẵn, không áp quy tắc nửa danh sách). v2 giữ tiêu
# chí, chỉ đổi cách hỏi: model chép bằng chứng cho từng ý, nhãn do code tính (scripts/run_sufficiency.py, verdict).
SUFF_VERSION = "suff-v2"
SUFF_LABELS = ("DU", "KHONG_DU")
SUFF_TYPES = ("THIEU", "ROI_RAC", "SAI_LECH")  # chỉ khi KHONG_DU; khi DU thì trường loai là "KHONG"

_SUFF_RULES = """Bạn tìm bằng chứng trong NGỮ CẢNH cho ĐÁP ÁN MẪU của câu hỏi y khoa tiếng Việt. Mục đích: biết một người KHÔNG có kiến thức y khoa, chỉ đọc ngữ cảnh, có rút ra được đáp án mẫu không. Với mỗi mục, làm lần lượt:

Bước 1. dang: DANH_SACH nếu câu hỏi hỏi nhiều mục cùng loại (các triệu chứng, các nguyên nhân, các bệnh, các cách làm...) và đáp án mẫu liệt kê từ 2 mục trở lên; còn lại là THUONG.

Bước 2. y_chinh: tách đáp án mẫu thành các ý chính.
- Ý chính là thông tin trực tiếp trả lời câu hỏi (tên chất, tên bệnh, nguyên nhân, cách xử trí, thời điểm, con số). DANH_SACH: mỗi mục của danh sách là một ý.
- Không tính là ý chính: phần nhắc lại câu hỏi, lời giải thích thêm, ví dụ minh họa, chi tiết bổ sung mà bỏ đi thì câu hỏi vẫn được trả lời.

Bước 3. Với từng ý chính, đọc HẾT ngữ cảnh từ đoạn đầu đến đoạn cuối để tìm câu nói ý đó:
- trich: chép nguyên văn cụm từ trong ngữ cảnh nói ý đó (tối đa 25 từ). Chấp nhận diễn đạt khác, từ đồng nghĩa, tên tương đương, cách nói cụ thể hơn nhưng phù hợp. Không có thì để "". Không dùng hiểu biết riêng để bù phần ngữ cảnh không nói; không chép từ câu hỏi hay đáp án mẫu.
- gan: CO nếu ngữ cảnh cho biết thông tin đó nói về đúng đối tượng câu hỏi hỏi (đúng thuốc, đúng bệnh, đúng bộ phận, đúng tình huống). Đối tượng có thể được nêu ở tiêu đề đoạn, ở câu trước đó trong cùng đoạn, hoặc nối được qua một câu khác trong ngữ cảnh. KHONG nếu thông tin nói về đối tượng khác, hoặc người đọc phải đoán nó nói về đối tượng nào. trich là "" thì gan là KHONG.

Bước 4. mau_thuan: chép nguyên văn câu trong ngữ cảnh nói NGƯỢC với đáp án mẫu về chính điều được hỏi của chính đối tượng đó. Để "" nếu không có. Nói về đối tượng khác, nói thêm mục khác, nói chi tiết hơn, hoặc không nhắc tới đều KHÔNG phải là mâu thuẫn.

Làm từng mục độc lập. Không xét độ dài, văn phong; thông tin thừa hoặc lạc đề trong ngữ cảnh không ảnh hưởng."""

_SUFF_EXAMPLES = """Ví dụ minh họa (không thuộc dữ liệu cần chấm):
- Câu hỏi: Thuốc X không được dùng cho ai? | Đáp án mẫu: Người suy gan nặng, vì gan không thải được thuốc. | Ngữ cảnh: "Thuốc X chống chỉ định ở bệnh nhân suy chức năng gan mức độ nặng." -> "dang": "THUONG", "y_chinh": [{"y": "người suy gan nặng", "trich": "chống chỉ định ở bệnh nhân suy chức năng gan mức độ nặng", "gan": "CO"}], "mau_thuan": "" (phần "vì..." là giải thích thêm, không phải ý chính).
- Cùng câu hỏi đó. Ngữ cảnh: "Thuốc X điều trị đau khớp. Suy gan nặng là trường hợp chống chỉ định của một số thuốc." -> trich "Suy gan nặng là trường hợp chống chỉ định của một số thuốc", gan KHONG (không nói thuốc nào), mau_thuan "".
- Cùng câu hỏi đó. Ngữ cảnh: "Thuốc X điều trị đau khớp, uống sau ăn." -> trich "", gan KHONG, mau_thuan "".
- Cùng câu hỏi đó. Ngữ cảnh: "Thuốc X dùng được cho người suy gan nặng mà không cần chỉnh liều." -> trich "", gan KHONG, mau_thuan "Thuốc X dùng được cho người suy gan nặng mà không cần chỉnh liều".
- Câu hỏi: Ai có nguy cơ cao bị loãng xương? | Đáp án mẫu: Phụ nữ sau mãn kinh, người cao tuổi, người hút thuốc. | Ngữ cảnh: "Loãng xương hay gặp ở người cao tuổi, phụ nữ đã mãn kinh, người thiếu vitamin D." -> "dang": "DANH_SACH", ba ý: "phụ nữ sau mãn kinh" (trich "phụ nữ đã mãn kinh", gan CO), "người cao tuổi" (trich "hay gặp ở người cao tuổi", gan CO), "người hút thuốc" (trich "", gan KHONG); mau_thuan "" (mục thêm "thiếu vitamin D" không phải mâu thuẫn)."""

_SUFF_MULTIHOP = """Câu hỏi ở đây có hai bước: xác định một THỰC THỂ ẨN không được nêu tên trong câu hỏi (ghi kèm mỗi mục), rồi hỏi một thông tin về thực thể đó. Vì vậy:
- y_chinh chỉ gồm thông tin được hỏi VỀ thực thể ẩn; bỏ câu "Đó là <thực thể ẩn>" của đáp án mẫu.
- gan: CO nếu ngữ cảnh cho biết thông tin đó nói về thực thể ẩn.
- Thêm trường noi: chép nguyên văn câu trong ngữ cảnh nối đối tượng được nêu trong câu hỏi với thực thể ẩn, đủ để biết thực thể ẩn là gì. Để "" nếu không có. Câu nối và thông tin được hỏi thường nằm ở hai đoạn khác nhau; đó là bình thường.

Ví dụ minh họa (không thuộc dữ liệu cần chấm). Câu hỏi: Thuốc X điều trị viêm khớp dạng thấp và một bệnh được nêu ngay sau; bệnh này do tinh thể gì lắng đọng? | Thực thể ẩn: Gút | Đáp án mẫu: Đó là bệnh gút, do tinh thể urat lắng đọng ở khớp.
- "[1] Thuốc X được dùng trị viêm khớp dạng thấp, gút. [2] Gút xảy ra khi tinh thể urat tích tụ trong khớp." -> y_chinh: "tinh thể urat" (trich "Gút xảy ra khi tinh thể urat tích tụ trong khớp", gan CO); noi "Thuốc X được dùng trị viêm khớp dạng thấp, gút".
- "[1] Thuốc X là thuốc kháng viêm. [2] Gút xảy ra khi tinh thể urat tích tụ trong khớp." -> như trên nhưng noi ""."""

_SUFF_OUTPUT = """Trả về DUY NHẤT một mảng JSON, mỗi mục một phần tử, đúng thứ tự, id chỉ là con số, không thêm chữ nào khác:
[{"id": "1", "dang": "THUONG|DANH_SACH", "y_chinh": [{"y": "<ý chính>", "trich": "<chép từ ngữ cảnh hoặc rỗng>", "gan": "CO|KHONG"}, ...], %s"mau_thuan": "<chép từ ngữ cảnh hoặc rỗng>"}, ...]"""


def sufficiency_prompt(items: list[dict], multihop: bool) -> str:
    """Prompt chấm một lô ngữ cảnh. items như judge_prompt, nhưng `prediction` là văn bản ngữ cảnh LLM đã thấy.

    Chấm mù như judge_prompt: không lộ question_idx, cấu hình; một lô không có hai ngữ cảnh của cùng một câu hỏi.
    """
    questions = [it["question"].strip() for it in items]
    assert len(set(questions)) == len(questions), "một lô có hai ngữ cảnh của cùng một câu hỏi"
    blocks = []
    for i, it in enumerate(items, 1):
        lines = [f"### Mục {i}", f"Câu hỏi: {it['question'].strip()}"]
        if multihop:
            lines.append(f"Thực thể ẩn: {it['hidden_entity'].strip()}")
        lines += [f"Đáp án mẫu: {it['reference'].strip()}", f"Ngữ cảnh:\n<<<\n{it['prediction'].strip()}\n>>>"]
        blocks.append("\n".join(lines))
    noi = '"noi": "<câu nối, chép từ ngữ cảnh hoặc rỗng>", ' if multihop else ""
    head = "\n\n".join([_SUFF_RULES, _SUFF_EXAMPLES] + ([_SUFF_MULTIHOP] if multihop else []))
    return f"{head}\n\nCác mục cần chấm:\n\n" + "\n\n".join(blocks) + "\n\n" + _SUFF_OUTPUT % noi


# --- Prompt CLAIMS (Đ12/Đ14). Giữ nguyên phần biến đổi ở cuối prompt để vLLM dùng lại prefix caching.
CLAIM_MAX_TOKENS = 768  # Prompt 1
GLEAN_MAX_TOKENS = 512  # Prompt 2
COI_MAX_TOKENS = 256  # Prompt 4
LAYER_MAX_TOKENS = 384  # Prompt 5 (pipeline tự dùng 512 khi tóm tắt cụm lúc nén KMeans)
FLAT_MAX_TOKENS = LAYER_MAX_TOKENS  # A2: cùng giới hạn token ra với tóm tắt của Full, để chỉ khác cấu trúc tầng
TRIPLE_MAX_TOKENS = 96  # Prompt 6, 6A, 6B-1, 6B-2

_COI_NO_NEIGHBORS = "(Không có mệnh đề liên quan.)"
_GLEAN_NO_CLAIMS = "(Chưa có mệnh đề nào.)"

_CLAIM_PROMPT_T = """Hãy trích xuất TOÀN BỘ các mệnh đề thông tin (claim) từ đoạn văn y khoa - sức khỏe tiếng Việt dưới đây (bao gồm giải phẫu, sinh lý, công dụng, liều dùng, triệu chứng, biến chứng, chẩn đoán, điều trị, lưu ý) thành các câu khẳng định độc lập.

Mỗi mệnh đề (claim) BẮT BUỘC tuân thủ 4 nguyên tắc sau:
1. Nguyên tử nhưng trọn nghĩa: Phải tách riêng từng mục trong danh sách liệt kê (kể cả các mục nối nhau bằng dấu phẩy hoặc "và"/"hoặc" như nhiều triệu chứng, tác dụng phụ, bệnh lý, nhóm thuốc, tác dụng sinh lý) thành từng dòng CLAIM riêng biệt. Tuy nhiên, không cắt vụn làm mất động từ điều kiện hoặc ngữ cảnh cảnh báo (ví dụ: giữ nguyên "Cần theo dõi chặt chẽ khi dùng thuốc X nếu xuất hiện ý đồ tự sát", không cắt cụt thành "Có ý đồ tự sát khi dùng thuốc X"). Phải trích xuất đầy đủ từ đầu đến hết tiểu mục cuối cùng của đoạn văn, không dừng giữa chừng.
2. Neo thực thể chính ở MỌI dòng CLAIM: MỌI dòng CLAIM (không chỉ dòng đầu tiên) ĐỀU PHẢI nêu rõ tên thực thể chính lấy từ mục "Chủ thể chính" bên dưới một cách tự nhiên, đúng ngữ pháp tiếng Việt (không ghép máy móc cụm "của X" vào cuối câu không hợp nghĩa). Thay thế toàn bộ đại từ và cách gọi tắt mơ hồ ("thuốc này", "thuốc", "bệnh này", "tình trạng này", "vị thuốc này", "cây này", "cơ quan này", "mẫu", "nó", "chúng") bằng tên cụ thể. Ngay cả khi câu gốc không có đại từ (ví dụ "Liều ban đầu là 75 mg/ngày", "Triệu chứng quá liều gồm nhức đầu"), vẫn BẮT BUỘC chèn tên chủ thể chính vào câu. Không thay tên bộ phận con hoặc hoạt chất bằng tên chủ thể chung làm sai nghĩa y khoa (ví dụ: nếu đoạn nói về "tủy thượng thận" trong bài "Tuyến thượng thận", hãy viết "Tủy thượng thận (thuộc tuyến thượng thận)..." thay vì đổi thành "Tuyến thượng thận"). Giữ nguyên đầy đủ liều lượng, đối tượng, độ tuổi, mốc thời gian, vị trí giải phẫu và điều kiện đi kèm.
3. 100% tiếng Việt chuẩn và trung thực tuyệt đối: Viết hoàn toàn bằng tiếng Việt dưới dạng câu hoàn chỉnh (chỉ giữ tên thuốc, hoạt chất, tên khoa học, đơn vị/ký hiệu có sẵn trong đoạn gốc). Không chuyển sang tiếng Anh hay tiếng Trung. Không suy diễn, không đổi bản chất thông tin (ví dụ không gán biện pháp điều trị như "ghép tim" thành "biến chứng"), không thêm kiến thức ngoài đoạn văn. Không dùng cụm dẫn thừa như "Đoạn văn cho biết".
4. Chỉ bỏ qua phần điều hướng/rác bài viết: Không trích xuất từ câu hỏi tu từ dẫn bài, tên tác giả, lời miễn trừ chung chung ("thông tin chỉ mang tính tham khảo"), khối liên kết bài khác ("Xem thêm:", "Có thể bạn quan tâm:", "Đọc thêm:"), số chú thích thừa dính cuối câu, hay tiêu đề cụt ở cuối đoạn không có nội dung.

Ví dụ minh họa (bài "Acecyst® là thuốc gì?" — Chủ thể chính: Acecyst; bài "Dấu hiệu nhiễm nấm Candida miệng" — Chủ thể chính: Nấm miệng):

Claim XẤU (KHÔNG viết như sau):
CLAIM: Thuốc gây đau đầu, buồn ngủ. (Sai: thiếu tên "Acecyst" và gộp 2 tác dụng phụ vào 1 dòng)
CLAIM: Cần tham khảo ý kiến bác sĩ trước khi dùng cho phụ nữ mang thai. (Sai: câu không có đại từ nhưng vẫn thiếu tên "Acecyst")
CLAIM: Mẫu sẽ được gửi đến phòng thí nghiệm để xét nghiệm. (Sai: không rõ mẫu gì, của bệnh nào)
CLAIM: Bài viết Tiêm insulin ở người bệnh đái tháo đường cung cấp thông tin về tiêm insulin. (Sai: trích nhầm khối "Có thể bạn quan tâm:")

Claim TỐT (HÃY viết như sau):
CLAIM: Thuốc Acecyst có thể gây đau đầu.
CLAIM: Thuốc Acecyst có thể gây buồn ngủ.
CLAIM: Cần tham khảo ý kiến bác sĩ trước khi sử dụng thuốc Acecyst cho phụ nữ mang thai.
CLAIM: Thuốc Acecyst an toàn khi dùng cho phụ nữ cho con bú.
CLAIM: Mẫu cạo tổn thương ở miệng của bệnh nhân nghi ngờ nhiễm nấm Candida miệng (nấm miệng) được gửi đến phòng thí nghiệm để xét nghiệm nấm C. albicans.

Định dạng đầu ra:
- Mỗi mệnh đề viết trên một dòng riêng, bắt đầu chính xác bằng "CLAIM: ".
- Không đánh số, không gạch đầu dòng, không thêm lời mở đầu hay giải thích.

Thông tin bài viết:
- Tiêu đề bài viết: {heading}
- Chủ thể chính (BẮT BUỘC nêu rõ hoặc gắn liên hệ trong MỌI dòng CLAIM): {keyword}
- Tiêu đề mục: {section_title}

Đoạn văn:
{body}

Hãy trích xuất ĐẦY ĐỦ tất cả các ý từ đầu đến hết đoạn văn (không bỏ sót tiểu mục ở cuối), tách rời từng ý trong danh sách dấu phẩy nhưng giữ trọn ngữ cảnh, và đảm bảo MỌI dòng "CLAIM: " đều nêu rõ hoặc gắn liên hệ tự nhiên với "{keyword}":"""

_CLAIM_PROMPT_NOT = """Hãy trích xuất TOÀN BỘ các mệnh đề (claim) từ văn bản y khoa này thành các câu khẳng định độc lập bằng tiếng Việt. Với mỗi mệnh đề:
1. Làm cho mệnh đề mang tính nguyên tử - tách rời mọi phát hiện/chỉ số được gộp chung thành các mệnh đề riêng lẻ, ngay cả khi chúng được trình bày cùng nhau trong văn bản (ví dụ: nếu văn bản nêu "các chỉ số A, B và C đều cải thiện", hãy tạo ba mệnh đề riêng biệt).
2. Làm cho mệnh đề đứng độc lập bằng cách đưa TOÀN BỘ ngữ cảnh cần thiết vào bên trong mỗi mệnh đề:
- Loại nghiên cứu và khoảng thời gian
- Đặc điểm quần thể và cỡ mẫu
- Bối cảnh nghiên cứu
- Các điều kiện liên quan
- Ý nghĩa thống kê nếu được nêu
3. Cấu trúc mỗi mệnh đề thành một câu hoàn chỉnh sao cho:
- Tránh các cụm từ như "nghiên cứu phát hiện" hoặc "kết quả cho thấy"
- Bao gồm đầy đủ thuật ngữ chuyên môn kèm từ viết tắt
- Có thể hiểu được mà không cần bất kỳ ngữ cảnh nào khác
- Chứa đầy đủ mọi thông tin điều kiện đi kèm

Ví dụ chuyển đổi:
Các mệnh đề XẤU (thiếu ngữ cảnh, nguồn mơ hồ hoặc chưa đầy đủ):
CLAIM: Huyết áp và nhịp tim đã cải thiện.
CLAIM: Nghiên cứu phát hiện sự cải thiện các dấu hiệu sinh tồn.
CLAIM: 30% bệnh nhân cho thấy kết quả tích cực.
CLAIM: Thử nghiệm ngẫu nhiên này chứng minh hiệu quả điều trị.
CLAIM: Trong nghiên cứu này, chỉ số BMI giảm đáng kể.
CLAIM: Phân tích hiện tại cho thấy kết quả được cải thiện.

Các mệnh đề TỐT:
CLAIM: Thử nghiệm đối chứng ngẫu nhiên giai đoạn 2010-2015 tại Mayo Clinic trên 100 bệnh nhân tăng huyết áp từ 45-65 tuổi chứng minh huyết áp tâm thu giảm 15 mmHg (95% CI: 10-20 mmHg, p<0.001) sau 6 tuần điều trị.
CLAIM: Thử nghiệm đối chứng ngẫu nhiên giai đoạn 2010-2015 tại Mayo Clinic trên 100 bệnh nhân tăng huyết áp từ 45-65 tuổi cho thấy nhịp tim lúc nghỉ giảm 8 nhịp/phút (95% CI: 5-11 nhịp/phút, p<0.001) sau 6 tuần điều trị.
CLAIM: Nghiên cứu đoàn hệ tiến cứu giai đoạn 2018-2020 tại Cleveland Clinic trên 250 bệnh nhân đái tháo đường từ 30-50 tuổi chứng minh nồng độ hemoglobin A1C giảm 1,2% (95% CI: 0,8-1,6%, p<0.01) ở nhóm can thiệp áp dụng thay đổi lối sống tích cực.
CLAIM: Thử nghiệm mù đôi có đối chứng giả dược giai đoạn 2015-2017 tại Bệnh viện Johns Hopkins trên 180 bệnh nhân viêm khớp từ 50-75 tuổi cho thấy thời gian cứng khớp buổi sáng giảm 45 phút (95% CI: 30-60 phút, p<0.005) ở bệnh nhân sử dụng phác đồ thử nghiệm.
CLAIM: Phân tích hồi cứu giai đoạn 2012-2014 tại Trung tâm Y tế Stanford trên 300 bệnh nhân phòng khám béo phì từ 18-40 tuổi chứng minh chỉ số khối cơ thể giảm 2,5 kg/m² (95% CI: 1,8-3,2 kg/m², p<0.001) sau 12 tháng quản lý cân nặng có cấu trúc.

Định dạng mỗi mệnh đề bắt đầu bằng 'CLAIM:' trên một dòng mới. Đưa vào mọi phát hiện được đề cập trong văn bản, dù nhỏ.

Văn bản: {text}"""

_GLEAN_PROMPT_T = """Bạn được cung cấp một đoạn văn sức khỏe tiếng Việt và danh sách các mệnh đề (claim) đã được trích xuất ở lượt 1. Nhiệm vụ của bạn là đối chiếu kỹ từ đầu đến cuối đoạn văn để tìm CHỈ NHỮNG thông tin y khoa còn BỊ SÓT mà chưa xuất hiện trong danh sách mệnh đề hiện có.

Quy tắc BẮT BUỘC:
1. KHÔNG lặp lại, KHÔNG diễn đạt lại bằng từ khác và KHÔNG chỉnh sửa bất kỳ mệnh đề nào đã có trong danh sách hiện có.
2. Chỉ trích xuất các thông tin y khoa thực sự bị bỏ sót (đặc biệt kiểm tra kỹ các tiểu mục ở nửa sau đoạn văn như Cách dùng, Liều dùng, Điều trị, Chống chỉ định, Tác dụng phụ, Lưu ý và các mục liệt kê nhỏ).
3. Mọi mệnh đề mới phải tuân thủ đúng chuẩn:
   - Nguyên tử (tách riêng từng ý liệt kê, nhưng không cắt cụt làm mất điều kiện hay ngữ cảnh cảnh báo).
   - Độc lập ngữ cảnh và nêu rõ hoặc gắn liên hệ tự nhiên với thực thể chính lấy từ mục "Chủ thể chính" bên dưới (không dùng đại từ mơ hồ như "thuốc này", "bệnh này", "nó", "chúng"; không thay tên bộ phận con bằng tên cơ quan mẹ làm sai nghĩa y khoa).
   - 100% tiếng Việt chuẩn (chỉ giữ tên thuốc, hoạt chất, tên khoa học, đơn vị có trong đoạn gốc), tuyệt đối không suy diễn hay thêm kiến thức ngoài đoạn văn.
   - Bỏ qua câu dẫn bài, tên tác giả, lời miễn trừ trách nhiệm chung chung ("chỉ mang tính tham khảo", "hãy hỏi ý kiến bác sĩ"), khối "Xem thêm:" / "Có thể bạn quan tâm:" / "Đọc thêm:", số chú thích thừa.
4. Nếu toàn bộ thông tin y khoa thực tế trong đoạn văn ĐÃ được bao phủ đầy đủ trong danh sách hiện có, CHỈ trả về duy nhất đúng một dòng: NO_ADDITIONAL_CLAIMS (không thêm lời giải thích, không trộn lẫn với CLAIM:).

Định dạng đầu ra:
- Nếu có thông tin bị sót: liệt kê CHỈ các mệnh đề MỚI, mỗi mệnh đề một dòng bắt đầu chính xác bằng "CLAIM: " (không đánh số, không gạch đầu dòng, không mở đầu/giải thích).
- Nếu không còn thông tin y khoa nào bị sót: trả về chính xác "NO_ADDITIONAL_CLAIMS".

Thông tin bài viết:
- Tiêu đề bài viết: {heading}
- Chủ thể chính: {keyword}
- Tiêu đề mục: {section_title}

Các mệnh đề đã có:
{claims}

Đoạn văn gốc:
{body}

Liệt kê CHỈ các mệnh đề MỚI còn bị sót bắt đầu bằng "CLAIM: " (hoặc trả về duy nhất "NO_ADDITIONAL_CLAIMS"):"""

_GLEAN_PROMPT_NOT = """Bạn được cung cấp một đoạn văn sức khỏe tiếng Việt và danh sách các mệnh đề (claim) đã được trích xuất ở lượt 1. Nhiệm vụ của bạn là đối chiếu kỹ từ đầu đến cuối đoạn văn để tìm CHỈ NHỮNG thông tin y khoa còn BỊ SÓT mà chưa xuất hiện trong danh sách mệnh đề hiện có.

Quy tắc BẮT BUỘC:
1. KHÔNG lặp lại, KHÔNG diễn đạt lại bằng từ khác và KHÔNG chỉnh sửa bất kỳ mệnh đề nào đã có trong danh sách hiện có.
2. Chỉ trích xuất các thông tin y khoa thực sự bị bỏ sót từ đầu đến cuối đoạn văn, bao gồm các ý nhỏ hoặc mục liệt kê chưa được nêu.
3. Mọi mệnh đề mới phải tuân thủ đúng chuẩn:
   - Nguyên tử (tách riêng từng ý liệt kê, nhưng không cắt cụt làm mất điều kiện hay ngữ cảnh cảnh báo).
   - Độc lập ngữ cảnh và có thể hiểu được khi đứng một mình (đưa đầy đủ thông tin ngữ cảnh, điều kiện có trong đoạn văn).
   - 100% tiếng Việt chuẩn (chỉ giữ tên thuốc, hoạt chất, tên khoa học, đơn vị có trong đoạn gốc), tuyệt đối không suy diễn hay thêm kiến thức ngoài đoạn văn.
4. Nếu toàn bộ thông tin y khoa thực tế trong đoạn văn ĐÃ được bao phủ đầy đủ trong danh sách hiện có, CHỈ trả về duy nhất đúng một dòng: NO_ADDITIONAL_CLAIMS (không thêm lời giải thích, không trộn lẫn với CLAIM:).

Định dạng đầu ra:
- Nếu có thông tin bị sót: liệt kê CHỈ các mệnh đề MỚI, mỗi mệnh đề một dòng bắt đầu chính xác bằng "CLAIM: " (không đánh số, không gạch đầu dòng, không mở đầu/giải thích).
- Nếu không còn thông tin y khoa nào bị sót: trả về chính xác "NO_ADDITIONAL_CLAIMS".

Các mệnh đề đã có:
{claims}

Đoạn văn gốc:
{text}

Liệt kê CHỈ các mệnh đề MỚI còn bị sót bắt đầu bằng "CLAIM: " (hoặc trả về duy nhất "NO_ADDITIONAL_CLAIMS"):"""

_COI_PROMPT = """Hãy viết một đoạn phân tích ngắn gọn bằng tiếng Việt (2–4 câu) giải thích cách Mệnh đề chính liên quan và giúp trả lời Câu hỏi dưới đây, có kết hợp ngữ cảnh hỗ trợ từ các Mệnh đề liên quan trong cụm lân cận 1-hop.

Quy tắc BẮT BUỘC:
1. Đặt trọng tâm vào Mệnh đề chính; không để các mệnh đề liên quan lấn át hoặc làm lệch khỏi ý cốt lõi của Mệnh đề chính.
2. Chỉ sử dụng các Mệnh đề liên quan trực tiếp hỗ trợ làm rõ câu hỏi (nối nguyên nhân, cơ chế, liều lượng, chống chỉ định hoặc chẩn đoán liên quan); chủ động bỏ qua các mệnh đề nhiễu không liên quan đến câu hỏi.
3. Bảo toàn chính xác tên thuốc, bệnh, hoạt chất, triệu chứng và con số có trong dữ liệu; tuyệt đối không suy diễn hay thêm kiến thức y khoa ngoài các mệnh đề được cung cấp.
4. Viết 100% tiếng Việt mạch lạc, đi thẳng vào nội dung (không mở đầu bằng "Dưới đây là phân tích...").

Câu hỏi: {question}
Mệnh đề chính: {claim}
Các mệnh đề liên quan (lân cận 1-hop):
{unique_contexts}

Phân tích ngắn gọn:"""

_LAYER_PROMPT = """Bạn được giao nhiệm vụ làm giàu ngữ cảnh và tổng hợp các mệnh đề y khoa hiện tại bằng cách tích hợp thông tin từ các bản tóm tắt ngữ cảnh ở tầng dưới.

Mục tiêu của bản tóm tắt:
1. BẮT BUỘC bảo toàn trọn vẹn ý nghĩa và TOÀN BỘ chi tiết chính xác của các mệnh đề hiện tại — tuyệt đối không lược bỏ hay làm tròn tên thuốc, hoạt chất, bệnh lý, liều lượng, đơn vị, độ tuổi, mốc thời gian, đối tượng và chống chỉ định.
2. Tích hợp các thông tin hỗ trợ có liên quan từ các bản tóm tắt ngữ cảnh ở tầng dưới để mở rộng và củng cố mệnh đề hiện tại.
3. Làm rõ các mối liên kết nhân quả hoặc liên kết y khoa ngầm giữa nhiều nguồn (ví dụ: thuốc A chứa hoạt chất B gây tác dụng phụ C dẫn đến biến chứng D), nhưng CHỈ dựa trên dữ liệu đã cho, tuyệt đối không suy diễn hay thêm kiến thức ngoài văn bản.
4. Lọc bỏ thông tin trùng lặp hoặc hoàn toàn lạc đề từ phần ngữ cảnh; tuy nhiên, khi phân vân một chi tiết y khoa có quan trọng hay không thì ưu tiên giữ lại thay vì xóa mất.
5. Viết 100% bằng tiếng Việt rõ ràng, chính xác, súc tích thành một đoạn văn mạch lạc (không mở đầu bằng "Bản tóm tắt như sau:", không chuyển sang tiếng Anh).

Các bản tóm tắt ngữ cảnh từ tầng dưới (hỗ trợ hoặc dẫn đến các mệnh đề hiện tại):
{context_summaries}

Các mệnh đề hiện tại cần được làm giàu ngữ cảnh:
{claims}

Bản tóm tắt:"""

# A2 (tóm tắt phẳng): bài báo không có prompt này. Giữ nguyên quy tắc của Prompt 5, chỉ đổi đầu vào từ "tóm tắt tầng
# dưới" thành "các mệnh đề liên quan" (mọi claim khác trong thành phần liên thông), để A2 so với Full chỉ khác cấu trúc.
_FLAT_PROMPT = """Bạn được giao nhiệm vụ làm giàu ngữ cảnh và tổng hợp mệnh đề y khoa chính bằng cách tích hợp thông tin từ các mệnh đề liên quan đến nó.

Mục tiêu của bản tóm tắt:
1. BẮT BUỘC bảo toàn trọn vẹn ý nghĩa và TOÀN BỘ chi tiết chính xác của mệnh đề chính — tuyệt đối không lược bỏ hay làm tròn tên thuốc, hoạt chất, bệnh lý, liều lượng, đơn vị, độ tuổi, mốc thời gian, đối tượng và chống chỉ định.
2. Tích hợp các thông tin hỗ trợ có liên quan từ các mệnh đề liên quan để mở rộng và củng cố mệnh đề chính.
3. Làm rõ các mối liên kết nhân quả hoặc liên kết y khoa ngầm giữa nhiều nguồn (ví dụ: thuốc A chứa hoạt chất B gây tác dụng phụ C dẫn đến biến chứng D), nhưng CHỈ dựa trên dữ liệu đã cho, tuyệt đối không suy diễn hay thêm kiến thức ngoài văn bản.
4. Lọc bỏ thông tin trùng lặp hoặc hoàn toàn lạc đề trong các mệnh đề liên quan; tuy nhiên, khi phân vân một chi tiết y khoa có quan trọng hay không thì ưu tiên giữ lại thay vì xóa mất.
5. Viết 100% bằng tiếng Việt rõ ràng, chính xác, súc tích thành một đoạn văn mạch lạc (không mở đầu bằng "Bản tóm tắt như sau:", không chuyển sang tiếng Anh).

Các mệnh đề liên quan:
{related}

Mệnh đề chính cần được làm giàu ngữ cảnh:
{claim}

Bản tóm tắt:"""

# GĐ6(3) khối Q: bản có câu hỏi của hai prompt tóm tắt trên. Viết một lần, không chỉnh theo kết quả.
_LAST_RULE_END = "không chuyển sang tiếng Anh)."
_SUMMARY_HEAD = "\n\nBản tóm tắt:"
_QUESTION_RULE = ("\n6. Giữ nguyên văn mọi chi tiết giúp trả lời câu hỏi; không trả lời thay, không thêm kiến thức ngoài "
                  "dữ liệu.")
_QUESTION_LINE = "\n\nCâu hỏi cần trả lời: {question}"

_TRIPLE_PROMPT = """Hãy trích xuất đúng MỘT bộ ba quan hệ (RDF triple) quan trọng nhất dạng SUBJECT - PREDICATE - OBJECT từ mệnh đề y khoa tiếng Việt dưới đây để dựng đồ thị tri thức.

Quy tắc BẮT BUỘC:
1. Chỉ trích xuất ĐÚNG 1 bộ ba phản ánh mối quan hệ trung tâm của mệnh đề.
2. Giữ nguyên chính xác 3 nhãn tiếng Anh "SUBJECT:", "PREDICATE:", "OBJECT:" trên 3 dòng riêng biệt; nội dung phía sau viết bằng tiếng Việt, trích trực tiếp từ mệnh đề (không tự bịa thực thể ngoài mệnh đề, không để trống trường nào).
3. SUBJECT và OBJECT phải là cụm danh từ thực thể súc tích (tên thuốc/hoạt chất, bệnh lý, triệu chứng, cơ quan, phương pháp chẩn đoán/điều trị, nhóm đối tượng hoặc mức liều kèm đơn vị), không chép nguyên cả câu dài làm thực thể và không tách con số đứng trơ không có đơn vị.
4. PREDICATE là cụm động từ hoặc quan hệ ngắn gọn nối SUBJECT với OBJECT.
5. Không đánh số, không gạch đầu dòng, không thêm lời mở đầu hay giải thích.

Ví dụ minh họa:

Mệnh đề: Nhiễm nấm Candida ở hầu họng là tác dụng phụ thường gặp khi sử dụng thuốc Symbicort.
SUBJECT: thuốc Symbicort
PREDICATE: gây tác dụng phụ
OBJECT: nhiễm nấm Candida ở hầu họng

Mệnh đề: Nấm Candida albicans là nguyên nhân phổ biến gây bệnh viêm thực quản.
SUBJECT: nấm Candida albicans
PREDICATE: là nguyên nhân gây
OBJECT: bệnh viêm thực quản

Mệnh đề: Liều khởi đầu của thuốc Febuxostat là uống 40 mg một lần mỗi ngày.
SUBJECT: thuốc Febuxostat
PREDICATE: có liều khởi đầu
OBJECT: uống 40 mg một lần mỗi ngày

Mệnh đề: Không dùng thuốc Allopurinol trong điều trị cơn gút cấp.
SUBJECT: thuốc Allopurinol
PREDICATE: chống chỉ định trong điều trị
OBJECT: cơn gút cấp

Mệnh đề cần trích xuất:
{claim}"""

_TRIPLE_FIX_PROMPT = """Đầu ra trích xuất RDF triple trước đó bị thiếu trường hoặc sai định dạng. Hãy sửa lại và trả về CHÍNH XÁC 3 dòng theo mẫu sau (mỗi trường đều phải có nội dung tiếng Việt trích trực tiếp từ mệnh đề, không bỏ trống, không giải thích thêm):
SUBJECT: <thực thể chủ thể súc tích>
PREDICATE: <quan hệ ngắn gọn>
OBJECT: <thực thể đối tượng súc tích>

Mệnh đề gốc: {claim}
Đầu ra bị lỗi trước đó:
{faulty_output}"""

_ENTITY_PROMPT = """Hãy trích xuất đúng 2 thực thể y khoa quan trọng nhất từ mệnh đề sau, mỗi thực thể là một cụm danh từ ngắn gọn bằng tiếng Việt (không giải thích thêm):
ENTITY_1: <thực thể thứ nhất>
ENTITY_2: <thực thể thứ hai>

Mệnh đề: {claim}"""

_RELATION_PROMPT = """Dựa trên mệnh đề dưới đây, hãy nêu ngắn gọn mối quan hệ bằng tiếng Việt giữa "{entity_1}" và "{entity_2}" trên đúng 1 dòng bắt đầu bằng "PREDICATE: " (không giải thích thêm).

Mệnh đề: {claim}"""


def claim_prompt(chunk: dict, variant: str) -> str:
    """Prompt 1 (tách claim lượt 1). `variant` là `"T"` (neo tiêu đề) hoặc `"noT"` (không tiêu đề)."""
    body = chunk_body(chunk)
    if variant == "T":
        return _CLAIM_PROMPT_T.format(
            heading=chunk["heading"],
            keyword=chunk["keyword"],
            section_title=chunk["section_title"],
            body=body,
        )
    if variant == "noT":
        return _CLAIM_PROMPT_NOT.format(text=body)
    raise ValueError(f"variant phải là 'T' hoặc 'noT', nhận {variant!r}")


def glean_prompt(chunk: dict, claims: list[str], variant: str) -> str:
    """Prompt 2 (tách claim bổ sung lượt 2). `variant` là `"T"` hoặc `"noT"`."""
    body = chunk_body(chunk)
    cleaned = [c.strip() for c in claims if c.strip()]
    claims_block = "\n".join(f"CLAIM: {c}" for c in cleaned) if cleaned else _GLEAN_NO_CLAIMS
    if variant == "T":
        return _GLEAN_PROMPT_T.format(
            heading=chunk["heading"],
            keyword=chunk["keyword"],
            section_title=chunk["section_title"],
            claims=claims_block,
            body=body,
        )
    if variant == "noT":
        return _GLEAN_PROMPT_NOT.format(claims=claims_block, text=body)
    raise ValueError(f"variant phải là 'T' hoặc 'noT', nhận {variant!r}")


def coi_prompt(question: str, claim: str, neighbors: list[str]) -> str:
    """Prompt 4 (tóm tắt thử 1-hop để rerank Claim of Interest)."""
    cleaned = [n.strip() for n in neighbors if n.strip()]
    unique_contexts = "\n".join(f"- {n}" for n in cleaned) if cleaned else _COI_NO_NEIGHBORS
    return _COI_PROMPT.format(
        question=question.strip(),
        claim=claim.strip(),
        unique_contexts=unique_contexts,
    )


def _summary_prompt(template: str, question: str | None, **fields: str) -> str:
    """question=None: đúng prompt gốc. Có question (GĐ6(3) khối Q): thêm một quy tắc và dòng câu hỏi, còn lại giữ nguyên."""
    if question is not None:
        template = template.replace(_LAST_RULE_END, _LAST_RULE_END + _QUESTION_RULE)
        template = template.replace(_SUMMARY_HEAD, _QUESTION_LINE + _SUMMARY_HEAD)
        fields["question"] = question.strip()
    return template.format(**fields)


def layer_prompt(child_summaries: list[str], claim: str, question: str | None = None) -> str:
    """Prompt 5 (tóm tắt theo tầng từ ngoài vào trong và khi nén cụm KMeans)."""
    cleaned = [s.strip() for s in child_summaries if s.strip()]
    if not cleaned:
        raise ValueError("child_summaries không được rỗng")
    context_summaries = "\n".join(f"- {s}" for s in cleaned)
    return _summary_prompt(
        _LAYER_PROMPT, question,
        context_summaries=context_summaries,
        claims=claim.strip(),
    )


def flat_prompt(claim: str, related: list[str], question: str | None = None) -> str:
    """Prompt tóm tắt phẳng của A2: mệnh đề chính cùng mọi claim khác trong thành phần liên thông, tóm tắt một lần."""
    cleaned = [r.strip() for r in related if r.strip()]
    if not cleaned:
        raise ValueError("related không được rỗng")
    return _summary_prompt(_FLAT_PROMPT, question, related="\n".join(f"- {r}" for r in cleaned), claim=claim.strip())


def triple_prompt(claim: str) -> str:
    """Prompt 6 (tách RDF triple SUBJECT / PREDICATE / OBJECT)."""
    return _TRIPLE_PROMPT.format(claim=claim.strip())


def triple_fix_prompt(claim: str, faulty_output: str) -> str:
    """Fallback 6A (sửa lại định dạng RDF triple từ output lỗi)."""
    return _TRIPLE_FIX_PROMPT.format(
        claim=claim.strip(),
        faulty_output=faulty_output.strip(),
    )


def entity_prompt(claim: str) -> str:
    """Fallback 6B-1 (tách 2 thực thể y khoa chính từ mệnh đề)."""
    return _ENTITY_PROMPT.format(claim=claim.strip())


def relation_prompt(claim: str, entity_1: str, entity_2: str) -> str:
    """Fallback 6B-2 (tách quan hệ PREDICATE giữa 2 thực thể)."""
    return _RELATION_PROMPT.format(
        claim=claim.strip(),
        entity_1=entity_1.strip(),
        entity_2=entity_2.strip(),
    )
