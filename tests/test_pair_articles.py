from collections import Counter

import pytest

from scripts.pair_articles import (
    bridge_leaks,
    compile_keyword_pattern,
    count_syllables,
    find_candidate_pairs,
    format_summary_table,
    group_chunks_by_article,
    is_valid_keyword,
    keyword_matches,
    keywords_overlap_phrase,
    select_balanced_pairs,
    strip_promo_callouts,
)


def _chunk(
    doc_id: str,
    topic: str,
    heading: str,
    keyword: str,
    body: str,
    sec_idx: int = 0,
    section_title: str = "Nội dung",
) -> dict:
    return {
        "chunk_id": f"{doc_id}_s{sec_idx:02d}_c00",
        "doc_id": doc_id,
        "url": f"https://youmed.vn/tin-tuc/{doc_id}/",
        "topic": topic,
        "heading": heading,
        "keyword": keyword,
        "section_title": section_title,
        "text": f"{heading}\n{section_title}\n\n{body}",
    }


def test_keyword_matching_preserves_diacritics_and_word_boundaries():
    assert not is_valid_keyword("ho", min_syllables=2)
    assert not is_valid_keyword("ho ?", min_syllables=2)
    assert not is_valid_keyword("---", min_syllables=2)
    assert not is_valid_keyword("Atocib là thuốc gì? Công dụng và lưu ý", min_syllables=2)
    assert not is_valid_keyword("Tinh dầu hoa nhài: công dụng và lưu ý", min_syllables=2)
    assert count_syllables("áp-xe") == 2
    assert is_valid_keyword("tăng huyết áp", min_syllables=2)

    with pytest.raises(ValueError):
        compile_keyword_pattern("   ")
    with pytest.raises(ValueError):
        compile_keyword_pattern("---")

    pat = compile_keyword_pattern("đau đầu")
    assert keyword_matches("Bệnh nhân bị đau đầu kéo dài.", pat)
    assert keyword_matches("ĐAU ĐẦU là triệu chứng thường gặp.", pat)
    assert not keyword_matches("Bệnh nhân bị dau dau kéo dài.", pat)

    pat_gan = compile_keyword_pattern("viêm gan")
    assert not keyword_matches("Tình trạng viêm gang tay rất hiếm.", pat_gan)
    assert keyword_matches("Bệnh viêm gan B lây qua đường máu.", pat_gan)


def test_promo_callouts_are_ignored_during_matching():
    pat = compile_keyword_pattern("hội chứng thận hư")
    promo_only = (
        "Tuyến thượng thận gồm phần vỏ và phần tủy tiết hormone điều hòa huyết áp. "
        "Xem thêm: Hội chứng thận hư: phương pháp chẩn đoán và điều trị. "
        "Lớp cầu nằm ngay dưới nang xơ của tuyến."
    )
    assert not keyword_matches(promo_only, pat)

    arrow_promo = "Đoạn đầu về thảo dược. >> Xem thêm: Hội chứng thận hư ở trẻ em\nĐoạn sau về liều dùng."
    assert not keyword_matches(arrow_promo, pat)

    # Đảm bảo việc cắt dòng 'Xem thêm' không ghép nhầm từ hai phía thành cụm keyword giả
    pat_bridge = compile_keyword_pattern("viêm gan")
    split_across_promo = "Bệnh nhân bị viêm Xem thêm: Bài viết khác. gan không to."
    assert " | " in strip_promo_callouts(split_across_promo)
    assert not keyword_matches(split_across_promo, pat_bridge)

    chunks = [
        _chunk(
            "disease_neph",
            "disease",
            "Hội chứng thận hư",
            "hội chứng thận hư",
            "Hội chứng thận hư làm mất nhiều protein qua nước tiểu và gây phù toàn thân kéo dài "
            "cần được chẩn đoán sinh thiết thận sớm tại chuyên khoa thận tiết niệu.",
        ),
        _chunk(
            "body_adrenal",
            "body-part",
            "Tuyến thượng thận",
            "tuyến thượng thận",
            promo_only,
        ),
    ]
    articles = group_chunks_by_article(chunks)
    cands = find_candidate_pairs(articles, min_syllables=2)
    assert cands["disease-body-part"] == []


