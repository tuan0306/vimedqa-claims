"""Unit test cho src/claims/graph.py (P10).

Dùng vector nhỏ dựng tay (2–3 chiều, đã chuẩn hóa L2), chạy hoàn toàn offline không nạp model.
"""

from __future__ import annotations

import json
import math
import unicodedata

import numpy as np

from src.claims.graph import (
    GRAPH_RECORD_FIELDS,
    build_graph,
    claim_neighbors,
    cluster_entities,
    graph_record,
    is_numeric_entity,
    merge_duplicate_claims,
    normalize_claim,
    plan_to_layers,
    select_claims_of_interest,
    summary_plan,
    top_claims,
)


def _vec_at_cosine_3d(cos_sim: float, axis: int) -> np.ndarray:
    """Trả về vector 3D đơn vị có cosine đúng bằng cos_sim so với [1, 0, 0], lệch theo trục y (1) hoặc z (2)."""
    sin_val = math.sqrt(max(0.0, 1.0 - cos_sim * cos_sim))
    vec = np.zeros(3, dtype=np.float64)
    vec[0] = cos_sim
    vec[axis] = sin_val
    return vec


# 1. normalize_claim
def test_normalize_claim_case_unicode_whitespace_and_dots() -> None:
    nfc = "  Thuốc   Vitamin C  giúp   tăng đề kháng.. "
    nfd = unicodedata.normalize("NFD", "thuốc vitamin c giúp tăng đề kháng.")
    assert normalize_claim(nfc) == "thuốc vitamin c giúp tăng đề kháng"
    assert normalize_claim(nfc) == normalize_claim(nfd)
    assert normalize_claim("...  Huyết áp cao  . ") == "huyết áp cao"
    assert normalize_claim("   ") == ""


# 2. merge_duplicate_claims
def test_merge_duplicate_claims_norm_cosine_transitive_and_distinct() -> None:
    # A (0) và B (1): cosine ~ 0.96 > 0.95
    # B (1) và C (2): cosine ~ 0.96 > 0.95
    # A (0) và C (2): cosine ~ 0.84 <= 0.95 -> chỉ cùng nhóm nhờ gộp bắc cầu AB, BC
    # D (3): trùng A sau chuẩn hóa (dù vector trực giao)
    # E (4): khác hẳn -> nhóm riêng
    theta = math.acos(0.96)
    v_a = np.array([1.0, 0.0, 0.0])
    v_b = np.array([math.cos(theta), math.sin(theta), 0.0])
    v_c = np.array([math.cos(2 * theta), math.sin(2 * theta), 0.0])
    v_d = np.array([0.0, 0.0, 1.0])
    v_e = np.array([0.0, 1.0, 0.0])

    assert float(v_a @ v_b) > 0.95
    assert float(v_b @ v_c) > 0.95
    assert float(v_a @ v_c) < 0.95

    texts = [
        "Paracetamol giảm đau.",
        "Thuốc paracetamol có tác dụng giảm đau",
        "Paracetamol dùng để giảm đau nhẹ",
        "  PARACETAMOL   giảm đau  ",
        "Ibuprofen chống viêm không steroid",
    ]
    emb = np.vstack([v_a, v_b, v_c, v_d, v_e])

    groups = merge_duplicate_claims(texts, emb, threshold=0.95)
    assert groups == [0, 0, 0, 0, 1]


def test_merge_duplicate_claims_empty_and_single() -> None:
    assert merge_duplicate_claims([], np.empty((0, 3))) == []
    assert merge_duplicate_claims(["Một claim duy nhất."], np.array([[1.0, 0.0, 0.0]])) == [0]


# 3. is_numeric_entity
def test_is_numeric_entity_cases() -> None:
    assert is_numeric_entity("75 mg") is False       # 2/4 = 50% (không quá 50%)
    assert is_numeric_entity("500") is True          # 3/3 = 100%
    assert is_numeric_entity("24-28") is True        # 4/5 = 80%
    assert is_numeric_entity("vitamin B12") is False # 2/10 = 20%
    assert is_numeric_entity("   ") is False


