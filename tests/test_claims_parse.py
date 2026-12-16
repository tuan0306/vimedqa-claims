"""Kiểm thử Đ14: bộ dựng prompt CLAIMS (`src/prompts.py`) và bộ đọc đầu ra (`src/claims/parse.py`).

Toàn bộ dữ liệu mẫu và đầu ra thật dưới đây được trích từ `docs/prompts_draft.md`
(mục 1.3, 2.3, 3.3, 4.3, 5.3, 6.3, 7.3) — không gọi model.
"""

from __future__ import annotations

import pytest

from src.claims.parse import (
    chunk_body,
    parse_claims,
    parse_entities,
    parse_gleaning,
    parse_relation,
    parse_triple,
    rule_triple,
)
from src.data import _format_chunk_text
from src.prompts import (
    CLAIM_MAX_TOKENS,
    COI_MAX_TOKENS,
    GLEAN_MAX_TOKENS,
    LAYER_MAX_TOKENS,
    TRIPLE_MAX_TOKENS,
    claim_prompt,
    coi_prompt,
    entity_prompt,
    glean_prompt,
    layer_prompt,
    relation_prompt,
    triple_fix_prompt,
    triple_prompt,
)

# --- Dữ liệu đoạn thật từ docs/prompts_draft.md ---

BODY_ACECYST = (
    "Phụ nữ mang thai và cho con bú\n"
    "- Đánh giá tình trạng của thai phụ trước khi quyết định dùng thuốc.\n"
    "- Cân nhắc giữa lợi ích và nguy cơ trước khi dùng ở phụ nữ mang thai. "
    "Cần tham khảo ý kiến của bác sĩ trước khi sử dụng thuốc cho đối tượng này.\n"
    "- Thuốc an toàn khi dùng cho phụ nữ cho con bú.\n"
    "Đối tượng lái xe và vận hành máy móc\n"
    "Vì thuốc có gây tác động lên hệ thần kinh bao gồm đau đầu, buồn ngủ,… "
    "Do đó, cần thận trọng khi dùng ở những đối tượng lái xe và vận hành máy móc."
)

CHUNK_ACECYST = {
    "chunk_id": "drug_3_s06_c00",
    "topic": "drug",
    "heading": "Acecyst® là thuốc gì? Công dụng, cách dùng và lưu ý",
    "keyword": "Acecyst",
    "section_title": "Đối tượng đặc biệt khi sử dụng",
    "text": (
        "Acecyst® là thuốc gì? Công dụng, cách dùng và lưu ý\n"
        "Đối tượng đặc biệt khi sử dụng\n\n"
        + BODY_ACECYST
    ),
}

BODY_ACECLOFENAC = (
    "Triệu chứng\n"
    "Triệu chứng khi quá liều bao gồm các tình trạng:\n"
    "- Nhức đầu.\n"
    "- Buồn nôn, nôn.\n"
    "- Đau vùng thượng vị, kích ứng tiêu hóa, xuất huyết tiêu hóa, hiếm khi xảy ra tình trạng tiêu chảy.\n"
    "- Bị mất phương hướng, kích động, hôn mê, buồn ngủ, choáng váng, ù tai.\n"
    "- Hạ huyết áp.\n"
    "- Suy hô hấp, ngất.\n"
    "- Thỉnh thoảng co giật.\n"
    "Trong trường hợp ngộ độc nặng, có thể xảy ra tình trạng suy thận cấp và tổn thương gan.\n"
    "Điều trị\n"
    "- Tập trung điều trị triệu chứng.\n"
    "- Lưu ý, nên dùng than hoạt tính trong vòng 1 giờ sau khi uống quá liều.\n"
    "- Đối với người lớn, nên lựa chọn biện pháp rửa dạ dày trong vòng 1 giờ sau khi uống quá liều "
    "có khả năng gây nguy hiểm tính mạng."
)

CHUNK_ACECLOFENAC = {
    "chunk_id": "drug_2_s10_c00",
    "topic": "drug",
    "heading": "Aceclofenac STADA 100mg là thuốc gì? giá, công dụng, cách dùng hiệu quả",
    "keyword": "Aceclofenac",
    "section_title": "Xử trí khi quá liều Aceclofenac STADA",
    "text": (
        "Aceclofenac STADA 100mg là thuốc gì? giá, công dụng, cách dùng hiệu quả\n"
        "Xử trí khi quá liều Aceclofenac STADA\n\n"
        + BODY_ACECLOFENAC
    ),
}

BODY_FEBUXOSTAT = (
    "Liều dùng\n"
    "Febuxostat là thuốc được chỉ định theo đơn của bác sĩ. Liều lượng cần được điều chỉnh phù hợp "
    "với độ tuổi và triệu chứng bệnh của từng bệnh nhân. Tùy theo từng đối tượng sử dụng mà liều dùng "
    "của thuốc sẽ khác nhau.\n"
    "Liều khởi đầu: uống 40 mg một lần mỗi ngày.\n"
    "Liều duy trì: uống 40 mg hoặc 80 một lần mỗi ngày.\n"
    "Lưu ý rằng, liều trình bày dưới đây chỉ mang tính chất tham khảo. Do đó, không được tự ý dùng "
    "mà phải tuân thủ chính xác liều lượng mà bác sĩ hướng dẫn.\n"
    "Cách dùng\n"
    "Thuốc được sử dụng bằng đường uống. Thức ăn không ảnh hưởng đến sự hấp thu thuốc trong cơ thể, "
    "vì vậy, có thể uống trước hay sau ăn đều được."
)