def test_excludes_overlapping_phrase_keywords_and_prefers_substantive_section():
    chunks = [
        _chunk(
            "disease_acl",
            "disease",
            "Đứt dây chằng đầu gối",
            "đứt dây chằng đầu gối",
            "Chấn thương đứt dây chằng đầu gối thường xảy ra khi chơi thể thao cường độ cao và làm khớp đầu gối mất vững.",
        ),
        _chunk(
            "body_knee",
            "body-part",
            "Cấu tạo đầu gối",
            "đầu gối",
            "Đầu gối là khớp lớn chịu lực của cơ thể, rất dễ tổn thương dây chằng và sụn chêm khi vận động mạnh.",
            sec_idx=0,
            section_title="Tóm tắt",
        ),
        _chunk(
            "body_knee",
            "body-part",
            "Cấu tạo đầu gối",
            "đầu gối",
            "Khớp đầu gối được cấu tạo bởi đầu dưới xương đùi, đầu trên xương chày và xương bánh chè phía trước.",
            sec_idx=1,
            section_title="Giải phẫu",
        ),
        _chunk(
            "body_knee",
            "body-part",
            "Cấu tạo đầu gối",
            "đầu gối",
            "Một số bệnh nội tiết như bệnh Basedow có thể gây phù niêm vùng cẳng chân ở người trưởng thành.",
            sec_idx=2,
            section_title="Bệnh lý liên quan",
        ),
        _chunk(
            "disease_basedow",
            "disease",
            "Bệnh Basedow",
            "bệnh Basedow",
            "Biểu hiện phù niêm trước xương chày trong bệnh Basedow thường khu trú ở vùng da dưới đầu gối đối xứng hai bên.",
            sec_idx=1,
            section_title="Triệu chứng",
        ),
    ]
    articles = group_chunks_by_article(chunks)
    assert keywords_overlap_phrase(articles["disease_acl"], articles["body_knee"])
    assert not keywords_overlap_phrase(articles["disease_basedow"], articles["body_knee"])

    cands = find_candidate_pairs(articles, min_syllables=2)
    db_pairs = cands["disease-body-part"]
    pair_ids = {(p["doc_id_a"], p["doc_id_b"]) for p in db_pairs}
    assert ("disease_acl", "body_knee") not in pair_ids
    assert ("disease_basedow", "body_knee") in pair_ids
    # Ưu tiên mục 'Giải phẫu' (s01) thay vì 'Tóm tắt' (s00)
    assert db_pairs[0]["chunk_id_b"] == "body_knee_s01_c00"


def test_find_candidate_pairs_excludes_duplicate_content():
    body_common = (
        "Bệnh tăng huyết áp là tình trạng áp lực máu lên thành động mạch tăng cao kéo dài "
        "và cần được theo dõi thường xuyên bởi bác sĩ tim mạch để tránh biến chứng nguy hiểm."
    )
    chunks = [
        _chunk("drug_1", "drug", "Thuốc Amlodipine", "thuốc Amlodipine", body_common),
        _chunk("disease_1", "disease", "Bệnh tăng huyết áp", "tăng huyết áp", body_common),
        _chunk(
            "disease_2",
            "disease",
            "Tăng huyết áp nguyên phát",
            "tăng huyết áp",
            "Trong điều trị tăng huyết áp nguyên phát, bác sĩ thường kê đơn thuốc Amlodipine "
            "giúp giãn mạch máu ngoại biên và hạ huyết áp ổn định cho người cao tuổi.",
        ),
        _chunk(
            "drug_1",
            "drug",
            "Thuốc Amlodipine",
            "thuốc Amlodipine",
            "Liều khởi đầu của thuốc Amlodipine cho người lớn thường là 5mg uống một lần mỗi ngày "
            "và có thể điều chỉnh lên tối đa 10mg tùy theo đáp ứng lâm sàng của bệnh nhân.",
            sec_idx=1,
        ),
    ]

    articles = group_chunks_by_article(chunks)
    cands = find_candidate_pairs(articles, min_syllables=2, jaccard_threshold=0.6)
    dd_pairs = cands["drug-disease"]

    pair_ids = {(p["doc_id_a"], p["doc_id_b"]) for p in dd_pairs}
    assert ("drug_1", "disease_2") in pair_ids
    assert ("drug_1", "disease_1") not in pair_ids
    for p in dd_pairs:
        pat = compile_keyword_pattern(p["bridge_entity"])
        assert keyword_matches(p["chunk_a"], pat)
        assert keyword_matches(p["chunk_b"], pat)