# 4. cluster_entities
def test_cluster_entities_cosine_numeric_and_ordering() -> None:
    v0 = np.array([1.0, 0.0, 0.0])
    v_close = _vec_at_cosine_3d(0.9, axis=1)  # cosine(v0, v_close) = 0.9 >= 0.8 -> cùng cụm
    v_far = _vec_at_cosine_3d(0.7, axis=2)    # cosine(v0, v_far) = 0.7, cosine(v_close, v_far) = 0.63 -> khác cụm

    names = [
        "vitamin C",     # 0 -> cụm 0
        "acid ascorbic", # 1 -> cosine 0.9 với vitamin C -> cụm 0
        "sắt",           # 2 -> cosine 0.7 với vitamin C -> cụm 1
        "500",           # 3 -> thực thể số -> cụm 2
        "24-28",         # 4 -> thực thể số KHÁC tên, dù cosine 1.0 với "500" -> cụm 3
        "500",           # 5 -> thực thể số GIỐNG HỆT "500" -> cụm 2
        "Vitamin C.",    # 6 -> giống hệt "vitamin C" sau chuẩn hóa -> cụm 0
    ]
    emb = np.vstack([v0, v_close, v_far, v0, v0, v0, v_far])

    clusters = cluster_entities(names, emb, threshold=0.8)
    assert clusters == [0, 0, 1, 2, 3, 2, 0]


def test_cluster_entities_numeric_check_uses_normalized_name() -> None:
    # "12a." có 2/4 chữ số (không phải số) nhưng "12a" có 2/3 (là số); cùng tên sau chuẩn hóa nên phải cùng cụm.
    emb = np.array([[1.0, 0.0], [1.0, 0.0]])
    assert cluster_entities(["12a", "12a."], emb) == [0, 0]


def test_cluster_entities_zero_or_one_non_numeric_skips_linkage() -> None:
    # 0 thực thể không phải số
    emb_num = np.array([[1.0, 0.0], [1.0, 0.0], [1.0, 0.0]])
    assert cluster_entities(["500", "24-28", "500"], emb_num) == [0, 1, 0]

    # 1 thực thể không phải số (lặp 2 lần khác hoa thường) + 1 thực thể số
    emb_one = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 0.0]])
    assert cluster_entities(["Paracetamol", "500", "paracetamol."], emb_one) == [0, 1, 0]

    # Rỗng
    assert cluster_entities([], np.empty((0, 2))) == []


# 5. build_graph + claim_neighbors
def test_build_graph_and_claim_neighbors_multiedge_and_self_loop() -> None:
    # 4 claim dựng tay:
    # c0: (0, 1) và c1: (0, 1) -> đa cạnh giữa hai nút 0 và 1
    # c2: (1, 1) -> vòng tự thân ở nút 1 (chung nút 1 với c0, c1)
    # c3: (2, 3) -> thành phần liên thông tách biệt
    claims = [
        {
            "claim_id": "c0",
            "text": "Vitamin C hỗ trợ miễn dịch.",
            "sources": ["ch1"],
            "subject": "Vitamin C",
            "predicate": "hỗ trợ",
            "object": "miễn dịch",
            "score": 0.9,
        },
        {
            "claim_id": "c1",
            "text": "vitamin C tăng cường miễn dịch.",
            "sources": ["ch2"],
            "subject": "vitamin C",
            "predicate": "tăng cường",
            "object": "miễn dịch",
            "score": 0.85,
        },
        {
            "claim_id": "c2",
            "text": "Miễn dịch tự bảo vệ cơ thể.",
            "sources": ["ch2"],
            "subject": "miễn dịch",
            "predicate": "liên quan đến",
            "object": "miễn dịch",
            "score": 0.7,
        },
        {
            "claim_id": "c3",
            "text": "Liều tối đa là 500.",
            "sources": ["ch3"],
            "subject": "liều tối đa",
            "predicate": "là",
            "object": "500",
            "score": 0.6,
        },
    ]
    entity_cluster = {
        "Vitamin C": 0,
        "vitamin C": 0,
        "miễn dịch": 1,
        "liều tối đa": 2,
        "500": 3,
    }

    graph = build_graph(claims, entity_cluster)
    assert len(graph["nodes"]) == 4
    assert len(graph["edges"]) == 4

    # Nút 0: "Vitamin C" và "vitamin C" hòa 1-1 -> chọn tên xuất hiện trước là "Vitamin C"
    node0 = graph["nodes"][0]
    assert node0 == {
        "node_id": 0,
        "name": "Vitamin C",
        "members": ["Vitamin C", "vitamin C"],
        "numeric": False,
    }
    # Nút 3: thực thể số "500"
    assert graph["nodes"][3]["numeric"] is True

    # Kiểm tra cạnh vòng tự thân được giữ lại
    assert {"claim_id": "c2", "u": 1, "v": 1} in graph["edges"]

    nbrs = claim_neighbors(graph)
    assert nbrs["c0"] == {"c1", "c2"}
    assert nbrs["c1"] == {"c0", "c2"}
    assert nbrs["c2"] == {"c0", "c1"}
    assert nbrs["c3"] == set()


