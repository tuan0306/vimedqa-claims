"""Khối K (GĐ6): A1cut, TreeCut, LayerCut, B2cut và scripts/run_contexts.py."""

import sys

import pytest

from scripts import run_contexts
from src.contexts import build_contexts, cut_text, fit_claims, graph_state, layer_order, tree_claims
from src.data import read_jsonl, write_jsonl
from src.prompts import answer_prompt

# Hai gốc c2, c5; c10 ở tầng 1 của cả hai cây, c9 ngoài mọi cây và có điểm cao nhất
CLAIMS = [{"claim_id": f"c{i}", "text": f"claim số {i}.", "score": s}
          for i, s in ((1, 0.1), (2, 0.8), (3, 0.7), (4, 0.2), (5, 0.6), (9, 0.9), (10, 0.3))]
GRAPH = {"question_idx": "q1", "chunk_ids": ["k1"], "claims": CLAIMS, "claims_of_interest": ["c2", "c5"],
         "layers": {"c2": [["c1"], ["c10", "c3"], ["c2"]], "c5": [["c10", "c4"], ["c5"]]},  # thứ tự chuỗi như file thật
         "summaries": {"c2": "Tóm tắt hai " * 4, "c5": "Tóm tắt năm " * 2}}


def ids(context):
    return [int(p.split("số ")[1].rstrip(".")) for p in context.split("\n\n")]


def test_layer_order_alternates_roots_and_uses_numeric_claim_id():
    assert layer_order(graph_state(GRAPH)) == ["c2", "c5", "c3", "c4", "c10", "c1"]


def test_build_contexts_selects_and_stays_within_limit():
    state = graph_state(GRAPH, {"c2": "Phẳng " * 6, "c5": "Phẳng " * 6})
    out = build_contexts(state, "đoạn thô " * 30, use_a2=True)
    limit = min(len(out["A2"]), len(out["Full"]))
    assert all(len(out[c]) <= limit for c in ("A1cut", "TreeCut", "LayerCut", "B2cut"))
    assert ids(out["A1"]) == [9, 2, 3, 5, 10, 4, 1]
    n = len(ids(out["A1cut"]))
    assert 1 < n < 7 and ids(out["A1cut"]) == [9, 2, 3, 5, 10, 4, 1][:n]
    assert ids(out["TreeCut"])[0] == 2 and 9 not in ids(out["TreeCut"]) and "c9" not in tree_claims(state)
    assert ids(out["LayerCut"]) == [2, 5, 3, 4, 10, 1][:len(ids(out["LayerCut"]))]
    no_a2 = build_contexts(graph_state(GRAPH), "đoạn thô " * 30, use_a2=False)
    assert "A2" not in no_a2 and len(no_a2["B2cut"]) <= len(no_a2["Full"])


def test_question_without_claims_has_no_claim_context():
    out = build_contexts(graph_state(GRAPH | {"claims": [], "claims_of_interest": [], "layers": {}, "summaries": {}}),
                         "đoạn", use_a2=False)
    assert out["B2"] == "đoạn" and all(out[c] is None for c in out if c != "B2")


def test_cut_boundaries():
    assert cut_text("một hai ba", 7) == "một hai" and cut_text("một hai ba", 8) == "một hai"
    assert cut_text("một hai ba", 6) == "một" and cut_text("một hai", 7) == "một hai"
    assert cut_text("dàiquá hai", 3) == "dài"
    assert fit_claims(["x" * 50, "y"], 10) == ["x" * 50]  # luôn giữ claim đầu


def test_full_answer_prompt_only_drops_length_rule():
    a, b = answer_prompt("Hỏi?", "ngữ cảnh"), answer_prompt("Hỏi?", "ngữ cảnh", full=True)
    assert "1–3 câu" in a and "1–3 câu" not in b and "đủ từng ý" in b
    assert len(set(a.splitlines()) ^ set(b.splitlines())) == 2


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    q = {"topic": "drug", "question": "Hỏi?", "answer": "Đáp."}
    data, out = tmp_path / "data", tmp_path / "outputs"
    write_jsonl([q | {"question_idx": f"q{i}", "question": f"Hỏi {i}?"} for i in (1, 2, 3)], data / "test_400.jsonl")
    write_jsonl([{"chunk_id": "k1", "text": "Đoạn thô " * 40, "url": "u", "heading": "h"}], data / "chunks.jsonl")
    write_jsonl([{"question_idx": f"q{i}", "chunk_ids": ["k1"]} for i in (1, 2, 3)], data / "retrieved_test.jsonl")
    for c in ("Full", "A2"):
        write_jsonl([GRAPH | {"question_idx": f"q{i}"} for i in (1, 2, 3)], out / "graphs" / f"{c}_test.jsonl")

    class FakeLLM(run_contexts.LLM):
        def __init__(self, *a, **kw):
            super().__init__(*a, backend=lambda cs, m, t: [("Trả lời.", 1, 1)] * len(cs), **kw)

    monkeypatch.setattr(run_contexts, "LLM", FakeLLM)

    def run(*extra):
        monkeypatch.setattr(sys, "argv", ["run_contexts", "--split", "test", "--data-dir", str(data), "--in-dir", str(out),
                                          "--out-dir", str(out), "--cache", str(tmp_path / "c.sqlite"), *extra])
        run_contexts.main()
    return run, out


def test_run_contexts_names_shards_and_check(workspace, capsys):
    run, out = workspace
    run("--configs", "B2", "TreeCut", "Full", "--shard", "1/2")
    assert [r["question_idx"] for r in read_jsonl(out / "TreeCut_test_s1.jsonl")] == ["q2"]
    run("--configs", "B2", "TreeCut", "Full")
    rows = read_jsonl(out / "Full-gd6_test.jsonl")
    assert len(rows) == 3 and rows[0]["config"] == "Full-gd6" and rows[0]["prediction"] == "Trả lời."
    assert set(rows[0]) == {"question_idx", "topic", "question", "reference", "config", "chunk_ids", "context", "prediction"}
    write_jsonl([r | {"config": "Full"} for r in rows], out / "Full_test.jsonl")
    run("--check")
    assert "Full  trùng ngữ cảnh đã lưu 3/3" in capsys.readouterr().out
    write_jsonl([r | {"context": "khác"} for r in rows], out / "Full_test.jsonl")
    with pytest.raises(AssertionError):
        run("--check")


def test_tensor_parallel_reaches_engine(workspace, monkeypatch):
    run, _ = workspace
    seen, fake = [], run_contexts.LLM
    monkeypatch.setattr(run_contexts, "LLM", lambda *a, **kw: seen.append(kw) or fake(*a, **kw))
    run("--configs", "B2", "--tensor-parallel", "2")
    assert seen[0]["tensor_parallel_size"] == 2


def test_out_names():
    n = run_contexts.out_name
    assert [n(c, "multihop") for c in ("B2cut", "A1cut", "A2")] == ["B2gcut", "A1cutg", "A2g"]
    assert n("B2", "test") == "B2-gd6" and n("B2cut", "test") == "B2cut" and n("B2", "fresh", "-llama") == "B2-llama"