CHUNK_FEBUXOSTAT = {
    "chunk_id": "drug_599_s04_c00",
    "topic": "drug",
    "heading": "Thuốc điều trị bệnh gout Febuxostat: liều dùng và lưu ý khi sử dụng",
    "keyword": "Febuxostat",
    "section_title": "Hướng dẫn dùng thuốc Febuxostat",
    "text": (
        "Thuốc điều trị bệnh gout Febuxostat: liều dùng và lưu ý khi sử dụng\n"
        "Hướng dẫn dùng thuốc Febuxostat\n\n"
        + BODY_FEBUXOSTAT
    ),
}

# --- Output thật từ docs/prompts_draft.md ---

REAL_CLAIMS_ACECYST = """CLAIM: Cần đánh giá tình trạng của phụ nữ mang thai trước khi quyết định dùng thuốc Acecyst.
CLAIM: Cần cân nhắc giữa lợi ích và nguy cơ trước khi dùng thuốc Acecyst cho phụ nữ mang thai.
CLAIM: Cần tham khảo ý kiến của bác sĩ trước khi sử dụng thuốc Acecyst cho phụ nữ mang thai.
CLAIM: Thuốc Acecyst an toàn khi dùng cho phụ nữ cho con bú.
CLAIM: Thuốc Acecyst có thể gây tác động lên hệ thần kinh là đau đầu.
CLAIM: Thuốc Acecyst có thể gây tác động lên hệ thần kinh là buồn ngủ.
CLAIM: Cần thận trọng khi dùng thuốc Acecyst cho người lái xe và vận hành máy móc vì thuốc có tác động lên hệ thần kinh."""

REAL_CLAIMS_ACEHASAN = """CLAIM: Thuốc Acehasan được sản xuất bởi Công ty TNHH Ha San (Dermapharm).
CLAIM: Thuốc Acehasan chứa hoạt chất Acetylcystein (N-Acetylcystein), là dẫn chất N-acetyl của acid amin tự nhiên L-cystein.
CLAIM: Thuốc Acehasan có tác dụng long đờm, làm thông đường hô hấp trong bệnh lý viêm phế quản cấp.
CLAIM: Thuốc Acehasan có tác dụng long đờm, làm thông đường hô hấp trong bệnh lý viêm phế quản mạn.
CLAIM: Thuốc Acehasan có tác dụng long đờm, làm thông đường hô hấp trong bệnh lý viêm khí quản.
CLAIM: Thuốc Acehasan có tác dụng long đờm, làm thông đường hô hấp trong bệnh lý viêm phổi.
CLAIM: Thuốc Acehasan được dùng làm thuốc giải độc trong trường hợp quá liều paracetamol.
CLAIM: Thuốc Acehasan được bào chế dưới dạng thuốc cốm đóng gói hàm lượng 100 mg hoặc 200 mg.
CLAIM: Một hộp thuốc Acehasan gồm 30 gói."""

REAL_GLEAN_BAD_SALBUTAMOL = """Dưới đây là các mệnh đề bổ sung:
CLAIM: Người mẫn cảm với các thành phần của thuốc Salbutamol không được sử dụng thuốc này.
CLAIM: Không dùng cho phụ nữ mang thai bị động thai trong 3 – 6 tháng đầu thai kỳ.
CLAIM: Không dùng thuốc Salbutamol cho người bệnh tăng huyết áp nặng hoặc cường giáp.
NO_ADDITIONAL_CLAIMS"""

CLAIM_SYMBICORT = "Nhiễm nấm Candida ở hầu họng là tác dụng phụ thường gặp khi sử dụng thuốc Symbicort."
CLAIM_FEBUXOSTAT = "Liều khởi đầu của thuốc Febuxostat là uống 40 mg một lần mỗi ngày."
CLAIM_ALLOPURINOL = "Không dùng thuốc Allopurinol trong điều trị cơn gút cấp."
CLAIM_SALBUTAMOL = (
    "Có thể giảm nguy cơ gây co thắt phế quản nghịch thường khi dùng thuốc Salbutamol "
    "bằng cách điều trị phối hợp với corticosteroid hít."
)