def test_build_graph_representative_name_majority_wins() -> None:
    claims = [
        {"claim_id": "c0", "text": "t0", "sources": ["s0"], "subject": "Vit C", "predicate": "p", "object": "A", "score": 0.5},
        {"claim_id": "c1", "text": "t1", "sources": ["s0"], "subject": "vitamin C", "predicate": "p", "object": "A", "score": 0.5},
        {"claim_id": "c2", "text": "t2", "sources": ["s0"], "subject": "vitamin C", "predicate": "p", "object": "A", "score": 0.5},
    ]
    graph = build_graph(claims, {"Vit C": 0, "vitamin C": 0, "A": 1})
    assert graph["nodes"][0]["name"] == "vitamin C"
    assert graph["nodes"][0]["members"] == ["Vit C", "vitamin C"]


# 6. top_claims + select_claims_of_interest
def test_top_claims_ranking_and_tie_break() -> None:
    scores = {"c3": 0.8, "c1": 0.9, "c2": 0.8, "c0": 0.5}
    assert top_claims(scores, k=3) == ["c1", "c2", "c3"]
    assert top_claims(scores, k=10) == ["c1", "c2", "c3", "c0"]
    assert top_claims({}, k=5) == []


def test_select_claims_of_interest_nms() -> None:
    # c1 xếp 1, c2 xếp 2 là láng giềng của c1 -> loại c2
    # c3 xếp 3 là láng giềng của c2 nhưng KHÔNG là láng giềng của c1 -> giữ c3
    neighbors = {
        "c1": {"c2"},
        "c2": {"c1", "c3"},
        "c3": {"c2"},
    }
    assert select_claims_of_interest(["c1", "c2", "c3"], neighbors) == ["c1", "c3"]


# 7. summary_plan
def test_summary_plan_chain_disconnected_and_cycle() -> None:
    # Đường thẳng a - b - c kèm thành phần liên thông khác x - y
    neighbors_chain = {
        "a": {"b"},
        "b": {"a", "c"},
        "c": {"b"},
        "x": {"y"},
        "y": {"x"},
    }
    plan = summary_plan(neighbors_chain, "a")
    assert plan == [[("c", [])], [("b", ["c"])], [("a", ["b"])]]
    assert plan_to_layers(plan) == [["c"], ["b"], ["a"]]

    # Chu trình 4 đỉnh a - b - c - d - a không lặp vô hạn; c là con của cả b và d
    neighbors_cycle = {
        "a": {"b", "d"},
        "b": {"a", "c"},
        "c": {"b", "d"},
        "d": {"c", "a"},
    }
    cycle_plan = summary_plan(neighbors_cycle, "a")
    assert cycle_plan == [
        [("c", [])],
        [("b", ["c"]), ("d", ["c"])],
        [("a", ["b", "d"])],
    ]

    # Nút cô lập
    assert summary_plan({"solo": set()}, "solo") == [[("solo", [])]]


# 8. Bản ghi đồ thị JSONL mẫu (kiểm tra đủ trường cho P8 graph_stats.py)
def test_graph_record_jsonl_roundtrip_schema(tmp_path) -> None:
    claims = [
        {
            "claim_id": "c0",
            "text": "Vitamin C tan trong nước.",
            "sources": ["drug_121_s03_c00"],
            "subject": "vitamin C",
            "predicate": "tan trong",
            "object": "nước",
            "triple_source": "p6",
            "score": 0.93,
        }
    ]
    g = build_graph(claims, {"vitamin C": 0, "nước": 1})
    nbrs = claim_neighbors(g)
    plan = summary_plan(nbrs, "c0")

    rec = graph_record(
        question_idx="drug_121",
        config="Full",
        chunk_ids=["drug_121_s03_c00"],
        claims=claims,
        nodes=g["nodes"],
        edges=g["edges"],
        top_claims_ids=top_claims({"c0": 0.93}, k=10),
        coi_scores={"c0": 0.81},
        claims_of_interest=["c0"],
        layers={"c0": plan_to_layers(plan)},
        summaries={"c0": "Vitamin C tan trong nước."},
        compressed=False,
    )

    out_path = tmp_path / "Full_val.jsonl"
    out_path.write_text(json.dumps(rec, ensure_ascii=False) + "\n", encoding="utf-8")
    loaded = json.loads(out_path.read_text(encoding="utf-8").splitlines()[0])

    assert set(GRAPH_RECORD_FIELDS).issubset(loaded.keys())
    assert loaded["question_idx"] == "drug_121"
    assert loaded["layers"]["c0"][-1] == ["c0"]
    assert loaded["compressed"] is False
    assert set(loaded["nodes"][0].keys()) == {"node_id", "name", "members", "numeric"}
    assert set(loaded["edges"][0].keys()) == {"claim_id", "u", "v"}