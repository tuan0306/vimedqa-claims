"""CLAIMS S1–S9: claim theo đoạn, triple theo claim, vector và điểm reranker, rồi đồ thị, tóm tắt và câu trả lời.

Đặc tả: docs/giai_doan_2/README.md (pipeline S1–S9, quyết định 1–7, "Định dạng đầu ra"). Chạy trên Kaggle (GPU):
    python -m scripts.run_claims --split val --limit 20 --steps s1 s2          # vLLM
    python -m scripts.run_claims --split val --limit 20 --steps s3             # bge-m3 + reranker, tiến trình riêng
    python -m scripts.run_claims --split val --limit 20 --steps s4-s9          # đồ thị → tóm tắt → trả lời, tiến trình riêng
    python -m scripts.run_claims --split val --limit 20 --top 10 --steps s1 s2 # top-10 (Full-10); đoạn chung dùng lại cache
    python -m scripts.run_claims --split val --limit 20 --top 10 --variants T --steps s4-s9 --configs Full
    python -m scripts.run_claims --split val --limit 20 --variants T --steps s4-s9 --configs Full H --coi-rank s3  # Full-q, H-q

S3 và s4-s9 phải chạy ở tiến trình riêng: vLLM giữ VRAM tới khi tiến trình kết thúc.

s4-s9 (S4 đồ thị, S5 tóm tắt thử, S6 reranker, S7 claim of interest và các tầng, S8 tóm tắt theo tầng có nén KMeans,
tóm tắt phẳng A2, S9 trả lời; --coi-rank s3 bỏ S5–S6, xếp claim of interest theo điểm S3): nhiều GPU thì chia CÂU HỎI cho mỗi GPU một worker; mỗi worker chạy vLLM
(gpu_memory_utilization S49_VLLM_MEM) cùng bge-m3, reranker trên chính GPU đó, làm trọn S4–S9 cho phần câu hỏi của nó
và ghi kết quả ra một file phần; tiến trình chính gộp các phần, ghi file và báo cáo. Một GPU: chạy trong tiến trình chính.
Ghi ra (tên cấu hình theo src/claims/pipeline.py::config_name, vd Full, Full-10, Full-noT, Full-q):
    <out-dir>/<cấu hình>_<split>[_n<limit>].jsonl          câu trả lời, cùng các trường với baseline
    <out-dir>/graphs/<cấu hình>_<split>[_n<limit>].jsonl   file đồ thị (A2, Full), định dạng ở P10_graph.md
    report_<split>_k<top>[_n<limit>].json, mục s4_s9       hình dạng đồ thị, tốc độ từng bước, thống kê câu trả lời

Nhiều GPU (--gpus auto, mặc định): S1, S2 chia việc cho mỗi GPU một tiến trình vLLM (CUDA_VISIBLE_DEVICES riêng).
Chạy cả s1 s2: chia theo đoạn, mỗi worker làm S1 rồi S2 trên claim của các đoạn của nó, để mỗi GPU chỉ khởi động vLLM
một lần (khoảng 2–3,5 phút trên T4). Chỉ s1: chia theo đoạn; chỉ s2: chia theo claim. Worker chỉ sinh output và ghi vào cache SQLite dùng chung (chế độ WAL); sau đó
tiến trình chính đọc lại toàn bộ từ cache (cache_only) để dựng kết quả, ghi file và báo cáo. Vì vậy chỉ một nơi ghi
file, và output là đúng nội dung cache, như mọi lượt chạy khác. Một GPU hoặc không có GPU: chạy trong tiến trình chính.

Đoạn đầu vào (bắt buộc dùng chung với baseline, để so sánh công bằng):
    --top 5:  <data-dir>/retrieved_<split>.jsonl           (B2)
    --top 10: 10 đoạn đầu của <data-dir>/runs/rerank_<split>.jsonl  (B2-10)
    --top g:  đúng các đoạn của B2g (src/baselines.py::select_passages): 2 đoạn bằng chứng + 3 đoạn B2; chỉ multihop,
              file mang tag kg, cấu hình mang hậu tố g (Fullg, A2g, ...)
    multihop: chép retrieved_multihop.jsonl, runs/rerank_multihop.jsonl từ Drive outputs/multihop_baselines/ vào data/.

Ghi ra <out-dir>/claims/ (gộp với file đã có, khóa theo chunk_id hoặc văn bản claim, nên chạy nhiều lượt dồn vào cùng file):
    claims_<T|noT>.jsonl        S1: chunk_id, claims (Prompt 1 + Prompt 2), n_p1, truncated_p1, truncated_p2
    triples.jsonl               S2: claim, subject, predicate, object, source (p6 / 6a / 6b / rule)
    emb/{claims,entities}.npy   S3: vector bge-m3 đã chuẩn hóa (float16), cùng thứ tự với emb/{claims,entities}.json
    question_claims_<T|noT>_<split>_k<top>[_n<limit>].jsonl
                                S3: mỗi câu hỏi: question_idx, question, chunk_ids,
                                    claims [{text, chunk_id, score}] theo hạng đoạn rồi thứ tự trong đoạn (chưa gộp trùng)
    report_<split>_k<top>[_n<limit>].json   số liệu cho mốc 17/12: số claim, tỉ lệ nêu keyword, nguồn triple, tốc độ
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

from src.claims.pipeline import (
    COI_RANKS,
    CONFIGS,
    GRAPH_CONFIGS,
    TRIPLE_SOURCES,
    VARIANTS,
    answer,
    build_context,
    build_question_graph,
    choose_claims_of_interest,
    config_name,
    extract_claims,
    extract_triples,
    flat_summaries,
    graph_shape,
    keyword_rate,
    layer_summaries,
    question_claims,
    question_record,
    trial_summaries,
)
from src.baselines import select_passages
from src.data import QUESTION_FILES, load_split, read_jsonl, write_jsonl
from src.llm import CJK_TEXT, DEFAULT_MODEL

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)  # HuggingFace in mỗi yêu cầu HTTP ở mức INFO, làm ngập log

RANKINGS = {5: "retrieved_{split}.jsonl", 10: "runs/rerank_{split}.jsonl", "g": "retrieved_{split}.jsonl"}
MAX_MODEL_LEN = 8192  # Prompt 2 gồm cả đoạn lẫn danh sách claim lượt 1; giống baseline
EMB_MODEL = "BAAI/bge-m3"  # cùng model và cách nạp với scripts/run_retrieval.py
RERANK_MODEL = "BAAI/bge-reranker-v2-m3"
# s4-s9: vLLM chung GPU với bge-m3 và reranker (fp16, khoảng 1,1 GB mỗi model). Đo trên T4 (v7, 17/12): đặt 0,75 thì
# vLLM giữ thực tế 11,5 GB, còn 3 GB không đủ cho hai model phụ khi nạp. 0,70 vẫn để KV cache khoảng 3 GB (prompt
# dài nhất khoảng 3k token).
S49_VLLM_MEM = 0.70
AUX_BATCH = 16  # cỡ lô của bge-m3 và reranker khi chung GPU với vLLM (S3 chạy riêng thì dùng --batch-size)


def load_questions(data_dir: Path, split: str, limit: int | None) -> list[dict]:
    """Giống hệt scripts/run_baseline.py, để --limit 20 ra đúng 20 câu đã chạy baseline."""
    questions = load_split(data_dir, split)
    if limit:
        keep = set(random.Random(42).sample(range(len(questions)), limit))
        questions = [q for i, q in enumerate(questions) if i in keep]  # giữ thứ tự gốc
    return questions


def load_ranking(data_dir: Path, split: str, top: int | str, questions: list[dict]) -> dict[str, list[str]]:
    path = data_dir / RANKINGS[top].format(split=split)
    run = {r["question_idx"]: r["chunk_ids"][:5 if top == "g" else top] for r in read_jsonl(path)}
    missing = [q["question_idx"] for q in questions if q["question_idx"] not in run]
    if missing:
        raise SystemExit(f"{path} thiếu {len(missing)} câu hỏi, ví dụ {missing[:3]}")
    if top == "g":  # cùng hàm với baseline, kể cả phần cắt theo MAX_CONTEXT_CHARS, để khớp đúng B2g
        text_of = {c["chunk_id"]: c["text"] for c in read_jsonl(data_dir / "chunks.jsonl")}
        return {q["question_idx"]: select_passages("B2g", q, run, text_of, {})[0] for q in questions}
    short = [q["question_idx"] for q in questions if len(run[q["question_idx"]]) < top]
    if short:
        log.warning("%d câu có ít hơn %d đoạn trong %s", len(short), top, path)
    return {q["question_idx"]: run[q["question_idx"]] for q in questions}


def upsert(path: Path, rows: list[dict], key: str) -> int:
    """Gộp vào file JSONL đã có (bản mới thay bản cũ cùng khóa, thứ tự cũ giữ nguyên). Trả về số dòng của file."""
    merged = {r[key]: r for r in (read_jsonl(path) if path.exists() else [])}
    merged.update({r[key]: r for r in rows})
    return write_jsonl(merged.values(), path)


def detect_gpus() -> list[str]:
    """Mã các GPU dùng được: theo CUDA_VISIBLE_DEVICES nếu đã đặt, không thì theo nvidia-smi. Không gọi torch, để tiến
    trình chính không chiếm bộ nhớ GPU của worker."""
    vis = os.environ.get("CUDA_VISIBLE_DEVICES")
    if vis is not None:
        return [x.strip() for x in vis.split(",") if x.strip() and x.strip() != "-1"]
    try:
        out = subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    return [str(i) for i, line in enumerate(l for l in out.splitlines() if l.startswith("GPU "))]


def shard(items: list, n: int) -> list[list]:
    """Chia đều theo kiểu xen kẽ (phần tử i vào phần i mod n), bỏ phần rỗng."""
    return [part for part in (items[i::n] for i in range(n)) if part]


def _launch_workers(jobs: list[dict], gpus: list[str], log_prefix: Path) -> None:
    """Chạy mỗi việc ở một tiến trình riêng trên một GPU, chờ tất cả; tiến trình nào lỗi thì dừng, in cuối log của nó."""
    log_prefix.parent.mkdir(parents=True, exist_ok=True)
    procs = []
    for i, (job, gpu) in enumerate(zip(jobs, gpus)):
        job_path, log_path = Path(f"{log_prefix}_w{i}.json"), Path(f"{log_prefix}_w{i}.log")
        job_path.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
        log_f = log_path.open("w", encoding="utf-8")
        env = os.environ | {"CUDA_VISIBLE_DEVICES": gpu}
        cmd = [sys.executable, "-m", "scripts.run_claims", "--worker", str(job_path)]
        procs.append((subprocess.Popen(cmd, env=env, stdout=log_f, stderr=subprocess.STDOUT), log_f, log_path))
        log.info("Worker %d trên GPU %s: %d việc, log ở %s", i, gpu, len(job["items"]), log_path)
    failed = []
    for proc, log_f, log_path in procs:
        rc = proc.wait()
        log_f.close()
        if rc:
            failed.append((rc, log_path))
    for rc, log_path in failed:
        tail = log_path.read_text(encoding="utf-8", errors="replace")[-4000:]
        log.error("Worker lỗi (mã %d), cuối %s:\n%s", rc, log_path, tail)
    if failed:
        raise SystemExit(f"{len(failed)}/{len(procs)} worker lỗi; phần đã sinh vẫn nằm trong cache, chạy lại để tiếp")


def run_worker(job_path: Path) -> None:
    """Một worker: sinh output cho phần việc của mình bằng vLLM, ghi vào cache chung. Không ghi file kết quả."""
    from src.llm import LLM

    job = json.loads(job_path.read_text(encoding="utf-8"))
    model = job.get("model", DEFAULT_MODEL)
    if job["step"] == "s49":
        llm = LLM(model, cache_path=job["cache"], max_model_len=MAX_MODEL_LEN, gpu_memory_utilization=S49_VLLM_MEM)
        parts, speed = process_questions(set(job["items"]), job["split"], job["top"], job["variants"], job["configs"],
                                         job["suffix"], Path(job["data_dir"]), Path(job["claims_dir"]), llm,
                                         AuxModels(model), job["coi_rank"])
        write_jsonl(parts, Path(job["out"]))
        Path(job["out"]).with_suffix(".speed.json").write_text(json.dumps(speed), encoding="utf-8")
        log.info("Worker xong s49: %d câu. Cache: %s", len(job["items"]), llm.usage())
        return
    llm = LLM(model, cache_path=job["cache"], max_model_len=MAX_MODEL_LEN)
    if job["step"] in ("s1", "s12"):
        chunk_of = {c["chunk_id"]: c for c in read_jsonl(Path(job["data_dir"]) / "chunks.jsonl")}
        chunks = [chunk_of[c] for c in job["items"]]
        res = extract_claims(llm, chunks, tuple(job["variants"]))
        if job["step"] == "s12":
            # Sinh output cho claim của các đoạn của worker; tiến trình chính dựng triple (cả luật cuối) từ cache
            keyword_of: dict[str, str] = {}
            for v in job["variants"]:
                for c in chunks:
                    for t in res[v][c["chunk_id"]]["claims"]:
                        keyword_of.setdefault(t, c["keyword"])
            extract_triples(llm, list(keyword_of), keyword_of)
    else:
        keyword_of = dict(job["items"])
        extract_triples(llm, list(keyword_of), keyword_of)
    log.info("Worker xong %s: %d việc. Cache: %s", job["step"], len(job["items"]), llm.usage())


def measure(llm, step: str, fn, warm=None, own: bool = False):
    """Chạy fn, trả về (kết quả, số đo tốc độ). Token tính trên các lời gọi mới sinh (không tính phần lấy từ cache).
    warm: nếu có, chạy trước fn để sinh output song song (worker); thời gian và token tính cả phần này (đếm theo cache).
    own: chỉ đếm lời gọi do chính llm này sinh (llm.generated), dùng trong worker s4-s9: các worker cùng ghi một cache
    nên chênh lệch của cả bảng cache sẽ cộng lẫn phần của worker khác."""
    count = (lambda: dict(llm.generated)) if own else llm.usage
    before, t0 = count(), time.time()
    if warm:
        warm()
    res = fn()
    sec, after = time.time() - t0, count()
    new = {k: after[k] - before[k] for k in after}
    speed = {"seconds": round(sec, 1), "new_calls": new["calls"], "in_tokens": new["in_tokens"],
             "out_tokens": new["out_tokens"],
             "in_tok_per_s": round(new["in_tokens"] / sec, 1) if new["calls"] else None,
             "out_tok_per_s": round(new["out_tokens"] / sec, 1) if new["calls"] else None}
    log.info("%s: %s", step, speed)
    return res, speed


def run_s1(llm, chunks: list[dict], variants: list[str], claims_dir: Path, parallel=None) -> dict:
    """parallel: None (một tiến trình) hoặc hàm (step, items) -> None chạy worker trên nhiều GPU trước khi đọc cache."""
    warm = parallel and (lambda: parallel("s1", [c["chunk_id"] for c in chunks]))
    res, speed = measure(llm, "S1", lambda: extract_claims(llm, chunks, tuple(variants)), warm)
    kw_of = {c["chunk_id"]: c["keyword"] for c in chunks}
    report = {"speed": speed}
    for v in variants:
        recs = list(res[v].values())
        n = [len(r["claims"]) for r in recs]
        claims = [t for r in recs for t in r["claims"]]
        rates = [x for x in (keyword_rate(r["claims"], kw_of[r["chunk_id"]]) for r in recs) if x is not None]
        report[v] = {
            "chunks": len(recs), "claims": sum(n), "claims_per_chunk_mean": round(statistics.mean(n), 2),
            "claims_per_chunk_max": max(n), "chunks_without_claims": sum(x == 0 for x in n),
            "claims_from_gleaning": sum(len(r["claims"]) - r["n_p1"] for r in recs),
            "truncated_p1": sum(r["truncated_p1"] for r in recs), "truncated_p2": sum(r["truncated_p2"] for r in recs),
            "keyword_rate_mean_over_chunks": round(statistics.mean(rates), 3) if rates else None,
            "claims_with_cjk": sum(bool(CJK_TEXT.search(t)) for t in claims),
        }
        rows = upsert(claims_dir / f"claims_{v}.jsonl", recs, "chunk_id")
        log.info("S1 %s: %s (file có %d đoạn)", v, report[v], rows)
    return report


def run_s2(llm, chunks: list[dict], variants: list[str], claims_dir: Path, parallel=None) -> dict:
    keyword_of: dict[str, str] = {}
    for v in variants:
        claims_of = load_claims(claims_dir, v, [c["chunk_id"] for c in chunks])
        for c in chunks:  # keyword của đoạn nguồn đầu tiên (thứ tự đoạn của lượt chạy, rồi T trước không-T)
            for t in claims_of[c["chunk_id"]]["claims"]:
                keyword_of.setdefault(t, c["keyword"])
    warm = parallel and (lambda: parallel("s2", list(keyword_of.items())))
    res, speed = measure(llm, "S2", lambda: extract_triples(llm, list(keyword_of), keyword_of), warm)
    by_source = {s: sum(r["source"] == s for r in res.values()) for s in TRIPLE_SOURCES}
    report = {"speed": speed, "claims": len(res), "by_source": by_source,
              "fallback_share": round(1 - by_source["p6"] / len(res), 4) if res else None}
    rows = upsert(claims_dir / "triples.jsonl", list(res.values()), "claim")
    log.info("S2: %s (file có %d claim)", report, rows)
    if report["fallback_share"] and report["fallback_share"] > 0.10:
        log.warning("Hơn 10% claim phải xuống fallback: xem lại Prompt 6 trên val (README GĐ2, mục Rủi ro)")
    return report


def load_claims(claims_dir: Path, variant: str, chunk_ids: list[str]) -> dict[str, dict]:
    path = claims_dir / f"claims_{variant}.jsonl"
    have = {r["chunk_id"]: r for r in read_jsonl(path)} if path.exists() else {}
    missing = [c for c in chunk_ids if c not in have]
    if missing:
        raise SystemExit(f"{path}: thiếu claim của {len(missing)} đoạn (chạy --steps s1 trước), ví dụ {missing[:3]}")
    return have


class EmbStore:
    """Vector bge-m3 theo văn bản, lưu dồn qua các lượt chạy: chỉ mã hóa văn bản chưa có."""

    def __init__(self, base: Path):
        self.npy, self.idx = base.with_suffix(".npy"), base.with_suffix(".json")
        self.texts: list[str] = json.loads(self.idx.read_text(encoding="utf-8")) if self.idx.exists() else []
        self.emb = np.load(self.npy) if self.npy.exists() else None
        assert self.emb is None or len(self.emb) == len(self.texts), f"{self.npy} lệch với {self.idx}"

    def add(self, texts: list[str], encode) -> int:
        have = set(self.texts)
        new = [t for t in dict.fromkeys(texts) if t not in have]
        if new:
            vec = encode(new).astype(np.float16)
            self.emb = vec if self.emb is None else np.concatenate([self.emb, vec])
            self.texts += new
            self.npy.parent.mkdir(parents=True, exist_ok=True)
            np.save(self.npy, self.emb)
            self.idx.write_text(json.dumps(self.texts, ensure_ascii=False), encoding="utf-8")
        return len(new)


def run_s3(questions, ranking, variants, claims_dir: Path, split: str, top: int, suffix: str, batch_size: int) -> dict:
    import torch
    from sentence_transformers import SentenceTransformer

    assert torch.cuda.is_available(), "Cần GPU cho bge-m3 và reranker"
    chunk_ids = list(dict.fromkeys(c for q in questions for c in ranking[q["question_idx"]]))
    triples = {r["claim"]: r for r in read_jsonl(claims_dir / "triples.jsonl")} if (claims_dir / "triples.jsonl").exists() else {}
    per_variant = {}
    for v in variants:
        claims_of = load_claims(claims_dir, v, chunk_ids)
        per_variant[v] = {q["question_idx"]: question_claims(ranking[q["question_idx"]], claims_of) for q in questions}
    all_claims = list(dict.fromkeys(c["text"] for qc in per_variant.values() for cl in qc.values() for c in cl))
    missing = [c for c in all_claims if c not in triples]
    if missing:
        raise SystemExit(f"triples.jsonl thiếu {len(missing)} claim (chạy --steps s2 trước), ví dụ {missing[:2]}")
    entities = list(dict.fromkeys(e for c in all_claims for e in (triples[c]["subject"], triples[c]["object"])))

    t0 = time.time()
    embedder = SentenceTransformer(EMB_MODEL, device="cuda").half()
    embedder.max_seq_length = 512

    def encode(texts):
        return embedder.encode(texts, batch_size=batch_size, normalize_embeddings=True, convert_to_numpy=True,
                               show_progress_bar=False)

    new_claims = EmbStore(claims_dir / "emb" / "claims").add(all_claims, encode)
    new_ents = EmbStore(claims_dir / "emb" / "entities").add(entities, encode)
    t_emb = time.time() - t0
    del embedder
    torch.cuda.empty_cache()

    t0 = time.time()
    reranker = Reranker("cuda", batch_size)
    q_text = {q["question_idx"]: q["question"] for q in questions}
    pairs = list(dict.fromkeys((qi, c["text"]) for qc in per_variant.values() for qi, cl in qc.items() for c in cl))
    scores = reranker([(q_text[qi], t) for qi, t in pairs])
    score_of = {p: round(float(s), 6) for p, s in zip(pairs, scores)}
    t_rerank = time.time() - t0

    report = {"seconds_embed": round(t_emb, 1), "seconds_rerank": round(t_rerank, 1), "new_claim_vectors": new_claims,
              "new_entity_vectors": new_ents, "rerank_pairs": len(pairs)}
    for v in variants:
        rows = [{"question_idx": q["question_idx"], "question": q["question"], "chunk_ids": ranking[q["question_idx"]],
                 "claims": [c | {"score": score_of[(q["question_idx"], c["text"])]}
                            for c in per_variant[v][q["question_idx"]]]}
                for q in questions]
        path = claims_dir / f"question_claims_{v}_{split}_k{top}{suffix}.jsonl"
        write_jsonl(rows, path)
        n = [len(r["claims"]) for r in rows]
        report[v] = {"claims_per_question_mean": round(statistics.mean(n), 1), "claims_per_question_max": max(n),
                     "unique_claims_per_question_mean": round(statistics.mean(len({c["text"] for c in r["claims"]})
                                                                              for r in rows), 1)}
        log.info("S3 %s -> %s: %s", v, path, report[v])
    log.info("S3: %s", {k: x for k, x in report.items() if k not in variants})
    return report


class Reranker:
    """bge-reranker-v2-m3 gọi thẳng qua transformers (cách dùng trong model card), trả về LOGIT, không qua sigmoid.

    Lý do (v7, 17/12): model chạy fp16 mà áp sigmoid thì điểm sát 1 bị làm tròn về vài bậc của fp16; 200 điểm tóm tắt
    thử chỉ có 48 giá trị khác nhau, 51 điểm bằng đúng 1,0, nên thứ hạng claim of interest do quy tắc hòa điểm quyết
    định. Sigmoid đơn điệu nên logit giữ nguyên thứ tự mà không bão hòa. Dùng chung cho S3 và S6, cùng một thang điểm.
    Nạp trên CPU rồi đưa bản fp16 lên GPU (không giữ bản fp32 trên GPU cạnh vLLM). Cặp dài quá 1.024 token bị cắt.
    """

    def __init__(self, device: str, batch_size: int):
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        self.tok = AutoTokenizer.from_pretrained(RERANK_MODEL)
        model = AutoModelForSequenceClassification.from_pretrained(RERANK_MODEL)
        self.model = (model.half() if device == "cuda" else model).to(device).eval()
        self.device, self.batch_size = device, batch_size

    def __call__(self, pairs: list[tuple[str, str]]) -> list[float]:
        import torch

        out = [0.0] * len(pairs)
        order = sorted(range(len(pairs)), key=lambda i: len(pairs[i][0]) + len(pairs[i][1]))  # lô cùng cỡ, ít đệm
        with torch.inference_mode():
            for b in range(0, len(order), self.batch_size):
                idx = order[b:b + self.batch_size]
                enc = self.tok([pairs[i][0] for i in idx], [pairs[i][1] for i in idx], padding=True, truncation=True,
                               max_length=1024, return_tensors="pt").to(self.device)
                for i, x in zip(idx, self.model(**enc).logits.view(-1).float().tolist()):
                    out[i] = x
        return out


class AuxModels:
    """bge-m3, bge-reranker-v2-m3 và tokenizer của model sinh cho s4-s9. Nạp ở lần dùng đầu tiên, tức sau khi vLLM đã giữ phần
    VRAM của nó ở S5, trên GPU của tiến trình; không có GPU thì chạy CPU (chậm, chỉ để thử ở local). Model và cách nạp
    giống S3, để điểm reranker của tóm tắt thử cùng thang với điểm claim–câu hỏi."""

    def __init__(self, model: str = DEFAULT_MODEL, batch_size: int = AUX_BATCH):
        self.model, self.batch_size = model, batch_size
        self._emb = self._rer = self._tok = None

    @staticmethod
    def _device() -> str:
        import torch

        return "cuda" if torch.cuda.is_available() else "cpu"

    def embed(self, texts: list[str]) -> np.ndarray:
        if self._emb is None:
            from sentence_transformers import SentenceTransformer

            # Nạp trên CPU rồi mới đưa bản fp16 lên GPU: nạp thẳng lên GPU thì có lúc giữ bản fp32 (khoảng 2,2 GB)
            # và hết bộ nhớ cạnh vLLM (v7 ngày 17/12, top-10)
            self._emb = SentenceTransformer(EMB_MODEL, device="cpu")
            if self._device() == "cuda":
                self._emb.half().to("cuda")
            self._emb.max_seq_length = 512
        return self._emb.encode(texts, batch_size=self.batch_size, normalize_embeddings=True, convert_to_numpy=True,
                                show_progress_bar=False).astype(np.float32)

    def rerank(self, pairs: list[tuple[str, str]]) -> list[float]:
        if not pairs:
            return []
        if self._rer is None:
            self._rer = Reranker(self._device(), self.batch_size)
        return self._rer(pairs)

    def n_tokens(self, text: str) -> int:
        if self._tok is None:
            from transformers import AutoTokenizer

            self._tok = AutoTokenizer.from_pretrained(self.model)
        return len(self._tok.encode(text, add_special_tokens=False))


def vec_lookup(store: EmbStore):
    """Hàm tra vector đã lưu ở S3 theo văn bản (float32); thiếu văn bản nào thì dừng, báo chạy s3 trước."""
    pos = {t: i for i, t in enumerate(store.texts)}

    def get(texts: list[str]) -> np.ndarray:
        missing = [t for t in texts if t not in pos]
        if missing:
            raise SystemExit(f"{store.npy}: thiếu vector của {len(missing)} văn bản (chạy --steps s3 trước), "
                             f"ví dụ {missing[:2]}")
        return store.emb[[pos[t] for t in texts]].astype(np.float32)

    return get


def process_questions(qids: set[str], split: str, top: int, variants: list[str], configs: list[str], suffix: str,
                      data_dir: Path, claims_dir: Path, llm, aux, coi_rank: str = "trial") -> tuple[list[dict], dict]:
    """S4–S9 cho các câu hỏi có question_idx trong qids; câu hỏi của mọi bản prompt gom chung trong từng lần gọi LLM.

    aux: đối tượng có embed, rerank, n_tokens (AuxModels, hoặc bản giả trong test). Trả về (các phần kết quả, mỗi phần
    một cặp (bản prompt, câu hỏi): câu trả lời, bản ghi đồ thị và hình dạng đồ thị; số đo tốc độ từng bước).
    """
    triple_of = {r["claim"]: r for r in read_jsonl(claims_dir / "triples.jsonl")}
    claim_vec = vec_lookup(EmbStore(claims_dir / "emb" / "claims"))
    entity_vec = vec_lookup(EmbStore(claims_dir / "emb" / "entities"))
    speed: dict[str, dict] = {}

    t0 = time.time()
    states = []
    for v in variants:
        path = claims_dir / f"question_claims_{v}_{split}_k{top}{suffix}.jsonl"
        if not path.exists():
            raise SystemExit(f"Thiếu {path} (chạy --steps s3 với cùng --split --top --limit trước)")
        rows = [r for r in read_jsonl(path) if r["question_idx"] in qids]
        if len(rows) != len(qids):
            raise SystemExit(f"{path} có {len(rows)}/{len(qids)} câu cần chạy (chạy lại --steps s3)")
        states += [build_question_graph(r, triple_of, claim_vec, entity_vec) | {"variant": v} for r in rows]
    speed["S4"] = {"seconds": round(time.time() - t0, 1)}
    log.info("S4: %d đồ thị (%d bản prompt) trong %.1f giây", len(states), len(variants), speed["S4"]["seconds"])

    if any(c != "A1" for c in configs):
        if coi_rank == "trial":
            _, speed["S5"] = measure(llm, "S5 tóm tắt thử", lambda: trial_summaries(llm, states), own=True)
        t0 = time.time()
        choose_claims_of_interest(states, aux.rerank, coi_rank)
        speed["S6_S7"] = {"seconds": round(time.time() - t0, 1)}
        log.info("S6–S7: %s", speed["S6_S7"])
    if {"Full", "H"} & set(configs):
        _, speed["S8"] = measure(llm, "S8 tóm tắt theo tầng",
                                 lambda: layer_summaries(llm, states, aux.n_tokens, aux.embed, aux.rerank), own=True)
    if "A2" in configs:
        _, speed["A2"] = measure(llm, "A2 tóm tắt phẳng", lambda: flat_summaries(llm, states), own=True)

    top1 = {}
    if {"Full", "H"} & set(configs):
        need = {s["chunk_ids"][0] for s in states}
        top1 = {c["chunk_id"]: c["text"] for c in read_jsonl(data_dir / "chunks.jsonl") if c["chunk_id"] in need}
    jobs = [(s, c) for s in states for c in configs]
    contexts = [build_context(s, c, top1.get(s["chunk_ids"][0], "")) for s, c in jobs]
    preds, speed["S9"] = measure(llm, "S9 trả lời", lambda: answer(llm, [s["question"] for s, _ in jobs], contexts), own=True)

    # Tín hiệu cho R (README GĐ2, bảng cấu hình): điểm reranker của câu hỏi với nội dung Full (các tóm tắt nối lại, không
    # đánh số) và với đoạn top-1 của B2. Tính ngay ở đây để lượt val có đủ dữ liệu chốt quy tắc R mà không chạy lại.
    r_signals = {}
    if top1:
        full_text = {id(s): "\n\n".join(s["summaries"][k] for k in s["claims_of_interest"]) for s in states}
        pairs = [(s["question"], t) for s in states for t in (full_text[id(s)], top1[s["chunk_ids"][0]]) if t]
        score = iter(aux.rerank(pairs))
        for s in states:
            r_signals[id(s)] = {"full_score": round(next(score), 6) if full_text[id(s)] else None,
                                "top1_score": round(next(score), 6)}

    parts = {id(s): {"variant": s["variant"], "question_idx": s["question_idx"], "shape": graph_shape(s),
                     "answers": {}, "records": {}, "r_signals": r_signals.get(id(s))} for s in states}
    for (s, c), ctx, pred in zip(jobs, contexts, preds):
        part = parts[id(s)]
        part["answers"][c] = {"chunk_ids": s["chunk_ids"], "context": ctx, "prediction": pred}
        if c in GRAPH_CONFIGS:
            part["records"][c] = question_record(s, c, config_name(c, top, s["variant"], coi_rank))
    return list(parts.values()), speed


def _stats(xs: list) -> dict | None:
    return {"mean": round(statistics.mean(xs), 2), "median": statistics.median(xs), "max": max(xs)} if xs else None


def write_s49(parts: list[dict], questions: list[dict], split: str, top: int, suffix: str, variants: list[str],
              configs: list[str], out_dir: Path, speed: dict, coi_rank: str = "trial") -> dict:
    """Ghi câu trả lời (cùng trường với baseline, theo thứ tự câu hỏi) và file đồ thị; trả về mục s4_s9 của báo cáo."""
    got = {(p["variant"], p["question_idx"]): p for p in parts}
    missing = [(v, q["question_idx"]) for v in variants for q in questions if (v, q["question_idx"]) not in got]
    if missing:
        raise SystemExit(f"Thiếu kết quả của {len(missing)} câu, ví dụ {missing[:3]}")
    report: dict = {"speed": speed}
    for v in variants:
        ps = [got[(v, q["question_idx"])] for q in questions]
        for c in configs:
            name = config_name(c, top, v, coi_rank)
            rows = [{"question_idx": q["question_idx"], "topic": q["topic"], "question": q["question"],
                     "reference": q["answer"], "config": name, **p["answers"][c]} for q, p in zip(questions, ps)]
            path = out_dir / f"{name}_{split}{suffix}.jsonl"
            write_jsonl(rows, path)
            lens = [len(r["prediction"]) for r in rows]
            ctx = [len(r["context"]) for r in rows if r["context"] is not None]
            report.setdefault("answers", {})[name] = {
                "file": str(path), "prediction_chars": _stats(lens), "empty": sum(n == 0 for n in lens),
                "cjk": sum(bool(CJK_TEXT.search(r["prediction"])) for r in rows),
                "context_chars": _stats(ctx), "no_context": len(rows) - len(ctx)}
            if c in GRAPH_CONFIGS:
                gpath = out_dir / "graphs" / f"{name}_{split}{suffix}.jsonl"
                write_jsonl([p["records"][c] for p in ps], gpath)
            log.info("%-10s -> %s: %s", name, path, report["answers"][name])
        if ps and ps[0]["r_signals"] is not None:
            name = config_name("Full", top, v, coi_rank)
            write_jsonl([{"question_idx": q["question_idx"], "config": name, **p["r_signals"]}
                         for q, p in zip(questions, ps)], out_dir / "claims" / f"r_signals_{name}_{split}{suffix}.jsonl")
        sh = [p["shape"] for p in ps]
        coi = [x["claims_of_interest"] for x in sh]
        report[v + ("-q" if coi_rank == "s3" else "")] = {
            "raw_claims": _stats([x["raw_claims"] for x in sh]), "claims_after_dedup": _stats([x["claims"] for x in sh]),
            "merged_duplicates": sum(x["raw_claims"] - x["claims"] for x in sh),
            "nodes": _stats([x["nodes"] for x in sh]), "edges": _stats([x["edges"] for x in sh]),
            "max_node_degree": _stats([x["max_node_degree"] for x in sh]),
            "claims_of_interest": _stats(coi), "questions_with_at_most_2_coi": sum(n <= 2 for n in coi),
            "depth": _stats([d for x in sh for d in x["depth"]]),
            "layer1": _stats([n for x in sh for n in x["layer1"]]),
            "component": _stats([n for x in sh for n in x["component"]]),
            "compressed_questions": sum(x["compressed"] for x in sh),
        }
        log.info("Đồ thị %s (claim of interest xếp theo %s): %s", v, coi_rank, report[v + ("-q" if coi_rank == "s3" else "")])
        if coi and sum(n <= 2 for n in coi) > len(coi) / 2:
            log.warning("Đa số câu chỉ có 1–2 claim of interest: có thể có nút trung tâm (README GĐ2, mốc 17/12)")
    return report


def run_s49(questions: list[dict], args, gpus: list[str], suffix: str, claims_dir: Path) -> dict:
    """s4-s9: nhiều GPU thì chia câu hỏi cho mỗi GPU một worker (vLLM + bge-m3 + reranker trên cùng GPU); một GPU thì
    chạy trong tiến trình chính."""
    qids = [q["question_idx"] for q in questions]
    common = {"split": args.split, "top": args.top, "variants": args.variants, "configs": args.configs,
              "suffix": suffix, "data_dir": str(args.data_dir), "claims_dir": str(claims_dir), "coi_rank": args.coi_rank,
              "model": args.model}
    if len(gpus) > 1:
        # Tên file phần/log của worker phân biệt mọi tham số của lượt (v11: lượt noT ghi đè log worker của lượt T)
        prefix = claims_dir / "workers" / f"s49_{args.split}_k{args.top}{suffix}_{'_'.join(args.variants)}_{args.coi_rank}"
        jobs = [{"step": "s49", "items": part, "cache": str(args.cache), "out": f"{prefix}_w{i}.parts.jsonl", **common}
                for i, part in enumerate(shard(qids, len(gpus)))]
        t0 = time.time()
        _launch_workers(jobs, gpus[: len(jobs)], prefix)
        parts = [p for j in jobs for p in read_jsonl(Path(j["out"]))]
        speed = {"seconds": round(time.time() - t0, 1), "workers": [
            json.loads(Path(j["out"]).with_suffix(".speed.json").read_text(encoding="utf-8")) for j in jobs]}
    else:
        from src.llm import LLM

        llm = LLM(args.model, cache_path=args.cache, cache_only=args.cache_only, max_model_len=MAX_MODEL_LEN,
                  gpu_memory_utilization=S49_VLLM_MEM, tensor_parallel_size=args.tensor_parallel)
        t0 = time.time()
        parts, speed = process_questions(set(qids), args.split, args.top, args.variants, args.configs, suffix,
                                         args.data_dir, claims_dir, llm, AuxModels(args.model), args.coi_rank)
        speed["seconds"] = round(time.time() - t0, 1)
        log.info("Cache: %s", llm.usage())
    return write_s49(parts, questions, args.split, args.top, suffix, args.variants, args.configs, args.out_dir, speed,
                     args.coi_rank)


def main() -> None:
    p = argparse.ArgumentParser(description="CLAIMS S1–S3.", formatter_class=argparse.RawDescriptionHelpFormatter,
                                epilog=__doc__)
    p.add_argument("--data-dir", type=Path, default=Path("data"))
    p.add_argument("--out-dir", type=Path, default=Path("outputs"))
    p.add_argument("--cache", type=Path, default=Path("outputs/llm_cache.sqlite"))
    p.add_argument("--split", choices=list(QUESTION_FILES), default="val")
    p.add_argument("--model", default=DEFAULT_MODEL, help="Model vLLM (GĐ6 khối M). Claim gộp theo chunk_id và triple theo "
                   "văn bản claim, nên model khác BẮT BUỘC dùng --out-dir và --cache riêng.")
    p.add_argument("--top", type=lambda s: s if s == "g" else int(s), choices=list(RANKINGS), default=5,
                   help="5 (B2), 10 (B2-10) hoặc g (đoạn của B2g, chỉ multihop).")
    p.add_argument("--variants", nargs="+", choices=VARIANTS, default=list(VARIANTS),
                   help="Bản Prompt 1/2: T (neo tiêu đề) và noT (ablation, chỉ chạy trên val).")
    p.add_argument("--steps", nargs="+", choices=("s1", "s2", "s3", "s4-s9"), default=["s1", "s2"])
    p.add_argument("--configs", nargs="+", choices=CONFIGS, default=list(CONFIGS),
                   help="Cấu hình CLAIMS cho s4-s9 (A1 chỉ claim, A2 tóm tắt phẳng, Full theo tầng, H = Full + đoạn top-1).")
    p.add_argument("--coi-rank", choices=COI_RANKS, default="trial",
                   help="s4-s9: xếp claim of interest theo tóm tắt thử (trial, bài báo) hoặc điểm S3 (s3, ra Full-q, H-q).")
    p.add_argument("--limit", type=int, help="Chỉ chạy N câu lấy ngẫu nhiên (seed 42, giống run_baseline).")
    p.add_argument("--cache-only", action="store_true", help="Không gọi model; thiếu cache thì báo lỗi (dùng ở local).")
    p.add_argument("--batch-size", type=int, default=64, help="Cỡ lô của bge-m3 và reranker (S3).")
    p.add_argument("--gpus", default="auto",
                   help="Số GPU cho S1, S2: auto (mọi GPU thấy được) hoặc một số; 1 = chạy trong tiến trình chính.")
    p.add_argument("--tensor-parallel", type=int, default=1, help="Trải MỘT model lên N GPU trong tiến trình chính, thay vì mỗi "
                   "GPU một worker; cho model không vừa một T4 (GĐ6(2) khối C, 14B). Áp dụng cho mọi bước gọi LLM.")
    p.add_argument("--worker", type=Path, help=argparse.SUPPRESS)  # nội bộ: một worker của --gpus
    args = p.parse_args()
    if args.worker:
        run_worker(args.worker)
        return
    if args.model != DEFAULT_MODEL and args.out_dir == Path("outputs"):
        p.error("model khác phải dùng --out-dir riêng, nếu không claim của hai model trộn vào nhau")
    if args.top == "g" and args.split != "multihop":
        p.error("--top g chỉ chạy được với --split multihop")
    for alone in ("s3", "s4-s9"):
        if alone in args.steps and len(args.steps) > 1:
            p.error(f"{alone} chạy ở tiến trình riêng (vLLM giữ VRAM tới khi tiến trình kết thúc): gọi lại với "
                    f"--steps {alone}")

    questions = load_questions(args.data_dir, args.split, args.limit)
    ranking = load_ranking(args.data_dir, args.split, args.top, questions)
    chunk_ids = list(dict.fromkeys(c for q in questions for c in ranking[q["question_idx"]]))
    claims_dir = args.out_dir / "claims"
    suffix = f"_n{args.limit}" if args.limit else ""
    log.info("%s, top-%s: %d câu, %d đoạn khác nhau, bản %s, bước %s", args.split, args.top, len(questions),
             len(chunk_ids), args.variants, args.steps)

    report_path = claims_dir / f"report_{args.split}_k{args.top}{suffix}.json"
    report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else {}
    report |= {"split": args.split, "top": args.top, "questions": len(questions), "chunks": len(chunk_ids)}

    gpus = [] if args.cache_only else detect_gpus()
    if args.gpus != "auto":
        if not args.gpus.isdigit() or int(args.gpus) < 1:
            p.error("--gpus phải là auto hoặc số nguyên >= 1")
        gpus = gpus[: int(args.gpus)]
    if args.tensor_parallel > 1 and not args.cache_only and "s3" not in args.steps:  # S3 không gọi LLM
        if len(gpus) < args.tensor_parallel:
            p.error(f"--tensor-parallel {args.tensor_parallel} nhưng chỉ thấy {len(gpus)} GPU")
        gpus = []  # không chia worker

    if "s3" in args.steps:
        report["s3"] = run_s3(questions, ranking, args.variants, claims_dir, args.split, args.top, suffix,
                              args.batch_size)
    elif "s4-s9" in args.steps:
        log.info("s4-s9: cấu hình %s, %s", args.configs,
                 f"chia {len(gpus)} worker" if len(gpus) > 1 else "chạy trong tiến trình chính")
        res = run_s49(questions, args, gpus, suffix, claims_dir)
        # Lượt T và lượt noT cùng top ghi chung một file báo cáo: gộp theo bản prompt, không ghi đè
        s49 = report.setdefault("s4_s9", {})
        s49.setdefault("answers", {}).update(res.pop("answers", {}))
        s49.setdefault("speed", {})["_".join(args.variants) + ("-q" if args.coi_rank == "s3" else "")] = \
            res.pop("speed") | {"gpus": len(gpus) or args.tensor_parallel}
        s49.update(res)
    else:
        from src.llm import LLM

        chunk_of = {c["chunk_id"]: c for c in read_jsonl(args.data_dir / "chunks.jsonl")}
        chunks = [chunk_of[c] for c in chunk_ids]
        parallel = None
        if len(gpus) > 1:
            def parallel(step, items):  # noqa: E306
                parts = shard(items, len(gpus))
                jobs = [{"step": step, "items": part, "variants": args.variants, "cache": str(args.cache),
                         "data_dir": str(args.data_dir), "model": args.model} for part in parts]
                _launch_workers(jobs, gpus[: len(parts)],
                                claims_dir / "workers" / f"{step}_{args.split}_k{args.top}{suffix}")
        log.info("s1, s2: %s", f"chia {len(gpus)} worker, GPU {gpus}" if parallel else
                 f"chạy trong tiến trình chính, model trải {args.tensor_parallel} GPU")
        # Có worker thì tiến trình chính chỉ đọc cache: mọi output đều do worker sinh
        llm = LLM(args.model, cache_path=args.cache, cache_only=args.cache_only or parallel is not None, max_model_len=MAX_MODEL_LEN,
                  tensor_parallel_size=args.tensor_parallel)
        if parallel and {"s1", "s2"} <= set(args.steps):
            # Một lượt worker cho cả S1 và S2; tốc độ ghi ở s12_speed, S1 và S2 sau đó chỉ đọc cache
            _, report["s12_speed"] = measure(llm, "S1+S2 (worker)", lambda: parallel("s12", chunk_ids))
            parallel = None
        if "s1" in args.steps:
            report["s1"] = run_s1(llm, chunks, args.variants, claims_dir, parallel)
        if "s2" in args.steps:
            report["s2"] = run_s2(llm, chunks, args.variants, claims_dir, parallel)
        report["gpus"] = len(gpus) or args.tensor_parallel
        log.info("Cache: %s", llm.usage())

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    log.info("Báo cáo: %s", report_path)


if __name__ == "__main__":
    main()