# 1. Mọi hàm dựng prompt chạy được, không còn { hay }, chứa đúng biến đã truyền
def test_all_prompt_builders_and_constants():
    assert CLAIM_MAX_TOKENS == 768
    assert GLEAN_MAX_TOKENS == 512
    assert COI_MAX_TOKENS == 256
    assert LAYER_MAX_TOKENS == 384
    assert TRIPLE_MAX_TOKENS == 96

    existing_claims = [
        "Thuốc Febuxostat được chỉ định theo đơn của bác sĩ và cần điều chỉnh liều phù hợp với độ tuổi và triệu chứng bệnh của từng bệnh nhân.",
        CLAIM_FEBUXOSTAT,
    ]
    question = (
        "Vì sao người bệnh hen suyễn dùng bình hít Symbicort cần súc miệng sau khi hít, "
        "và nếu nấm lan đến thực quản thì chẩn đoán bằng cách nào?"
    )
    coi_claim = (
        "Người bệnh cần súc miệng sau khi hít liều duy trì thuốc Symbicort "
        "để giảm thiểu nguy cơ nhiễm nấm ở hầu họng."
    )
    neighbors = [
        "Thuốc Symbicort chứa budesonide và formoterol fumarat, được dùng để điều trị bệnh hen suyễn và COPD.",
        CLAIM_SYMBICORT,
    ]
    child_summaries = [
        "Nấm Candida albicans thường xuất hiện ở miệng là nguyên nhân phổ biến gây bệnh viêm thực quản do nhiễm trùng.",
        "Khi nhiễm nấm Candida miệng có biến chứng lan đến thực quản, có thể xác định chẩn đoán bằng phương pháp nuôi cấy phết họng hoặc nội soi.",
    ]
    faulty_output = "Chủ ngữ: corticosteroid hít\nVị ngữ: giảm nguy cơ\nOBJECT:"

    p1_t = claim_prompt(CHUNK_ACECYST, "T")
    p1_not = claim_prompt(CHUNK_ACECYST, "noT")
    p2_t = glean_prompt(CHUNK_FEBUXOSTAT, existing_claims, "T")
    p2_not = glean_prompt(CHUNK_FEBUXOSTAT, existing_claims, "noT")
    p4 = coi_prompt(question, coi_claim, neighbors)
    p5 = layer_prompt(child_summaries, coi_claim)
    p6 = triple_prompt(CLAIM_SYMBICORT)
    p6a = triple_fix_prompt(CLAIM_SALBUTAMOL, faulty_output)
    p6b1 = entity_prompt(CLAIM_SYMBICORT)
    p6b2 = relation_prompt(CLAIM_SYMBICORT, "thuốc Symbicort", "nhiễm nấm Candida ở hầu họng")

    for rendered in (p1_t, p1_not, p2_t, p2_not, p4, p5, p6, p6a, p6b1, p6b2):
        assert "{" not in rendered and "}" not in rendered

    # Kiểm tra biến đã điền đúng
    assert CHUNK_ACECYST["heading"] in p1_t
    assert CHUNK_ACECYST["keyword"] in p1_t
    assert CHUNK_ACECYST["section_title"] in p1_t
    assert BODY_ACECYST in p1_t
    assert BODY_ACECYST in p1_not

    assert CHUNK_FEBUXOSTAT["heading"] in p2_t
    assert CHUNK_FEBUXOSTAT["keyword"] in p2_t
    assert CHUNK_FEBUXOSTAT["section_title"] in p2_t
    assert f"CLAIM: {CLAIM_FEBUXOSTAT}" in p2_t
    assert BODY_FEBUXOSTAT in p2_t
    assert f"CLAIM: {CLAIM_FEBUXOSTAT}" in p2_not
    assert BODY_FEBUXOSTAT in p2_not

    # Ca biên: đầu vào chứa dấu ngoặc nhọn thật không làm lỗi str.format
    braced_chunk = {
        "chunk_id": "brace_01",
        "heading": "Thuốc {X}",
        "keyword": "{X}",
        "section_title": "Mục {1}",
        "text": _format_chunk_text("Thuốc {X}", "Mục {1}", "Liều {40} mg/ngày."),
    }
    assert "Liều {40} mg/ngày." in claim_prompt(braced_chunk, "T")
    assert "Liều {40} mg/ngày." in claim_prompt(braced_chunk, "noT")
    assert "SUBJECT: {bad}" in triple_fix_prompt("Mệnh đề {1}", "SUBJECT: {bad}")
    assert '"{e1}"' in relation_prompt("Mệnh đề {1}", "{e1}", "{e2}")

    # glean_prompt với danh sách rỗng / chỉ khoảng trắng -> dòng đánh dấu rõ ràng
    p2_empty_t = glean_prompt(CHUNK_FEBUXOSTAT, [], "T")
    p2_blank_not = glean_prompt(CHUNK_FEBUXOSTAT, ["  ", ""], "noT")
    assert "\n(Chưa có mệnh đề nào.)\n" in p2_empty_t
    assert "\n(Chưa có mệnh đề nào.)\n" in p2_blank_not

    # layer_prompt không chấp nhận child_summaries rỗng hoặc chỉ khoảng trắng
    with pytest.raises(ValueError):
        layer_prompt([], coi_claim)
    with pytest.raises(ValueError):
        layer_prompt(["   "], coi_claim)

    assert question in p4
    assert coi_claim in p4
    assert f"- {CLAIM_SYMBICORT}" in p4

    assert f"- {child_summaries[0]}" in p5
    assert f"- {child_summaries[1]}" in p5
    assert coi_claim in p5

    assert CLAIM_SYMBICORT in p6
    assert CLAIM_SALBUTAMOL in p6a and faulty_output in p6a
    assert CLAIM_SYMBICORT in p6b1
    assert '"thuốc Symbicort"' in p6b2 and '"nhiễm nấm Candida ở hầu họng"' in p6b2
    assert CLAIM_SYMBICORT in p6b2

    with pytest.raises(ValueError):
        claim_prompt(CHUNK_ACECYST, "invalid")
    with pytest.raises(ValueError):
        glean_prompt(CHUNK_FEBUXOSTAT, existing_claims, "invalid")


