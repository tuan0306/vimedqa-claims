# Phân công

Thành viên: **Tuấn** (trưởng nhóm), **Phong**, **Nhật**, **Điền**.

- **Tuấn**: phần lõi kỹ thuật (vLLM, truy xuất, CLAIMS, baseline), phân tích kết quả, và **rà soát, duyệt cuối mọi phần**.
- **Phong**: chuẩn bị dữ liệu (các module có đặc tả rõ, có test), cùng chấm tay.
- **Điền**: soạn prompt tiếng Việt và hướng dẫn chấm; từ GĐ2 thêm một việc code nhỏ (Đ14: đưa prompt vào code và đọc đầu ra LLM); phần viết: các phần báo cáo không phụ thuộc kết quả, trích dẫn, hình minh họa, LaTeX.
- **Nhật**: kiểm tra dữ liệu, chấm tay, và code đánh giá tự động (`src/evaluate.py`, N6, chuyển từ Phong ngày 13/12).

## Tình trạng (cập nhật 16/12)

- **Xong:** P1, P2, P7 (PR #14, sửa ở PR #15), tập multi-hop (thay P9, P5, N3, Đ13; bản cuối 14/12: 180 câu, Drive `data/multihop_final.jsonl`, xem `docs/multihop_generation.md`), N1, Đ1, Đ2, Đ12 (PR #12). Đ10 do Tuấn làm thay 13/12 (phân xử không mù, xem `experiment_plan.md` mục Dữ liệu). Bước 5 của Tuấn (PR #13). **16/12:** Đ14 (PR #19), N6 (PR #18) và `scripts/run_judge.py` của Tuấn (PR #20, prompt judge-v2) đã merge.
- **Trễ:** ~~`evaluate.py` (N6, chuyển từ Phong sang Nhật 13/12, chưa có PR)~~ **xong 16/12 (PR #18)**. Tuấn: ~~chọn model chấm (hạn 11/12)~~ **chốt 14/12: Gemini 3.5 Flash-Lite** (`experiment_plan.md`, mục Đánh giá). ~~Tiêu chí ĐÚNG / MỘT PHẦN / SAI và prompt judge (hạn 12/12)~~ **xong 14/12:** `docs/judge.md`, prompt ở `src/prompts.py` (chưa chạy thử trên Gemini).
- **Hết bị chặn 14/12:** P4/N2 có tiêu chí ở `docs/judge.md`, chấm theo đúng tiêu chí đó (câu multi-hop chấm hai trường).
- **P9 bỏ (13/12):** câu multi-hop do Claude Opus 5.5 sinh trực tiếp theo tiêu chí cố định trong `docs/multihop_generation.md`, Phong không phải chạy. P5/N3 kiểm tra **169 câu** (không phải ~300). **Sửa 14/12: P5, N3, Đ13 bỏ.** Claude làm lại tập (quy tắc v2 + lọc rò rỉ truy xuất bằng GPU), tập cuối 180 câu `data/multihop_final.jsonl`, không kiểm tra tay.
- **GĐ2 (plan 14/12, `docs/giai_doan_2/README.md`):** chia phần code CLAIMS cho Phong (P10, module đồ thị) và Điền (Đ14, prompt + parse); N6 chuyển sang GĐ2. LLM-judge (viết và chạy `scripts/run_judge.py`) do Tuấn làm, 18–20/12. Đặc tả từng việc nằm trong `docs/giai_doan_2/`.
- **Đang tới hạn:** P10 và P4/N2 (cùng 17/12; ~~Đ14, N6~~ xong 16/12), mốc CLAIMS 20 câu val của Tuấn (17/12).

## Quy tắc chung
Các bước cụ thể (git, Pull Request, Drive, Kaggle, chấm tay): xem `quy_trinh.md`.
- **Code:** mỗi việc làm trên một nhánh riêng, mở Pull Request trên GitHub. **Chỉ Tuấn được merge** vào `main`. PR phải có test, và test phải chạy qua.
- **Tài liệu và slide:** gửi bản nháp cho Tuấn duyệt. Bản cuối do Tuấn chốt.
- Nộp đúng định dạng và đúng hạn. Chưa chắc thì hỏi trước khi làm, đừng đoán.
- Việc chấm tay theo cặp phải **chấm độc lập**: không bàn với nhau, không xem kết quả của người kia trước khi nộp.
- Mọi file chấm tay dùng Google Sheets theo mẫu được giao (người soạn ghi ở bảng "Ai làm gì" bên dưới, Tuấn duyệt). Không đổi tên cột.
- **Báo cáo viết bằng tiếng Anh**, template ACL Short Paper, **tối đa 4 trang** nội dung chính (không tính References). Tài liệu nội bộ viết tiếng Việt.
- **Trễ hạn:** biết sẽ trễ thì báo trong nhóm chat **trước hạn ít nhất 1 ngày**, ghi rõ đã xong đến đâu.

---

## Tuấn

| Thời gian | Việc |
|---|---|
| 06/12 – 08/12 | Bước 0 (repo, venv), **bước 1 (chạy thử vLLM trên Kaggle)** |
| 08/12 – 13/12 | Bước 3 (truy xuất), bước 4 (`llm.py` + cache), bước 5 (baseline, gồm **prompt trả lời dùng chung** cho B0–B\* và mọi cấu hình CLAIMS), LLM-judge trong bước 6 (gồm **tiêu chí ĐÚNG / MỘT PHẦN / SAI** và prompt judge; gửi tiêu chí cho P4/N2 trước 12/12, dùng lại cho P6/N4), bước 7 |
| 06/12 – 18/12 | Hướng dẫn chấm: tự soạn cho P4/N2, P6/N4 (tiêu chí judge ở trên) và Đ7/N5 (chấm đồ thị, cùng lúc chốt định dạng file đồ thị trước 18/12); ~~duyệt hướng dẫn multi-hop do Điền soạn (Đ13)~~ (bỏ 14/12). Gửi **trước ngày bắt đầu** của mỗi việc chấm |
| 10/12 – 12/12 | **Đường găng:** chọn model sinh câu và model chấm (đều khác họ Qwen, **hai model khác nhau**, trước tối 11/12); viết và thử prompt sinh câu multi-hop trên khoảng 10 cặp, giao cho Phong chạy (P9). Sửa 09/12: Tuấn không tự chạy sinh câu nữa, để dồn thời gian cho bước 5–6 và CLAIMS |
| 11/12 – 21/12 | GĐ2 (`docs/giai_doan_2/README.md`): ghép pipeline CLAIMS (`src/claims/pipeline.py`, `scripts/run_claims.py`, nén KMeans, ngữ cảnh A1/A2/Full/H, quy tắc R); tự viết prompt tóm tắt phẳng cho A2 (bài báo không có); viết và chạy LLM-judge (`docs/giai_doan_2/judge_runner.md`, 18–20/12); duyệt PR P10, Đ14, N6; mốc 17/12. ~~Chuyển prompt Đ12 vào `src/prompts.py`~~ (giao Điền, Đ14) |
| 14/12 – 23/12 | Chạy toàn bộ cấu hình |
| trước 07/12 | Tạo thư mục `report/` từ template ACL (để Điền nộp Đ2) |
| 22/12 – 30/12 | Phân tích, viết báo cáo (tiếng Anh): Abstract, **mục 4** Method, **mục 5** Experimental Setup (trừ phần Data), **mục 6** Results and Analysis, **mục 7** Conclusion and Future Work, **mục 8** Summarization of the proposed method (những thay đổi của nhóm so với bài báo). **Duyệt mọi PR và bản nháp** |

---

## Phong

| # | Thời gian | Việc | Giao | Đạt khi |
|---|---|---|---|---|
| P1 | 06/12 – 09/12 | **Bước 2: `src/data.py`** theo đặc tả trong `plan_giai_doan_1.md`: tải ViMedAQA, lấy mẫu test 400 / val 100 (seed 42, phân tầng, mỗi bài tối đa 1 câu), parse kho bằng `ast.literal_eval`, chuẩn hóa NFC, chia đoạn | PR gồm `src/data.py`, `scripts/prepare_data.py`, test trong `tests/`. File `data/*.jsonl` (tên và trường theo bước 2 của plan) **không đưa vào git**: tải lên Drive `data/` sau khi PR được merge | Test qua: chia đoạn không mất chữ, ID không trùng, cùng seed ra cùng mẫu. Tuấn duyệt PR |
| P2 | 09/12 – 10/12 | Bảng thống kê dữ liệu cho báo cáo (**tiếng Anh**): số bài, số đoạn, độ dài, phân bố theo chủ đề; % context gốc tìm thấy trong kho | PR gồm `scripts/data_stats.py`; bảng in ra dán vào mô tả PR để Điền dùng | Số liệu sinh lại được bằng script |
| P4 | **15/12 – 17/12** (dời từ 12–13/12) | Chấm tay 20 câu trả lời baseline trên val (cặp với Nhật) theo **đúng tiêu chí `docs/judge.md`**, để đo độ đồng ý giữa người và judge và chọn cỡ lô (model chấm đã chốt). **Phụ thuộc:** Tuấn gửi Sheet và 20 câu (không ghi tên cấu hình) | Sheet: `question_idx`, nhãn ĐÚNG / MỘT PHẦN / SAI, lý do 1 câu | Đủ 20 nhãn, có lý do cho mọi nhãn khác ĐÚNG |
| P7 | 12/12 – 13/12 | **Chọn cặp bài cho tập multi-hop** (bước 8, không cần LLM): ghép bài có liên kết bằng `keyword` và thực thể trùng giữa các đoạn; **khoảng 350 cặp** (dư cho cặp sinh câu hỏng), mỗi cặp kèm 2 đoạn có thực thể chung. Yêu cầu: (1) **cân bằng loại liên kết**: thuốc–bệnh, bệnh–bộ phận cơ thể, dược liệu–bệnh, mỗi loại khoảng 1/3 (loại nào không đủ thì ghi số thật); (2) **mỗi bài nằm trong tối đa 3 cặp**, để vài bài phổ biến (vd "tăng huyết áp") không chiếm cả tập; (3) so khớp `keyword` **theo ranh giới từ, giữ dấu, keyword từ 2 âm tiết trở lên** (keyword 1 âm tiết như "ho" sẽ khớp nhầm, vd trong "cho"); (4) mỗi cặp ghi **thực thể cầu nối** (thực thể xuất hiện ở cả hai bài, nối bài A sang bài B) và loại liên kết. Prompt sinh câu dùng trường này để câu hỏi **chỉ nêu tên một thực thể**; nêu cả hai thì BM25 lấy được cả hai bài ngay và tập multi-hop mất tác dụng | PR gồm `scripts/pair_articles.py` + test; file `data/multihop_pairs.jsonl` lên Drive, mỗi dòng: ID 2 bài, 2 đoạn, thực thể cầu nối, loại liên kết | Không cặp nào là 2 bài trùng nội dung; không bài nào quá 3 cặp; in bảng số cặp theo loại liên kết; đọc ngẫu nhiên 20 cặp thấy liên quan thật và thực thể cầu nối đúng. Tuấn duyệt PR |
| P9 | 13/12 – 14/12 | **Chạy sinh khoảng 300 câu multi-hop thô** từ `data/multihop_pairs.jsonl` (P7), bằng prompt và model Tuấn giao. **Không sửa prompt**; output lỗi định dạng thì ghi lại, báo Tuấn | File `data/multihop_raw.jsonl` lên Drive: mỗi câu có ID 2 bài, 2 đoạn bằng chứng, câu hỏi, đáp án | Đủ khoảng 300 câu (mục tiêu còn khoảng 150 câu sau khi lọc), mọi câu đủ trường; Tuấn đọc ngẫu nhiên 10 câu trước khi giao P5/N3 |
| P5 | **BỎ 14/12** (Claude làm thay, xem Tình trạng) · 15/12 – 19/12 | Kiểm tra **toàn bộ** khoảng 300 câu multi-hop thô (cặp với Nhật) theo 3 tiêu chí trong hướng dẫn | Sheet: ID, đạt/loại theo từng tiêu chí, lý do loại | Đủ mọi dòng, mọi câu loại có lý do |
| P10 | 15/12 – 17/12 | **Module đồ thị CLAIMS `src/claims/graph.py`**: gộp claim trùng, gộp thực thể bằng UPGMA (0,8, luật thực thể số), dựng đồ thị, láng giềng 1-hop, chọn claim of interest, kế hoạch tóm tắt theo tầng; **chốt định dạng file đồ thị**. Đặc tả: `docs/giai_doan_2/P10_graph.md` | PR gồm `src/claims/graph.py` + `tests/test_claims_graph.py` (thêm `scipy` vào `requirements.txt`) | Đủ 7 nhóm test trong đặc tả, chạy ở local không cần GPU; Tuấn duyệt PR. **Hạn 17/12**; Draft PR từ 15/12 vì mốc 17/12 ghép code từ nhánh |
| P8 | 20/12 – 22/12 | **Thống kê đồ thị cho RQ3:** từ file đồ thị Tuấn xuất ra, tính mỗi câu: số nút, số cạnh, số cạnh nối giữa hai bài, số thành phần liên thông, độ đa dạng nguồn (tỉ lệ đoạn đầu vào có claim trong bản tóm tắt) | PR gồm `scripts/graph_stats.py` + test trên đồ thị nhỏ tính tay | Số liệu sinh lại được; Tuấn duyệt PR. **Phụ thuộc:** Tuấn chốt định dạng file đồ thị trước 18/12 |
| P6 | 22/12 – 24/12 | Chấm tay 50 câu trả lời cuối (cặp với Nhật). Tuấn chọn ngẫu nhiên 50 câu test, mỗi câu kèm câu trả lời của một cấu hình (trộn B0–Full, **không ghi tên cấu hình** để người chấm không bị ảnh hưởng). Dùng để đo độ khớp giữa người chấm và LLM chấm | Sheet như P4 | Đủ 50 nhãn |

**Giao diện `evaluate.py`** (N6). Giữ đúng tên hàm và kiểu dữ liệu để code của Tuấn gọi được:

```python
rouge_l(preds: list[str], refs: list[str]) -> list[float]            # tokenizer âm tiết, chữ thường, giữ dấu
bertscore_f1(preds: list[str], refs: list[str]) -> list[float]       # xlm-roberta-large; import bert_score bên trong hàm
bleu(preds: list[str], refs: list[str]) -> float                       # BLEU-4 corpus-level, cùng tokenizer âm tiết với rouge_l
bootstrap_ci(scores: list[float], n: int = 1000, seed: int = 42) -> tuple[float, float, float]  # (trung bình, cận dưới, cận trên) 95%
mcnemar(a: list[bool], b: list[bool]) -> float                        # p-value, bản exact (binomial)
cohen_kappa(l1: list[str], l2: list[str]) -> float
```

- `bert-score` cần tải model khoảng 1,4 GB nên không có trong `requirements.txt`. Test của `bertscore_f1` dùng `pytest.importorskip("bert_score")`.
- Được thêm `scipy` vào `requirements.txt` nếu cần.
- Recall@k và MRR **không** làm ở đây: đã có trong `src/retrieval.py` (bước 3, `retrieval_metrics`).

## Điền

| # | Thời gian | Việc | Giao | Đạt khi |
|---|---|---|---|---|
| Đ1 | 07/12 – 10/12 | Tra license và bài báo gốc của ViMedAQA và ViMedAQA-database | Ghi chú + BibTeX | Có link nguồn chính thức |
| Đ2 | 07/12 – 12/12 | `references.bib` cho mọi tài nguyên: CLAIMS, ViMedAQA, ViHealthQA, Qwen2.5, bge-m3, bge-reranker-v2-m3, vLLM, BM25, RRF, HyDE, ROUGE, BERTScore, Cohen's kappa. Related Work: RAG (Lewis et al. 2020), RAPTOR, GraphRAG (Edge et al. 2024), MedGraphRAG, KGP, SiReRAG, MedRAG, propositions / Dense X Retrieval (Chen et al. 2024). Các bài này đều có trong mục References của bài báo CLAIMS | `references.bib` | Mỗi mục lấy từ nguồn chính thức (ACL Anthology, arXiv, trang model), không tự gõ tay |
| Đ12 | 11/12 – 14/12 | **Soạn bản nháp prompt tiếng Việt cho CLAIMS** từ phụ lục A của bài báo (`docs/2026.acl-long.743.md`). Không dịch máy móc, mà viết lại cho bài sức khỏe phổ thông tiếng Việt: Prompt 1 (tách claim, **có `heading` + `keyword` của bài, mỗi claim bắt buộc nêu thực thể chính**, bỏ phần thời gian, cỡ mẫu, p-value) **và bản không-T** của Prompt 1 (dịch sát prompt bài báo, không có tiêu đề; dùng cho ablation T), Prompt 2, 4, 5, 6. **Không làm** Prompt 3 (HyDE đã cắt) và Prompt 7 (prompt trả lời dùng chung của Tuấn, bước 5). Mỗi prompt kèm 2 ví dụ tốt và 1 ví dụ xấu lấy từ đoạn thật trong kho. Thử Prompt 1 với Qwen2.5-7B-Instruct trên HuggingChat hoặc Qwen Chat cho 5 đoạn, ghi lỗi thấy được (claim thiếu tên thuốc/bệnh, bịa, lẫn tiếng Anh). **Prompt 1 nộp trước, hạn 12/12**; các prompt còn lại hạn 14/12 | `docs/prompts_draft.md` (không viết code; Tuấn chuyển vào `src/prompts.py`) | Mỗi prompt có ví dụ lấy từ kho thật; có ghi chú kết quả thử Prompt 1 |
| Đ13 | **BỎ 14/12** (Claude làm thay, xem Tình trạng) · 13/12 – 14/12 | **Hướng dẫn chấm và Sheet mẫu cho P5/N3** (kiểm tra câu multi-hop) theo 3 tiêu chí ở bước 8 của `plan_giai_doan_1.md`, mỗi tiêu chí kèm 2 ví dụ đạt và 2 ví dụ loại, theo mẫu Sheet N1 (tab Hướng dẫn + tab Chấm). **Không gồm** tiêu chí ĐÚNG / MỘT PHẦN / SAI (Tuấn làm, bước 6) | Google Sheets trong Drive `cham_tay/` | Tuấn duyệt trước 15/12 (ngày P5/N3 bắt đầu) |
| Đ14 | 15/12 – 17/12 · **xong 16/12 (PR #19)** | **Đưa prompt CLAIMS vào code và đọc đầu ra LLM:** chép nguyên văn Prompt 1 (T, không-T), 2, 4, 5, 6, 6A, 6B từ `prompts_draft.md` vào `src/prompts.py` kèm hàm dựng prompt; viết Prompt 2 bản không-T theo ghi chú mục 4.1; `src/claims/parse.py` đọc claim, triple, thực thể. Đặc tả: `docs/giai_doan_2/D14_prompts_parse.md` | PR gồm `src/prompts.py`, `src/claims/__init__.py`, `src/claims/parse.py`, `tests/test_claims_parse.py` | Đủ 9 nhóm test trong đặc tả (dùng output thật trong `prompts_draft.md`); Tuấn duyệt PR. **Hạn 17/12**; Draft PR từ 15/12 vì mốc 17/12 ghép code từ nhánh |
| Đ3 | 19/12 – 22/12 | **Vẽ hình (chữ trong hình bằng tiếng Anh)**, dời từ 08–14/12 vì pipeline còn đổi đến mốc 17/12: (1) sơ đồ pipeline CLAIMS của nhóm; (2) ví dụ minh họa bài toán (một câu hỏi, các đoạn truy xuất, đồ thị nhỏ, câu trả lời; giữ nguyên câu tiếng Việt, kèm bản dịch tiếng Anh) | File hình (PDF ưu tiên, hoặc PNG) + file nguồn `.drawio` | Đúng pipeline trong `experiment_plan.md`; đọc rõ khi in ở cỡ một cột ACL; Tuấn duyệt |
| Đ10 | 12/12 – 13/12 | **(Tuấn làm thay 13/12, có LLM hỗ trợ, đã xem nhãn của hai người nên không mù; Sheet "Phân xử câu lệch N1" trong `cham_tay/`.)** **Phân xử câu lệch N1:** với mỗi câu mà Tuấn và Nhật chấm khác nhau (có lỗi / không lỗi), Điền chấm lại theo đúng hướng dẫn N1, **không xem nhãn và ghi chú của hai người**. Tuấn gửi danh sách câu lệch (chỉ cột câu hỏi, đáp án, context) sau khi N1 xong | Sheet: `question_idx`, có lỗi, loại lỗi, ghi chú | Đủ mọi câu lệch |
| Đ5 | 21/12 – 25/12 | (Dời từ 14–20/12 để ưu tiên Đ12–Đ13.) **Bản nháp báo cáo bằng tiếng Anh**, các phần không phụ thuộc kết quả: **mục 1** Introduction (khoảng 0,5 trang), **mục 2** Problem Description (khoảng 0,5 trang, gồm hình ví dụ ở Đ3), **mục 3** Related Work (khoảng 0,4 trang), **phần Data trong mục 5** Experimental Setup (khoảng 0,3 trang, dùng bảng P2). Cả báo cáo chỉ có **4 trang** nội dung chính, nên phải viết ngắn. Đồng thời bổ sung vào `references.bib` các mục còn thiếu (model sinh câu, model chấm do Tuấn chọn; `bm25s`), vì Điền giữ file này | Các file `.tex` trong `report/` + `references.bib` | Đúng yêu cầu ở `LM-code_requirements.md`; không vượt số trang ước tính; mọi `\cite` có trong `references.bib`; Tuấn duyệt |
| Đ6 | 14/12 – 23/12 | Chạy hộ notebook Kaggle bằng quota của mình khi Tuấn gửi: **không sửa code**, chỉ chạy và tải output. Tuấn chia sẻ một Kaggle Dataset riêng tư (code + dữ liệu) cho Điền, nên **không cần token GitHub** | Output + ảnh chụp log cuối | Output đủ file, log không lỗi |
| Đ7 | 22/12 – 25/12 | Chấm 30 đồ thị CLAIMS (cặp với Nhật) | Sheet theo mẫu | Đủ 30 đồ thị |
| Đ8 | 26/12 – 29/12 | Ghép báo cáo: dán bảng kết quả, đánh số hình/bảng, kiểm tra giới hạn **4 trang** (không tính References) | File `.tex` biên dịch được + PDF | Biên dịch không lỗi; nội dung chính ≤ 4 trang |
| Đ9 | 29/12 – 30/12 | **Mục 9 của báo cáo:** nén code, dữ liệu, notebook, đưa lên Google Drive, chia sẻ "Anyone with the link", ghi link vào báo cáo | File zip trên Drive + link trong `.tex` | Mở link bằng trình duyệt ẩn danh vẫn tải được; Tuấn kiểm tra |

**Điền nộp ở đâu:**

| Việc | Nộp vào | Cách nộp |
|---|---|---|
| Đ1 | Ghi chú + link nguồn ghi trong mô tả PR của Đ2; BibTeX gộp vào `report/references.bib` | Pull Request (chung với Đ2) |
| Đ2 | Repo: `report/references.bib` | Pull Request |
| Đ3 | Repo: `report/figures/` (PNG/PDF + file nguồn `.drawio`) | Pull Request |
| Đ5, Đ8 | Repo: `report/` (các file `.tex`) | Pull Request |
| Đ9 | Drive: `NLP-final/nop_bai/` (file zip); link ghi vào `report/` | Pull Request cho phần link |
| Đ6 | Drive: `NLP-final/outputs/`; ảnh log cuối gửi trong nhóm chat | Tải lên Drive + nhắn nhóm |
| Đ12 | Repo: `docs/prompts_draft.md` | Pull Request |
| Đ13 | Drive: `NLP-final/cham_tay/` (Sheet mẫu) | Gửi link trong nhóm chat |
| Đ7, Đ10 | Drive: `NLP-final/cham_tay/` | Sheet theo mẫu |

Pull Request không cần dòng lệnh: trên GitHub, vào thư mục `report/` → **Add file → Upload files** (hoặc sửa file bằng nút bút chì) → chọn **Create a new branch and start a pull request**.

## Nhật

| # | Thời gian | Việc | Giao | Đạt khi |
|---|---|---|---|---|
| N1 | 09/12 – 11/12 | Đọc **toàn bộ 500 câu** (`test_400.jsonl` + `val_100.jsonl`, Sheet mẫu trong Drive `cham_tay/`), ghi lỗi dữ liệu theo 5 loại: (1) câu hỏi phụ thuộc ngữ cảnh, đọc riêng không hiểu; (2) câu hỏi sai dạng (tiếng Anh, kiểu trắc nghiệm không có lựa chọn, sai chính tả nặng); (3) đáp án không có trong context; (4) đáp án không trả lời đúng câu hỏi (quá chung, lặp lại câu hỏi, trả lời ý khác); (5) câu hỏi quá chung, nhiều đáp án đúng. Không chấm đúng/sai về y khoa. **Chấm độc lập**, không xem kết quả của người khác. Khoảng 170 câu/ngày | Sheet: `question_idx`, có lỗi, loại lỗi, ghi chú | Đủ 500 dòng. Tuấn so với bản chấm của Tuấn và tính kappa. Câu lệch do Điền phân xử (Đ10), không hỏi lại Nhật để giữ chấm độc lập |
| N2 | **15/12 – 17/12** (dời từ 12–13/12) | Chấm tay 20 câu (cặp với Phong), như P4 | Như P4 | Như P4 |
| N3 | **BỎ 14/12** (Claude làm thay, xem Tình trạng) · 15/12 – 19/12 | Kiểm tra **toàn bộ** khoảng 300 câu multi-hop (cặp với Phong), như P5 | Như P5 | Như P5 |
| N4 | 22/12 – 24/12 | Chấm tay 50 câu trả lời cuối (cặp với Phong), như P6 | Như P6 | Như P6 |
| N5 | 22/12 – 25/12 | Chấm 30 đồ thị CLAIMS (cặp với Điền) | Như Đ7 | Như Đ7 |
| N6 | 14/12 – **17/12** (chuyển sang GĐ2 ngày 14/12) · **xong 16/12 (PR #18)** | **Độ đo tự động: `src/evaluate.py`**, đúng các hàm ở mục "Giao diện `evaluate.py`" bên dưới. Đặc tả: `docs/giai_doan_2/N6_evaluate.md` | PR gồm `src/evaluate.py` + test | Có test cho câu tiếng Việt có dấu (ROUGE không về 0); test kappa và McNemar trên ví dụ tính tay. Tuấn duyệt PR. Chuyển từ Phong (P3) sang Nhật ngày 13/12 |

---

## Ai làm gì (tránh chồng việc)

| Thứ | Người làm | Người duyệt |
|---|---|---|
| Prompt trả lời dùng chung (B0, B1, B2, B\*, A1, A2, Full, H) | Tuấn | |
| Tiêu chí ĐÚNG / MỘT PHẦN / SAI + prompt LLM-judge | Tuấn | |
| Prompt CLAIMS 1 (T và không-T), 2, 4, 5, 6 | Điền (Đ12) | Tuấn |
| Đưa prompt CLAIMS vào `src/prompts.py`, đọc đầu ra (`src/claims/parse.py`) | Điền (Đ14) | Tuấn |
| Module đồ thị `src/claims/graph.py`, định dạng file đồ thị | Phong (P10) | Tuấn |
| Ghép pipeline CLAIMS (`src/claims/pipeline.py`, `scripts/run_claims.py`) | Tuấn | |
| Prompt tóm tắt phẳng (A2) | Tuấn | |
| Prompt sinh câu multi-hop, chọn model sinh câu và model chấm | Tuấn | |
| Chạy sinh câu multi-hop | Claude Opus 5.5 (thay P9, 13/12) | Tuấn |
| Hướng dẫn chấm: P4/N2, P6/N4, Đ7/N5 | Tuấn | |
| ~~Hướng dẫn chấm: P5/N3 (multi-hop)~~ (bỏ 14/12) | ~~Điền (Đ13)~~ | Tuấn |
| `src/evaluate.py` (độ đo tự động, bootstrap, McNemar, kappa) | Nhật (N6) | Tuấn |
| Chạy LLM-judge (`scripts/run_judge.py`) | Tuấn | |
| `references.bib` | Điền | Tuấn |

---

## Tuấn rà soát thế nào

- **Code (P1, P10, Đ14, N6):** duyệt qua PR, đối chiếu với đặc tả trong `docs/giai_doan_2/`. Chạy test; đọc phần logic chính (lấy mẫu, chia đoạn, tokenizer ROUGE). Không merge nếu thiếu test.
- **Chấm tay theo cặp:** tính Cohen's kappa. Kappa dưới khoảng 0,6 thì xem lại những dòng hai người lệch nhau.
- **Viết và hình (Đ3, Đ5, Đ8):** đối chiếu với `experiment_plan.md` và yêu cầu giảng viên; sửa trực tiếp trên bản nháp.
- **Trích dẫn (Đ1, Đ2):** mở link nguồn của vài mục ngẫu nhiên.
- **Chạy hộ (Đ6):** so số dòng output với số câu đầu vào.
