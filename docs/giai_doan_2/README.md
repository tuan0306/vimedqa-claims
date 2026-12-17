# Giai đoạn 2: Cài CLAIMS và hạ tầng đánh giá

**Thời gian:** 15/12 – 23/12/2026. Đây là các dòng "GĐ2: cài CLAIMS" (11/12 – 21/12) và "Chạy toàn bộ" (14/12 – 23/12) trong lịch tổng của `experiment_plan.md`. Lịch đã trễ vì GĐ1 kéo dài đến 14/12.

**Mục tiêu:** khi xong giai đoạn này, nhóm có:
- pipeline CLAIMS chạy được theo batch: tách claim → triple → đồ thị cục bộ → claim of interest → tóm tắt theo tầng → trả lời;
- đầu ra đủ mọi cấu hình CLAIMS (A1, A2, Full, H, R, Full-10, Fullg; không-T chỉ trên val) trên val 100, test 400 và multi-hop 180, cùng định dạng với baseline;
- file đồ thị cho từng câu, cho RQ3 (P8) và chấm tay đồ thị (Đ7/N5);
- `evaluate.py` (độ đo tự động) và `run_judge.py` (LLM-judge) chạy được. Nhãn judge của baseline đã có.

**Không thuộc giai đoạn này:** bảng kết quả cuối, chấm tay 50 câu (P6/N4), chấm đồ thị (Đ7/N5), phân tích lỗi, viết báo cáo. Tất cả thuộc GĐ3, từ 22/12.

Đặc tả chi tiết cho từng người:
- `P10_graph.md`: Phong, module đồ thị `src/claims/graph.py`.
- `D14_prompts_parse.md`: Điền, chuyển prompt vào code và parse đầu ra.
- `N6_evaluate.md`: Nhật, độ đo tự động `src/evaluate.py` và chấm tay N2.
- `judge_runner.md`: Tuấn, viết và chạy LLM-judge `scripts/run_judge.py`.

Quyết định chung vẫn ở `experiment_plan.md`, việc và hạn của từng người vẫn ở `phan_cong.md` (nguồn duy nhất). File này mô tả cách làm và thứ tự.

---

## Hiện trạng đầu vào (14/12)

| Thứ | Có ở đâu | Ghi chú |
|---|---|---|
| Đoạn truy xuất top-5 (B2) | `data/retrieved_{val,test}.jsonl`; multi-hop: Drive `outputs/multihop_baselines/retrieved_multihop.jsonl` | Mọi cấu hình CLAIMS **bắt buộc** đọc các file này (so sánh công bằng) |
| Top-10 (cho Full-10) | `data/runs/rerank_{val,test}.jsonl`, `.../rerank_multihop.jsonl` | Lấy 10 đoạn đầu, không truy xuất lại |
| Ngữ cảnh oracle multi-hop | `src/baselines.py`, cấu hình `B2g` (2 đoạn bằng chứng + 3 đoạn B2 đầu tiên không trùng) | Fullg dùng đúng tập đoạn này |
| Câu trả lời baseline | Drive `outputs/` (val, test) và `outputs/multihop_baselines/` | B0, B1, B2, B2-10, Bstar (+ B2g trên multi-hop) |
| Prompt trả lời dùng chung | `src/prompts.py::answer_prompt` | Mọi cấu hình CLAIMS dùng nguyên, chỉ khác ngữ cảnh |
| Bản nháp prompt CLAIMS | `docs/prompts_draft.md` (Đ12): Prompt 1 T v2.1 và không-T, 2, 4, 5, 6, fallback 6A/6B | **Chưa nằm trong code.** Bản T v2.1 chưa chạy thử (số đo trong file là của v2) |
| Prompt và tiêu chí judge | `docs/judge.md`, `src/prompts.py::judge_prompt` (`judge-v2`) | Đã chạy thử 200 câu val ngày 16/12 (`docs/judge.md`) |
| Bọc LLM + cache | `src/llm.py` (vLLM, SQLite, `fix_cjk`) | Cache là bản gốc của kết quả |
| Tập sạch | Drive `data/qa_errors_final.json` (106 câu lỗi) | Mọi bảng báo trên cả tập đủ và tập sạch |

---

## Pipeline và chia việc

