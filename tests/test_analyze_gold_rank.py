from scripts.analyze_gold_rank import rank_group


def test_rank_group_buckets():
    assert rank_group(1) == "hạng 1"
    assert rank_group(2) == rank_group(5) == "hạng 2–5"
    assert rank_group(None) == "không có"
