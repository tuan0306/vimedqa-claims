from scripts.vi_du_dinh_tinh import depth_of

GRAPH = {"layers": {"r": [["c3"], ["c1", "c2"], ["r"]]}}  # ngoài vào trong, phần tử cuối là gốc


def test_depth_of_counts_from_root():
    assert depth_of(GRAPH, "r", "r") == 0
    assert depth_of(GRAPH, "r", "c2") == 1
    assert depth_of(GRAPH, "r", "c3") == 2
    assert depth_of(GRAPH, "r", "zz") is None