```
đoạn (chunks.jsonl) ──[S1 LLM: Prompt 1 (+2)]──> claim theo đoạn          Điền: prompt + parse  │ Tuấn: chạy
claim ──[S2 LLM: Prompt 6, fallback 6A/6B/luật]──> triple theo claim      Điền: prompt + parse  │ Tuấn: chạy
(mỗi câu hỏi) claim của các đoạn của nó ──[S3 GPU: bge-m3, reranker]──> vector, điểm claim–câu hỏi   Tuấn
──[S4 CPU]──> gộp claim trùng, gộp thực thể (UPGMA 0,8), đồ thị, top-10 claim                         Phong
──[S5 LLM: Prompt 4]──> tóm tắt thử 1-hop ──[S6 reranker]──> xếp lại ──[S7 CPU]──> claim of interest, các tầng   Điền (prompt) │ Phong (lọc, tầng) │ Tuấn (chạy)
──[S8 LLM: Prompt 5, từng độ sâu, nén KMeans khi > 2k token]──> tóm tắt theo tầng                     Tuấn
──[S9 LLM: answer_prompt]──> câu trả lời                                                                Tuấn
câu trả lời ──[evaluate.py | run_judge.py]──> độ đo, nhãn                                               Nhật | Tuấn
```

- **S1, S2 chạy theo đoạn và theo claim, không theo câu hỏi.** Claim của một đoạn được tách một lần, dùng chung cho mọi câu hỏi và mọi cấu hình có đoạn đó (cache LLM lo việc này). Triple tách một lần cho mỗi claim (khóa theo văn bản claim).
- **Mỗi bước LLM là một lần `llm.generate()` cho mọi câu của lượt chạy** (quy tắc của dự án). S8 là vòng lặp theo độ sâu: mỗi vòng gom mọi (câu hỏi, claim of interest) cùng độ sâu vào một lần gọi.
- **Bước GPU không phải LLM (S3, S6, nén KMeans)** dùng `bge-m3` và `bge-reranker-v2-m3` như bước 3. S3 chạy ở tiến trình riêng. S4–S9 (`--steps s4-s9`): trên Kaggle 2×T4 chia **câu hỏi** cho mỗi GPU một worker, mỗi worker chạy vLLM (`gpu_memory_utilization` 0,70; 0,75 làm hết bộ nhớ khi nạp bge-m3 ở v7) cùng bge-m3 và reranker (nạp fp16 từ CPU) trên chính GPU đó, nên cả hai GPU cùng làm mọi bước (sửa 17/12; bản cũ để vLLM ở GPU 0, model phụ ở GPU 1 thì GPU 1 gần như ngồi chờ). Trên Colab 1×T4: cùng cách đó trong tiến trình chính. Đặt `JAX_PLATFORMS=cpu` (14/12: JAX có sẵn trên Colab chiếm VRAM làm reranker hết bộ nhớ).

### Định nghĩa các cấu hình (khớp `experiment_plan.md`)

| Mã | Tập đoạn đầu vào | Ngữ cảnh đưa vào `answer_prompt` | Chạy trên |
|---|---|---|---|
| A1 | top-5 (B2) | Mọi claim (đã gộp trùng) của 5 đoạn, xếp theo điểm reranker giảm dần, cắt ở `MAX_CONTEXT_CHARS` (16.000, như baseline) | val, test, multi-hop |
| A2 | top-5 | Cùng claim of interest với Full; mỗi claim of interest: toàn bộ claim trong thành phần liên thông của nó, **tóm tắt một lần** (prompt phẳng, Tuấn viết); nối theo thứ tự xếp hạng | val, test, multi-hop |
| Full | top-5 | Tóm tắt theo tầng của mỗi claim of interest, nối theo thứ tự xếp hạng | val, test, multi-hop |
| H | top-5 | Tóm tắt của Full **+ đoạn top-1** của B2 | val, test, multi-hop |
| R | — | **Khóa 17/12: R(H)** = câu trả lời H nếu (điểm reranker câu hỏi–nội dung Full) − (điểm câu hỏi–đoạn top-1) > **1,332**, không thì B2; câu không có tóm tắt lấy B2. Ngưỡng chốt trên val 100, áp nguyên lên test và multi-hop. **Không gọi LLM** | val, test, multi-hop |
| Full-10 | top-10 | Như Full | **chỉ val 100** (cắt khỏi test và multi-hop ngày 17/12: kém Full trên val, B2-10 không hơn B2; multi-hop chỉ chạy nếu còn quota) |
| Fullg | B2g (2 đoạn bằng chứng + 3 đoạn B2) | Như Full | multi-hop (cặp với B2g) |
| Full không-T | top-5 | Như Full, claim tách bằng Prompt 1 bản không-T | chỉ val (ablation T) |
| Full-q, H-q | top-5 | Như Full, H, nhưng claim of interest xếp theo **điểm S3** (claim–câu hỏi) thay cho điểm tóm tắt thử; bỏ S5–S6. Cải tiến của nhóm (thêm 17/12), lý do ở quyết định 9 | **Full-q: val, test, multi-hop. H-q: chỉ val** (kém H có ý nghĩa trên val 100, p = 0,04) |