# 2. Bản không-T không rò rỉ heading, keyword hay section_title
def test_not_variants_do_not_leak_heading_or_section_title():
    # Đoạn drug_3_s06_c00 không chứa "Acecyst" hay heading/section_title trong phần thân
    p1_not = claim_prompt(CHUNK_ACECYST, "noT")
    assert CHUNK_ACECYST["heading"] not in p1_not
    assert CHUNK_ACECYST["keyword"] not in p1_not
    assert CHUNK_ACECYST["section_title"] not in p1_not
    assert BODY_ACECYST in p1_not

    p2_not = glean_prompt(
        CHUNK_ACECYST,
        ["Thuốc an toàn khi dùng cho phụ nữ cho con bú."],
        "noT",
    )
    assert CHUNK_ACECYST["heading"] not in p2_not
    assert CHUNK_ACECYST["keyword"] not in p2_not
    assert CHUNK_ACECYST["section_title"] not in p2_not
    assert "Thông tin bài viết:" not in p2_not
    assert "Chủ thể chính" not in p2_not
    # Phương án 1 cho _GLEAN_PROMPT_NOT: không mang luật lọc/rà tiểu mục đặc thù youmed.vn của bản T
    assert "Xem thêm:" not in p2_not
    assert "Có thể bạn quan tâm:" not in p2_not
    assert "Cách dùng, Liều dùng" not in p2_not
    assert BODY_ACECYST in p2_not

    # Khi heading xuất hiện lại trong thân đoạn, bản không-T chỉ bỏ tiền tố đầu, giữ nguyên phần thân
    dup_heading = "TIÊU_ĐỀ_ĐẶC_TRƯNG_XYZ"
    dup_section = "MỤC_ĐẶC_TRƯNG_XYZ"
    dup_body = f"{dup_heading} được nhắc lại một lần trong thân đoạn."
    dup_chunk = {
        "chunk_id": "dup_h_01",
        "heading": dup_heading,
        "keyword": "TỪ_KHÓA_ĐẶC_TRƯNG_XYZ",
        "section_title": dup_section,
        "text": _format_chunk_text(dup_heading, dup_section, dup_body),
    }
    p1_dup = claim_prompt(dup_chunk, "noT")
    assert dup_section not in p1_dup
    assert dup_chunk["keyword"] not in p1_dup
    assert p1_dup.count(dup_heading) == 1
    assert p1_dup.endswith(dup_body)


# 3. Prefix caching: phần đầu tĩnh trước biến đầu tiên giống hệt nhau giữa 2 lời gọi khác nhau
def test_prefix_caching_identical_static_prefix():
    # Prompt 1 bản T
    p1_t_a = claim_prompt(CHUNK_ACECYST, "T")
    p1_t_b = claim_prompt(CHUNK_ACECLOFENAC, "T")
    cut = p1_t_a.index(CHUNK_ACECYST["heading"])
    assert cut > 1000
    assert p1_t_a[:cut] == p1_t_b[:cut]
    assert p1_t_b[cut:].startswith(CHUNK_ACECLOFENAC["heading"])

    # Prompt 1 bản không-T
    p1_not_a = claim_prompt(CHUNK_ACECYST, "noT")
    p1_not_b = claim_prompt(CHUNK_ACECLOFENAC, "noT")
    cut = p1_not_a.index(BODY_ACECYST)
    assert cut > 1000
    assert p1_not_a[:cut] == p1_not_b[:cut]
    assert p1_not_b[cut:] == BODY_ACECLOFENAC

    # Prompt 2 bản T & không-T
    p2_t_a = glean_prompt(CHUNK_ACECYST, ["Claim A."], "T")
    p2_t_b = glean_prompt(CHUNK_FEBUXOSTAT, ["Claim B."], "T")
    cut = p2_t_a.index(CHUNK_ACECYST["heading"])
    assert cut > 500
    assert p2_t_a[:cut] == p2_t_b[:cut]

    p2_not_a = glean_prompt(CHUNK_ACECYST, ["Claim A."], "noT")
    p2_not_b = glean_prompt(CHUNK_FEBUXOSTAT, ["Claim B."], "noT")
    cut = p2_not_a.index("CLAIM: Claim A.")
    assert cut > 500
    assert p2_not_a[:cut] == p2_not_b[:cut]

    # Prompt 6 (triple): dùng mệnh đề không nằm trong ví dụ minh họa của prompt
    claim_other = "Cây hoa Cứt lợn có tác dụng kém đối với viêm mũi xoang có mủ đặc."
    p6_a = triple_prompt(CLAIM_SALBUTAMOL)
    p6_b = triple_prompt(claim_other)
    cut = p6_a.index(CLAIM_SALBUTAMOL)
    assert cut > 1500
    assert p6_a[:cut] == p6_b[:cut]
    assert p6_b[cut:] == claim_other

    # Prompt 4 (COI), Prompt 5 (Layer), Fallback 6A & 6B-1
    p4_a = coi_prompt("Câu hỏi 1?", CLAIM_SYMBICORT, [])
    p4_b = coi_prompt("Câu hỏi 2?", CLAIM_FEBUXOSTAT, [CLAIM_ALLOPURINOL])
    cut = p4_a.index("Câu hỏi 1?")
    assert cut > 300 and p4_a[:cut] == p4_b[:cut]

    p5_a = layer_prompt(["Tóm tắt A."], CLAIM_SYMBICORT)
    p5_b = layer_prompt(["Tóm tắt B."], CLAIM_FEBUXOSTAT)
    cut = p5_a.index("- Tóm tắt A.")
    assert cut > 500 and p5_a[:cut] == p5_b[:cut]

    p6a_1 = triple_fix_prompt(CLAIM_SYMBICORT, "lỗi 1")
    p6a_2 = triple_fix_prompt(CLAIM_FEBUXOSTAT, "lỗi 2")
    cut = p6a_1.index(CLAIM_SYMBICORT)
    assert cut > 150 and p6a_1[:cut] == p6a_2[:cut]

    p6b1_1 = entity_prompt(CLAIM_SYMBICORT)
    p6b1_2 = entity_prompt(CLAIM_FEBUXOSTAT)
    cut = p6b1_1.index(CLAIM_SYMBICORT)
    assert cut > 100 and p6b1_1[:cut] == p6b1_2[:cut]

    p6b2_1 = relation_prompt(CLAIM_SYMBICORT, "thuốc Symbicort", "nhiễm nấm Candida ở hầu họng")
    p6b2_2 = relation_prompt(CLAIM_FEBUXOSTAT, "thuốc Febuxostat", "uống 40 mg một lần mỗi ngày")
    cut = p6b2_1.index("thuốc Symbicort")
    assert cut > 50 and p6b2_1[:cut] == p6b2_2[:cut]


