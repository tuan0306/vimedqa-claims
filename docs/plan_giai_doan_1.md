# Giai đoạn 1: Hạ tầng, truy xuất và các baseline B0/B1/B2

**Mục tiêu:** khi xong giai đoạn này, nhóm có:
- pipeline dữ liệu và truy xuất chạy được;
- bảng kết quả B0/B1/B2 trên 100 câu validation (sau đó 400 câu test);
- số đo tốc độ LLM thật trên Kaggle, để quyết định số câu cho giai đoạn CLAIMS.

**Thời gian:** 06/12 – 13/12/2026 (xem lịch tổng ở `experiment_plan.md`). **Chưa làm ở giai đoạn này:** tách claim, đồ thị, tóm tắt theo tầng (giai đoạn 2); tập multi-hop (làm song song, **ưu tiên cao từ 09/12**, xem bước 8).

Xem quyết định chung ở `experiment_plan.md`.

**Tiến độ** (cập nhật 13/12/2026). Giai đoạn 1 quá hạn ở bước 6–8; ba bước này làm tiếp song song với giai đoạn 2 trước mốc 17/12:

| Bước | Trạng thái | Ghi chú |
|---|---|---|
| 0. Chuẩn bị | Xong | Còn chờ: mỗi thành viên tự xác minh số điện thoại Kaggle |
| 1. Chạy thử GPU | Xong 06/12 | PR #4, số đo ở `experiment_plan.md` |
| 2. Dữ liệu | Xong 13/12 | P1 (PR #6), P2 (PR #8). Dữ liệu ở Drive `NLP-final/data/`. N1 xong: kappa Nhật–Tuấn 0,50; 71 câu lệch do Tuấn phân xử (không mù, xem `experiment_plan.md` mục Dữ liệu). Tập sạch: test 316/400, val 78/100 |
| 3. Truy xuất | Xong 08/12 | Nhánh `b3-retrieval`. Kết quả ở Drive `NLP-final/data/`: `b3_retrieval.zip` (`retrieved_*.jsonl`, `runs/`) và `b3_outputs.zip` (thêm `index/` vector bge-m3 của kho, 56 MB, dùng lại khi cần truy xuất câu hỏi mới, ví dụ tập multi-hop); BM25 và RRF chạy lại ở local giống từng byte với Kaggle |
| 4. Bọc LLM | Xong 06/12 | PR #5, đã kiểm tra trên Kaggle 2×T4 (`notebooks/01_llm_check.ipynb`) |
| 5. Baseline | Xong 09/12 (merge 13/12, PR #13) | `src/prompts.py`, `src/baselines.py`, `scripts/run_baseline.py`, notebook `03_baseline.ipynb`. Đã chạy B0/B1/B2/B2-10/B\* trên val 100 và test 400 (Kaggle T4, 09/12); output và `llm_cache.sqlite` ở Drive `outputs/` (2.499 lượt sinh, 3,06M token vào). Sinh lại từ cache ở local khớp từng byte. ROUGE-L tạm trên val: B0 37,4 / B1 51,4 / B2 53,0 / B2-10 52,8 / B\* 62,5 (số chính thức chờ bước 6). Qwen lẫn tiếng Trung giữa câu (vd "tiền史"): 45/2.500 câu, `src/llm.py::fix_cjk` sinh lại (dặn chỉ viết tiếng Việt, 4 mẫu có seed), chỉ 2 câu còn phải cắt. Không câu nào chạm 256 token, prompt dài nhất 3.997 token. Chưa tính điểm test |
| 6. Đánh giá | Chuyển sang GĐ2 (14/12) | `evaluate.py` (N6, Nhật) và bộ chạy judge (Tuấn) chuyển sang GĐ2, đặc tả ở `docs/giai_doan_2/N6_evaluate.md` và `judge_runner.md`. LLM-judge (Tuấn): model chấm chốt 14/12 (Gemini 3.5 Flash-Lite, hạn mức 500 yêu cầu/ngày nên gộp nhiều câu mỗi lời gọi, xem `experiment_plan.md`). Tiêu chí và prompt xong 14/12 (`docs/judge.md`), chưa chạy thử trên Gemini. Còn: P4/N2 (chấm tay), `evaluate.py`. Hiện chỉ có ROUGE-L tạm |
| 7. Chạy test | Đã sinh xong, chờ đánh giá | Câu trả lời B0/B1/B2/B2-10/B\* trên test 400 đã có từ 09/12 (bước 5). Còn: đánh giá (cần bước 6), ví dụ định tính, ngân sách CLAIMS |
| 8. Multi-hop | Đang làm (trễ) | **Đường găng** (RQ2 trong `experiment_plan.md`). P7 xong 13/12 (PR #14, sửa ở PR #15): 350 cặp ở Drive `data/multihop_pairs.jsonl`. Sinh câu xong 13/12 (Claude Opus 5.5, thay P9): 169 câu đạt / 181 cặp bỏ, Drive `data/multihop_raw.jsonl`, tiêu chí ở `docs/multihop_generation.md`. **Bản cuối 14/12:** 180 câu `data/multihop_final.jsonl` (quy tắc v2 + lọc rò rỉ truy xuất, không kiểm tra tay; Đ13, P5/N3 bỏ). **Xong 14/12:** truy xuất B2 và baseline B0/B1/B2/B2-10/Bstar/B2g trên 180 câu (`multihop_generation.md`). Còn: CLAIMS (GĐ2) và đánh giá bằng judge |

---

## Số liệu đã đo (2026-12-06)

| Thông tin | Giá trị | Ảnh hưởng |
|---|---|---|
| Kho `ViMedAQA-database` | 2.665 bài, 26,1 MB text, trung vị 8,6k ký tự/bài | Ước tính khoảng 15–25k đoạn sau khi chia. Index nhẹ |
| Cột `sections`, `abstract` | Chuỗi dạng Python repr (`"[{'title': ..., 'content': [...]}]"`) | Parse bằng `ast.literal_eval`, **không** dùng `json.loads` |
| `article_url` của 2.217 câu test | 100% có trong kho | Đo được Recall@k ở mức bài viết |
| Số bài khác nhau trong test | 1.275 | Nhiều câu cùng một bài, nên khi lấy mẫu phải rải đều theo bài |
| `context` gốc tìm thấy nguyên văn trong kho | 225/300 câu (75%) | 25% lệch do khoảng trắng, định dạng, cần chuẩn hóa trước khi so |
| Độ dài đáp án mẫu | Trung vị 97 ký tự, p90 192 | Ép mô hình trả lời ngắn (1–3 câu), nếu không ROUGE sẽ thấp |
| Máy local | Không có GPU NVIDIA, RAM 8 GB, Python 3.12, có `uv` | Local chỉ để viết code, xử lý dữ liệu, BM25. Mọi thứ cần GPU chạy trên Kaggle |

---

## Cấu trúc thư mục

```
NLP-finalterm/         # gốc repo
├── docs/              # bài báo, yêu cầu giảng viên, các plan
├── src/
│   ├── data.py        # tải ViMedAQA, lấy mẫu, parse và chia đoạn kho tài liệu
│   ├── retrieval.py   # BM25, dense (bge-m3), RRF, rerank
│   ├── llm.py         # bọc vLLM + cache SQLite
│   ├── prompts.py     # toàn bộ prompt, một chỗ duy nhất
│   ├── baselines.py   # B0, B1, B2
│   └── evaluate.py    # ROUGE-L, BLEU, BERTScore, LLM-judge, bootstrap, McNemar
├── scripts/           # lệnh chạy: prepare_data, build_index, run_baseline, evaluate
├── notebooks/         # notebook Kaggle: chỉ cài đặt, kéo code, gọi scripts
├── tests/             # test nhỏ cho chia đoạn, RRF, ROUGE tiếng Việt, cache
├── data/              # (gitignore) dữ liệu đã xử lý, index, embedding
└── outputs/           # (gitignore) output LLM, bảng kết quả
```

Code nằm trong `src/`, notebook chỉ gọi lại, để chạy giống nhau ở local và Kaggle.

---

## Bước 0: Chuẩn bị (0,5 ngày)

- [x] `git init` trong `NLP-finalterm/` + repo GitHub **private**. Kaggle kéo code qua GitHub token, lưu bằng Kaggle Secrets. Commit cả `docs/` để cả nhóm dùng chung.
- [x] `.gitignore`: `data/`, `outputs/`, `.venv/`, `*.npy`, `*.sqlite`.
- [x] Tạo lại venv: `uv venv .venv --clear` trong `NLP-finalterm/`. Venv hiện tại chỉ có `pip`, và được tạo ở `CK/.venv` rồi mới dời vào đây, nên các script trong `.venv/Scripts` trỏ sai đường dẫn.
- [x] `requirements.txt` cho local: `datasets`, `bm25s`, `numpy`, `rouge-score`, `pytest`. Thư viện cần GPU (`vllm`, `sentence-transformers`, `FlagEmbedding`, `bert-score`) chỉ cài trên Kaggle.
- [ ] Mỗi thành viên có tài khoản Kaggle **đã xác minh số điện thoại**. Chưa xác minh thì không bật được GPU và Internet.

**Xong khi:** mọi thành viên clone repo và chạy được `pytest` (rỗng) ở local.

## Bước 1: Chạy thử GPU trên Kaggle (0,5–1 ngày). LÀM ĐẦU TIÊN vì rủi ro cao nhất

- [x] Notebook `notebooks/00_smoke_test.ipynb`: cài vLLM, tải `Qwen/Qwen2.5-7B-Instruct-AWQ`, chạy trên **T4**.
- [x] Sinh 64 prompt tiếng Việt cùng lúc (ví dụ "Tóm tắt đoạn sau thành các ý chính" + một đoạn trong kho, `max_tokens=512`). Ghi lại:
  - thời gian tải model, VRAM dùng;
  - **token/giây tổng**, khi batch 64 và khi chạy từng prompt;
  - chất lượng tiếng Việt: đọc 5 output.
- [x] Đo `bge-m3` mã hóa 1.000 đoạn (thời gian, VRAM).
- [x] Ghi kết quả vào `experiment_plan.md`, mục "Số đo tốc độ".

**Xong khi:** có số token/giây thật. **Nếu vLLM không chạy được trên T4**, thử lần lượt:
1. Ghim phiên bản vLLM cũ hơn có hỗ trợ T4;
2. Dùng `transformers` với `generate` theo batch (chậm hơn, phải giảm số câu);
3. Đổi sang `Qwen2.5-3B-Instruct`.

## Bước 2: Dữ liệu (1 ngày)

**Câu hỏi:**
- [x] Tải `tmnam20/ViMedAQA` (config `all`).
- [x] Lấy mẫu với seed 42, phân tầng theo `topic`:
  - **test:** 400 câu = 100 câu × 4 chủ đề, **mỗi bài viết tối đa 1 câu** (kiểm tra lại số bài khác nhau theo từng chủ đề; nếu thiếu thì cho tối đa 2 câu/bài);
  - **val:** 100 câu = 25 × 4, cùng quy tắc.
- [x] Lưu `data/test_400.jsonl`, `data/val_100.jsonl`, giữ nguyên `question_idx` để tra ngược.

**Kho tài liệu:**
- [x] Tải `tmnam20/ViMedAQA-database`, parse `abstract` và `sections` bằng `ast.literal_eval`.
- [x] Chia đoạn **theo section trước**, section dài thì cắt tiếp khoảng 1.200 ký tự, chồng lấn 200 ký tự, cắt ở ranh giới câu.
- [x] Đầu mỗi đoạn ghi `heading` của bài và tiêu đề section, giúp cả BM25 lẫn LLM biết đoạn nói về gì.
- [x] Mỗi đoạn có các trường: `chunk_id, doc_id, url, topic, heading, keyword, section_title, text` (`text` = `heading` + tiêu đề mục + thân đoạn). Lưu `data/chunks.jsonl`.
- [x] Chuẩn hóa Unicode NFC cho cả câu hỏi lẫn kho. Văn bản tiếng Việt hay lẫn NFC và NFD, làm BM25 khớp sai.

**Kiểm tra chất lượng** (đưa vào phần Dữ liệu của báo cáo):
- [x] Bảng thống kê: số bài, số đoạn, độ dài đoạn, phân bố theo chủ đề.
- [x] Sau khi chuẩn hóa, bao nhiêu % `context` gốc tìm thấy trong đúng một đoạn. Tỉ lệ này cũng là trần của Recall theo đoạn.
- [x] Đọc tay **toàn bộ 500 câu**: câu hỏi có tự hiểu được không, đáp án có đúng với context không. Tuấn chấm 08/12 (74/500 câu có lỗi), Nhật chấm độc lập (N1, 97/500); kappa 0,50. 71 câu lệch do Tuấn phân xử 13/12 (không mù): 56 câu có lỗi. Tổng 106 câu lỗi, tập sạch test 316, val 78. Chi tiết và quy tắc tập "sạch" ở `experiment_plan.md`, mục Dữ liệu.

**Test:** chia đoạn không làm mất văn bản; ID không trùng; lấy mẫu với cùng seed cho cùng kết quả.

## Bước 3: Truy xuất (1–1,5 ngày)

- [x] **BM25** (`bm25s`), chạy được ở local. Tách token tiếng Việt theo **âm tiết, chữ thường**. Chỉ thêm tách từ (`pyvi`) nếu recall kém.
- [x] **Dense:** chạy `bge-m3` trên Kaggle **một lần** cho toàn bộ đoạn, lưu `embeddings.npy` và tải lên thành Kaggle Dataset. Tìm kiếm bằng tích vô hướng numpy (29.322 đoạn × 1024 số float, khoảng 120 MB, không cần FAISS).
- [x] **Hybrid:** RRF với k = 60, lấy top-20 từ mỗi nguồn.
- [x] **Rerank:** `bge-reranker-v2-m3` chấm top-20, giữ top-5.
- [x] Query: chỉ dùng câu hỏi. HyDE **đã cắt 09/12** vì truy xuất đã gần bão hòa (xem `experiment_plan.md`).
- [x] **Lưu kết quả truy xuất của B2** ra `data/retrieved_<split>.jsonl` (ID câu hỏi → top-k ID đoạn, đã rerank). A1, A2, Full ở giai đoạn 2 **bắt buộc đọc từ file này**, không truy xuất lại. Nhờ vậy so sánh công bằng.

**Đánh giá trên val 100:**

| Cách truy xuất | Recall@1 / @5 / @10 (bài) | MRR | Hit@5 (đoạn chứa context gốc) |
|---|---|---|---|
| BM25 | 90,0 / 96,0 / 96,0 | 0,928 | 92,0 |
| Dense (bge-m3) | 85,0 / 89,0 / 92,0 | 0,866 | 85,0 |
| Hybrid RRF | 89,0 / 95,0 / 97,0 | 0,916 | 93,0 |
| Hybrid + rerank | 94,0 / 96,0 / 97,0 | 0,948 | 96,0 |

Test 400 (cùng cột): BM25 83,2 / 96,2 / 96,5, 0,887, 87,8; Dense 86,0 / 93,8 / 95,5, 0,894, 88,0; RRF 88,8 / 97,2 / 98,2, 0,923, 91,8; **RRF + rerank 92,2 / 97,2 / 98,2, 0,944, 94,8**. Chạy 08/12 trên Kaggle (`notebooks/02_retrieval.ipynb`); dòng BM25 khớp từng số với bản chạy ở local.

**Chốt (theo val, test xác nhận):** B2 = RRF + rerank top-5 (cao nhất mọi cột; rerank tăng Hit@1 thêm 13 điểm trên val, 9,7 điểm trên test). B1 = **RRF top-5** (Hit@5 cao nhất trong các cách chưa rerank: 93 so với BM25 92 trên val, 91,8 so với 87,8 trên test). Nhận xét cho báo cáo: BM25 rất mạnh vì câu hỏi ViMedAQA thường nêu thẳng tên thuốc/bệnh; dense một mình kém BM25 trên val nhưng hai cách bổ sung cho nhau (RRF tăng R@10 và Hit@10). Trần cho bước sinh câu trả lời: 94,8% câu test có đoạn đúng trong 5 đoạn đưa vào LLM.

**Kiểm định McNemar chính xác trên test 400** (số câu chỉ cách thứ nhất đúng / chỉ cách thứ hai đúng): rerank so với RRF: Hit@1 58/19, p < 0,0001; Hit@5 13/1, p = 0,002. RRF so với BM25: Hit@1 47/22, p = 0,004; Hit@5 25/9, p = 0,009. RRF so với dense: Hit@5 22/7, p = 0,008. Trên val 100 chỉ rerank so với RRF ở Hit@1 có ý nghĩa (15/2, p = 0,002), vì val nhỏ.

Bảng này đưa thẳng vào báo cáo. Nó cũng quyết định cấu hình truy xuất cho B1/B2 và CLAIMS.

**Test:** RRF trên ví dụ nhỏ tính tay ra đúng; Recall@k bằng 1 khi tài liệu đúng đứng đầu.

## Bước 4: Bọc LLM và cache (0,5 ngày)

- [x] `llm.generate(prompts: list[str], max_tokens, temperature=0) -> list[str]`: nhận **cả danh sách**, gửi vLLM một lần.
- [x] Áp chat template của Qwen. System prompt chung: "Bạn là trợ lý y khoa, trả lời bằng tiếng Việt."
- [x] Cache SQLite với key = sha256(tên model + tham số + prompt). Lời gọi trùng thì lấy từ cache, không sinh lại.
- [x] Chế độ `cache_only` cho local: thiếu cache thì báo lỗi, không gọi model. Nhờ vậy code phân tích chạy được ở local với cache tải về từ Kaggle.
- [x] Ghi số token vào/ra của mỗi lời gọi để tính chi phí cho báo cáo.

**Test:** gọi 2 lần cùng prompt thì lần 2 không gọi backend (dùng backend giả).

## Bước 5: Các baseline (1 ngày)

| Mã | Ngữ cảnh đưa vào LLM |
|---|---|
| B0 | Không có ngữ cảnh |
| B1 | Top-5 đoạn từ cách truy xuất tốt nhất **chưa rerank**: Hybrid RRF (chốt 08/12, `data/runs/rrf_<split>.jsonl`) |
| B2 | Hybrid top-20, rerank, lấy top-5 |
| B2-10 | Như B2 nhưng lấy top-10 (10 đoạn đầu của `data/runs/rerank_<split>.jsonl`). Trung vị 8.773 ký tự, dài nhất 12.488 ký tự: không vừa `max_model_len` 4096, nên `run_baseline` dùng 8192. Chạy trên val 100 và cả test 400 (rẻ, mỗi câu một lời gọi); Full-10 chỉ chạy 200 câu test (50/chủ đề, seed 42) ở GĐ2 |
| B\* | Đoạn context gốc của câu hỏi (ngữ cảnh vàng): cận trên của bước trả lời, tương ứng thiết lập open-book của bài ViMedAQA |

- [x] Prompt trả lời **dùng chung cho mọi cấu hình**, kể cả CLAIMS sau này, chỉ khác phần ngữ cảnh (`src/prompts.py::answer_prompt`). Yêu cầu trả lời **1–3 câu**, ngắn gọn, đúng trọng tâm. Ngữ cảnh không đủ thì vẫn trả lời bằng hiểu biết của mô hình. `max_tokens` 256. B\* đưa vào context gốc kèm tiêu đề bài và tiêu đề mục, cùng định dạng với đoạn trong kho.
- [x] Chạy val 100, sửa prompt nếu cần, **chốt prompt rồi mới** chạy test 400. Không chỉnh prompt dựa trên kết quả test.
- [x] Lưu `outputs/<config>_<split>.jsonl` gồm câu hỏi, ngữ cảnh, câu trả lời, ID các đoạn đã dùng (`scripts/run_baseline.py`; chạy thử thêm hậu tố `_n20`).

## Bước 6: Đánh giá (1–1,5 ngày)

- [ ] **ROUGE-L:** dùng `rouge-score` **kèm tokenizer riêng**, tách theo âm tiết, chữ thường, giữ dấu. Tokenizer mặc định của thư viện xóa ký tự ngoài a–z0–9, sẽ làm hỏng tiếng Việt có dấu. Thêm 1 test cho trường hợp này.
- [ ] **BLEU:** cùng tokenizer âm tiết như ROUGE-L, báo BLEU-4 corpus-level. Thêm để so được với bài ViMedAQA (họ dùng BLEU, METEOR, ROUGE-L, BERTScore; nhóm bỏ METEOR vì phần khớp đồng nghĩa chỉ có cho tiếng Anh).
- [ ] **BERTScore:** `bert-score` với `xlm-roberta-large`, báo cáo F1 thô (không rescale, vì không có baseline cho tiếng Việt).
- [ ] **LLM-as-a-judge:** chấm ĐÚNG / SAI / ĐÚNG MỘT PHẦN so với đáp án mẫu, kèm lý do ngắn. Số chính: tỉ lệ ĐÚNG (MỘT PHẦN = 0, dùng cho McNemar); số phụ: điểm mềm (MỘT PHẦN = 0,5, dùng cho bootstrap). Chốt 09/12, không đổi sau khi thấy kết quả.
  - Tiêu chí ghi rõ trong `prompts.py`: đúng nội dung y khoa chính, không mâu thuẫn với đáp án mẫu, không chấm văn phong.
  - **Model chấm phải khác họ với Qwen.** Chọn một model mở khác họ vừa với T4 và hiểu tiếng Việt, hoặc một API miễn phí chỉ dùng cho phần chấm. Thử 20 câu, so với chấm tay rồi chốt. Ghi lựa chọn và lý do vào `experiment_plan.md`.
- [ ] **Chấm tay 50 câu** (2 người chấm độc lập): tính Cohen's kappa giữa hai người và giữa người với LLM chấm.
- [ ] **Bootstrap 1.000 lần** để lấy khoảng tin cậy 95%. McNemar cho các cặp B0–B1, B1–B2 (dựa trên nhãn đúng/sai của LLM chấm).
- [ ] Script `evaluate.py` sinh bảng Markdown/LaTeX dán thẳng vào báo cáo.
- [ ] Mọi bảng báo trên **hai tập**: đủ câu và tập đã loại câu bị gắn cờ lỗi dữ liệu (bản thống nhất sau N1).

## Bước 7: Chạy test và chốt giai đoạn (0,5 ngày)

- [ ] Chạy B0/B1/B2 trên test 400, đánh giá, lưu bảng. Phần chạy đã xong 09/12 (bước 5, kèm B2-10 và B\*); còn đánh giá và bảng.
- [ ] Ghi 5–10 ví dụ thú vị (B2 đúng mà B0 sai, và ngược lại) cho phần phân tích định tính.
- [ ] **Ước tính ngân sách CLAIMS:** từ số token/giây ở bước 1 và độ dài đoạn thực tế, tính lại thời gian cho giai đoạn 2. Nếu vượt quota thì giảm số câu test **trước khi** code giai đoạn 2.

## Bước 8 (song song, đường găng): Tập multi-hop. Tuấn viết prompt; Phong chọn cặp (P7) và chạy sinh câu (P9); ~~Phong và Nhật kiểm tra (P5, N3)~~ bỏ 14/12, thay bằng lọc rò rỉ truy xuất (xem `multihop_generation.md` mục Bản v2)

Không phụ thuộc các bước trên ngoài `data/chunks.jsonl` (bước 2). Đây là chỗ trả lời RQ2 ("cơ chế giúp khi nào?"), nên ưu tiên ngay sau bước 5.
- [x] Chọn model sinh câu hỏi khác họ với Qwen. **Chốt 13/12:** Claude Opus 5.5 sinh trực tiếp (không chạy trên Kaggle), khác model chấm.
- [x] Chọn **khoảng 350 cặp** bài có liên kết: thuốc–bệnh, bệnh–bộ phận cơ thể, dược liệu–bệnh, mỗi loại khoảng 1/3 (dùng `keyword` và đoạn trùng thực thể). **Phong làm (P7)**, không cần LLM. Mỗi bài tối đa 3 cặp; so khớp `keyword` theo ranh giới từ, giữ dấu, từ 2 âm tiết trở lên; mỗi cặp ghi **thực thể cầu nối** và loại liên kết (chi tiết ở P7 trong `phan_cong.md`). **Xong 13/12:** 350 cặp, thuốc–bệnh 131 / bệnh–bộ phận 89 / dược liệu–bệnh 130 (bệnh–bộ phận chỉ nhận cặp hai bài nhắc tới nhau nên không đủ 1/3; hai loại kia bù), 454 bài, 0 cặp lộ cầu nối; đọc 20 cặp ngẫu nhiên thấy khoảng 17 cặp liên quan thật.
- [x] Viết prompt sinh câu hỏi **bắt buộc dùng cả hai bài**, kèm đáp án và 2 đoạn bằng chứng. Câu hỏi **chỉ nêu tên một thực thể**, đi qua thực thể cầu nối mới tới bài thứ hai; nêu cả hai thì BM25 lấy được cả hai bài ngay (như test 400, R@10 98%) và tập multi-hop mất tác dụng. **Dùng model khác họ với Qwen** (Qwen là model trả lời), có thể dùng chung model chấm ở bước 6.
- [x] **Xong 13/12, 169 câu** (thấp hơn mục tiêu 300: phần lớn cặp bỏ vì thực thể cầu nối chỉ là một mục trong danh sách dài, hoặc đoạn B trùng cặp trước; thuốc–bệnh 47 / bệnh–bộ phận 58 / dược liệu–bệnh 64). Kế hoạch ban đầu: sinh khoảng **300** câu thô để sau khi lọc còn khoảng **150** câu (sửa 09/12, trước là 250 → 100–150). Cỡ này chỉ phát hiện được chênh lệch accuracy khoảng 10 điểm trở lên, nên lấy mức trên; P5/N3 kiểm tra toàn bộ câu thô. Lưu kèm ID 2 bài và 2 đoạn bằng chứng của mỗi câu (cần cho thiết lập oracle).
- [x] **Thay bằng bản v2 (14/12):** Claude tự chấm v1 thấy 119/169 câu lộ bài ẩn; sinh lại theo quy tắc v2 và lọc tự động, còn **180 câu** `data/multihop_final.jsonl` (thuốc–bệnh 87 / dược liệu–bệnh 79 / bệnh–bộ phận 14). Chi tiết ở `docs/multihop_generation.md` mục Bản v2. Các mục kiểm tra tay dưới đây **bỏ**; tiêu chí 1 và 2 được kiểm bằng máy (bài ẩn không vào top-5 ở BM25, dense, RRF, rerank; bằng chứng nguyên văn), tiêu chí 3 chỉ Claude tự rà.
- [ ] ~~Viết hướng dẫn kiểm tra tay (bắt buộc), mỗi câu 2 người kiểm tra độc lập:~~
  1. Câu hỏi có thật sự cần **cả hai** bài không (một bài là trả lời được thì loại);
  2. Đáp án có đúng và có trong bằng chứng không;
  3. Câu hỏi có tự hiểu được, tiếng Việt tự nhiên không.
  Chỉ giữ câu **cả hai người cùng đạt**.
- [x] ~~Ghi tỉ lệ bị loại và Cohen's kappa giữa 2 người.~~ Thay bằng số liệu lọc: 262 câu thô → 193 qua lọc rò rỉ → 180 sau khi mỗi bài ẩn giữ một câu.
- [ ] Truy xuất cho tập multi-hop bằng đúng cấu hình B2 (`run_retrieval`, dùng lại `index/`), đo tỉ lệ lấy được **cả hai** bài trong top-5. Theo cách lọc thì tỉ lệ này là 0% (bài ẩn không vào top-5 sau rerank ở câu nào, bài được nêu luôn vào: `retrieval_rank` trong file); vẫn cần file truy xuất 20 đoạn cho B2-10 và các cấu hình khác.
- [x] **Xong 14/12:** chạy thử 20 câu, rồi cả 180 câu ở thiết lập oracle (Qwen + 2 đoạn bằng chứng, chưa kèm 3 đoạn truy xuất). Câu oracle thấp nhất đã đối chiếu bằng chứng: không thấy lỗi đề hay đáp án, lỗi nằm ở model (xem `multihop_generation.md`, mục "Chạy oracle trên 180 câu").
- [x] **Xong 14/12 (baseline):** ngữ cảnh oracle cho mỗi câu là Bstar (2 đoạn bằng chứng) và B2g (2 đoạn bằng chứng + 3 đoạn truy xuất, bỏ đoạn trùng). Còn: chạy **Full** (CLAIMS) trên cả ngữ cảnh truy xuất lẫn oracle, khi GĐ2 xong.

---

## Phân công

Xem `phan_cong.md`.
- **Tuấn:** bước 0, 1, 3, 4, 5, LLM-judge (bước 6), bước 7, prompt sinh câu của bước 8. Duyệt mọi PR.
- **Phong:** thêm chọn cặp bài (P7, xong 13/12) và chạy sinh câu (P9) cho bước 8, script thống kê đồ thị cho RQ3 (P8), để giảm tải đường găng của Tuấn.
- **Điền:** phân xử câu lệch N1 (Đ10). Tuấn đã làm thay 13/12.
- **Phong:** bước 2 (`data.py`).
- **Nhật:** phần độ đo tự động của bước 6 (`evaluate.py`, chuyển từ Phong 13/12; từ 14/12 thuộc GĐ2, xem `docs/giai_doan_2/`).
- **Nhật, Điền:** kiểm tra dữ liệu, chấm tay, viết, trích dẫn.

Mốc: bước 1 xong **trước 08/12** (Tuấn, đạt); `data/*.jsonl` xong **trước 09/12** (Phong, đạt), vì bước 3 cần; `evaluate.py` (Nhật, N6, hạn mới 16/12; trước đó Phong, hạn 13/12, **trễ**); bảng B0/B1/B2 trên val trước 13/12 (Tuấn, **trễ**: đã có câu trả lời, chờ `evaluate.py` và LLM-judge).

Thứ tự phụ thuộc: 0 → (1, 2 song song) → 3 → 4 → 5 → 6 → 7. Bước 8 bắt đầu sau bước 2.

## Kết quả giao nộp khi xong giai đoạn 1

1. `data/test_400.jsonl`, `data/val_100.jsonl`, `data/chunks.jsonl` kèm bảng thống kê.
2. Bảng so sánh các cách truy xuất trên val, và `data/retrieved_val.jsonl`, `data/retrieved_test.jsonl` dùng chung cho mọi cấu hình.
3. Bảng B0/B1/B2 trên test 400 (ROUGE-L, BERTScore, LLM-judge, kèm khoảng tin cậy 95%).
4. Số token/giây thật và ngân sách GPU đã tính lại cho giai đoạn 2.
5. Prompt trả lời đã chốt, dùng lại cho CLAIMS.

## Rủi ro

| Rủi ro | Dấu hiệu | Xử lý |
|---|---|---|
| vLLM không chạy trên T4 | Lỗi CUDA/kernel ở bước 1 | Theo các phương án dự phòng ở bước 1 |
| Recall truy xuất quá cao (mỗi câu chỉ cần một đoạn) | **Đã xảy ra 08/12:** R@5 97,2%, R@10 98,2% (test) | Cắt HyDE; đẩy tập multi-hop lên đường găng; nêu rõ trong báo cáo kèm lý do (80% câu hỏi nêu tên chủ thể của bài) |
| LLM trả lời dài, ROUGE thấp | Độ dài trung vị > 300 ký tự | Siết prompt, đặt `max_tokens` khoảng 150 |
| Hết quota Kaggle | Dùng > 15 giờ/tuần chỉ cho giai đoạn 1 | Cache kỹ, chỉ chạy test 400 sau khi chốt mọi thứ trên val |