A1, A2, Full, H, Full-q, Full-10, Fullg dùng claim **bản T** (giữ T ngày 17/12: Full-noT hơn Full trên val 100 nhưng không có ý nghĩa, p = 0,14; quy tắc đặt trước chỉ xem lại khi thua rõ rệt). Kết quả val 100 và toàn bộ quyết định khóa trước khi chạy test: `experiment_plan.md`, mục Mốc quyết định.

### Quyết định kỹ thuật (chốt 14/12)

Thay đổi một quyết định sau ngày này phải ghi lý do ở đây. Mục nào khác bài báo thì ghi vào phần Cài đặt của báo cáo.

1. **Tiền tố đầu ra giữ tiếng Anh:** `CLAIM:`, `NO_ADDITIONAL_CLAIMS`, `SUBJECT:` / `PREDICATE:` / `OBJECT:`, `ENTITY_1:` / `ENTITY_2:`; nội dung sau tiền tố là tiếng Việt.
   *Lý do:* đây là tiền tố đã chạy thử trong Đ12 (Qwen theo đúng định dạng). Tiền tố ASCII cố định thì parse bằng biểu thức chính quy ổn định, không vướng chuẩn hóa dấu tiếng Việt. Parser vẫn chấp nhận chữ thường, `**` và gạch đầu dòng (Đ14).

2. **Cả hai bản Prompt 1 chỉ nhận phần thân đoạn** (bỏ tiền tố `heading\nsection_title\n\n` mà `src/data.py::_format_chunk_text` đã ghép). Bản T nhận tiêu đề qua các trường riêng `{heading}`, `{keyword}`, `{section_title}`.
   *Lý do:* bản T không bị lặp tiêu đề. Bản không-T thì tiêu đề không lọt vào, nên ablation đo đúng tác dụng của việc neo tiêu đề.

3. **Tách bổ sung (Prompt 2) chạy đúng một lượt cho mọi đoạn,** dùng bản cùng loại với Prompt 1 (T đi với T, không-T đi với không-T). Claim của đoạn là claim của Prompt 1 nối với claim mới của Prompt 2.
   *Lý do:* bài báo dùng một lượt tách bổ sung. Chạy thử Đ12 cho thấy lượt này lấy lại được tiểu mục bị sót (mục *Điều trị* ở T1). Hai lượt trở lên làm token vào tăng gấp đôi lần nữa mà không có số đo nào cho thấy lợi.

4. **Luật cuối khi tách triple thất bại** (thay SciSpaCy của bài báo, vì SciSpaCy chỉ dùng được cho tiếng Anh): triple là `(keyword, "liên quan đến", keyword)`, với `keyword` lấy từ bài của đoạn nguồn đầu tiên. Claim thành một **vòng tự thân ở nút chủ thể của bài**, nên vẫn là láng giềng của mọi claim chạm vào nút đó.
   *Lý do:* không lấy cả câu claim làm thực thể, vì vector bge-m3 của các câu cùng bài thường có cosine trên 0,8, và UPGMA sẽ gộp nhầm chúng thành một nút. Không lấy `section_title` làm thực thể, vì các mục như "Nguyên nhân", "Điều trị" lặp ở mọi bài và sẽ nối nhầm các bài với nhau. Không thêm thư viện NER tiếng Việt chỉ cho một nhánh dự phòng hiếm. Thống kê đồ thị báo số claim phải dùng luật này (`triple_source = "rule"`).