# 4. chunk_body trả đúng phần thân (khớp src/data.py::_format_chunk_text); sai tiền tố raise AssertionError
def test_chunk_body_valid_and_invalid_prefix():
    assert chunk_body(CHUNK_ACECYST) == BODY_ACECYST
    assert chunk_body(CHUNK_ACECLOFENAC) == BODY_ACECLOFENAC

    # Khớp ngược với _format_chunk_text kể cả khi heading/section_title rỗng hoặc CRLF
    for heading, section_title in (
        ("Tiêu đề bài", ""),
        ("", "Tiêu đề mục"),
        ("", ""),
    ):
        ch = {
            "chunk_id": "fmt_edge",
            "heading": heading,
            "section_title": section_title,
            "text": _format_chunk_text(heading, section_title, "Nội dung đoạn."),
        }
        assert chunk_body(ch) == "Nội dung đoạn."

    crlf_chunk = {
        **CHUNK_ACECYST,
        "text": CHUNK_ACECYST["text"].replace("\n", "\r\n"),
    }
    assert chunk_body(crlf_chunk) == BODY_ACECYST

    bad_prefix_chunk = {**CHUNK_ACECYST, "text": BODY_ACECYST}
    with pytest.raises(AssertionError):
        chunk_body(bad_prefix_chunk)

    missing_blank_line_chunk = {
        **CHUNK_ACECYST,
        "text": f"{CHUNK_ACECYST['heading']}\n{CHUNK_ACECYST['section_title']}\n{BODY_ACECYST}",
    }
    with pytest.raises(AssertionError):
        chunk_body(missing_blank_line_chunk)


# 5. parse_claims: output thật và các dạng nhiễu định dạng, đánh số, markdown dị dạng, dòng trống, claim lặp
def test_parse_claims_real_outputs_and_noisy_formatting():
    parsed_acecyst = parse_claims(REAL_CLAIMS_ACECYST)
    assert len(parsed_acecyst) == 7
    assert parsed_acecyst[0] == (
        "Cần đánh giá tình trạng của phụ nữ mang thai trước khi quyết định dùng thuốc Acecyst."
    )
    assert parsed_acecyst[-1] == (
        "Cần thận trọng khi dùng thuốc Acecyst cho người lái xe và vận hành máy móc "
        "vì thuốc có tác động lên hệ thần kinh."
    )

    parsed_acehasan = parse_claims(REAL_CLAIMS_ACEHASAN)
    assert len(parsed_acehasan) == 9
    assert parsed_acehasan[0] == "Thuốc Acehasan được sản xuất bởi Công ty TNHH Ha San (Dermapharm)."
    assert parsed_acehasan[-1] == "Một hộp thuốc Acehasan gồm 30 gói."

    noisy = """Dưới đây là các mệnh đề trích xuất từ đoạn văn:

- CLAIM: Thuốc Acecyst có thể gây đau đầu.
* **CLAIM:** Thuốc Acecyst có thể gây buồn ngủ.
  **CLAIM**: Thuốc Acecyst an toàn khi dùng cho phụ nữ cho con bú.
• **CLAIM: Cần tham khảo ý kiến bác sĩ trước khi sử dụng thuốc Acecyst cho phụ nữ mang thai.**
claim: Thuốc Acecyst có thể gây đau đầu.
CLAIM:   
**CLAIM:**   
**CLAIM**: **
**CLAIM:** *
CLAIM: **Thuốc Acecyst** cần thận trọng ở người lái xe.
1. CLAIM: Thuốc Acecyst có thể tác động lên hệ thần kinh.
2) CLAIM: Không tự ý dùng thuốc Acecyst khi chưa đánh giá thai phụ.
- 3. **CLAIM:** Liều dùng: theo chỉ định bác sĩ.
**4. CLAIM:** Thuốc Acecyst dùng cho người lớn.
– CLAIM: Thuốc Acecyst có dạng gói cốm.
***CLAIM:*** Thuốc Acecyst giúp long đờm.
CLAIM:**Thuốc Acecyst** gây buồn ngủ nhẹ.
CLAIM: **Thuốc Acecyst**
CLAIM: *Thuốc Acecyst an toàn.*
**CLAIM: **Thuốc Acecyst** dùng được cho phụ nữ cho con bú.**
CLAIM： Thuốc Acecyst chứa acetylcystein.
"CLAIM: Thuốc Acecyst cần thận trọng khi vận hành máy móc."
Ghi chú: thông tin chỉ mang tính tham khảo."""

    assert parse_claims(noisy) == [
        "Thuốc Acecyst có thể gây đau đầu.",
        "Thuốc Acecyst có thể gây buồn ngủ.",
        "Thuốc Acecyst an toàn khi dùng cho phụ nữ cho con bú.",
        "Cần tham khảo ý kiến bác sĩ trước khi sử dụng thuốc Acecyst cho phụ nữ mang thai.",
        "Thuốc Acecyst cần thận trọng ở người lái xe.",  # bỏ in đậm giữa câu
        "Thuốc Acecyst có thể tác động lên hệ thần kinh.",
        "Không tự ý dùng thuốc Acecyst khi chưa đánh giá thai phụ.",
        "Liều dùng: theo chỉ định bác sĩ.",
        "Thuốc Acecyst dùng cho người lớn.",
        "Thuốc Acecyst có dạng gói cốm.",
        "Thuốc Acecyst giúp long đờm.",
        "Thuốc Acecyst gây buồn ngủ nhẹ.",
        "Thuốc Acecyst",
        "Thuốc Acecyst an toàn.",
        "Thuốc Acecyst dùng được cho phụ nữ cho con bú.",
        "Thuốc Acecyst chứa acetylcystein.",
        "Thuốc Acecyst cần thận trọng khi vận hành máy móc.",
    ]


