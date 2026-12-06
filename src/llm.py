"""Gọi LLM theo batch, có cache SQLite.

Dùng:
    from src.llm import LLM
    llm = LLM()                                   # trên Kaggle: nạp vLLM khi cần
    answers = llm.generate(["Câu hỏi 1", "Câu hỏi 2"], max_tokens=256)

    llm = LLM(cache_only=True)                    # ở local: chỉ đọc cache tải từ Kaggle

Mọi lời gọi của một bước pipeline phải gom vào MỘT lần generate() để vLLM batch.
Chạy 2 GPU: chạy 2 tiến trình (CUDA_VISIBLE_DEVICES=0 và =1), mỗi tiến trình một nửa số câu,
dùng chung một file cache (SQLite ở chế độ WAL chịu được 2 tiến trình ghi).
"""

import hashlib
import json
import sqlite3
from collections.abc import Callable
from pathlib import Path

DEFAULT_MODEL = "Qwen/Qwen2.5-7B-Instruct-AWQ"
SYSTEM_PROMPT = "Bạn là trợ lý y khoa, trả lời bằng tiếng Việt."
# Cấu hình đã chạy được trên Kaggle T4 (xem docs/experiment_plan.md, "Số đo tốc độ")
DEFAULT_ENGINE_KWARGS = {
    "quantization": "awq",
    "dtype": "half",  # T4 không hỗ trợ bfloat16
    "max_model_len": 4096,
    "gpu_memory_utilization": 0.90,
    "seed": 42,
}

Messages = list[dict]
# Backend nhận danh sách hội thoại, trả về (text, số token vào, số token ra) cho từng hội thoại.
Backend = Callable[[list[Messages], int, float], list[tuple[str, int, int]]]


class CacheMiss(RuntimeError):
    pass


class LLM:
    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        cache_path: str | Path = "outputs/llm_cache.sqlite",
        cache_only: bool = False,
        backend: Backend | None = None,
        **engine_kwargs,
    ):
        self.model = model
        self.cache_only = cache_only
        self._backend = backend
        self._engine_kwargs = {**DEFAULT_ENGINE_KWARGS, **engine_kwargs}
        Path(cache_path).parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(cache_path, timeout=60)
        self._db.execute("PRAGMA journal_mode=WAL")
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS cache ("
            "key TEXT PRIMARY KEY, model TEXT, messages TEXT, params TEXT, "
            "output TEXT, in_tokens INTEGER, out_tokens INTEGER)"
        )

    def generate(
        self,
        prompts: list[str],
        max_tokens: int = 512,
        temperature: float = 0.0,
        system: str = SYSTEM_PROMPT,
    ) -> list[str]:
        """Trả về câu trả lời theo đúng thứ tự prompts. Chỉ sinh những prompt chưa có trong cache."""
        convs = [[{"role": "system", "content": system}, {"role": "user", "content": p}] for p in prompts]
        params = {"max_tokens": max_tokens, "temperature": temperature}
        keys = [self._key(c, params) for c in convs]

        found = self._lookup(set(keys))
        # Prompt trùng nhau trong cùng một lần gọi chỉ sinh một lần
        missing = {k: c for k, c in zip(keys, convs) if k not in found}
        if missing:
            if self.cache_only:
                raise CacheMiss(f"{len(missing)}/{len(set(keys))} prompt chưa có trong cache (cache_only=True)")
            results = self._get_backend()(list(missing.values()), max_tokens, temperature)
            rows = [
                (k, self.model, json.dumps(c, ensure_ascii=False), json.dumps(params), text, n_in, n_out)
                for (k, c), (text, n_in, n_out) in zip(missing.items(), results)
            ]
            with self._db:
                self._db.executemany("INSERT OR REPLACE INTO cache VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
            found.update({r[0]: r[4] for r in rows})
        return [found[k] for k in keys]

    def usage(self) -> dict:
        """Tổng số lời gọi và token trong cache, để báo cáo chi phí."""
        n, n_in, n_out = self._db.execute(
            "SELECT COUNT(*), COALESCE(SUM(in_tokens), 0), COALESCE(SUM(out_tokens), 0) FROM cache WHERE model = ?",
            (self.model,),
        ).fetchone()
        return {"calls": n, "in_tokens": n_in, "out_tokens": n_out}

    def _key(self, conv: Messages, params: dict) -> str:
        payload = json.dumps([self.model, conv, params], ensure_ascii=False, sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def _lookup(self, keys: set[str]) -> dict[str, str]:
        found = {}
        keys = list(keys)
        for i in range(0, len(keys), 500):  # giới hạn số tham số của SQLite
            chunk = keys[i : i + 500]
            q = f"SELECT key, output FROM cache WHERE key IN ({','.join('?' * len(chunk))})"
            found.update(self._db.execute(q, chunk).fetchall())
        return found

    def _get_backend(self) -> Backend:
        if self._backend is None:
            self._backend = _vllm_backend(self.model, self._engine_kwargs)
        return self._backend


def _vllm_backend(model: str, engine_kwargs: dict) -> Backend:
    from vllm import LLM as VLLM, SamplingParams  # chỉ import trên máy có GPU

    engine = VLLM(model=model, **engine_kwargs)

    def run(convs: list[Messages], max_tokens: int, temperature: float):
        outs = engine.chat(convs, SamplingParams(temperature=temperature, max_tokens=max_tokens))
        return [(o.outputs[0].text, len(o.prompt_token_ids), len(o.outputs[0].token_ids)) for o in outs]

    return run
