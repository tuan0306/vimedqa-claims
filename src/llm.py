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
import re
import sqlite3
import time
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
        # Lời gọi và token do CHÍNH đối tượng này sinh (usage() đếm cả bảng cache, gồm phần tiến trình khác ghi vào)
        self.generated = {"calls": 0, "in_tokens": 0, "out_tokens": 0}
        Path(cache_path).parent.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(cache_path, timeout=60)
        # Đổi sang WAL cần khóa độc quyền và không chờ theo timeout: 2 worker mở cùng lúc thì một bên
        # nhận "database is locked" ngay (test CI chập chờn 18/12), nên thử lại.
        for attempt in range(50):
            try:
                self._db.execute("PRAGMA journal_mode=WAL")
                break
            except sqlite3.OperationalError as e:
                if "locked" not in str(e) or attempt == 49:
                    raise
                time.sleep(0.2)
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
        convs, params, keys = self._prepare(prompts, max_tokens, temperature, system)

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
            self.generated["calls"] += len(rows)
            self.generated["in_tokens"] += sum(r[5] for r in rows)
            self.generated["out_tokens"] += sum(r[6] for r in rows)
        return [found[k] for k in keys]

    def token_counts(
        self,
        prompts: list[str],
        max_tokens: int = 512,
        temperature: float = 0.0,
        system: str = SYSTEM_PROMPT,
    ) -> list[tuple[int, int] | None]:
        """(số token vào, số token ra) đã lưu trong cache cho từng prompt, None nếu chưa có. Cùng tham số với generate().

        Dùng để biết output nào dừng vì chạm max_tokens (bị cắt) và để đo tốc độ sinh thật.
        """
        _, _, keys = self._prepare(prompts, max_tokens, temperature, system)
        found = {}
        uniq = list(set(keys))
        for i in range(0, len(uniq), 500):  # giới hạn số tham số của SQLite
            chunk = uniq[i : i + 500]
            q = f"SELECT key, in_tokens, out_tokens FROM cache WHERE key IN ({','.join('?' * len(chunk))})"
            found.update({k: (n_in, n_out) for k, n_in, n_out in self._db.execute(q, chunk)})
        return [found.get(k) for k in keys]

    def usage(self) -> dict:
        """Tổng số lời gọi và token trong cache, để báo cáo chi phí."""
        n, n_in, n_out = self._db.execute(
            "SELECT COUNT(*), COALESCE(SUM(in_tokens), 0), COALESCE(SUM(out_tokens), 0) FROM cache WHERE model = ?",
            (self.model,),
        ).fetchone()
        return {"calls": n, "in_tokens": n_in, "out_tokens": n_out}

    def _prepare(self, prompts: list[str], max_tokens: int, temperature: float, system: str):
        convs = [[{"role": "system", "content": system}, {"role": "user", "content": p}] for p in prompts]
        # cjk: cách backend xử lý câu lẫn chữ CJK (xem fix_cjk); đổi cách xử lý thì phải đổi giá trị để không đọc nhầm cache cũ
        params = {"max_tokens": max_tokens, "temperature": temperature, "cjk": "retry_vi_sample4_then_cut"}
        return convs, params, [self._key(c, params) for c in convs]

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


# Chữ Hán, kana, dấu câu CJK, Hangul (U+3000–U+D7FF) và dấu câu toàn khổ như ，：？ (U+F000–U+FFFF).
# Tiếng Việt không có ký tự nào trong các khoảng này. chr() để regex trong file chỉ có ASCII.
CJK_TEXT = re.compile(f"[{chr(0x3000)}-{chr(0xD7FF)}{chr(0xF000)}-{chr(0xFFFF)}]")
VI_ONLY = "\n\nLưu ý: chỉ viết bằng tiếng Việt, không dùng chữ Hán hay bất kỳ ngôn ngữ nào khác."


def fix_cjk(convs: list[Messages], results: list[tuple[str, int, int]], sample: Callable) -> list[tuple[str, int, int]]:
    """Qwen2.5 hay chuyển sang tiếng Trung giữa câu tiếng Việt (val 09/12: 11/500 câu trả lời, vd "tiền史").

    Câu nào có chữ CJK thì sinh lại: cuối prompt thêm VI_ONLY, lấy nhiều mẫu (sample trả về danh sách ứng viên cho mỗi
    hội thoại, lấy mẫu có seed nên vẫn tái lập), chọn ứng viên đầu tiên không có CJK; không có thì cắt ứng viên đầu
    từ chữ CJK đầu tiên. Chỉ greedy + dặn thêm thì sửa được 3/11 (lần chạy 09/12), vì sau "tiền" model gần như chắc
    chắn chọn 史. Không cấm token trong vLLM: logit_bias và allowed_token_ids đều làm EngineCore chết trên T4 (vLLM 0.34).
    """
    redo = [i for i, (text, _, _) in enumerate(results) if CJK_TEXT.search(text)]
    if not redo:
        return results
    print(f"Sinh lại {len(redo)}/{len(results)} câu có chữ CJK (dặn chỉ viết tiếng Việt, lấy nhiều mẫu)", flush=True)
    retry = [c[:-1] + [{**c[-1], "content": c[-1]["content"] + VI_ONLY}] for c in (convs[i] for i in redo)]
    out, cut = list(results), 0
    for i, cands in zip(redo, sample(retry)):
        ok = [c for c in cands if not CJK_TEXT.search(c[0])]
        if ok:
            out[i] = ok[0]
        else:
            cut += 1
            text, n_in, n_out = cands[0]
            out[i] = (text[: CJK_TEXT.search(text).start()].rstrip(), n_in, n_out)
    print(f"Sinh lại vẫn còn CJK, phải cắt: {cut}/{len(redo)} câu", flush=True)
    return out


# Sinh lại câu có CJK: số mẫu và nhiệt độ. Seed cố định để tái lập (cache vẫn là bản gốc, xem experiment_plan).
RETRY_SAMPLING = {"n": 4, "temperature": 0.7, "seed": 42}


def _vllm_backend(model: str, engine_kwargs: dict) -> Backend:
    from vllm import LLM as VLLM, SamplingParams  # chỉ import trên máy có GPU

    engine = VLLM(model=model, **engine_kwargs)

    def run(convs: list[Messages], max_tokens: int, temperature: float):
        def gen(cs, **kw):
            params = {"temperature": temperature, "max_tokens": max_tokens, **kw}
            outs = engine.chat(cs, SamplingParams(**params))
            return [[(c.text, len(o.prompt_token_ids), len(c.token_ids)) for c in o.outputs] for o in outs]

        return fix_cjk(convs, [c[0] for c in gen(convs)], lambda cs: gen(cs, **RETRY_SAMPLING))

    return run