5. **Nén bằng KMeans (phụ lục A.5):**
   - Kích hoạt khi tổng token của các tóm tắt con đưa vào một lần gọi Prompt 5 vượt **2.000** (đếm bằng tokenizer của Qwen), như bài báo.
   - Số cụm `k = min(số tóm tắt, max(2, trần(tổng token / 1.500)))`. Gom bằng `sklearn.cluster.KMeans(n_clusters=k, n_init=10, random_state=42)` trên vector bge-m3 đã chuẩn hóa.
   - Mỗi cụm tóm tắt bằng Prompt 5, với `{claims}` vẫn là claim hiện tại (giữ trọng tâm như bài báo nhấn mạnh), `max_tokens = 512`.
   - Tổng tóm tắt cụm vẫn vượt 2.000 thì lặp lại, tối đa 3 vòng. Sau 3 vòng thì bỏ cụm có điểm reranker (so với câu hỏi) thấp nhất cho tới khi vừa.
   - *Lý do:* bài báo chỉ nói "số cụm ước theo tổng độ dài". Lấy 1.500 token mỗi cụm thì đầu vào mỗi lần tóm tắt cụm dưới 2.000 token trong trường hợp thường, và đầu ra sau một vòng vừa ngưỡng khi tổng đầu vào dưới khoảng 7.500 token. Giới hạn vòng lặp để không chạy vô hạn. Đây là lựa chọn của nhóm, ghi vào báo cáo. Ghi `compressed = true` trong file đồ thị khi có nén.

6. **Gộp claim trùng trong từng câu hỏi** (khác bài báo, đã ghi ở `experiment_plan.md`):
   - Hai claim là trùng khi giống nhau sau chuẩn hóa (NFC, chữ thường, gộp khoảng trắng) hoặc khi cosine bge-m3 **> 0,95**. Gộp bắc cầu.
   - Claim đại diện là claim xuất hiện đầu tiên theo thứ hạng đoạn rồi theo thứ tự trong đoạn. Văn bản, triple và điểm reranker lấy từ claim đại diện; `sources` gồm mọi đoạn nguồn.
   - *Lý do:* top-5 thường gồm nhiều đoạn cùng bài, nên claim lặp gần nguyên văn sẽ thành nhiều cạnh song song, chiếm chỗ trong top-10 claim và lặp lại trong tóm tắt. Ngưỡng 0,95 chỉ bắt các câu gần như cùng chữ; hai câu khác nhau một con số (liều 40 mg với 80 mg) thường dưới ngưỡng này. P8 kiểm số cặp bị gộp trên val, nếu thấy gộp nhầm thì nâng ngưỡng trước khi chạy test.

7. **Tóm tắt thử (Prompt 4) cho claim không có láng giềng 1-hop:** truyền đúng dòng `(Không có mệnh đề liên quan.)` vào `{unique_contexts}`. Claim vẫn được tóm tắt thử và chấm điểm như mọi claim khác.
   *Lý do:* bài báo nối các claim láng giềng làm ngữ cảnh, nên không có láng giềng thì ngữ cảnh rỗng. Một dòng đánh dấu rõ ràng giữ đúng nghĩa đó, còn để trống thì prompt có tiêu đề mà không có nội dung. Lặp lại chính claim (đề xuất trước) sẽ khiến model tưởng có thêm bằng chứng.

8. **Phiên bản vLLM: ghim `vllm==0.34.0` trên Kaggle cho mọi lượt chạy đưa vào bảng kết quả**, như baseline val và test. Colab chỉ dùng để thử và gỡ lỗi; output Colab không vào bảng.
   - Baseline multi-hop ngày 14/12 chạy vLLM 0.35.0 trên Colab, nên **sinh lại trên Kaggle bằng 0.34.0** cùng phiên chạy CLAIMS multi-hop (khoảng 35 phút).
   - **Phải dùng file cache mới** (`outputs/llm_cache_multihop_v034.sqlite`), vì khóa cache của `src/llm.py` chỉ gồm model, prompt và tham số, không có phiên bản vLLM; dùng lại cache cũ sẽ trả về đúng output của 0.35.0.
   - Giữ bản 0.35.0 trên Drive làm lưu trữ. Đồng thời so hai bản để ghi vào báo cáo mức chênh do phiên bản.
   - *Lý do:* các phép so cặp trên multi-hop (B2 với Full, B2g với Fullg) phải cùng phiên bản vLLM, nếu không thì chênh lệch không chỉ đến từ phương pháp. Sinh lại rẻ hơn nhiều so với việc phải giải thích trong báo cáo.


