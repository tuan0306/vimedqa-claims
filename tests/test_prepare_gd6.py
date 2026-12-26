"""GĐ6: lấy mẫu 200 câu mới và ViHERMES."""

import pytest

from scripts.prepare_fresh import sample_fresh
from scripts.prepare_vihermes import add_noise, contexts, passage_chunks, sample_questions
from src.claims.parse import chunk_body


def qa(i, url, topic="drug", **kw):
    return {"question_idx": f"{topic}_{i}", "question": f"Câu {topic} {i}?", "context": f"ctx {i}", "topic": topic,
            "article_url": url, **kw}


def test_fresh_prefers_new_articles_and_never_repeats_old_questions():
    old = [qa(0, "a"), qa(1, "b")]
    rows = [*old, qa(2, "a", context="CTX  0"), qa(3, "a", context="khác"), qa(4, "b", question="câu DRUG 1?"),
            qa(5, "c"), qa(6, "c"), qa(7, "d")]
    s = sample_fresh(rows, old, per_topic=3)
    assert [r["article_url"] for r in s][:2] in (["c", "d"], ["d", "c"]) and s[2]["question_idx"] == "drug_3"
    assert s == sample_fresh(rows[::-1], old, per_topic=3)  # không phụ thuộc thứ tự đầu vào
    with pytest.raises(ValueError):
        sample_fresh(rows, old, per_topic=4)


def test_vihermes_contexts_chunks_and_noise():
    block = "[CONTEXT 1]\nID: a\nTitle: Văn bản A\nBody:\nNội dung a.\n\nĐoạn hai.\n\n[CONTEXT 2]\nID: b\nTitle: Văn bản B\nBody:\nNội dung b."
    c = contexts(block)
    assert c == {"a": ("Văn bản A", "Nội dung a.\n\nĐoạn hai."), "b": ("Văn bản B", "Nội dung b.")}
    (chunk,) = passage_chunks("b", *c["b"])
    assert chunk_body(chunk) == "Nội dung b." and chunk["keyword"] == "Văn bản B"  # Prompt 1 đọc được đoạn
    title = {"g1": "A", "g2": "B", "x": "A", "y": "C", "z": "D", "t": "E"}
    q = {"question_idx": "q", "evidence_chunk_ids": ["g1", "g2"]}
    assert add_noise(q, ["g1", "x", "y", "z", "t"], title) == ["g1", "g2", "y", "z", "t"]
    assert add_noise(q | {"evidence_chunk_ids": ["g1"] * 5}, ["x", "y", "z", "t"], title)[5:] == ["y", "z"]


def test_vihermes_one_question_per_tuple(monkeypatch):
    from scripts import prepare_vihermes as V
    monkeypatch.setattr(V, "PER_HOP", 3)
    monkeypatch.setattr(V, "PILOT", 2)
    rows = [{"hop_level": h, "used_context_ids": ["a"], "answer": "x" * (900 if t == 0 else 9), "question": "q",
             "source_tuple_id": f"h{h}t{t}"} for h in (2, 3) for t in range(6) for _ in range(3)]
    main_, pilot = sample_questions(rows, {"a": [{"chunk_id": "a_c00"}]})
    tuples = [q["source_tuple_id"] for q in main_ + pilot]
    assert len(main_) == 6 and len(pilot) == 2 and len(set(tuples)) == 8 and not any(t.endswith("t0") for t in tuples)
