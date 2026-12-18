import pytest

from scripts.analyze_multihop import compare, holm, r_pick


def test_holm_matches_hand_computation_and_keeps_order():
    # Sắp tăng: 0,01×4 = 0,04; 0,02×3 = 0,06; 0,03×2 = 0,06 (giữ đơn điệu); 0,5×1 = 0,5
    assert holm([0.03, 0.01, 0.5, 0.02]) == pytest.approx([0.06, 0.04, 0.5, 0.06])
    assert holm([0.4, 0.9]) == [0.8, 0.9]  # cắt ở 1 không làm giảm p lớn hơn
    assert holm([0.6, 0.7]) == [1.0, 1.0]


def test_r_pick_uses_threshold_and_falls_back_to_b2():
    h = {"q0": "DUNG", "q1": "DUNG", "q2": "DUNG"}
    b2 = {"q0": "SAI", "q1": "SAI", "q2": "SAI"}
    sig = {"q0": 2.0, "q1": 1.332, "q2": None}  # đúng bằng ngưỡng thì chưa vượt; không có tóm tắt thì lấy B2
    assert r_pick(h, b2, sig, 1.332) == {"q0": "DUNG", "q1": "SAI", "q2": "SAI"}


def test_compare_counts_discordant_pairs_on_strict_correctness():
    a = {"q0": "DUNG", "q1": "MOT_PHAN", "q2": "SAI", "q3": "DUNG"}
    b = {"q0": "SAI", "q1": "DUNG", "q2": "DUNG", "q3": "DUNG"}  # MỘT PHẦN tính là không ĐÚNG
    r = compare(a, b, list(a))
    assert (r["only_a"], r["only_b"]) == (1, 2) and r["diff"] == pytest.approx(0.25)
