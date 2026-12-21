"""Test bộ chấm ngữ cảnh đủ / không đủ (docs/giai_doan_5/README.md, 3.2), không gọi API."""

import json
import re
import sqlite3

import pytest

from scripts.run_judge import cache_key, judge_items
from scripts.run_sufficiency import SUFFICIENCY, load_items, parse_sufficiency, select, verdict
from src.prompts import JUDGE_VERSION, SUFF_LABELS, SUFF_TYPES, SUFF_VERSION, sufficiency_prompt


def item(q, config="B2", ctx=None, **kw):
    return {"question_idx": f"q{q}", "question": f"Câu hỏi {q}?", "reference": f"Đáp án {q}.",
            "prediction": f"[1] Ngữ cảnh {q} của nguồn {config}." if ctx is None else ctx, "config": config, **kw}


def y(*pairs):  # (trich, gan)
    return [{"y": f"ý {i}", "trich": t, "gan": g} for i, (t, g) in enumerate(pairs)]


def row(ideas, dang="THUONG", mau_thuan="", **kw):
    return {"id": "1", "dang": dang, "y_chinh": ideas, "mau_thuan": mau_thuan, **kw}


CO, KO, NO = ("có", "CO"), ("có", "KHONG"), ("", "KHONG")


def answer(prompt, ideas):
    n = len(re.findall(r"^### Mục \d+$", prompt, flags=re.M))
    return json.dumps([row(ideas) | {"id": str(i)} for i in range(1, n + 1)])


def test_prompt_is_blind():
    p = sufficiency_prompt([item(1, "Full", "[1] Đoạn một."), item(2, "B2", "[1] Đoạn hai.", hidden_entity="Gút")], False)
    assert "### Mục 1" in p and "### Mục 2" in p and "### Mục 3" not in p
    assert "[1] Đoạn hai." in p and "Đáp án mẫu: Đáp án 1." in p
    for leak in ("q1", "B2", "Full", "tóm tắt", "Thực thể ẩn: Gút"):
        assert leak not in p


def test_multihop_prompt_has_entity():
    assert "Thực thể ẩn: Gút" in sufficiency_prompt([item(1, hidden_entity="Gút")], True)


def test_batch_rejects_two_contexts_of_one_question():
    with pytest.raises(AssertionError):
        sufficiency_prompt([item(1, "B2"), item(1, "Full")], False)


@pytest.mark.parametrize("r, multihop, expected", [
    (row(y(CO)), False, "KHONG"),
    (row(y(CO, NO)), False, "THIEU"),  # câu thường cần mọi ý chính
    (row(y(CO, NO), "DANH_SACH"), False, "KHONG"),  # danh sách: k >= n/2
    (row(y(CO, NO, NO), "DANH_SACH"), False, "THIEU"),
    (row(y(CO, KO, NO), "DANH_SACH"), False, "ROI_RAC"),  # đủ nửa số mục nhưng chỉ một mục gắn đúng
    (row(y(KO)), False, "ROI_RAC"),
    (row(y(CO), mau_thuan="câu ngược"), False, "SAI_LECH"),  # mâu thuẫn xét trước
    (row(y(CO), noi="câu nối"), True, "KHONG"),
    (row(y(CO), noi=""), True, "ROI_RAC"),  # multi-hop thiếu câu nối
    (row(y(NO), noi="câu nối"), True, "THIEU"),
    (row(y(NO), noi=""), True, "THIEU"),
])
def test_verdict_rules(r, multihop, expected):
    (parsed,) = parse_sufficiency(json.dumps([r]), 1, multihop)
    out = verdict(parsed, multihop)
    assert out["loai"] == expected and out["label"] == ("DU" if expected == "KHONG" else "KHONG_DU")
    assert out["label"] in SUFF_LABELS and out["loai"] in ("KHONG", *SUFF_TYPES)


def test_parse_rejects_malformed():
    for bad in (row([]), row(y(CO), "KHAC"), row(y(("có", "ĐÚNG"))), row(y((None, "CO"))), row(y(("", "CO"))),
                row(y(CO), mau_thuan=None), row("ý")):
        assert parse_sufficiency(json.dumps([bad]), 1, False) is None
    assert parse_sufficiency(json.dumps([row(y(CO))]), 1, True) is None  # multi-hop thiếu trường noi
    assert parse_sufficiency(json.dumps([row(y(CO))]), 2, False) is None


def test_runner_separates_contexts_caches_and_keeps_judge_keys(tmp_path):
    cache = tmp_path / "s.sqlite"
    items = [item(q, c) for c in ("B2", "Full") for q in range(3)] + [item(9, ctx="  ")]
    prompts = []

    def call(p):
        prompts.append(p)
        return answer(p, y(NO))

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