9. **Chi tiết cài S4–S9 (17/12, `src/claims/pipeline.py`).** Bài báo không nói, nhóm chọn:
   - **Danh sách claim dài cắt ở `MAX_CONTEXT_CHARS` (16.000 ký tự, như baseline), xếp theo điểm reranker claim–câu hỏi giảm dần:** láng giềng 1-hop trong Prompt 4, toàn bộ claim của A1, claim của thành phần liên thông trong prompt phẳng A2. *Lý do:* claim chạm vào một nút trung tâm có thể có hàng trăm láng giềng, vượt `max_model_len` 8192; cắt theo điểm giữ claim liên quan nhất.
   - **Nén KMeans: cụm chỉ một phần tử giữ nguyên, không gọi Prompt 5.** *Lý do:* tóm tắt lại một văn bản không gộp được gì, chỉ thêm rủi ro mất chi tiết và tốn lời gọi. Mọi phần khác giữ đúng quyết định 5.
   - **A2:** prompt phẳng (`src/prompts.py::flat_prompt`) giữ nguyên 5 quy tắc của Prompt 5, chỉ đổi đầu vào thành "các mệnh đề liên quan"; cùng claim of interest, cùng tập claim và cùng giới hạn token ra (384) với Full, nên A2 so với Full chỉ khác cấu trúc tầng. Claim of interest không có láng giềng thì tóm tắt là chính nó, ở cả A2 lẫn Full.
   - **H:** tóm tắt của Full trước, đoạn top-1 cuối; đoạn luôn giữ, phần tóm tắt cắt cho vừa `MAX_CONTEXT_CHARS`.
   - **Output LLM rỗng** (tóm tắt thử, tóm tắt tầng, tóm tắt phẳng) thì dùng văn bản claim; tóm tắt cụm rỗng thì nối các thành viên. Câu không tách được claim nào: A1, A2, Full dùng prompt không ngữ cảnh (như B0), H chỉ còn đoạn top-1.
   - **Thứ tự khi hòa điểm:** theo số thứ tự claim (c2 trước c10). Láng giềng trong một tầng theo `graph.summary_plan`.
   - **Điểm reranker là logit, không qua sigmoid** (S3 claim–câu hỏi, S6 tóm tắt thử, tín hiệu R; sửa 17/12). *Lý do:* reranker chạy fp16, áp sigmoid thì điểm sát 1 bị làm tròn: ở lượt Kaggle v7, 200 điểm tóm tắt thử chỉ có 48 giá trị khác nhau, 51 điểm bằng đúng 1,0, nên thứ hạng claim of interest thực chất do quy tắc hòa điểm quyết định. Sigmoid đơn điệu nên logit giữ nguyên thứ tự. Ngưỡng của R (nếu dùng) chốt trên thang logit.
   - **Thêm Full-q, H-q** (`--coi-rank s3`, 17/12). *Lý do:* trên 20 câu val, bước xếp lại claim of interest theo tóm tắt thử (bài báo mục 3.3) giữ claim có điểm S3 cao nhất làm claim of interest chỉ ở 7/20 câu (đứng đầu 1/20). Claim trúng đáp án thường là láng giềng của nút trung tâm của bài, nên bị loại nhường cho một claim chung chung có tóm tắt thử điểm cao hơn; tóm tắt theo tầng của claim đó rồi làm rơi chi tiết đáp án (`medicine_9042`: "quả sung chín màu đỏ nâu", S3 = 8,1, bị loại; Full trả lời "tím đen" lấy từ quả si). Bài báo đánh giá trắc nghiệm, chỉ cần ý chính; ViMedAQA là câu hỏi mở cần chi tiết. Full giữ nguyên làm bản cài đúng bài báo; Full-q là cải tiến của nhóm, báo cáo riêng. Mô phỏng trên đồ thị 20 câu: số claim of interest gần như không đổi (3,9 so với 3,8), nên chi phí S8 tương đương; bỏ S5 tiết kiệm 10 lời gọi mỗi câu. Chọn cấu hình CLAIMS chính sau val 100, không chọn theo 20 câu.
   - **Tín hiệu cho R** ghi ở `outputs/claims/r_signals_<cấu hình>_<split>.jsonl`: điểm reranker của câu hỏi với nội dung Full (các tóm tắt nối lại) và với đoạn top-1, tính trong cùng lượt s4-s9.

---

## Lịch và việc từng người

Hôm nay 14/12 (thứ Hai). Họp Chủ nhật 20/12.

