"""Phần điều phối nhiều GPU của scripts/run_claims.py: chạy worker trong tiến trình (không cần GPU) bằng backend giả."""

import json
import re
import sys

import pytest

import src.llm
from scripts import run_claims as R
from src.data import read_jsonl, write_jsonl
from src.llm import DEFAULT_MODEL, LLM, CacheMiss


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


def test_main_tensor_parallel_covers_s1_s2(setup, monkeypatch):
    # Lượt thử 26/12: S1-S2 vẫn nạp 14B lên từng T4 nên hết KV cache; giờ phải là một model trải hai GPU, không worker
    tmp_path, data, chunks = setup
    seen = []

    class RecordingLLM(LLM):
        def __init__(self, *a, **kw):
            seen.append(kw)
            super().__init__(*a, backend=fake_backend, **kw)

    monkeypatch.setattr(src.llm, "LLM", RecordingLLM)
    monkeypatch.setattr(R, "_launch_workers", lambda *a: pytest.fail("không được chia worker"))
    monkeypatch.setattr(R, "load_questions", lambda *a: [{"question_idx": "q0"}])
    monkeypatch.setattr(R, "load_ranking", lambda *a: {"q0": [c["chunk_id"] for c in chunks]})
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "0,1")
    cmd = ["run_claims", "--data-dir", str(data), "--out-dir", str(tmp_path / "o"), "--cache", str(tmp_path / "tp.sqlite"),
           "--model", "m14", "--tensor-parallel", "2", "--variants", "T", "--steps", "s1", "s2"]
    monkeypatch.setattr(sys, "argv", cmd)
    R.main()
    assert [(k["tensor_parallel_size"], k["cache_only"]) for k in seen] == [(2, False)]
    rep = json.loads((tmp_path / "o" / "claims" / "report_val_k5.json").read_text(encoding="utf-8"))
    assert rep["gpus"] == 2 and rep["s1"]["speed"]["new_calls"] and rep["s2"]["speed"]["new_calls"]  # bảng cổng đọc
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "0")
    with pytest.raises(SystemExit):
        R.main()
    # Lượt thử 27/12: notebook truyền cùng tham số cho S3, bước này không dùng LLM và mỗi tiến trình chỉ thấy một GPU
    monkeypatch.setattr(R, "run_s3", lambda *a: {"ok": 1})
    monkeypatch.setattr(sys, "argv", cmd[:-2] + ["s3"])
    R.main()
    assert json.loads((tmp_path / "o" / "claims" / "report_val_k5.json").read_text(encoding="utf-8"))["s3"] == {"ok": 1}


# --- s4-s9 -----------------------------------------------------------------------------------------------------------

import numpy as np

S49_TEXTS = {  # claim -> (subject, object); mỗi câu: hai claim chung thực thể "x<i>" và một claim riêng
    "{q}: A gây B.": ("A{q}", "x{q}"), "{q}: B do C.": ("x{q}", "C{q}"), "{q}: D trị E.": ("D{q}", "E{q}")}


class FakeAux:
    """Thay AuxModels: vector one-hot theo văn bản, reranker chấm theo độ dài, token = số ký tự."""
    vocab: list = []

    def __init__(self, *a):
        pass

    def embed(self, texts):
        for t in texts:
            if t not in self.vocab:
                self.vocab.append(t)
        return np.array([np.eye(64)[self.vocab.index(t) % 64] for t in texts])

    def rerank(self, pairs):
        return [float(len(t)) for _, t in pairs]

    def n_tokens(self, text):
        return len(text)


def s49_backend(convs, max_tokens, temperature):
    out = []
    for c in convs:
        p = c[-1]["content"]
        tail = p.strip().splitlines()[-2] if p.startswith("Bạn được giao") else ""
        starts = {"Hãy viết": "thử", "Bạn được": "tóm tắt " + tail, "Dựa vào": "đáp"}
        text = next((v for k, v in starts.items() if p.startswith(k)), "lỗi")
        out.append((text, 100, 10))
    return out


