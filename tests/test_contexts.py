"""Khối K (GĐ6): A1cut, TreeCut, LayerCut, B2cut và scripts/run_contexts.py."""

import hashlib
import sys

import pytest

from scripts import run_contexts
from src.claims.graph import claim_neighbors, plan_to_layers, summary_plan
from src.contexts import build_contexts, cut_text, fit_claims, graph_state, layer_order, tree_claims, tree_plans
from src.data import read_jsonl, write_jsonl
from src.prompts import answer_prompt, flat_prompt, layer_prompt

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
    assert n("Full", "test", question_aware=True) == "Full-cq" and n("B2cut", "fresh", question_aware=True) == "B2cut-cq"
    assert n("B2", "test") == "B2-gd6" and n("B2cut", "test") == "B2cut" and n("B2", "fresh", "-llama") == "B2-llama"


def test_summary_prompts_unchanged_without_question():
    """Băm của code trước GĐ6(3): không truyền câu hỏi thì prompt giữ nguyên từng ký tự, kể cả văn bản có dấu ngoặc nhọn."""
    sha = lambda s: hashlib.sha256(s.encode()).hexdigest()  # noqa: E731
    assert sha(layer_prompt(["con một", " con {hai} "], "gốc {x}")) == "7bc815b0e0bee33ae422271b391a7243a4d6a8cf35a8938b0b52bc7f65394823"
    assert sha(flat_prompt("gốc {x}", ["liên quan một", " {hai} "])) == "e934cc6235f2c67a35f37e1e96e4ecae08fa81879b23c4185f9b81d7bd7b3c75"


@pytest.mark.parametrize("make", [lambda q: layer_prompt(["con {a}"], "gốc", q), lambda q: flat_prompt("gốc", ["con {a}"], q)])
def test_question_only_adds_rule_and_question_line(make):
    old, new = make(None).splitlines(), make(" Hỏi {gì}? ").splitlines()
    added = ["6. Giữ nguyên văn mọi chi tiết giúp trả lời câu hỏi; không trả lời thay, không thêm kiến thức ngoài dữ liệu.",
             "Câu hỏi cần trả lời: Hỏi {gì}?"]
    assert [line for line in new if line in added] == added
    assert [line for line in new if line and line not in added] == [line for line in old if line]
    assert new[-3:] == [added[1], "", "Bản tóm tắt:"]


# c1-c2-c3 nối tiếp nhau, c4 rời
EDGES = [{"claim_id": "c1", "u": 0, "v": 1}, {"claim_id": "c2", "u": 1, "v": 2}, {"claim_id": "c3", "u": 2, "v": 3},
         {"claim_id": "c4", "u": 8, "v": 9}]
TREE = {"question_idx": "q1", "chunk_ids": ["k1"], "edges": EDGES, "claims_of_interest": ["c1", "c4"], "compressed": False,
        "claims": [{"claim_id": f"c{i}", "text": f"claim số {i}.", "score": 1 - i / 10} for i in (1, 2, 3, 4)],
        "layers": {"c1": [["c3"], ["c2"], ["c1"]], "c4": [["c4"]]}, "summaries": {"c1": "Cũ.", "c4": "claim số 4."}}


def test_tree_plans_rebuild_children_and_reject_mismatch():
    plans = tree_plans(TREE)
    assert plans["c1"] == [[("c3", [])], [("c2", ["c3"])], [("c1", ["c2"])]] and plans["c4"] == [[("c4", [])]]
    assert plan_to_layers(summary_plan(claim_neighbors(TREE), "c1")) == TREE["layers"]["c1"]
    with pytest.raises(AssertionError):
        tree_plans(TREE | {"layers": {"c1": [["c2"], ["c1"]], "c4": [["c4"]]}})


def test_question_aware_run(workspace, monkeypatch):
    run, out = workspace
    seen = []

    class Recorder(run_contexts.LLM):
        def generate(self, prompts, **kw):
            seen.append((prompts, kw))
            return super().generate(prompts, **kw)

    class NoAux:
        def __init__(self, model):
            self.n_tokens, self.embed, self.rerank = (lambda text: 1), None, None

    monkeypatch.setattr(run_contexts, "LLM", Recorder)
    monkeypatch.setattr(run_contexts, "AuxModels", NoAux)
    for c in ("Full", "A2"):
        write_jsonl([TREE | {"question_idx": f"q{i}"} for i in (1, 2, 3)], out / "graphs" / f"{c}_test.jsonl")
    run("--question-aware", "--shard", "1/2")
    layers2, layers1, flats, answers = (p for p, _ in seen)
    assert len(layers2) == len(layers1) == len(flats) == 1 and len(answers) == 3
    assert all("Câu hỏi cần trả lời: Hỏi 2?" in p for p in (*layers2, *layers1, *flats))
    assert "- claim số 3." in layers2[0] and "- Trả lời." in layers1[0]  # tầng trong đọc tóm tắt của tầng ngoài
    full, cut = (read_jsonl(out / f"{c}-cq_test_s1.jsonl")[0] for c in ("Full", "B2cut"))
    assert full["config"] == "Full-cq" and full["context"] == "[1] Trả lời.\n\n[2] claim số 4."
    assert cut["context"].startswith("[1] Đoạn thô") and len(cut["context"]) <= len(full["context"])
    graph = read_jsonl(out / "graphs" / "Full-cq_test_s1.jsonl")[0]
    assert graph["config"] == "Full-cq" and graph["summaries"] == {"c1": "Trả lời.", "c4": "claim số 4."}
    assert (out / "A2-cq_test_s1.jsonl").exists() and not (out / "Full-gd6_test_s1.jsonl").exists()
    with pytest.raises(SystemExit):
        run("--question-aware", "--configs", "B2")