**Cập nhật 17/12 tối:** việc của Tuấn ngày 18–20/12 trên val đã xong sớm: P10 merge (PR #22), S4–S9 merge (PR #23), val 100 đủ cấu hình (Kaggle v11), judge mọi baseline (val, test) và CLAIMS trên val, quy tắc R và danh sách cấu hình chạy test đã khóa (`experiment_plan.md`, mục Mốc quyết định). Phong bắt đầu P8 được ngay (file đồ thị `outputs/graphs/*_val.jsonl`). Việc tiếp theo của Tuấn: chuẩn bị multi-hop (Fullg, dữ liệu multi-hop lên Kaggle, notebook sinh lại baseline multi-hop bằng vLLM 0.34.0), rồi chạy test 400.

| Ngày | Tuấn | Phong | Điền | Nhật |
|---|---|---|---|---|
| 14/12 tối | Duyệt plan này (8 quyết định đã chốt), gửi đặc tả cho nhóm, chuẩn bị Sheet P4/N2 | Đọc `P10_graph.md` | Đọc `D14_prompts_parse.md` | Đọc `N6_evaluate.md` |
| 15/12 | Khung `scripts/run_claims.py`: S1–S2 trên 20 câu val (dùng prompt nháp nếu Đ14 chưa xong) | **P10** bắt đầu; **P4** chấm tay 20 câu | **Đ14** (prompt vào `src/prompts.py` + `src/claims/parse.py`), mở PR sớm | **N6** hoàn thiện; **N2** chấm tay 20 câu |
| 16/12 | S3–S9, ghép code P10 và Đ14 từ nhánh Draft | **P10** tiếp (Draft PR) | **Đ14** tiếp (Draft PR) | **N6** tiếp |
| **17/12 — mốc** | Chạy CLAIMS trên 20 câu val, top-5 và top-10; so T với không-T; chạy thử H. Quyết định (xem dưới) | **P10** PR (hạn 17/12) | **Đ14** PR (hạn 17/12) | **N6** PR (hạn 17/12) |
| 18/12 | Duyệt và merge P10, Đ14, N6; sửa pipeline theo kết quả mốc; viết prompt tóm tắt phẳng A2; viết `run_judge.py` | Sửa PR P10 theo góp ý | Sửa PR Đ14 theo góp ý | Sửa PR N6 theo góp ý |
| 19/12 | Chạy A1, A2, Full, H, Full không-T trên val 100 (GPU, chạy nền); thử judge trên 20 câu P4/N2, chọn cỡ lô; chấm judge mọi baseline | — | Đ3 (hình) bắt đầu | — |
| 20/12 (họp) | Chốt quy tắc R trên val; **khóa mọi prompt và tham số**; chấm judge baseline (tiếp, nếu hết hạn mức ngày 19/12) | P8 bắt đầu (file đồ thị đã có từ lượt val) | Đ3 | Tính độ đo tự động cho baseline bằng `evaluate.py` |
| 21/12 | **Xong GĐ2 phần cài đặt:** Full chạy được trên val 100. Bắt đầu chạy test 400 | P8 | Đ5 bắt đầu; Đ6 chạy hộ | — |
| 22/12 – 23/12 | Chạy test 400, multi-hop (B2 và B2g, kèm sinh lại baseline multi-hop bằng vLLM 0.34.0, quyết định 8), Full-10; chấm judge các cấu hình CLAIMS khi có đầu ra | P8 (hạn 22/12) | Đ6 chạy hộ một phần cấu hình | Độ đo tự động cho các cấu hình CLAIMS khi có đầu ra |

### Mốc 17/12: quyết định gì

Chạy trên **cùng 20 câu val** (seed 42, như `run_baseline --limit 20`), top-5 và top-10.

- **T hay không-T** (theo `experiment_plan.md`): Tuấn chấm tay claim của khoảng 20 đoạn (đoạn của 20 câu này, cả hai bản), xem claim có sai so với đoạn gốc, thiếu thực thể chính hay bị cắt cụt không. Thêm hai số tự động: tỉ lệ claim có nêu `keyword` của bài (chuẩn hóa NFC, chữ thường) và điểm câu trả lời Full. Lưu ý từ 13/12: hai bản khác nhau cả ở tiêu đề lẫn cách viết prompt, nên chênh lệch đo được là gộp hai yếu tố.
- **H:** luôn giữ (gần như không tốn thêm).
- **Cắt hay giữ:** claim kém rõ rệt hoặc Full thua B2 rõ rệt thì cắt theo thứ tự **R → A1 → ablation T**. **Không cắt A2.**
- **Đo hình dạng đồ thị** trên 20 câu: bậc lớn nhất của nút, số claim of interest mỗi câu, số claim trong tầng 1 và độ sâu của mỗi claim of interest. Rủi ro cần xem: bản T bắt mọi claim nêu thực thể chính, nên nút của thực thể chính có thể thành nút trung tâm nối gần hết claim của bài. Khi đó mọi claim cùng bài là láng giềng của nhau, mỗi bài chỉ còn một claim of interest, và tầng 1 gồm gần hết claim của bài. Nếu thấy hiện tượng này (ví dụ đa số câu chỉ có 1–2 claim of interest), Tuấn quyết định cách xử lý trước khi chạy val 100.
- **Đo tốc độ thật** (token vào, token ra mỗi giây; thời gian mỗi bước), rồi tính lại bảng ngân sách bên dưới.

---

## Ngân sách GPU (ước tính, đo lại ở mốc 17/12)

**Số đoạn khác nhau cần tách claim** (đo 14/12 trên file truy xuất thật):

| Phạm vi | Đoạn khác nhau | Ký tự |
|---|---|---|
| val top-5 | 498 | 0,43 triệu |
| test top-5 | 1.933 | 1,68 triệu |
| multi-hop top-5 / B2g | 858 / 869 | 0,78 / 0,79 triệu |
| Mọi top-5 + B2g | 3.283 | 2,86 triệu |
| Top-10 (val 100, test 200, multi-hop 180) | 4.212 | 3,55 triệu |
| **Tổng mọi cấu hình** | **5.155** | **4,36 triệu** |

- **Số claim:** khoảng 0,012–0,022 claim mỗi ký tự (14,5 claim/đoạn 1.200 ký tự ngày 06/12; 80 claim/5 đoạn với bản T v2 trong `prompts_draft.md`), nên khoảng **50–95 nghìn claim** trước khi gộp trùng. Mỗi claim một lời gọi tách triple.
- **Token ra ước tính:** claim 1,5–2,5 triệu, triple 2–4 triệu, tóm tắt (thử + theo tầng + phẳng) khoảng 4–5 triệu, trả lời dưới 1 triệu. Tổng khoảng **8–12 triệu token ra**.
- **Token vào là nút thắt.** Lượt baseline multi-hop ngày 14/12 (Colab T4, vLLM 0.35.0): 1.080 prompt mất khoảng 35 phút, tốc độ token vào khoảng 900–1.500 mỗi giây. Prompt 1 và Prompt 6 dài, nên **bắt buộc đặt phần biến đổi ở cuối prompt** để vLLM dùng lại phần đầu chung (prefix caching, bật sẵn trong vLLM V1). Bản nháp Đ12 đã đặt như vậy, Đ14 phải giữ nguyên.
- Kết luận tạm: khoảng 10–20 giờ GPU T4 cho mọi cấu hình, chia cho nhiều tài khoản Kaggle (Đ6). Nếu số đo ở mốc 17/12 vượt khoảng 30 giờ: thu hẹp Full-10 (bỏ multi-hop hoặc giảm test 200 xuống 100) **trước khi** chạy test. Không thu hẹp test 400 của Full.

---

## Định dạng đầu ra (chốt trước khi code)

- **Câu trả lời:** `outputs/<cấu hình>_<split>.jsonl`, **cùng các trường với baseline** (`question_idx`, `topic`, `question`, `reference`, `config`, `chunk_ids`, `context`, `prediction`), để `evaluate.py` và `run_judge.py` xử lý mọi cấu hình như nhau. Chạy thử thêm hậu tố `_n20`. Tên cấu hình: `A1`, `A2`, `Full`, `H`, `R`, `Full-10`, `Fullg`, `Full-noT`, `Full-q`, `H-q`.
- **Claim theo đoạn:** `outputs/claims/claims_<T|noT>.jsonl`: `chunk_id`, `claims` (danh sách văn bản, sau Prompt 1 và Prompt 2).
- **Triple theo claim:** `outputs/claims/triples.jsonl`: `claim` (văn bản), `subject`, `predicate`, `object`, `source` (`p6` / `6a` / `6b` / `rule`).
- **Đồ thị theo câu:** `outputs/graphs/<cấu hình>_<split>.jsonl`, định dạng ở `P10_graph.md`. **Chốt ngày 17/12** cùng PR P10, trước mốc 18/12 mà P8 và Đ7/N5 cần.
- Mọi file nằm trong `outputs/` (gitignore), đưa lên Drive `outputs/` và Kaggle Dataset chung theo `quy_trinh.md`.

## Cấu trúc code mới

```
src/
├── prompts.py          # thêm Prompt 1 (T, không-T), 2, 4, 5, 6, 6A, 6B (Điền, Đ14); prompt tóm tắt phẳng A2 (Tuấn)
├── claims/
│   ├── __init__.py
│   ├── parse.py        # đọc đầu ra LLM: claim, triple, thực thể; tách thân đoạn (Điền, Đ14)
│   ├── graph.py        # gộp claim trùng, UPGMA, đồ thị, láng giềng, claim of interest, kế hoạch tóm tắt theo tầng (Phong, P10)
│   └── pipeline.py     # S1–S9 theo batch, nén KMeans, ghép ngữ cảnh A1/A2/Full/H (Tuấn)
└── evaluate.py         # ROUGE-L, BLEU, BERTScore, bootstrap, McNemar, kappa (Nhật, N6)
scripts/
├── run_claims.py       # chạy các bước, --split --config --limit --steps (Tuấn)
├── run_judge.py        # LLM-judge theo docs/judge.md (Tuấn)
├── graph_stats.py      # thống kê đồ thị cho RQ3 (Phong, P8)
└── make_notebook_claims.py  # notebook Kaggle 04_claims.ipynb, theo mẫu make_notebook_baseline.py (Tuấn)
```

Thư viện mới: `scipy` (UPGMA, McNemar exact), `scikit-learn` (KMeans), `google-genai` (gọi Gemini). Người dùng thư viện nào thì thêm vào `requirements.txt` trong PR của mình.

---

## Kết quả giao nộp khi xong giai đoạn 2

1. `src/claims/` và `scripts/run_claims.py` đã merge, có test; notebook Kaggle chạy được từ đầu.
2. Đầu ra A1, A2, Full, H, R, Full-10, Fullg (multi-hop) và Full không-T (val) trên đủ các tập trong bảng cấu hình, cùng file đồ thị.
3. `src/evaluate.py` và `scripts/run_judge.py` đã merge. Có nhãn judge cho mọi baseline và bắt đầu có nhãn cho CLAIMS.
4. Kết quả mốc 17/12 (T hay không-T, tốc độ thật, ngân sách tính lại) ghi vào `experiment_plan.md`.
5. Mọi prompt và tham số khóa ngày 20/12, trước khi chạy test.

## Rủi ro

| Rủi ro | Dấu hiệu | Xử lý |
|---|---|---|
| Không kịp mốc 17/12 (Tuấn ghép code từ 2 nhánh Draft chưa duyệt; judge đã dời sau mốc) | 16/12 tối S1–S9 chưa chạy được đầu cuối, hoặc nhánh Draft P10/Đ14 lệch giao diện | Ghép bằng bản tạm của Tuấn theo đúng giao diện trong đặc tả, thay bằng code của Phong và Điền khi PR merge; dời mốc sang 18/12 thay vì cắt bước |
| Prefill chậm, vượt quota | Mốc 17/12: hơn 2 phút/câu ở top-5 | Kiểm tra prefix caching (phần đầu prompt phải giống hệt nhau); thu hẹp Full-10; tách claim và triple trong một lời gọi (ý chưa làm trong `experiment_plan.md`) |
| Triple lỗi định dạng nhiều | Hơn 10% claim phải xuống fallback | Sửa Prompt 6 trên val; luật cuối (quyết định 4) bảo đảm không mất claim |
| Đồ thị rời rạc (32% câu test có cả 5 đoạn từ một bài) | Ít cạnh nối giữa hai bài | Không sửa, đây là kết quả cho RQ2/RQ3; so với multi-hop |
| Hết bộ nhớ GPU khi chạy vLLM cùng bge | `CUDA out of memory` khi nạp reranker | Tách GPU (Kaggle 2×T4) hoặc hai tiến trình; `JAX_PLATFORMS=cpu` |
| Judge Gemini trả JSON hỏng, hoặc tên model và hạn mức khác dự kiến | Lần gọi đầu (Tuấn, 18–19/12) | Thử ngay 18/12 trên 20 câu; quy tắc gọi lại ở `docs/judge.md` |
| Lẫn tiếng Trung trong claim hoặc tóm tắt | `fix_cjk` báo nhiều câu phải cắt | Đã có cơ chế sinh lại; đếm và báo trong thống kê |
