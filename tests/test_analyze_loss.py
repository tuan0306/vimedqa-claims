import pytest

from scripts.analyze_loss import answer_tokens, coverage, depth_retention, stage_texts

GRAPH = {
    "chunk_ids": ["k1"],
    "claims": [{"claim_id": "c0", "text": "Thuốc A gây mất ngủ."}, {"claim_id": "c1", "text": "Thuốc A gây đỏ da."},
               {"claim_id": "c2", "text": "Thuốc A dùng đường tiêm."}],
    "top_claims": ["c1", "c2"],
    "claims_of_interest": ["c2"],
    "layers": {"c2": [["c0"], ["c1"], ["c2"]]},  # ngoài vào trong: c0 ở tầng 2, c1 tầng 1, gốc c2
    "summaries": {"c2": "Thuốc A dùng đường tiêm, gây đỏ da."},
}


def test_answer_tokens_and_coverage():
    t = answer_tokens("Thuốc A gây mất ngủ", "Thuốc A gây gì?")
    assert t == {"mất", "ngủ"}
    assert coverage(t, "Bị mất ngủ kéo dài") == 1.0 and coverage(t, "mất trí") == 0.5 and coverage(t, None) == 0.0
    assert coverage(set(), "bất kỳ") == 1.0


def test_stage_texts_follow_the_pipeline():
    st = stage_texts(GRAPH, {"k1": "đoạn gốc"})
    assert st["đoạn văn"] == "đoạn gốc" and "mất ngủ" in st["mọi claim (S1)"]
    assert "mất ngủ" not in st["top-10 claim"] and "mất ngủ" in st["cây quanh CoI (S7)"]
    assert st["claim gốc CoI"] == "Thuốc A dùng đường tiêm." and st["tóm tắt (S8)"] == GRAPH["summaries"]["c2"]


def test_depth_retention_counts_first_appearance_from_root():
    out = depth_retention(GRAPH, {"tiêm", "đỏ", "da", "mất", "ngủ"})
    assert out[0] == [1, 1]  # "tiêm" ở gốc, còn trong tóm tắt
    assert out[1] == [2, 2]  # "đỏ", "da" ở tầng 1, còn
    assert out[2] == [0, 2]  # "mất", "ngủ" ở tầng 2, mất
    assert sum(n for _, n in out.values()) == pytest.approx(5)