# 6. parse_gleaning: chỉ NO_ADDITIONAL_CLAIMS -> []; lẫn CLAIM và NO_ADDITIONAL_CLAIMS -> lấy CLAIM
def test_parse_gleaning_stop_flag_and_mixed_output():
    assert parse_gleaning("NO_ADDITIONAL_CLAIMS") == []
    assert parse_gleaning("  NO_ADDITIONAL_CLAIMS  \n") == []
    assert parse_gleaning("**NO_ADDITIONAL_CLAIMS**") == []
    assert parse_gleaning("CLAIM: NO_ADDITIONAL_CLAIMS") == []
    assert parse_gleaning("CLAIM: **NO_ADDITIONAL_CLAIMS**") == []
    assert parse_gleaning("CLAIM: *NO_ADDITIONAL_CLAIMS*") == []
    assert parse_gleaning('CLAIM: "NO_ADDITIONAL_CLAIMS"') == []
    assert parse_gleaning("CLAIM: `NO_ADDITIONAL_CLAIMS`") == []
    assert parse_gleaning("CLAIM: NO_ADDITIONAL_CLAIMS (không có thêm mệnh đề nào).") == []

    # Ví dụ tốt 1 (Febuxostat, mục 4.3)
    good_gleaning = """CLAIM: Liều duy trì của thuốc Febuxostat là uống 40 mg hoặc 80 mg một lần mỗi ngày.
CLAIM: Thuốc Febuxostat được sử dụng bằng đường uống.
CLAIM: Thức ăn không ảnh hưởng đến sự hấp thu của thuốc Febuxostat nên có thể uống thuốc trước hay sau ăn đều được."""
    assert len(parse_gleaning(good_gleaning)) == 3

    # Ví dụ xấu 1 (Salbutamol, mục 4.3): có mở đầu thừa, 3 CLAIM và lẫn NO_ADDITIONAL_CLAIMS
    assert parse_gleaning(REAL_GLEAN_BAD_SALBUTAMOL) == [
        "Người mẫn cảm với các thành phần của thuốc Salbutamol không được sử dụng thuốc này.",
        "Không dùng cho phụ nữ mang thai bị động thai trong 3 – 6 tháng đầu thai kỳ.",
        "Không dùng thuốc Salbutamol cho người bệnh tăng huyết áp nặng hoặc cường giáp.",
    ]

    # Lặp claim kèm cờ dừng
    dup_mixed = (
        "CLAIM: Thuốc Febuxostat được sử dụng bằng đường uống.\n"
        "CLAIM: Thuốc Febuxostat được sử dụng bằng đường uống.\n"
        "CLAIM: NO_ADDITIONAL_CLAIMS."
    )
    assert parse_gleaning(dup_mixed) == ["Thuốc Febuxostat được sử dụng bằng đường uống."]


