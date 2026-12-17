"""Phần điều phối nhiều GPU của scripts/run_claims.py: chạy worker trong tiến trình (không cần GPU) bằng backend giả."""

import json
import re

import pytest

import src.llm
from scripts import run_claims as R
from src.data import read_jsonl, write_jsonl
from src.llm import LLM, CacheMiss


def fake_backend(convs, max_tokens, temperature):
    out = []
    for c in convs:
        p = c[-1]["content"]
        if p.startswith("Hãy trích xuất TOÀN BỘ"):
            tag = re.search(r"\((c\d+)\)", p).group(1)  # mã đoạn nằm trong thân đoạn giả
            text = f"CLAIM: Thuốc {tag} gây ho.\nCLAIM: Thuốc {tag} gây sốt."
        elif p.startswith("Bạn được cung cấp"):
            text = "NO_ADDITIONAL_CLAIMS"
        elif p.startswith("Hãy trích xuất đúng MỘT bộ ba") and "gây sốt" in p.rsplit("\n", 1)[-1]:
            text = "không đúng định dạng"  # buộc đi qua 6A, 6B, luật cuối
        elif p.startswith("Hãy trích xuất đúng MỘT bộ ba"):
            text = "SUBJECT: thuốc\nPREDICATE: gây\nOBJECT: ho"
        else:
            text = "lỗi"
        out.append((text, 100, 10))
    return out


def _chunks(n):
    rows = []
    for i in range(n):
        h, s, kw = f"Thuốc K{i} là gì?", "Tác dụng phụ", f"K{i}"
        rows.append({"chunk_id": f"c{i}", "heading": h, "keyword": kw, "section_title": s,
                     "text": f"{h}\n{s}\n\nThuốc K{i} gây ho, sốt. (c{i})"})
    return rows


@pytest.fixture
def setup(tmp_path, monkeypatch):
    data = tmp_path / "data"
    chunks = _chunks(5)
    write_jsonl(chunks, data / "chunks.jsonl")

    class FakeLLM(LLM):  # worker tạo LLM không truyền backend: gắn backend giả
        def __init__(self, *a, **kw):
            super().__init__(*a, backend=fake_backend, **kw)

    monkeypatch.setattr(src.llm, "LLM", FakeLLM)
    return tmp_path, data, chunks


def _parallel(tmp_path, data, cache, n, seen):
    """Như hàm parallel trong main(), nhưng chạy worker ngay trong tiến trình."""
    def parallel(step, items):
        for i, part in enumerate(R.shard(items, n)):
            seen.append((step, part))
            job = tmp_path / f"{step}_w{i}.json"
            job.write_text(json.dumps({"step": step, "items": part, "variants": ["T", "noT"], "cache": str(cache),
                                       "data_dir": str(data)}, ensure_ascii=False), encoding="utf-8")
            R.run_worker(job)
    return parallel


def test_parallel_matches_single_process(setup):
    tmp_path, data, chunks = setup
    # Một tiến trình
    single = LLM(cache_path=tmp_path / "single.sqlite", backend=fake_backend)
    R.run_s1(single, chunks, ["T", "noT"], tmp_path / "single")
    rep_single = R.run_s2(single, chunks, ["T", "noT"], tmp_path / "single")
    # Hai worker, tiến trình chính chỉ đọc cache
    cache, seen = tmp_path / "par.sqlite", []
    parent = LLM(cache_path=cache, cache_only=True)
    par = _parallel(tmp_path, data, cache, 2, seen)
    rep1 = R.run_s1(parent, chunks, ["T", "noT"], tmp_path / "par", par)
    rep2 = R.run_s2(parent, chunks, ["T", "noT"], tmp_path / "par", par)

    for name in ("claims_T.jsonl", "claims_noT.jsonl", "triples.jsonl"):
        assert read_jsonl(tmp_path / "par" / name) == read_jsonl(tmp_path / "single" / name)
    assert rep2["by_source"] == rep_single["by_source"] and rep2["by_source"]["rule"] == 5
    # S1 chia theo đoạn, S2 chia theo claim; mỗi phần một worker, không sót, không trùng
    s1_parts = [p for s, p in seen if s == "s1"]
    assert sorted(c for p in s1_parts for c in p) == sorted(c["chunk_id"] for c in chunks) and len(s1_parts) == 2
    s2_items = [tuple(x) for s, p in seen if s == "s2" for x in p]
    assert len(s2_items) == len(set(s2_items)) == 10
    # số đo tốc độ tính cả phần worker sinh
    assert rep1["speed"]["new_calls"] == 20 and rep2["speed"]["new_calls"] > 0


