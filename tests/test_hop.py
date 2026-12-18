import pytest

from src.hop import (candidate_chunks, choose_hop, keyword_index, link_docs, link_docs_by_nodes,
                     passages_as_claims, split_multihop)

CHUNKS = [
    {"chunk_id": "d1_c0", "doc_id": "d1", "keyword": "Hạ natri máu"},
    {"chunk_id": "d1_c1", "doc_id": "d1", "keyword": "Hạ natri máu"},
    {"chunk_id": "d2_c0", "doc_id": "d2", "keyword": "Atocib"},  # 1 âm tiết: bỏ khi min_syllables = 2
    {"chunk_id": "d3_c0", "doc_id": "d3", "keyword": "Suy tim"},
    {"chunk_id": "d4_c0", "doc_id": "d4", "keyword": "Đái tháo đường"},
]


def test_keyword_index_normalizes_and_drops_short_keywords():
    idx = keyword_index(CHUNKS)
    assert idx["hạ natri máu"] == {"d1"} and "atocib" not in idx
    assert "atocib" in keyword_index(CHUNKS, min_syllables=1)


def test_link_docs_ranks_by_claim_count_and_skips_question_and_retrieved_docs():
    idx = keyword_index(CHUNKS)
    claims = [
        {"text": "Atocib có thể gây hạ natri máu.", "score": 1.0},
        {"text": "Hạ natri máu nặng gây co giật.", "score": 3.0},
        {"text": "Hạ natri máu nặng gây co giật.", "score": 3.0},  # trùng văn bản: tính một lần
        {"text": "Thuốc thận trọng ở người suy tim.", "score": 5.0},
        {"text": "Người đái tháo đường cần theo dõi.", "score": 9.0},
    ]
    question = "Atocib gây rối loạn điện giải nào ở người đái tháo đường?"  # đái tháo đường có trong câu hỏi: bỏ
    ranked = link_docs(claims, question, exclude_docs={"d9"}, index=idx)
    assert [d["doc_id"] for d in ranked] == ["d1", "d3"]
    assert ranked[0]["n_claims"] == 2 and ranked[0]["bridge"] == "Hạ natri máu nặng gây co giật."
    assert [d["doc_id"] for d in link_docs(claims, question, {"d1"}, idx)] == ["d3"]  # bài đã có trong top-5


def test_link_docs_matches_whole_syllables_only():
    idx = keyword_index([{"chunk_id": "x", "doc_id": "dx", "keyword": "Suy tim"}])
    assert link_docs([{"text": "Bệnh suy timpani giả định.", "score": 0.0}], "?", set(), idx) == []


def test_passages_as_claims_feeds_link_docs_with_rerank_scores():
    claims = passages_as_claims(["k1", "k2"], [0.9, 0.2], {"k1": "Thuốc gây suy tim.", "k2": "Có thể hạ natri máu."})
    assert claims == [{"text": "Thuốc gây suy tim.", "score": 0.9}, {"text": "Có thể hạ natri máu.", "score": 0.2}]
    ranked = link_docs(claims, "?", set(), keyword_index(CHUNKS))
    assert [d["doc_id"] for d in ranked] == ["d3", "d1"]  # cùng 1 đoạn nhắc tới: đoạn điểm rerank cao hơn trước
    with pytest.raises(ValueError):
        passages_as_claims(["k1"], [0.9, 0.2], {"k1": "x"})


def test_link_docs_by_nodes_needs_exact_name_and_ranks_by_degree():
    idx = keyword_index(CHUNKS)
    graph = {
        "nodes": [{"node_id": 0, "name": "Atocib", "members": ["Atocib"]},
                  {"node_id": 1, "name": "natri máu thấp", "members": ["natri máu thấp", "Hạ  natri máu"]},  # gộp
                  {"node_id": 2, "name": "người suy tim nặng", "members": ["người suy tim nặng"]},  # không trùng khớp
                  {"node_id": 3, "name": "Suy tim", "members": ["suy tim"]},
                  {"node_id": 4, "name": "đái tháo đường", "members": ["đái tháo đường"]}],
        "edges": [{"u": 0, "v": 1}, {"u": 0, "v": 2}, {"u": 1, "v": 3}, {"u": 1, "v": 4}, {"u": 4, "v": 3}],
    }
    q = "Atocib gây gì ở người đái tháo đường?"  # đái tháo đường có trong câu hỏi: bỏ
    ranked = link_docs_by_nodes(graph, q, set(), idx)
    assert ranked == [{"doc_id": "d1", "degree": 3, "node": "natri máu thấp"},
                      {"doc_id": "d3", "degree": 2, "node": "Suy tim"}]
    assert [d["doc_id"] for d in link_docs_by_nodes(graph, q, {"d1"}, idx)] == ["d3"]


def test_candidate_chunks_and_choose_hop():
    docs = [{"doc_id": "d1", "bridge": "claim A"}, {"doc_id": "d3", "bridge": "claim B"}]
    cands = candidate_chunks("Q?", docs, {"d1": ["d1_c0", "d1_c1"], "d3": ["d3_c0"]}, max_docs=2)
    assert cands == [("d1_c0", 0, "Q?", "Q? claim A"), ("d1_c1", 0, "Q?", "Q? claim A"), ("d3_c0", 1, "Q?", "Q? claim B")]
    assert candidate_chunks("Q?", docs, {"d1": ["d1_c0"]}, max_docs=1) == [("d1_c0", 0, "Q?", "Q? claim A")]
    scored = [["d1_c0", 0, 0.1, 5.0], ["d1_c1", 0, 2.0, 0.0], ["d3_c0", 1, 1.0, 9.0]]
    assert choose_hop(scored, m=2, n=2) == ["d1_c1", "d3_c0"]
    assert choose_hop(scored, m=1, n=5) == ["d1_c1", "d1_c0"]  # chỉ bài hạng 0
    assert choose_hop(scored, m=2, n=1, query="q+claim") == ["d3_c0"]
    assert choose_hop([], m=3, n=2) == []


def test_split_multihop_keeps_seen_in_dev_and_is_deterministic():
    ids = [f"q{i}" for i in range(20)]
    seen = {"q0", "q5"}
    s = split_multihop(ids, seen, n_dev=6)
    assert seen <= set(s["dev"]) and len(s["dev"]) == 6 and len(s["eval"]) == 14
    assert not set(s["dev"]) & set(s["eval"]) and s == split_multihop(ids, seen, n_dev=6)


def test_run_hop_shards_cover_all_questions_once():
    qs = list(range(7))
    parts = [qs[i::2] for i in range(2)]
    assert sorted(parts[0] + parts[1]) == qs and not set(parts[0]) & set(parts[1])
