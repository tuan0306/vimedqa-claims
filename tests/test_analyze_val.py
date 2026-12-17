from scripts.analyze_val import r_rule


def test_r_rule_picks_threshold_and_prefers_b2_on_ties():
    ids = ["q0", "q1", "q2"]
    claims = {"q0": "DUNG", "q1": "SAI", "q2": "DUNG"}
    b2 = {"q0": "MOT_PHAN", "q1": "DUNG", "q2": "DUNG"}  # MỘT PHẦN tính 0 (độ đo chính)
    sig = {"q0": 2.0, "q1": 0.5, "q2": None}  # q2 không có tóm tắt: luôn lấy B2
    t, s, n = r_rule(claims, b2, sig, ids)
    assert (t, s, n) == (0.5, 1.0, 1)  # t = 0,5: q0 lấy CLAIMS, q1 lấy B2
    # Hai lựa chọn hòa điểm thì giữ t lớn hơn (ít chọn CLAIMS hơn)
    t, s, n = r_rule({"q0": "DUNG"}, {"q0": "DUNG"}, {"q0": 1.0}, ["q0"])
    assert t == float("inf") and n == 0
