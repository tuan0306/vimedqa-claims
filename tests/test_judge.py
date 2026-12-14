import pytest

from src.prompts import ENTITY_VALUES, JUDGE_LABELS, judge_prompt, multihop_label

ITEMS = [
    {"question": "Acarbose trị bệnh gì?", "reference": "Đái tháo đường tuýp 2.", "prediction": "Tiểu đường tuýp 2.",
     "question_idx": "drug_1", "config": "B2", "hidden_entity": "Đái tháo đường"},
    {"question": "Vitamin D giúp hấp thu chất gì?", "reference": "Canxi.", "prediction": "Canxi và phospho.",
     "question_idx": "drug_2", "config": "Full", "hidden_entity": "Canxi"},
]


def test_prompt_is_blind_and_numbers_items():
    p = judge_prompt(ITEMS, multihop=False)
    assert "### Mục 1" in p and "### Mục 2" in p and "### Mục 3" not in p
    assert "Câu trả lời: Canxi và phospho." in p
    for leak in ("drug_1", "B2", "Full", "Thực thể ẩn: Đái"):  # không lộ mã câu, cấu hình; câu đơn không có thực thể ẩn
        assert leak not in p
    assert '"nhan": "DUNG|MOT_PHAN|SAI"' in p and "thuc_the" not in p


def test_multihop_prompt_has_entity_and_two_fields():
    p = judge_prompt(ITEMS, multihop=True)
    assert "Thực thể ẩn: Đái tháo đường" in p
    assert '"thuc_the": "DUNG|SAI|KHONG_NEU", "noi_dung": "DUNG|MOT_PHAN|SAI"' in p and '"nhan"' not in p


def test_batch_rejects_two_answers_to_same_question():
    with pytest.raises(AssertionError):
        judge_prompt([ITEMS[0], {**ITEMS[0], "prediction": "khác"}], multihop=False)


def test_multihop_label_table():
    expected = {
        ("DUNG", "DUNG"): "DUNG", ("DUNG", "MOT_PHAN"): "MOT_PHAN", ("DUNG", "SAI"): "MOT_PHAN",
        ("KHONG_NEU", "DUNG"): "DUNG", ("KHONG_NEU", "MOT_PHAN"): "MOT_PHAN", ("KHONG_NEU", "SAI"): "SAI",
        ("SAI", "DUNG"): "SAI", ("SAI", "MOT_PHAN"): "SAI", ("SAI", "SAI"): "SAI",
    }
    assert set(expected) == {(e, c) for e in ENTITY_VALUES for c in JUDGE_LABELS}
    for (e, c), label in expected.items():
        assert multihop_label(e, c) == label
    with pytest.raises(AssertionError):
        multihop_label("ĐÚNG", "DUNG")