# 7. parse_triple: chuẩn, thiếu trường, trường rỗng, chữ thường/markdown, đánh số, đảo thứ tự, 2 triple
def test_parse_triple_standard_and_edge_cases():
    # Ví dụ tốt 1a & 2a (mục 7.3)
    out_symbicort = (
        "SUBJECT: thuốc Symbicort\n"
        "PREDICATE: gây tác dụng phụ\n"
        "OBJECT: nhiễm nấm Candida ở hầu họng"
    )
    assert parse_triple(out_symbicort) == (
        "thuốc Symbicort",
        "gây tác dụng phụ",
        "nhiễm nấm Candida ở hầu họng",
    )

    out_febuxostat = (
        "SUBJECT: thuốc Febuxostat\n"
        "PREDICATE: có liều khởi đầu\n"
        "OBJECT: uống 40 mg một lần mỗi ngày"
    )
    assert parse_triple(out_febuxostat) == (
        "thuốc Febuxostat",
        "có liều khởi đầu",
        "uống 40 mg một lần mỗi ngày",
    )

    # Chữ thường, markdown **, gạch đầu dòng và dòng giải thích thừa ở cuối
    noisy_triple = (
        "Kết quả:\n"
        "- subject: thuốc Allopurinol\n"
        "* **PREDICATE:** chống chỉ định trong điều trị\n"
        "**OBJECT**: cơn gút cấp\n"
        "Giải thích: bộ ba giữ nguyên nghĩa phủ định."
    )
    assert parse_triple(noisy_triple) == (
        "thuốc Allopurinol",
        "chống chỉ định trong điều trị",
        "cơn gút cấp",
    )

    # Đánh số, không cách sau ':', in đậm/in nghiêng, giá trị chứa ':', đảo thứ tự dòng
    assert parse_triple(
        "1. OBJECT: *nhiễm nấm Candida: vùng hầu họng*\n"
        "2. PREDICATE:gây tác dụng phụ\n"
        "3. SUBJECT:**thuốc Symbicort**"
    ) == (
        "thuốc Symbicort",
        "gây tác dụng phụ",
        "nhiễm nấm Candida: vùng hầu họng",
    )

    # Dấu hai chấm toàn chiều rộng
    assert parse_triple(
        "SUBJECT： thuốc Febuxostat\nPREDICATE： có liều khởi đầu\nOBJECT： uống 40 mg/ngày"
    ) == ("thuốc Febuxostat", "có liều khởi đầu", "uống 40 mg/ngày")

    # Thiếu OBJECT -> None
    assert parse_triple("SUBJECT: thuốc Symbicort\nPREDICATE: gây tác dụng phụ") is None

    # OBJECT rỗng hoặc chỉ chứa dấu sao markdown -> None
    assert (
        parse_triple("SUBJECT: thuốc Symbicort\nPREDICATE: gây tác dụng phụ\nOBJECT:   ")
        is None
    )
    assert (
        parse_triple("**SUBJECT**: **\nPREDICATE: gây tác dụng phụ\nOBJECT: đau đầu")
        is None
    )

    # Ví dụ xấu mục 7.3 (sai nhãn tiếng Việt & tách inline bằng |) -> None
    assert parse_triple("Chủ ngữ: corticosteroid hít\nVị ngữ: giảm nguy cơ\nOBJECT:") is None
    assert (
        parse_triple(
            "1. SUBJECT: Salbutamol | PREDICATE: điều trị | OBJECT: hen suyễn nặng\n"
            "2. SUBJECT: corticosteroid hít | PREDICATE: giảm nguy cơ | OBJECT: co thắt phế quản"
        )
        is None
    )

    # 2 triple liên tiếp -> lấy triple đầu tiên
    two_triples = (
        "SUBJECT: thuốc Symbicort\n"
        "PREDICATE: gây tác dụng phụ\n"
        "OBJECT: nhiễm nấm Candida ở hầu họng\n"
        "SUBJECT: nấm Candida albicans\n"
        "PREDICATE: là nguyên nhân gây\n"
        "OBJECT: bệnh viêm thực quản"
    )
    assert parse_triple(two_triples) == (
        "thuốc Symbicort",
        "gây tác dụng phụ",
        "nhiễm nấm Candida ở hầu họng",
    )

    # Triple đầu có OBJECT rỗng -> không nhảy sang triple thứ 2
    broken_empty_first = (
        "SUBJECT: thuốc A\n"
        "PREDICATE: điều trị\n"
        "OBJECT:\n"
        "SUBJECT: thuốc B\n"
        "PREDICATE: gây\n"
        "OBJECT: đau đầu"
    )
    assert parse_triple(broken_empty_first) is None

    # Triple đầu thiếu hẳn dòng OBJECT -> không ghép chéo OBJECT của triple thứ 2
    broken_missing_first = (
        "SUBJECT: thuốc A\n"
        "PREDICATE: gây\n"
        "SUBJECT: thuốc B\n"
        "PREDICATE: chữa\n"
        "OBJECT: sốt"
    )
    assert parse_triple(broken_missing_first) is None


def test_parse_fields_strip_quotes_trailing_punct_and_inline_bold():
    # Cùng một thực thể phải ra cùng một chuỗi, để không thành nhiều nút trước khi gộp thực thể
    assert parse_triple('SUBJECT: "thuốc A"\nPREDICATE: gây\nOBJECT: \u201cho khan\u201d.') == ("thuốc A", "gây", "ho khan")
    assert parse_triple("SUBJECT: thuốc A\nPREDICATE: gây;\nOBJECT: nấm C. albicans.") == ("thuốc A", "gây", "nấm C. albicans")
    assert parse_triple("SUBJECT: thuốc A\nPREDICATE: gây\nOBJECT: .") is None
    assert parse_entities('ENTITY_1: "thuốc A"\nENTITY_2: bệnh B.') == ("thuốc A", "bệnh B")
    assert parse_relation("PREDICATE: gây ra.") == "gây ra"
    assert parse_claims("CLAIM: **Thuốc A** gây ho và **sốt**.\nCLAIM: Thuốc A gây ho và sốt.") == ["Thuốc A gây ho và sốt."]


