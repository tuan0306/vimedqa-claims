from scripts.analyze_depth import gate, locate

GRAPH = {
    "claims": [{"claim_id": c, "text": t} for c, t in
               [("a", "uống trước bữa ăn"), ("b", "thuốc trị đau"), ("c", "bảo quản nơi khô"), ("d", "gây ngứa da")]],
    "layers": {"b": [["c"], ["a", "x"], ["b"]], "a2": [["b"]]},
}


def test_locate_each_place():
    assert locate(GRAPH, {"đau"})[:3] == ("gốc", "b", 1)
    assert locate(GRAPH, {"bữa", "ăn"}) == ("tầng 1", "a", 2, 1.0)
    assert locate(GRAPH, {"khô"})[0] == "tầng 2+"
    assert locate(GRAPH, {"ngứa"})[0] == "ngoài cây"


def test_locate_tie_break():
    tokens = {"đau", "khô"}  # b (gốc) và c (tầng 2) cùng phủ một nửa
    assert locate(GRAPH, tokens)[1] == "b"
    assert locate(GRAPH, tokens, deepest=True)[1] == "c"


def test_gate_uses_summary_only_when_sufficient():
    raw, summ = {"a": True, "b": True, "c": False}, {"a": False, "b": False, "c": True}
    assert gate({"a": True, "b": False, "c": True}, raw, summ) == 2 / 3