@pytest.fixture
def s49_setup(tmp_path, monkeypatch):
    data, claims_dir = tmp_path / "data", tmp_path / "out" / "claims"
    qs = [{"question_idx": f"q{i}", "topic": "drug", "question": f"Câu hỏi {i}?", "answer": f"Đáp án {i}"}
          for i in range(4)]
    chunks = [{"chunk_id": f"q{i}_k{j}", "text": f"Bài {i}\nMục\n\nĐoạn {j}."} for i in range(4) for j in range(2)]
    write_jsonl(chunks, data / "chunks.jsonl")
    triples, rows = [], []
    for q in qs:
        i = q["question_idx"]
        claims = []
        for n, (t, (s, o)) in enumerate(S49_TEXTS.items()):
            text = t.format(q=i)
            triples.append({"claim": text, "subject": s.format(q=i), "predicate": "liên quan", "object": o.format(q=i),
                            "source": "p6"})
            claims.append({"text": text, "chunk_id": f"{i}_k{n % 2}", "score": 1.0 - n / 10})
        rows.append({"question_idx": i, "question": q["question"], "chunk_ids": [f"{i}_k0", f"{i}_k1"],
                     "claims": claims})
    write_jsonl(triples, claims_dir / "triples.jsonl")
    write_jsonl(rows, claims_dir / "question_claims_T_val_k5.jsonl")
    enc = FakeAux().embed
    R.EmbStore(claims_dir / "emb" / "claims").add([t["claim"] for t in triples], enc)
    R.EmbStore(claims_dir / "emb" / "entities").add([e for t in triples for e in (t["subject"], t["object"])], enc)

    class FakeLLM(LLM):
        def __init__(self, *a, **kw):
            super().__init__(*a, backend=s49_backend, **kw)

    monkeypatch.setattr(src.llm, "LLM", FakeLLM)
    monkeypatch.setattr(R, "AuxModels", FakeAux)
    return tmp_path, data, claims_dir, qs


def _s49_args(tmp_path, data, cache):
    import argparse
    return argparse.Namespace(split="val", top=5, variants=["T"], configs=list(R.CONFIGS), data_dir=data,
                              out_dir=tmp_path / "out", cache=cache, cache_only=False, coi_rank="trial", model=DEFAULT_MODEL,
                              tensor_parallel=1)


def test_s49_two_workers_match_single_process(s49_setup, monkeypatch):
    tmp_path, data, claims_dir, qs = s49_setup
    single = R.run_s49(qs, _s49_args(tmp_path, data, tmp_path / "single.sqlite"), [], "", claims_dir)
    files = {p.relative_to(tmp_path / "out"): read_jsonl(p) for p in (tmp_path / "out").rglob("*_val.jsonl")}

    def in_process(jobs, gpus, prefix):  # như _launch_workers, nhưng worker chạy ngay trong tiến trình
        assert len(jobs) == len(gpus) == 2
        for i, job in enumerate(jobs):
            path = tmp_path / f"s49_w{i}.json"
            path.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
            R.run_worker(path)

    monkeypatch.setattr(R, "_launch_workers", in_process)
    par = R.run_s49(qs, _s49_args(tmp_path, data, tmp_path / "par.sqlite"), ["0", "1"], "", claims_dir)
    assert {p.relative_to(tmp_path / "out"): read_jsonl(p) for p in (tmp_path / "out").rglob("*_val.jsonl")} == files
    assert len(par["speed"]["workers"]) == 2 and par["T"] == single["T"]

    full = read_jsonl(tmp_path / "out" / "Full_val.jsonl")
    assert [r["question_idx"] for r in full] == ["q0", "q1", "q2", "q3"]  # theo thứ tự câu hỏi, không theo worker
    assert list(full[0]) == ["question_idx", "topic", "question", "reference", "config", "chunk_ids", "context",
                             "prediction"]  # cùng trường, cùng thứ tự với baseline
    assert full[0]["prediction"] == "đáp" and full[0]["chunk_ids"] == ["q0_k0", "q0_k1"]
    h = read_jsonl(tmp_path / "out" / "H_val.jsonl")[0]["context"]
    assert h.endswith("Bài 0\nMục\n\nĐoạn 0.")  # đoạn top-1 của B2 ở cuối
    graphs = read_jsonl(tmp_path / "out" / "graphs" / "Full_val.jsonl")
    assert graphs[0]["config"] == "Full" and graphs[0]["claims_of_interest"]
    assert sorted(p.name for p in (tmp_path / "out" / "graphs").iterdir()) == ["A2_val.jsonl", "Full_val.jsonl"]
    assert single["T"]["claims_after_dedup"]["max"] == 3 and single["T"]["merged_duplicates"] == 0
    # Tín hiệu cho R: mỗi câu một dòng, điểm của nội dung Full và của đoạn top-1 (FakeAux chấm theo độ dài văn bản)
    sig = read_jsonl(tmp_path / "out" / "claims" / "r_signals_Full_val.jsonl")
    assert [r["question_idx"] for r in sig] == ["q0", "q1", "q2", "q3"]
    assert sig[0]["top1_score"] == len("Bài 0\nMục\n\nĐoạn 0.") and sig[0]["full_score"] > 0


