import sys

from scripts import run_baseline
from src import baselines
from src.baselines import load_run, select_passages
from src.data import load_multihop, read_jsonl, write_jsonl
from src.prompts import answer_prompt, format_context

Q = {"question_idx": "drug_1", "topic": "drug", "question": "Acarbose trị bệnh gì?", "answer": "Đái tháo đường tuýp 2.",
     "title": "Công dụng", "context": "Acarbose điều trị đái tháo đường tuýp 2.", "article_url": "u1"}
TEXT = {f"c{i}": f"đoạn {i}" for i in range(12)}
HEADING = {"u1": "Thuốc Acarbose"}


def test_prompt_shared_and_b0_has_no_context():
    with_ctx = answer_prompt("Hỏi gì?", format_context(["a", "b"]))
    no_ctx = answer_prompt("Hỏi gì?", None)
    assert "[1] a\n\n[2] b" in with_ctx and "Câu hỏi: Hỏi gì?" in with_ctx
    assert "Tài liệu" not in no_ctx and "Câu hỏi: Hỏi gì?" in no_ctx
    assert "1–3 câu" in with_ctx and "1–3 câu" in no_ctx  # cùng yêu cầu trả lời


def test_select_passages_per_config():
    run = {"drug_1": ["c3", "c1"]}
    assert select_passages("B0", Q, None, TEXT, HEADING) is None
    assert select_passages("B2", Q, run, TEXT, HEADING) == (["c3", "c1"], ["đoạn 3", "đoạn 1"])
    ids, (gold,) = select_passages("Bstar", Q, None, TEXT, HEADING)
    assert ids == [] and gold == "Thuốc Acarbose\nCông dụng\n\nAcarbose điều trị đái tháo đường tuýp 2."


def test_long_context_drops_lowest_ranked(monkeypatch):
    monkeypatch.setattr(baselines, "MAX_CONTEXT_CHARS", 12)
    run = {"drug_1": ["c1", "c2", "c3"]}  # mỗi đoạn 6 ký tự
    assert select_passages("B2", Q, run, TEXT, HEADING)[0] == ["c1", "c2"]


def test_load_run_keeps_top_k(tmp_path):
    write_jsonl([{"question_idx": "drug_1", "chunk_ids": [f"c{i}" for i in range(12)]}], tmp_path / "runs/rerank_val.jsonl")
    write_jsonl([{"question_idx": "drug_1", "chunk_ids": [f"c{i}" for i in range(20)]}], tmp_path / "runs/rrf_val.jsonl")
    assert len(load_run(tmp_path, "B2-10", "val")["drug_1"]) == 10
    assert len(load_run(tmp_path, "B1", "val")["drug_1"]) == 5


def test_run_baseline_end_to_end_with_fake_llm(tmp_path, monkeypatch):
    data = tmp_path / "data"
    write_jsonl([Q, Q | {"question_idx": "drug_2", "question": "Liều dùng Acarbose?"}], data / "val_100.jsonl")
    write_jsonl([{"chunk_id": k, "text": v, "url": "u1", "heading": "Thuốc Acarbose"} for k, v in TEXT.items()],
                data / "chunks.jsonl")
    run_rows = [{"question_idx": q, "chunk_ids": ["c2", "c5"]} for q in ("drug_1", "drug_2")]
    write_jsonl(run_rows, data / "retrieved_val.jsonl")

    calls = []

    def fake_backend(convs, max_tokens, temperature):
        calls.append(len(convs))
        return [("  Trả lời.  ", 10, 2) for _ in convs]

    real_llm = run_baseline.LLM
    monkeypatch.setattr(run_baseline, "LLM", lambda *a, **kw: real_llm(*a, backend=fake_backend, **kw))
    argv = ["run_baseline", "--data-dir", str(data), "--out-dir", str(tmp_path / "out"),
            "--cache", str(tmp_path / "c.sqlite"), "--configs", "B0", "B2"]
    monkeypatch.setattr(sys, "argv", argv)
    run_baseline.main()
    run_baseline.main()  # lần 2 lấy hết từ cache

    assert calls == [4]  # 2 câu × 2 cấu hình, gom trong một lần gọi; lần chạy thứ hai không gọi backend
    b2 = read_jsonl(tmp_path / "out/B2_val.jsonl")
    assert [r["question_idx"] for r in b2] == ["drug_1", "drug_2"]
    assert b2[0]["chunk_ids"] == ["c2", "c5"] and b2[0]["prediction"] == "Trả lời."
    assert "[1] đoạn 2\n\n[2] đoạn 5" == b2[0]["context"]
    assert read_jsonl(tmp_path / "out/B0_val.jsonl")[0]["context"] is None


MH = {"question_idx": "mhf_001", "topic": "drug-disease", "question": "?", "answer": "a",
      "named_chunk_id": "c1", "hidden_chunk_id": "c2"}


def test_multihop_bstar_is_two_evidence_chunks_and_b2g_adds_three_retrieved():
    run = {"mhf_001": ["c2", "c5", "c1", "c6", "c7", "c8"]}  # c1, c2 trùng đoạn bằng chứng
    assert select_passages("Bstar", MH, None, TEXT, HEADING) == (["c1", "c2"], ["đoạn 1", "đoạn 2"])
    ids, _ = select_passages("B2g", MH, run, TEXT, HEADING)
    assert ids == ["c1", "c2", "c5", "c6", "c7"]


def test_load_multihop_maps_fields(tmp_path):
    write_jsonl([{"question_id": "mhf_001", "link_type": "drug-disease", "question": "?"}], tmp_path / "multihop_final.jsonl")
    (row,) = load_multihop(tmp_path)
    assert row["question_idx"] == "mhf_001" and row["topic"] == "drug-disease"


def test_hop_configs_append_to_b2_and_never_drop_b2(monkeypatch):
    run = {"drug_1": ["c1", "c2"]}
    q = Q | {"hop_chunk_ids": ["c7", "c8"], "summaries": ["tóm 1", "tóm 2"]}  # mỗi đoạn 6 ký tự, tóm tắt 5
    assert select_passages("B2+hop", q, run, TEXT, HEADING) == (["c1", "c2", "c7", "c8"],
                                                                 ["đoạn 1", "đoạn 2", "đoạn 7", "đoạn 8"])
    assert select_passages("B2+S", q, run, TEXT, HEADING) == (["c1", "c2"], ["đoạn 1", "đoạn 2", "tóm 1", "tóm 2"])
    ids, ps = select_passages("B2+hop+S", q, run, TEXT, HEADING)
    assert ids == ["c1", "c2", "c7", "c8"] and ps[-2:] == ["tóm 1", "tóm 2"]
    monkeypatch.setattr(baselines, "MAX_CONTEXT_CHARS", 28)  # B2 12 + hop 12 = 24, thêm tóm tắt (5) thì quá: bỏ hết tóm tắt, giữ hop
    assert select_passages("B2+hop+S", q, run, TEXT, HEADING)[1] == ["đoạn 1", "đoạn 2", "đoạn 7", "đoạn 8"]
    monkeypatch.setattr(baselines, "MAX_CONTEXT_CHARS", 5)  # nhỏ hơn cả B2: bỏ mọi phần thêm, B2 vẫn giữ nguyên
    assert select_passages("B2+hop+S", q, run, TEXT, HEADING) == (["c1", "c2"], ["đoạn 1", "đoạn 2"])