# 8. parse_entities, parse_relation, rule_triple: mỗi hàm ít nhất một ca đúng và một ca lỗi
def test_parse_entities_relation_and_rule_triple():
    # parse_entities: đúng (2 thực thể, >2 thực thể lấy 2 đầu, ngược thứ tự, đánh số, markdown)
    assert parse_entities(
        "ENTITY_1: thuốc Symbicort\nENTITY_2: nhiễm nấm Candida ở hầu họng"
    ) == ("thuốc Symbicort", "nhiễm nấm Candida ở hầu họng")
    assert parse_entities(
        "ENTITY_1: thuốc Salbutamol\nENTITY_2: corticosteroid hít\nENTITY_3: co thắt phế quản nghịch thường"
    ) == ("thuốc Salbutamol", "corticosteroid hít")
    assert parse_entities(
        "- **entity_1:** thuốc Febuxostat\n* **ENTITY 2**: uống 40 mg một lần mỗi ngày"
    ) == ("thuốc Febuxostat", "uống 40 mg một lần mỗi ngày")
    assert parse_entities(
        "1. ENTITY_2:**nhiễm nấm Candida**\n2. ENTITY_1:**thuốc Symbicort**"
    ) == ("thuốc Symbicort", "nhiễm nấm Candida")

    # parse_entities: lỗi (thiếu ENTITY_2, rỗng, chỉ dấu sao, trùng nhãn ENTITY_1)
    assert parse_entities("ENTITY_1: thuốc Symbicort") is None
    assert parse_entities("ENTITY_1: thuốc Symbicort\nENTITY_2:   ") is None
    assert parse_entities("ENTITY_1:\nENTITY_2: thuốc B\nENTITY_3: bệnh C") is None
    assert parse_entities("**ENTITY_1**: **\nENTITY_2: bệnh B") is None
    assert parse_entities("ENTITY_1: thuốc A\nENTITY_1: bệnh B") is None

    # parse_relation: đúng & lỗi
    assert parse_relation("PREDICATE: gây tác dụng phụ") == "gây tác dụng phụ"
    assert parse_relation("- **predicate:** chống chỉ định trong điều trị") == (
        "chống chỉ định trong điều trị"
    )
    assert parse_relation("Quan hệ giữa hai thực thể:\nPREDICATE: gây tác dụng phụ") == (
        "gây tác dụng phụ"
    )
    assert parse_relation("PREDICATE: gây tác dụng phụ\nPREDICATE: liên quan đến") == (
        "gây tác dụng phụ"
    )
    assert parse_relation("PREDICATE:\nPREDICATE: gây tác dụng phụ") == "gây tác dụng phụ"
    assert parse_relation('"PREDICATE: gây tác dụng phụ"') == "gây tác dụng phụ"
    assert parse_relation("`PREDICATE: gây tác dụng phụ`") == "gây tác dụng phụ"
    assert parse_relation("1. PREDICATE:**gây tác dụng phụ**") == "gây tác dụng phụ"
    assert parse_relation("PREDICATE:   ") is None
    assert parse_relation("**PREDICATE**: **") is None
    assert parse_relation("Mối quan hệ là gây tác dụng phụ") is None

    # rule_triple: đúng & lỗi
    assert rule_triple("Acecyst") == ("Acecyst", "liên quan đến", "Acecyst")
    assert rule_triple("  Hội chứng thiểu sản tim trái  ") == (
        "Hội chứng thiểu sản tim trái",
        "liên quan đến",
        "Hội chứng thiểu sản tim trái",
    )
    with pytest.raises(ValueError):
        rule_triple("")
    with pytest.raises(ValueError):
        rule_triple("   ")


# 9. coi_prompt với neighbors=[] hoặc chỉ khoảng trắng chứa đúng dòng "(Không có mệnh đề liên quan.)"
def test_coi_prompt_empty_neighbors_placeholder():
    prompt_empty = coi_prompt(
        "Thuốc Acecyst có dùng được cho phụ nữ cho con bú không?",
        "Thuốc Acecyst an toàn khi dùng cho phụ nữ cho con bú.",
        [],
    )
    assert "\n(Không có mệnh đề liên quan.)\n" in prompt_empty
    assert "{" not in prompt_empty and "}" not in prompt_empty

    prompt_blank = coi_prompt(
        "Thuốc Acecyst có dùng được cho phụ nữ cho con bú không?",
        "Thuốc Acecyst an toàn khi dùng cho phụ nữ cho con bú.",
        ["", "   "],
    )
    assert "\n(Không có mệnh đề liên quan.)\n" in prompt_blank

    prompt_with_neighbors = coi_prompt(
        "Thuốc Acecyst có dùng được cho phụ nữ cho con bú không?",
        "Thuốc Acecyst an toàn khi dùng cho phụ nữ cho con bú.",
        ["Thuốc Acecyst có thể gây đau đầu."],
    )
    assert "(Không có mệnh đề liên quan.)" not in prompt_with_neighbors
    assert "\n- Thuốc Acecyst có thể gây đau đầu.\n" in prompt_with_neighbors