def test_parent_cache_only_fails_if_worker_left_gaps(setup):
    tmp_path, data, chunks = setup
    cache = tmp_path / "gap.sqlite"
    parent = LLM(cache_path=cache, cache_only=True)

    def half(step, items):  # chỉ sinh phần đầu: tiến trình chính phải báo thiếu, không lặng lẽ ghi kết quả thiếu
        _parallel(tmp_path, data, cache, 2, [])(step, R.shard(items, 2)[0])

    with pytest.raises(CacheMiss):
        R.run_s1(parent, chunks, ["T", "noT"], tmp_path / "gap", half)
    assert not (tmp_path / "gap" / "claims_T.jsonl").exists()


def test_shard_and_detect_gpus(monkeypatch):
    assert R.shard([1, 2, 3, 4, 5], 2) == [[1, 3, 5], [2, 4]]
    assert R.shard([1], 3) == [[1]]
    assert R.shard([], 2) == []
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "0,1")
    assert R.detect_gpus() == ["0", "1"]
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "")
    assert R.detect_gpus() == []
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "-1")
    assert R.detect_gpus() == []


def test_launch_workers_real_subprocesses(tmp_path):
    # Tiến trình con thật (python -m scripts.run_claims --worker), việc rỗng nên không nạp vLLM
    job = {"step": "s2", "items": [], "variants": ["T"], "cache": str(tmp_path / "c.sqlite"), "data_dir": "data"}
    R._launch_workers([job, job], ["0", "1"], tmp_path / "w" / "s2")
    logs = sorted((tmp_path / "w").glob("*.log"))
    assert len(logs) == 2 and all("Worker xong s2" in p.read_text(encoding="utf-8") for p in logs)
    # Một worker lỗi (không có chunks.jsonl ở data_dir): dừng cả lượt và báo
    bad = job | {"step": "s1", "items": ["x"], "data_dir": str(tmp_path / "khong_co")}
    with pytest.raises(SystemExit, match="1/2 worker lỗi"):
        R._launch_workers([job, bad], ["0", "1"], tmp_path / "w2" / "s1")


def test_combined_s12_workers_cover_both_steps(setup):
    # Như main() khi chạy cả s1 s2 trên nhiều GPU: một lượt worker "s12" chia theo đoạn, rồi S1, S2 chỉ đọc cache
    tmp_path, data, chunks = setup
    single = LLM(cache_path=tmp_path / "single.sqlite", backend=fake_backend)
    R.run_s1(single, chunks, ["T", "noT"], tmp_path / "single")
    R.run_s2(single, chunks, ["T", "noT"], tmp_path / "single")

    cache, seen = tmp_path / "s12.sqlite", []
    parent = LLM(cache_path=cache, cache_only=True)
    _, speed = R.measure(parent, "S1+S2", lambda: _parallel(tmp_path, data, cache, 2, seen)(
        "s12", [c["chunk_id"] for c in chunks]))
    rep1 = R.run_s1(parent, chunks, ["T", "noT"], tmp_path / "s12")  # không còn gọi model: thiếu là CacheMiss
    rep2 = R.run_s2(parent, chunks, ["T", "noT"], tmp_path / "s12")
    for name in ("claims_T.jsonl", "claims_noT.jsonl", "triples.jsonl"):
        assert read_jsonl(tmp_path / "s12" / name) == read_jsonl(tmp_path / "single" / name)
    assert [s for s, _ in seen] == ["s12", "s12"]
    assert speed["new_calls"] > 20 and rep1["speed"]["new_calls"] == 0 and rep2["speed"]["new_calls"] == 0
    assert rep2["by_source"]["rule"] == 5