def test_select_balanced_pairs_respects_cap_and_balance():
    chunks = []
    for d in range(5):
        kw = f"bệnh tim mạch {d}"
        chunks.append(
            _chunk(
                f"disease_{d}",
                "disease",
                f"Bệnh tim mạch loại {d}",
                kw,
                f"Tổng quan về {kw}: gây ảnh hưởng lâu dài đến tuần hoàn và cần điều trị phối hợp "
                f"nhiều phương pháp lâm sàng khác nhau theo hướng dẫn chuyên khoa tim mạch.",
            )
        )
        chunks.append(
            _chunk(
                f"disease_{d}",
                "disease",
                f"Bệnh tim mạch loại {d}",
                kw,
                f"Biến chứng thường gặp nhất là xơ vữa động mạch vành {d} và động mạch vành {d + 5}.",
                sec_idx=1,
                section_title="Biến chứng",
            )
        )
    for i in range(10):
        d = i % 5
        kw_d = f"bệnh tim mạch {d}"
        chunks.append(
            _chunk(
                f"drug_{i}",
                "drug",
                f"Thuốc hạ áp số {i}",
                f"thuốc hạ áp {i}",
                f"Thuốc hạ áp {i} được chỉ định hỗ trợ kiểm soát {kw_d} ở người trưởng thành "
                f"với liều lượng cá thể hóa theo mức huyết áp đo được tại phòng khám.",
            )
        )
        chunks.append(
            _chunk(
                f"body_{i}",
                "body-part",
                f"Động mạch vành nhánh {i}",
                f"động mạch vành {i}",
                f"Cấu trúc động mạch vành {i} dễ bị xơ vữa khi bệnh nhân mắc {kw_d} lâu năm "
                f"nếu không kiểm soát tốt mỡ máu và chế độ sinh hoạt hằng ngày.",
            )
        )
        chunks.append(
            _chunk(
                f"med_{i}",
                "medicine",
                f"Thảo dược đan sâm loại {i}",
                f"thảo dược đan sâm {i}",
                f"Trong y học cổ truyền, thảo dược đan sâm {i} được dùng hỗ trợ người bị {kw_d} "
                f"nhằm hoạt huyết hóa ứ và cải thiện lưu thông tuần hoàn ngoại biên.",
            )
        )

    articles = group_chunks_by_article(chunks)
    cands = find_candidate_pairs(articles, min_syllables=2)
    selected = select_balanced_pairs(cands, target_total=15, max_per_article=3, seed=42)
    selected_again = select_balanced_pairs(cands, target_total=15, max_per_article=3, seed=42)

    assert selected == selected_again
    assert len(selected) <= 15
    assert len(selected) >= 9

    usage = Counter()
    for p in selected:
        usage[p["doc_id_a"]] += 1
        usage[p["doc_id_b"]] += 1
    assert max(usage.values()) <= 3

    by_link = Counter(p["link_type"] for p in selected)
    assert set(by_link.keys()) == {"drug-disease", "disease-body-part", "medicine-disease"}
    assert max(by_link.values()) - min(by_link.values()) <= 1

    table = format_summary_table(selected, cands)
    assert "drug-disease" in table
    assert "disease-body-part" in table
    assert "medicine-disease" in table

    empty_table = format_summary_table([], {})
    assert "**0.0%**" in empty_table


def _cand(link_type: str, a: str, b: str) -> dict:
    return {"link_type": link_type, "doc_id_a": a, "doc_id_b": b, "chunk_id_a": f"{a}_c", "chunk_id_b": f"{b}_c"}


def test_bridge_leak_detected_by_syllables_or_chunk_mention():
    bridge = {"keyword": "Thùy thái dương"}
    other = {"keyword": "Sa sút trí tuệ thùy trán - thái dương", "_kw_any_pattern": None}
    chunk = _chunk("body_tl", "body-part", "Thùy thái dương", "thùy thái dương", "Thùy thái dương nằm dưới rãnh bên.")
    assert bridge_leaks(bridge, other, chunk)

    other2 = {"keyword": "Suy giáp", "_kw_any_pattern": compile_keyword_pattern("Suy giáp")}
    bridge2 = {"keyword": "Nhiệt độ cơ thể"}
    leaky = _chunk("body_t", "body-part", "Nhiệt độ cơ thể", "nhiệt độ cơ thể", "Suy giáp làm giảm nhiệt độ cơ thể.")
    clean = _chunk("body_t", "body-part", "Nhiệt độ cơ thể", "nhiệt độ cơ thể", "Nhiệt độ cơ thể bình thường khoảng 37 độ C.")
    assert bridge_leaks(bridge2, other2, leaky)
    assert not bridge_leaks(bridge2, other2, clean)


def test_disease_body_part_requires_mention_back():
    chunks = [
        _chunk(
            "disease_men1",
            "disease",
            "Đa u tuyến nội tiết",
            "đa u tuyến nội tiết",
            "Khối u tụy có thể gây huyết khối tĩnh mạch sâu ở chi dưới, cần theo dõi định kỳ bằng siêu âm và xét nghiệm.",
        ),
        _chunk(
            "body_vein",
            "body-part",
            "Tĩnh mạch",
            "tĩnh mạch",
            "Tĩnh mạch đưa máu nghèo oxy từ các mô về tim, thành mỏng hơn động mạch và có van một chiều.",
        ),
    ]
    cands = find_candidate_pairs(group_chunks_by_article(chunks), min_syllables=2)
    assert cands["disease-body-part"] == []


def test_select_refills_short_link_type():
    cands = {
        "drug-disease": [_cand("drug-disease", f"drug_{i}", f"dis_{i}") for i in range(10)],
        "disease-body-part": [_cand("disease-body-part", "dis_x", "body_0")],
        "medicine-disease": [_cand("medicine-disease", f"med_{i}", f"dis_m{i}") for i in range(10)],
    }
    selected = select_balanced_pairs(cands, target_total=9, max_per_article=3, seed=1)
    assert len(selected) == 9
    by_link = Counter(p["link_type"] for p in selected)
    assert by_link["disease-body-part"] == 1
    assert by_link["drug-disease"] + by_link["medicine-disease"] == 8
