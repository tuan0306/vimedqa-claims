"""Sinh demo.ipynb ở gốc repo: demo hỏi đáp y khoa (truy xuất, Mention-Hop, trả lời kèm nguồn, so sánh với CLAIMS).

Notebook lấy code từ repo công khai (git clone). Lệnh dưới ghi bản chưa có kết quả chạy:
    python -m scripts.make_notebook_demo
"""

from scripts.notebook_utils import REPO, Notebook

OUT = REPO / "demo.ipynb"


def main() -> None:
    nb = Notebook()
    nb.md(r"""
# Demo: hỏi đáp y khoa tiếng Việt có dẫn nguồn

Gõ một câu hỏi y khoa, hệ thống tìm trong 2.665 bài viết của youmed.vn, trả lời bằng tiếng Việt và cho xem đúng những đoạn đã dùng.

| Bước | Việc làm |
|---|---|
| 1. Tìm | BM25 + bge-m3, gộp bằng RRF, xếp lại bằng bge-reranker, giữ 5 đoạn |
| 2. Lấy thêm (Mention-Hop) | Tách claim từ 5 đoạn, tìm tên bài khác được nhắc tới, thêm tối đa 3 đoạn của các bài đó |
| 3. Trả lời | Qwen2.5-7B-Instruct đọc các đoạn **nguyên văn** |
| So sánh (tùy chọn) | CLAIMS: dựng đồ thị tri thức cục bộ từ claim, tóm tắt theo từng tầng, trả lời từ bản tóm tắt |

**Cách chạy:** mở trên Kaggle (GPU T4 x2, Internet On) hoặc Colab (GPU T4), bấm **Run All**. Không cần tải thêm file nào. Giao diện để gõ câu hỏi nằm ở mục 5.

> Demo phục vụ đồ án môn học, **không thay cho lời khuyên của bác sĩ**. Hệ thống có thể trả lời sai; luôn đọc đoạn nguồn kèm theo.
""")
    nb.md("## 1. Cài đặt")
    nb.code(r"""
import os
os.environ["JAX_PLATFORMS"] = "cpu"  # JAX có sẵn trên Kaggle giữ CUDA, vLLM không khởi tạo được
os.environ["VLLM_LOGGING_LEVEL"] = "ERROR"
!pip -q install "vllm==0.34.0" "nvidia-cutlass-dsl==4.8.0" bm25s gradio 2>&1 | tail -3
import site
for _p in site.getsitepackages():
    site.addsitedir(_p)
!nvidia-smi -L
""")
    nb.md("## 2. Code của đồ án\n\nLấy từ repo của nhóm, dùng đúng code đã chạy thực nghiệm.")
    nb.code(r"""
import subprocess
import sys
if not os.path.isdir("src/claims"):  # chưa đứng trong thư mục đồ án
    if not os.path.isdir("vimedqa-claims"):
        subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/tuan0306/vimedqa-claims"], check=True)
    os.chdir("vimedqa-claims")
sys.path.insert(0, os.getcwd())
print("Thư mục code:", os.getcwd())
""")
    nb.md("## 3. Nạp kho bài viết và model\n\nChỉ chạy một lần: chia đoạn kho bài, tính vector cho mọi đoạn, nạp LLM. Trên Colab với một GPU T4 mất khoảng 15 phút.")
    nb.code(r"""
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import torch
from datasets import load_dataset
from IPython.display import clear_output
from sentence_transformers import SentenceTransformer

from scripts.run_claims import EMB_MODEL, MAX_MODEL_LEN, S49_VLLM_MEM, AuxModels
from src.data import build_chunks
from src.hop import keyword_index
from src.llm import DEFAULT_ENGINE_KWARGS, DEFAULT_MODEL, LLM, _vllm_backend
from src.retrieval import BM25, tokenize

N_GPU = torch.cuda.device_count()
assert N_GPU, "Cần GPU: Kaggle chọn Accelerator GPU T4 x2, Colab chọn Runtime > T4 GPU"

t0 = time.time()
chunks = build_chunks(load_dataset("tmnam20/ViMedAQA-database", "all", split="train"))
CHUNK = {c["chunk_id"]: c for c in chunks}
IDS = list(CHUNK)
CHUNKS_OF = defaultdict(list)
for c in chunks:
    CHUNKS_OF[c["doc_id"]].append(c["chunk_id"])
KEYWORDS = keyword_index(chunks)
BM = BM25([tokenize(c["text"]) for c in chunks])

def encode_part(gpu):
    m = SentenceTransformer(EMB_MODEL, device="cpu").half().to(f"cuda:{gpu}")
    m.max_seq_length = 512
    return m.encode([c["text"] for c in chunks[gpu::N_GPU]], batch_size=32, normalize_embeddings=True,
                    convert_to_numpy=True, show_progress_bar=False)

if not os.path.exists("chunk_emb.npy"):
    t0 = time.time()
    SentenceTransformer(EMB_MODEL, device="cpu")  # tải model trước, để hai luồng không cùng tải
    emb = None
    with ThreadPoolExecutor(N_GPU) as ex:
        for g, part in enumerate(ex.map(encode_part, range(N_GPU))):
            emb = np.empty((len(chunks), part.shape[1]), np.float16) if emb is None else emb
            emb[g::N_GPU] = part
    np.save("chunk_emb.npy", emb)
    torch.cuda.empty_cache()
    clear_output(wait=True)  # bỏ các thanh tiến độ
    print(f"Tính vector cho {len(emb):,} đoạn trên {N_GPU} GPU: {time.time() - t0:.0f} giây")
EMB = np.load("chunk_emb.npy").astype(np.float32)
print(f"Kho: {len(CHUNKS_OF):,} bài, {len(chunks):,} đoạn")
""")
    nb.code(r"""
t0 = time.time()
backend = _vllm_backend(DEFAULT_MODEL, {**DEFAULT_ENGINE_KWARGS, "max_model_len": MAX_MODEL_LEN,
                                        "gpu_memory_utilization": 0.85 if N_GPU > 1 else S49_VLLM_MEM})
# Mọi việc trên GPU đi qua đúng một luồng: các yêu cầu từ giao diện xếp hàng, và cache SQLite chỉ dùng được ở luồng tạo ra nó.
# LLM ở GPU 0; bge-m3 và reranker ở GPU cuối.
WORKER = ThreadPoolExecutor(1, initializer=lambda: torch.cuda.set_device(N_GPU - 1))
llm = WORKER.submit(lambda: LLM(cache_path="demo_cache.sqlite", backend=backend)).result()
aux = AuxModels(DEFAULT_MODEL)
WORKER.submit(lambda: aux.rerank([("khởi động", " ".join(map(str, aux.embed(["khởi động"])[0][:2])))])).result()
clear_output(wait=True)  # bỏ các thanh tiến độ tải model
print(f"Nạp xong {DEFAULT_MODEL}, bge-m3, bge-reranker-v2-m3: {time.time() - t0:.0f} giây")
""")
    nb.md("## 4. Hệ thống hỏi đáp\n\nBa hàm chính: `search` (tìm), `answer_with_sources` (lấy thêm và trả lời), `compare_claims` (CLAIMS).")
    nb.code(r"""
# demo: hệ thống
import time

from src.baselines import select_passages
from src.claims.pipeline import (answer, build_context, build_question_graph, choose_claims_of_interest, extract_claims,
                                 extract_triples, layer_summaries, question_claims, trial_summaries)
from src.hop import candidate_chunks, choose_hop, link_docs
from src.prompts import format_context
from src.retrieval import dense_search, rrf, tokenize

MAX_QUESTION_CHARS = 500

def search(r):
    # 5 đoạn liên quan nhất: BM25 và bge-m3, mỗi bên 20 đoạn, gộp RRF rồi xếp lại
    q = r["question"]
    bm = [i for i, _ in BM.search([tokenize(q)], 20)[0]]
    dense = [i for i, _ in dense_search(aux.embed([q]), EMB, 20)[0]]
    ids = [IDS[i] for i, _ in rrf([bm, dense], k=60, top=20)]
    scores = aux.rerank([(q, CHUNK[c]["text"]) for c in ids])
    r["score"] = dict(sorted(zip(ids, scores), key=lambda x: -x[1])[:5])
    r["top5"] = list(r["score"])

def answer_with_sources(r):
    # Mention-Hop: tên bài khác được nhắc trong claim của 5 đoạn -> thêm 3 đoạn điểm cao nhất của các bài đó
    q, ids = r["question"], r["top5"]
    r["claims_of"] = extract_claims(llm, [CHUNK[c] for c in ids], ("T",))["T"]
    claims = question_claims(ids, r["claims_of"])
    r["claims"] = [c | {"score": round(s, 6)} for c, s in zip(claims, aux.rerank([(q, c["text"]) for c in claims]))]
    docs = link_docs(r["claims"], q, {CHUNK[c]["doc_id"] for c in ids}, KEYWORDS)[:10]
    cands = candidate_chunks(q, docs, CHUNKS_OF, 10)
    scores = aux.rerank([(q, CHUNK[c[0]]["text"]) for c in cands])
    hop = choose_hop([[c[0], c[1], s] for c, s in zip(cands, scores)], m=10, n=3)
    r["score"] |= {c[0]: s for c, s in zip(cands, scores) if c[0] in hop}
    r["bridge"] = {d["doc_id"]: d["bridge"] for d in docs}
    text_of = {c: CHUNK[c]["text"] for c in ids + hop}
    r["used"], passages = select_passages("B2+hop", {"question_idx": "q", "hop_chunk_ids": hop}, {"q": ids}, text_of, {})
    r["answer"] = answer(llm, [q], [format_context(passages)])[0]

def compare_claims(r):
    # CLAIMS trên cùng 5 đoạn: claim -> triple -> đồ thị cục bộ -> chọn claim gốc -> tóm tắt từ tầng ngoài vào
    q, ids, keyword_of = r["question"], r["top5"], {}
    for c in r["claims"]:
        keyword_of.setdefault(c["text"], CHUNK[c["chunk_id"]]["keyword"])
    triples = extract_triples(llm, list(keyword_of), keyword_of)
    s = build_question_graph({"question_idx": "q", "question": q, "chunk_ids": ids, "claims": r["claims"]},
                             triples, aux.embed, aux.embed)
    trial_summaries(llm, [s])
    choose_claims_of_interest([s], aux.rerank)
    layer_summaries(llm, [s], aux.n_tokens, aux.embed, aux.rerank)
    r["graph"] = s
    contexts = {"Không có tài liệu": None, "5 đoạn thô": format_context([CHUNK[c]["text"] for c in ids]),
                "CLAIMS (tóm tắt nhiều tầng)": build_context(s, "Full", "")}
    r["compare"] = dict(zip(contexts, answer(llm, [q] * 3, list(contexts.values()))))
    r["summary"] = contexts["CLAIMS (tóm tắt nhiều tầng)"] or ""

def ask(question, compare=False):
    # Trả dần kết quả sau mỗi bước, để giao diện hiện nguồn trước rồi mới tới câu trả lời
    q = " ".join((question or "").split())
    if not q:
        raise ValueError("Bạn chưa nhập câu hỏi.")
    if len(q) > MAX_QUESTION_CHARS:
        raise ValueError(f"Câu hỏi dài quá {MAX_QUESTION_CHARS} ký tự, hãy rút gọn.")
    t0, r = time.time(), {"question": q}
    steps = [(search, "Đã tìm được đoạn liên quan, đang đọc và viết câu trả lời…"),
             (answer_with_sources, "Đang dựng đồ thị và tóm tắt theo tầng để so sánh…" if compare else "")]
    for step, status in steps + ([(compare_claims, "")] if compare else []):
        WORKER.submit(step, r).result()
        r["status"], r["seconds"] = status, time.time() - t0
        yield r
""")
    nb.code(r"""
# demo: hiển thị
import math
import textwrap
from html import escape

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np

LOW_SCORE = 0.33  # 99% trong 400 câu test có đoạn đầu đạt trên mức này
BOX = "border:1px solid #cbd5e1;border-radius:8px;padding:10px 14px;margin:8px 0;background:#ffffff;color:#0f172a"

def relevance(logit):
    return 1 / (1 + math.exp(-logit))

def source_card(i, cid, r):
    c, extra = CHUNK[cid], ""
    if cid not in r["top5"]:
        extra = ("<div style='color:#9a3412'>Lấy thêm vì được nhắc trong: “"
                 + escape(r["bridge"][c["doc_id"]]) + "”</div>")
    body = escape(c["text"]).replace("\n", "<br>")
    link = f"<a href='{escape(c['url'], quote=True)}' target='_blank' style='color:#1d4ed8'>mở bài gốc</a>"
    return (f"<details style='{BOX}'><summary><b>[{i}] {escape(c['heading'])}</b> · {escape(c['section_title'] or '')} "
            f"· độ liên quan {relevance(r['score'][cid]):.2f}</summary>{extra}<div>{body}</div>"
            f"<div>{link} · <code>{cid}</code></div></details>")

def claim_table(s):
    # Nội dung 10 claim được vẽ, cùng số với hình; claim gốc in cam
    rows = "".join(f"<tr><td style='padding:2px 10px 2px 0;font-weight:bold;color:{'#c2410c' if c in s['claims_of_interest'] else '#64748b'}'>"
                   f"{i}</td><td style='text-align:left'>{escape(s['by_id'][c]['text'])}</td></tr>"
                   for i, c in enumerate(s["top_claims"], 1))
    return f"<details style='{BOX}' open><summary><b>10 claim liên quan nhất</b> (số khớp với hình đồ thị; cam: claim gốc)</summary><table>{rows}</table></details>"

def render(r, reference=None):
    out = [f"<div style='{BOX}'><b>Câu hỏi:</b> {escape(r['question'])}</div>"]
    if relevance(r["score"][r["top5"][0]]) < LOW_SCORE:
        out.append(f"<div style='{BOX};border-color:#b45309'><b>Lưu ý:</b> không thấy đoạn nào thật sự khớp với câu hỏi. "
                   "Có thể câu hỏi nằm ngoài kho bài viết, đừng dựa vào câu trả lời này.</div>")
    if "answer" in r:
        out.append(f"<div style='{BOX};border-left:5px solid #15803d;font-size:1.1em'>{escape(r['answer'])}</div>")
    if reference:
        out.append(f"<div style='{BOX}'><b>Đáp án mẫu:</b> {escape(reference)}</div>")
    if r["status"]:
        out.append(f"<div style='{BOX}'><i>{r['status']}</i></div>")
    if "compare" in r:
        rows = "".join(f"<tr><td style='padding:4px 12px 4px 0;text-align:left;white-space:nowrap'><b>{k}</b></td>"
                       f"<td style='text-align:left'>{escape(v)}</td></tr>" for k, v in r["compare"].items())
        summary = escape(r["summary"]).replace("\n", "<br>")
        out.append(f"<div style='{BOX}'><b>Cùng câu hỏi, đổi ngữ cảnh đưa cho LLM</b><table>{rows}</table>"
                   f"<details><summary>Bản tóm tắt của CLAIMS</summary>{summary}</details></div>")
        out.append(claim_table(r["graph"]))
    ids = r.get("used", r["top5"])
    out.append(f"<div><b>Nguồn ({len(ids)} đoạn)</b> · {r['seconds']:.0f} giây</div>")
    return "".join(out + [source_card(i, c, r) for i, c in enumerate(ids, 1)])

def draw_graph(r):
    # 10 claim liên quan nhất, mỗi cạnh ghi số thứ tự claim (nội dung ở bảng claim); cam: claim gốc của một bản tóm tắt
    s = r.get("graph")
    if not s or not s["top_claims"]:
        return None
    number = {c: i for i, c in enumerate(s["top_claims"], 1)}
    label = {n["node_id"]: textwrap.fill(textwrap.shorten(n["name"], 60, placeholder="…"), 18) for n in s["nodes"]}
    g = nx.Graph()
    for e in sorted((e for e in s["edges"] if e["claim_id"] in number), key=lambda e: number[e["claim_id"]]):
        g.add_edge(e["u"], e["v"])
        g.edges[e["u"], e["v"]].setdefault("claims", []).append(e["claim_id"])
    fig, ax = plt.subplots(figsize=(12, 7.5))
    ax.set(xlim=(0, 1200), ylim=(0, 750))
    ax.axis("off")
    fig.subplots_adjust(0.01, 0.01, 0.99, 0.94)
    # Mỗi cụm rời một cột, bề ngang theo số nút của cụm
    parts, left, pos = sorted(nx.connected_components(g), key=len, reverse=True), 0, {}
    for part in parts:
        width = 1200 * len(part) / len(g)
        # Cụm hai nút xếp dọc: xếp ngang thì hết chỗ ở mép hình
        layout = dict(zip(part, [(0, 0.35), (0, -0.35)])) if len(part) == 2 else nx.kamada_kawai_layout(g.subgraph(part))
        for n, (x, y) in layout.items():
            pos[n] = np.array([left + width * (0.5 + 0.38 * x), 375 + 300 * y])
        left += width
    # Đo khung chữ thật của từng nút rồi đẩy các khung đè nhau ra xa
    text = {n: ax.text(0, 0, label[n], ha="center", va="center", fontsize=9, zorder=3, color="#0f172a",
                       bbox={"boxstyle": "round,pad=0.45", "fc": "#dbeafe", "ec": "#1e3a8a"}) for n in g}
    to_data, half = ax.transData.inverted(), {}
    for n, t in text.items():
        (x0, y0), (x1, y1) = to_data.transform(t.get_window_extent(fig.canvas.get_renderer()).get_points())
        half[n] = np.array([(x1 - x0) / 2 + 26, (y1 - y0) / 2 + 24])
    nodes = list(g)
    for _ in range(400):
        moved = False
        for i, a in enumerate(nodes):
            for b in nodes[i + 1:]:
                d = pos[b] - pos[a]
                over = half[a] + half[b] - abs(d)
                if (over > 0).all():
                    k = int(np.argmin(over))  # đẩy theo chiều ít đè nhất
                    push = np.zeros(2)
                    push[k] = (over[k] / 2 + 1) * (1 if d[k] >= 0 else -1)
                    pos[a], pos[b], moved = pos[a] - push, pos[b] + push, True
        for n in nodes:
            pos[n] = np.clip(pos[n], half[n], np.array([1200, 750]) - half[n])
        if not moved:
            break
    badges = []
    for n, t in text.items():
        t.set_position(pos[n])
    for u, v, d in g.edges(data=True):
        root = any(c in s["claims_of_interest"] for c in d["claims"])
        color = "#c2410c" if root else "#64748b"
        ax.plot(*zip(pos[u], pos[v]), color=color, lw=2.6 if root else 1.3, zorder=1)
        # Đặt số ở chỗ thoáng nhất trên cạnh: xa mọi khung chữ và mọi số khác
        spots = [pos[u] + t * (pos[v] - pos[u]) for t in np.linspace(0.2, 0.8, 25)] if u != v else [pos[u] + [0, half[u][1]]]
        def room(p):
            return min([max(abs(p - pos[n]) - half[n] + 24) for n in g] + [np.hypot(*(p - q)) - 10 for q in badges])
        best = max(spots, key=room)
        badges.append(best)
        ax.text(*best, ", ".join(str(number[c]) for c in d["claims"]), ha="center", va="center", fontsize=9, zorder=4,
                color="white", weight="bold", bbox={"boxstyle": "round,pad=0.3", "fc": color, "ec": "white"})
    ax.set_title(f"Đồ thị tri thức cục bộ: {len(s['claims'])} claim, {len(s['nodes'])} thực thể. "
                 f"Hình vẽ {len(number)} claim liên quan nhất; số trên cạnh là số claim ở bảng, cam là claim gốc", fontsize=10)
    plt.close(fig)
    return fig
""")
    nb.md(r"""
### Ba câu hỏi mẫu

Chọn từ bộ đánh giá của đồ án để minh họa, kèm đáp án mẫu. Bấm vào từng nguồn để đọc nguyên văn.

Ba câu không nói lên cách nào tốt hơn. Trên 600 câu, đoạn thô đúng 83,5%, CLAIMS đúng 61,5%. Chạy lại có thể ra câu chữ hơi khác, nhất là ở CLAIMS: mỗi câu cần khoảng 90 lời gọi LLM nối tiếp nhau, và GPU gom lô khác đi thì kết quả có thể lệch.

**Mẫu 1.** Câu hỏi chỉ hỏi **vỏ rễ**. Bài gốc ghi "Vỏ rễ chứa triterpenes và sterol", còn hentriacontane, α-amyrin, lupeol là của các bộ phận trên mặt đất.
""")
    nb.code(r"""
from IPython.display import HTML, clear_output, display

def show(question, reference):
    for r in ask(question, compare=True):
        pass
    clear_output(wait=True)  # bỏ thanh tiến độ của vLLM
    display(HTML(render(r, reference)))
    fig = draw_graph(r)
    if fig:
        display(fig)

show("Vỏ rễ của Cải trời có chứa những thành phần hóa học nào?", "Vỏ rễ của Cải trời có chứa triterpenes và sterol.")
""")
    nb.md("**Mẫu 2.** Câu hỏi cần hai bài viết: bài về dầu cây trà nhắc tới một bệnh thận, còn thông tin về bệnh đó nằm ở bài khác.")
    nb.code(r"""
show("Ngoài các phản ứng ở da như ngứa, ban đỏ, dầu cây trà còn được ghi nhận gây ảnh hưởng đến một bệnh thận ở một số "
     "trường hợp; bệnh thận này còn có tên gọi nào khác và xảy ra do đâu?",
     "Đó là bệnh thận IgA, còn gọi là bệnh Berger; bệnh xảy ra khi kháng thể immunoglobulin A (IgA) tích tụ nhiều trong "
     "thận, gây viêm cục bộ.")
""")
    nb.md("**Mẫu 3.** Một câu khó, trong lần đánh giá của đồ án hệ thống trả lời sai còn CLAIMS trả lời đúng.")
    nb.code(r"""
show("Tác dụng phụ nào có thể xảy ra khi sử dụng Khoản đông hoa lâu dài, nồng độ cao?",
     "Có nguy cơ gây độc đối với gan và có thể làm xuất hiện các khối u gan ở chuột nếu sử dụng Khoản đông hoa trong thời "
     "gian dài với nồng độ cao.")
""")
    nb.md(r"""
## 5. Giao diện: gõ câu hỏi của bạn

Chạy ô dưới. Trên Kaggle, bấm vào đường link `gradio.live` hiện ra (ai có link đều mở được, link tắt khi tắt notebook). Mỗi câu mất khoảng 30 giây. Đánh dấu "So sánh với CLAIMS" để xem thêm đồ thị tri thức và câu trả lời từ bản tóm tắt, mất khoảng 2 phút.
""")
    nb.code(r"""
import gradio as gr

def respond(question, compare):
    try:
        for r in ask(question, compare):
            yield render(r), draw_graph(r)
    except ValueError as e:  # câu hỏi rỗng hoặc quá dài
        raise gr.Error(str(e), print_exception=False)

with gr.Blocks(title="Hỏi đáp y khoa tiếng Việt") as app:
    gr.Markdown("# Hỏi đáp y khoa tiếng Việt có dẫn nguồn\n"
                "Trả lời từ 2.665 bài viết của youmed.vn. **Không thay cho lời khuyên của bác sĩ.**")
    question = gr.Textbox(label="Câu hỏi", placeholder="Ví dụ: Người bị gút nên kiêng ăn gì?", lines=2)
    compare = gr.Checkbox(label="So sánh với CLAIMS (đồ thị tri thức + tóm tắt nhiều tầng), lâu hơn")
    button = gr.Button("Hỏi", variant="primary")
    gr.Examples(["Người bị gút nên kiêng ăn gì?", "Niệu đạo nam được chia thành mấy đoạn?",
                 "Uống paracetamol quá liều có nguy hiểm không?"], question)
    result, graph = gr.HTML(), gr.Plot(label="Đồ thị tri thức cục bộ")
    gr.on([button.click, question.submit], respond, [question, compare], [result, graph])

# Chạy nền (Save & Run All) thì không mở link công khai
ON_KAGGLE_BATCH = os.environ.get("KAGGLE_KERNEL_RUN_TYPE") == "Batch"
app.queue().launch(share=not ON_KAGGLE_BATCH, inline=not ON_KAGGLE_BATCH, quiet=ON_KAGGLE_BATCH)
""")
    nb.md(r"""
## Nguồn đã dùng

- Kho bài viết: `tmnam20/ViMedAQA-database` (Tran et al., 2024), bài gốc của youmed.vn, license CC BY-NC 4.0.
- Model: Qwen2.5-7B-Instruct-AWQ, BAAI/bge-m3, BAAI/bge-reranker-v2-m3. Thư viện: vLLM, bm25s, sentence-transformers, Gradio.
- CLAIMS (Guan et al., ACL 2026): nhóm tự cài lại. Mention-Hop: bước nhóm thêm vào.

Notebook này được sinh bởi `scripts/make_notebook_demo.py`.
""")
    nb.save(OUT)


if __name__ == "__main__":
    main()
