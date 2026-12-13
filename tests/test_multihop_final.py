from scripts.check_multihop_retrieval import best_rank, named_side
from scripts.finalize_multihop import aliases

PAIR = {"keyword_a": "Mướp sát", "heading_a": "Mướp sát", "keyword_b": "Viêm phúc mạc",
        "heading_b": "Chảy máu cam (chảy máu mũi)"}


def test_named_side_uses_bridge_keyword():
    rec = {"question_id": "x", "bridge_entity": "Viêm phúc mạc", "named_entity": "Mướp sát"}
    assert named_side(rec, PAIR) == "a"


def test_aliases_include_parenthesised_name():
    al = aliases(PAIR, "b")
    assert {"viêm phúc mạc", "chảy máu cam", "chảy máu mũi"} <= al


def test_best_rank_missing_is_999():
    assert best_rank(["d1", "d2"], "d2") == 2
    assert best_rank(["d1"], "d9") == 999
