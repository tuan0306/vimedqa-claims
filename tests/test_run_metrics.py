from scripts.run_metrics import answer_files, row_metrics

ROWS = [{"question_idx": "a", "prediction": "thuốc gây mất ngủ", "reference": "thuốc gây mất ngủ"},
        {"question_idx": "b", "prediction": "không rõ", "reference": "đau đầu kéo dài"}]


def test_answer_files_skips_trial_runs(tmp_path):
    for n in ("B2_val.jsonl", "B2_val_n20.jsonl", "B2+hop+S-m5n2_multihop_dev.jsonl", "notes.jsonl"):
        (tmp_path / n).write_text("")
    assert [(s, c) for s, c, _ in answer_files(tmp_path)] == [("multihop_dev", "B2+hop+S-m5n2"), ("val", "B2")]


def test_row_metrics_reports_judge_only_when_complete():
    full = row_metrics(ROWS, {"a": "DUNG", "b": "MOT_PHAN"}, None)
    assert full["judge_dung"] == 0.5 and full["judge_dung_motphan"] == 1.0 and full["judge_missing"] == 0
    assert full["rouge_l"] == 0.5 and full["n"] == 2
    part = row_metrics(ROWS, {"a": "DUNG"}, None)
    assert part["judge_missing"] == 1 and "judge_dung" not in part


def test_stratified_sample_is_balanced_and_deduplicated():
    import random

    from scripts.make_human_check import stratified
    pool = {("val", c): [{"question_idx": f"q{i}", "prediction": f"{c if i % 2 else 'same'}{i}"} for i in range(10)]
            for c in ("A", "B", "C")}
    s = stratified(pool, 9, random.Random(42))
    assert len({(r["question_idx"], r["prediction"]) for r in s}) == len(s) <= 9
    assert len(stratified(pool, 9, random.Random(42))) == len(s)  # cùng seed, cùng kết quả
