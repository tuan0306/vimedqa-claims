import pytest

from src.retrieval import BM25, dense_search, gold_chunk_ids, retrieval_metrics, rrf, tokenize


def test_tokenize_syllables_lowercase_no_punct():
    assert tokenize("Thuốc Clarityne: liều 10mg/ngày, ĐAU đầu?") == [
        "thuốc", "clarityne", "liều", "10mg", "ngày", "đau", "đầu"]


def test_rrf_matches_hand_computation():
    # a: 1/61 + 1/62; b: 1/62 + 1/61; c: 1/63; d: 1/63 -> hòa thì giữ thứ tự xuất hiện đầu tiên
    fused = rrf([["a", "b", "c"], ["b", "a", "d"]], k=60)
    assert [i for i, _ in fused] == ["a", "b", "c", "d"]
    assert fused[0][1] == pytest.approx(1 / 61 + 1 / 62)
    assert fused[2][1] == pytest.approx(1 / 63)


def test_rrf_top_limits_output():
    assert len(rrf([["a", "b", "c"]], top=2)) == 2


CHUNKS = [
    {"chunk_id": "x_s00_c00", "url": "u1", "text": "Mở đầu. Đoạn văn   gốc nằm trọn ở đây. Hết."},
    {"chunk_id": "x_s01_c00", "url": "u1", "text": "Phần đầu của context dài vắt qua hai đoạn"},
    {"chunk_id": "x_s01_c01", "url": "u1", "text": "vắt qua hai đoạn và phần cuối của context dài."},
    {"chunk_id": "y_s00_c00", "url": "u2", "text": "Đoạn văn gốc nằm trọn ở đây."},
]


def test_gold_full_containment_same_article_only():
    q = {"article_url": "u1", "context": "Đoạn văn gốc\nnằm trọn ở đây."}
    assert gold_chunk_ids(q, CHUNKS, window=10) == {"x_s00_c00"}


def test_gold_falls_back_to_start_or_end_window():
    q = {"article_url": "u1", "context": "Phần đầu của context dài vắt qua hai đoạn và phần cuối của context dài."}
    assert gold_chunk_ids(q, CHUNKS, window=12) == {"x_s01_c00", "x_s01_c01"}


def test_metrics_perfect_and_miss():
    url_of = {"a1": "u1", "a2": "u1", "b1": "u2"}
    qs = [{"question_idx": "q1", "article_url": "u1"}, {"question_idx": "q2", "article_url": "u2"}]
    runs = {"q1": ["a1", "b1"], "q2": ["a2", "a1"]}
    gold = {"q1": {"a1"}, "q2": {"b1"}}
    m = retrieval_metrics(qs, runs, url_of, gold, ks=(1, 2))
    assert m["R@1"] == 0.5 and m["R@2"] == 0.5  # q1 đúng bài ở hạng 1, q2 không có bài đúng
    assert m["MRR"] == 0.5
    assert m["Hit@1"] == 0.5


def test_metrics_counts_article_rank_not_chunk_rank():
    url_of = {"a1": "u1", "b1": "u2", "b2": "u2"}
    qs = [{"question_idx": "q", "article_url": "u1"}]
    m = retrieval_metrics(qs, {"q": ["b1", "b2", "a1"]}, url_of, {"q": {"a1"}}, ks=(2, 3))
    assert m["R@2"] == 0.0 and m["R@3"] == 1.0
    assert m["MRR"] == pytest.approx(1 / 3)


def test_bm25_finds_matching_chunk():
    docs = ["thuốc clarityne trị dị ứng", "gan và thận bài tiết bilirubin", "rau ngổ chứa tinh dầu"]
    index = BM25([tokenize(d) for d in docs])
    hits = index.search([tokenize("Bilirubin được bài tiết qua đâu?"), tokenize("từ không có trong kho")], k=2)
    assert hits[0][0][0] == 1
    assert hits[1] == []  # truy vấn toàn từ lạ thì không trả gì, không lỗi


def test_dense_search_orders_by_dot_product():
    import numpy as np
    c = np.array([[1, 0], [0, 1], [0.6, 0.8]], dtype=np.float32)
    q = np.array([[0, 1]], dtype=np.float32)
    assert [i for i, _ in dense_search(q, c, k=2)[0]] == [1, 2]


def test_ties_broken_by_chunk_index():
    import numpy as np
    c = np.array([[0, 1], [1, 0], [0, 1], [0, 1]], dtype=np.float32)
    assert [i for i, _ in dense_search(np.array([[0, 1]], dtype=np.float32), c, k=3)[0]] == [0, 2, 3]
    index = BM25([["x"], ["y"], ["x"], ["x"]])
    assert [i for i, _ in index.search([["x"]], k=3)[0]] == [0, 2, 3]