def test_s49_coi_rank_s3_two_workers(s49_setup, monkeypatch):
    # Full-q, H-q: không gọi tóm tắt thử (S5); tên file, file đồ thị, tín hiệu R và mục báo cáo đều mang hậu tố -q,
    # nên không ghi đè kết quả của Full, H khi chạy chung thư mục.
    tmp_path, data, claims_dir, qs = s49_setup
    prompts = []

    def backend(convs, max_tokens, temperature):
        prompts.extend(c[-1]["content"] for c in convs)
        return s49_backend(convs, max_tokens, temperature)

    def in_process(jobs, gpus, prefix):
        assert "_s3" in str(prefix)  # file phần của worker không trùng với lượt trial
        for i, job in enumerate(jobs):
            path = tmp_path / f"s49q_w{i}.json"
            path.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
            R.run_worker(path)

    class RecordingLLM(LLM):
        def __init__(self, *a, **kw):
            super().__init__(*a, backend=backend, **kw)

    monkeypatch.setattr(R, "_launch_workers", in_process)
    monkeypatch.setattr(src.llm, "LLM", RecordingLLM)
    args = _s49_args(tmp_path, data, tmp_path / "q.sqlite")
    args.configs, args.coi_rank = ["Full", "H"], "s3"
    rep = R.run_s49(qs, args, ["0", "1"], "", claims_dir)
    assert prompts and not any(p.startswith("Hãy viết") for p in prompts)  # không có Prompt 4 (tóm tắt thử)
    out = tmp_path / "out"
    assert sorted(p.name for p in out.glob("*_val.jsonl")) == ["Full-q_val.jsonl", "H-q_val.jsonl"]
    assert [p.name for p in (out / "graphs").iterdir()] == ["Full-q_val.jsonl"]
    g = read_jsonl(out / "graphs" / "Full-q_val.jsonl")[0]
    assert g["config"] == "Full-q" and g["claims_of_interest"][0] == max(g["coi_scores"], key=g["coi_scores"].get)
    assert (out / "claims" / "r_signals_Full-q_val.jsonl").exists() and "T-q" in rep and "T" not in rep


def test_s49_tensor_parallel_reaches_engine(s49_setup, monkeypatch):
    tmp_path, data, claims_dir, qs = s49_setup
    seen = {}

    class RecordingLLM(LLM):
        def __init__(self, *a, **kw):
            seen.update(kw)
            super().__init__(*a, backend=s49_backend, **kw)

    monkeypatch.setattr(src.llm, "LLM", RecordingLLM)
    args = _s49_args(tmp_path, data, tmp_path / "tp.sqlite")
    args.tensor_parallel = 2
    rep = R.run_s49(qs, args, [], "", claims_dir)
    assert seen["tensor_parallel_size"] == 2 and seen["gpu_memory_utilization"] == R.S49_VLLM_MEM
    assert rep["speed"]["seconds"] >= 0  # bảng cổng của notebook 13 đọc khóa này


def test_s49_requires_s3_outputs(s49_setup):
    tmp_path, data, claims_dir, qs = s49_setup
    args = _s49_args(tmp_path, data, tmp_path / "c.sqlite")
    args.variants = ["noT"]
    with pytest.raises(SystemExit, match="chạy --steps s3"):
        R.run_s49(qs, args, [], "", claims_dir)


def test_measure_own_ignores_other_writers(tmp_path):
    cache = tmp_path / "c.sqlite"
    me, other = LLM(cache_path=cache, backend=s49_backend), LLM(cache_path=cache, backend=s49_backend)

    def work():
        other.generate(["Hãy viết a", "Hãy viết b"])  # worker khác ghi vào cùng cache trong lúc đo
        me.generate(["Hãy viết c"])

    _, own = R.measure(me, "x", work, own=True)
    assert own["new_calls"] == 1
    _, shared = R.measure(me, "y", lambda: other.generate(["Hãy viết d"]))
    assert shared["new_calls"] == 1  # mặc định: đếm theo cả bảng cache (cách S1, S2 dùng với worker)


def test_top_g_uses_b2g_passages(tmp_path):
    from src.claims.pipeline import config_name
    write_jsonl([{"chunk_id": f"c{i}", "text": f"đoạn {i}"} for i in range(9)], tmp_path / "chunks.jsonl")
    write_jsonl([{"question_idx": "mh1", "chunk_ids": ["c2", "c5", "c1", "c6", "c7", "c8"]}],
                tmp_path / "retrieved_multihop.jsonl")
    q = {"question_idx": "mh1", "named_chunk_id": "c1", "hidden_chunk_id": "c2"}
    # Như B2g: 2 đoạn bằng chứng + 3 đoạn đầu không trùng trong top-5 của B2 (c8 nằm ngoài top-5)
    assert R.load_ranking(tmp_path, "multihop", "g", [q]) == {"mh1": ["c1", "c2", "c5", "c6", "c7"]}
    assert config_name("Full", "g", "T") == "Fullg" and config_name("H", "g", "T", "s3") == "Hg-q"
