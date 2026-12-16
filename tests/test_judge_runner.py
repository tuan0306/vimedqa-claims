"""Test bộ chạy judge (docs/giai_doan_2/judge_runner.md), không gọi API."""

import json
import re

import pytest

from scripts.run_judge import Retry, judge_items, make_batches, parse_output


def item(q, config="B2", pred=None, **kw):
    return {"question_idx": f"q{q}", "question": f"Câu hỏi {q}?", "reference": f"Đáp án {q}.",
            "prediction": f"Trả lời {q} của {config}." if pred is None else pred, "config": config, **kw}


class Fake:
    """Đọc số mục trong prompt, trả mảng JSON hợp lệ; `bad` = số lần đầu trả output hỏng."""

    def __init__(self, fields=None, bad=0, bad_output="không phải JSON"):
        self.prompts, self.fields, self.bad, self.bad_output = [], fields or {"nhan": "DUNG"}, bad, bad_output

    def __call__(self, prompt):
        self.prompts.append(prompt)
        if len(self.prompts) <= self.bad:
            return self.bad_output
        n = len(re.findall(r"^### Mục \d+$", prompt, flags=re.M))
        return json.dumps([{"id": str(i), "ly_do": "x", **self.fields} for i in range(1, n + 1)])


@pytest.fixture
def cache(tmp_path):
    return tmp_path / "judge.sqlite"


def test_batches_never_repeat_a_question():
    items = [item(q, c) for c in ("B0", "B2", "Full") for q in range(4)]
    batches = make_batches(items, 3)
    assert sorted(id(it) for b in batches for it in b) == sorted(id(it) for it in items)
    for b in batches:
        assert len(b) <= 3 and len({it["question"] for it in b}) == len(b)


def test_same_answer_judged_once_and_cached(cache):
    items = [item(1, "B2", "giống"), item(1, "Full", "giống"), item(2)]
    fake = Fake()
    out = judge_items(items, fake, 10, 100, cache)
    assert len(fake.prompts) == 1 and fake.prompts[0].count("### Mục") == 2
    assert {r["label"] for r in out.values()} == {"DUNG"} and len(out) == 2
    again = Fake()
    assert judge_items(items, again, 10, 100, cache) == out and again.prompts == []


@pytest.mark.parametrize("bad", [
    "không phải JSON",
    json.dumps([{"id": "1", "ly_do": "x", "nhan": "DUNG"}]),  # thiếu id
    json.dumps([{"id": str(i), "ly_do": "x", "nhan": "ĐÚNG"} for i in (1, 2, 3)]),  # nhãn lạ
])
def test_broken_output_retries_batch_then_singles(cache, bad):
    fake = Fake(bad=2, bad_output=bad)
    out = judge_items([item(q) for q in range(3)], fake, 3, 100, cache)
    assert len(fake.prompts) == 2 + 3 and len(out) == 3
    assert fake.prompts[0] == fake.prompts[1] and all(p.count("### Mục") == 1 for p in fake.prompts[2:])


def test_always_broken_leaves_unjudged(cache):
    fake = Fake(bad=10**6)
    assert judge_items([item(q) for q in range(3)], fake, 3, 100, cache) == {} and len(fake.prompts) == 5


def test_max_calls_stops_without_fake_labels(cache):
    fake = Fake()
    out = judge_items([item(q) for q in range(3)], fake, 1, 2, cache)
    assert len(fake.prompts) == 2 and len(out) == 2


def test_transient_errors_count_toward_max_calls(cache):
    n = [0]

    def flaky(prompt):
        n[0] += 1
        if n[0] == 1:
            raise Retry(0)
        return Fake()(prompt)

    assert len(judge_items([item(1)], flaky, 10, 2, cache)) == 1 and n[0] == 2
    n[0] = 0
    assert judge_items([item(2)], flaky, 10, 1, cache) == {} and n[0] == 1  # lỗi rồi hết lượt


def test_empty_answer_is_sai_without_call(cache):
    def boom(prompt):
        raise AssertionError("không được gọi")

    out = judge_items([item(1, pred="  "), item(2, pred="", hidden_entity="Gút")], boom, 10, 100, cache)
    assert [r["label"] for r in out.values()] == ["SAI", "SAI"]


@pytest.mark.parametrize("thuc_the, noi_dung, label", [
    ("DUNG", "SAI", "MOT_PHAN"), ("KHONG_NEU", "DUNG", "DUNG"), ("SAI", "DUNG", "SAI"), ("DUNG", "DUNG", "DUNG"),
])
def test_multihop_final_label(cache, thuc_the, noi_dung, label):
    fake = Fake(fields={"thuc_the": thuc_the, "noi_dung": noi_dung})
    (r,) = judge_items([item(1, hidden_entity="Gút")], fake, 10, 100, cache).values()
    assert r == {"ly_do": "x", "thuc_the": thuc_the, "noi_dung": noi_dung, "label": label}
    assert "Thực thể ẩn: Gút" in fake.prompts[0]


def test_single_and_multihop_in_separate_batches(cache):
    fake = Fake(fields={"nhan": "DUNG", "thuc_the": "DUNG", "noi_dung": "DUNG"})
    judge_items([item(1), item(2, hidden_entity="Gút")], fake, 10, 100, cache)
    assert len(fake.prompts) == 2


def test_parse_output_accepts_fenced_and_rejects_duplicate_ids():
    ok = '```json\n[{"id": 1, "ly_do": "a", "nhan": "SAI"}]\n```'
    assert parse_output(ok, 1, False) == [{"ly_do": "a", "nhan": "SAI"}]
    dup = json.dumps([{"id": "1", "ly_do": "a", "nhan": "SAI"}] * 2)
    assert parse_output(dup, 2, False) is None and parse_output(None, 1, False) is None
