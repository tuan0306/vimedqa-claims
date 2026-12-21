"""Test bộ chấm ngữ cảnh đủ / không đủ (docs/giai_doan_5/README.md, 3.2), không gọi API."""

import json
import re
import sqlite3

import pytest

from scripts.run_judge import cache_key, judge_items
from scripts.run_sufficiency import SUFFICIENCY, load_items, parse_sufficiency, select
from src.prompts import JUDGE_VERSION, SUFF_LABELS, SUFF_TYPES, SUFF_VERSION, sufficiency_prompt


def item(q, config="B2", ctx=None, **kw):
    return {"question_idx": f"q{q}", "question": f"Câu hỏi {q}?", "reference": f"Đáp án {q}.",
            "prediction": f"[1] Ngữ cảnh {q} của nguồn {config}." if ctx is None else ctx, "config": config, **kw}


def answer(prompt, du="DU", loai="KHONG"):
    n = len(re.findall(r"^### Mục \d+$", prompt, flags=re.M))
    return json.dumps([{"id": str(i), "ly_do": "x", "du": du, "loai": loai} for i in range(1, n + 1)])


def test_prompt_is_blind():
    p = sufficiency_prompt([item(1, "Full", "[1] Đoạn một."), item(2, "B2", "[1] Đoạn hai.", hidden_entity="Gút")], False)
    assert "### Mục 1" in p and "### Mục 2" in p and "### Mục 3" not in p
    assert "[1] Đoạn hai." in p and "Đáp án mẫu: Đáp án 1." in p
    for leak in ("q1", "B2", "Full", "tóm tắt", "Thực thể ẩn: Gút"):
        assert leak not in p
    assert all(v in p for v in (*SUFF_LABELS, *SUFF_TYPES))


def test_multihop_prompt_has_entity():
    assert "Thực thể ẩn: Gút" in sufficiency_prompt([item(1, hidden_entity="Gút")], True)


def test_batch_rejects_two_contexts_of_one_question():
    with pytest.raises(AssertionError):
        sufficiency_prompt([item(1, "B2"), item(1, "Full")], False)


def test_parse_requires_type_exactly_when_insufficient():
    row = {"id": "1", "ly_do": "a"}
    ok = json.dumps([row | {"du": "KHONG_DU", "loai": "ROI_RAC"}])
    assert parse_sufficiency(ok, 1, False) == [{"ly_do": "a", "du": "KHONG_DU", "loai": "ROI_RAC"}]
    assert parse_sufficiency(json.dumps([row | {"du": "DU", "loai": "KHONG"}]), 1, True)[0]["du"] == "DU"
    for du, loai in (("DU", "THIEU"), ("KHONG_DU", "KHONG"), ("ĐỦ", "KHONG"), ("KHONG_DU", "KHAC"), ("KHONG_DU", None)):
        assert parse_sufficiency(json.dumps([row | {"du": du, "loai": loai}]), 1, False) is None


def test_runner_separates_contexts_caches_and_keeps_judge_keys(tmp_path):
    cache = tmp_path / "s.sqlite"
    items = [item(q, c) for c in ("B2", "Full") for q in range(3)] + [item(9, ctx="  ")]
    prompts = []

    def call(p):
        prompts.append(p)
        return answer(p, "KHONG_DU", "THIEU")

    out = judge_items(items, call, 5, 100, cache, task=SUFFICIENCY)
    assert len(out) == 7 and all(r["label"] == "KHONG_DU" and r["loai"] == "THIEU" for r in out.values())
    assert sum(p.count("### Mục") for p in prompts) == 6  # ngữ cảnh rỗng không gọi API
    for p in prompts:
        qs = re.findall(r"^Câu hỏi: (.+)$", p, flags=re.M)
        assert len(qs) == len(set(qs))
    n = len(prompts)
    assert judge_items(items, call, 5, 100, cache, task=SUFFICIENCY) == out and len(prompts) == n
    versions = {v for (v,) in sqlite3.connect(cache).execute("SELECT judge_version FROM judge")}
    assert versions == {SUFF_VERSION}
    assert cache_key("q", "x") == cache_key("q", "x", JUDGE_VERSION) != cache_key("q", "x", SUFF_VERSION)


def test_select_keeps_only_subset_and_fails_on_missing():
    rows = [{"question_idx": q} for q in "abc"]
    assert [r["question_idx"] for r in select(rows, {"a", "c"})] == ["a", "c"]
    with pytest.raises(AssertionError):
        select(rows, {"a", "z"})


def test_load_items_uses_context_not_answer(tmp_path):
    path = tmp_path / "Full_val.jsonl"
    path.write_text(json.dumps({"question_idx": "q1", "question": "Hỏi?", "reference": "Đáp.", "config": "Full",
                                "context": "[1] ngữ cảnh", "prediction": "câu trả lời"}, ensure_ascii=False), encoding="utf-8")
    (it,) = load_items(path, None, None)
    assert it["prediction"] == "[1] ngữ cảnh" and "câu trả lời" not in str(it) and "hidden_entity" not in it
