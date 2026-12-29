# Sufficient In, Insufficient Out

**Auditing Multi-Level Summarization on Local Knowledge Graphs for Vietnamese Medical Question Answering**

[![CI](https://github.com/tuan0306/vimedqa-claims/actions/workflows/ci.yml/badge.svg)](https://github.com/tuan0306/vimedqa-claims/actions/workflows/ci.yml)

Đồ án cuối kỳ NLP, đề tài LM03, Trường Đại học Khoa học Tự nhiên, ĐHQG-HCM.

| Báo cáo | Demo | Dữ liệu và kết quả |
|---|---|---|
| [`report/main.pdf`](report/main.pdf) | [`demo.ipynb`](demo.ipynb) | [Google Drive](https://drive.google.com/drive/folders/116gywdXnOfPYkm76nzFL4tSX22LvVcZ9) |

## Đồ án làm gì

CLAIMS (Guan et al., ACL 2026) trả lời câu hỏi y sinh bằng bản tóm tắt nhiều tầng của một đồ thị tri thức cục bộ, thay cho các đoạn văn đã truy xuất. Bài gốc không kiểm xem bản tóm tắt có còn giữ bằng chứng cần để trả lời hay không.

Nhóm cài lại CLAIMS cho hỏi đáp y khoa tiếng Việt và làm ba việc:

1. **Theo dõi bằng chứng.** Tách pipeline thành sáu thao tác. Sau mỗi thao tác, chấm xem ngữ cảnh còn đủ để trả lời không và câu trả lời có đúng không.
2. **Đối chứng cắt ngắn.** PassagesCut là chính các đoạn văn gốc, cắt để không dài hơn bản tóm tắt.
3. **Mention-Hop.** Lấy thêm đoạn của các bài viết được nhắc tên trong đoạn đã truy xuất, không cần đồ thị.

## Kết quả chính

| Ngữ cảnh đưa cho model | Trả lời đúng (%) | Đủ bằng chứng (%) |
|---|---:|---:|
| Passages: 5 đoạn gốc | **83,5** | **95,2** |
| PassagesCut: đoạn gốc cắt ngắn | 82,2 | 88,7 |
| CLAIMS: tóm tắt nhiều tầng | 61,5 | 67,5 |

Kết quả trên 600 câu ViMedAQA, đọc và viết đều bằng Qwen2.5-7B.

- Đoạn gốc cắt ngắn vẫn hơn CLAIMS 20,7 điểm, nên độ ngắn không phải là lý do CLAIMS kém.
- Phần lớn khoảng cách rơi vào những câu mà bản tóm tắt đã làm mất bằng chứng.
- Khoảng cách vẫn còn khi đổi sang Llama 3.1 8B, khi dùng model 14B để tóm tắt, khi cho model tóm tắt xem câu hỏi, và trên bộ quy định y tế ViHERMES.
- PassagesCut mất lợi thế khi đoạn chứa đáp án không đứng đầu danh sách.
- Trên 120 câu cần hai bài viết, Mention-Hop nâng tỉ lệ đúng từ 24,2% lên 46,7%.

Bảng đầy đủ, khoảng tin cậy và phân tích lỗi nằm trong báo cáo.

## Chạy demo

Mở `demo.ipynb` bằng Colab (GPU T4) hoặc Kaggle (GPU T4 x2), bật Internet rồi bấm Run All. Notebook tự tải code của repo này và kho bài viết từ Hugging Face. Kết quả chạy đã lưu sẵn trong file nên xem được ngay mà không cần GPU.

## Cài đặt trên máy

Cần Python 3.10 trở lên. Phần này đủ để chạy test, tính bảng và chấm điểm, không cần GPU.

```bash
git clone https://github.com/tuan0306/vimedqa-claims
cd vimedqa-claims
python -m venv .venv
.venv\Scripts\activate          # Windows; Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
```

Thư viện cần GPU (vLLM 0.34.0, sentence-transformers, bert-score) được cài ngay trong các notebook Kaggle.

## Tính lại các bảng từ kết quả có sẵn

`data/` và `outputs/` không nằm trong git. Tải `data.zip` và bốn file `outputs/outputs_*.zip` từ [Google Drive](https://drive.google.com/drive/folders/116gywdXnOfPYkm76nzFL4tSX22LvVcZ9). Mỗi zip chứa sẵn thư mục `vimedqa-claims/`, nên giải nén vào **thư mục cha** của repo để `data/` và `outputs/` rơi đúng chỗ. Sau đó chạy ở gốc repo:

```bash
python outputs/make_tables.py            # Bảng 1-4, Hình 2-3, câu hỏi hai bài
python -m scripts.analyze_gd6            # khoảng tin cậy, kiểm định McNemar, hiệu chỉnh Holm
python -m scripts.analyze_test           # các phép so trên 400 câu test, Mention-Hop
python -m scripts.analyze_sufficiency --set confirm
python -m scripts.analyze_depth          # bằng chứng còn lại theo vị trí trong cây
python -m scripts.analyze_rerun          # lượt chạy lại để kiểm độ ổn định
python -m scripts.eval_retrieval --split test
```

## Chạy lại thực nghiệm từ đầu

Các bước cần GPU chạy trên Kaggle (T4 x2) bằng notebook trong `notebooks/`. Mỗi notebook đã nhúng sẵn code cần dùng, và được sinh từ `scripts/make_notebook_*.py`. Output LLM được cache ra SQLite nên chạy lại không sinh lại từ đầu.

| Bước | Lệnh hoặc notebook | GPU |
|---|---|:---:|
| Lấy mẫu câu hỏi, chia đoạn kho bài | `python -m scripts.prepare_data` | |
| Truy xuất: BM25, bge-m3, RRF, rerank | `02_retrieval` | có |
| NoContext, NoRerank, Passages, Passages-10, GoldContext | `03_baseline` | có |
| CLAIMS và các biến thể trên test | `04_claims` | có |
| Câu hỏi hai bài | `05_multihop` | có |
| Mention-Hop | `06_hop`, `07_hop_answers` | có |
| BERTScore | `08_bertscore` | có |
| Các ngữ cảnh cắt ngắn | `09_contexts` | có |
| 200 câu mới | `10_fresh` | có |
| ViHERMES | `11_vihermes` | có |
| Llama 3.1 8B làm mọi bước | `12_model2` | có |
| Qwen2.5-14B viết tóm tắt | `13_writer14b` | có |
| Prompt tóm tắt có câu hỏi | `17_question` | có |
| 464 câu có đoạn đúng ở hạng 2-5 | `18_hard` | có |
| Chạy lại CLAIMS để kiểm độ ổn định | `20_rerun` | có |
| Chấm đúng/sai | `python -m scripts.run_judge --model gemini-3.5-flash-lite --files outputs/B2_test.jsonl` | |
| Chấm đủ/thiếu bằng chứng | `python -m scripts.run_sufficiency --model gemini-3.5-flash-lite --set confirm` | |
| ROUGE-L, BLEU-4 và bảng độ đo | `python -m scripts.run_metrics` | |

Hai lệnh chấm điểm gọi API Gemini và đọc khóa từ biến môi trường `GEMINI_API_KEY`. Không ghi khóa vào file nào trong repo. Notebook `00`, `01` chỉ kiểm tra môi trường; các bản `*_pilot` là lượt chạy thử ít câu.

## Tên cấu hình trong code và trong báo cáo

| Trong code | Trong báo cáo | Ngữ cảnh |
|---|---|---|
| `B0` | NoContext | Không có |
| `B1` | NoRerank | 5 đoạn, không xếp lại |
| `B2` | Passages | 5 đoạn đã xếp lại |
| `B2-10` | Passages-10 | 10 đoạn đã xếp lại |
| `Bstar` | GoldContext | Đoạn nguồn có sẵn trong ViMedAQA |
| `B2cut` | PassagesCut | 5 đoạn, cắt theo độ dài bản tóm tắt |
| `A1` | Claims | Mọi claim tách từ 5 đoạn |
| `A1cut` | ClaimsCut | Claim xếp hạng cao, cắt theo độ dài |
| `TreeCut` | GraphCut | Chỉ claim nối với claim gốc trong đồ thị |
| `LayerCut` | LayerCut | Như trên, xếp theo tầng |
| `A2` | FlatSum | Tóm tắt một lượt |
| `Full` | CLAIMS | Tóm tắt theo từng tầng |
| `A2-cq`, `Full-cq`, `B2cut-cq` | FlatSum+Q, CLAIMS+Q, PassagesCut-Q | Prompt tóm tắt có câu hỏi, và đoạn gốc cắt theo độ dài tương ứng |
| `H` | CLAIMS+Top1 | Bản tóm tắt kèm đoạn hạng 1 |
| `Full-q` | CLAIMS-QRoot | Chọn claim gốc theo độ liên quan với câu hỏi |
| `B2+hop-m10n3` | Mention-Hop | 5 đoạn kèm 3 đoạn của bài được nhắc tên |

Đuôi `_test` là 400 câu test, `_fresh` là 200 câu mới, `_hard` là 464 câu có đoạn đúng ở hạng 2-5, `_multihop` là câu hỏi hai bài. Chữ `g` sau tên cấu hình (`B2g`, `Fullg`) nghĩa là được cho sẵn cả hai đoạn đúng.

## Cấu trúc repo

```
src/            thư viện: dữ liệu, truy xuất, prompt, gọi LLM, độ đo, Mention-Hop
  claims/       pipeline CLAIMS: tách claim, dựng đồ thị, tóm tắt theo tầng
scripts/        lệnh chạy từng bước, chấm điểm, phân tích, sinh notebook
notebooks/      notebook thực nghiệm trên Kaggle
tests/          test tự động, chạy trên CI
report/         nguồn LaTeX và PDF của báo cáo
docs/           kế hoạch, nhật ký từng giai đoạn, tiêu chí chấm
demo.ipynb      demo hỏi đáp có dẫn nguồn
```

Tài liệu nên đọc trước: [kế hoạch thực nghiệm](docs/experiment_plan.md), [tiêu chí chấm](docs/judge.md), [dàn ý và số liệu của báo cáo](docs/giai_doan_7/README.md), [vị trí các file kết quả](docs/vi_tri_output.md), [quy trình làm việc](docs/quy_trinh.md).

## Dữ liệu, model và giấy phép

| Thành phần | Nguồn |
|---|---|
| Câu hỏi | [`tmnam20/ViMedAQA`](https://huggingface.co/datasets/tmnam20/ViMedAQA) (Tran et al., 2024), CC BY-NC 4.0 |
| Kho bài viết | [`tmnam20/ViMedAQA-database`](https://huggingface.co/datasets/tmnam20/ViMedAQA-database), 2.665 bài của youmed.vn, 29.322 đoạn |
| Câu hỏi hai bài | 180 câu nhóm tạo thêm bằng Claude Opus 5.5, có kiểm tra tự động và người đối chiếu |
| Kiểm chứng ngoài | [ViHERMES](https://github.com/ura-hcmut/ViHERMES) (Nguyen et al., 2026), 160 câu |
| Model đọc và viết | Qwen2.5-7B-Instruct AWQ; Qwen2.5-14B-Instruct AWQ và Llama 3.1 8B để đối chiếu |
| Truy xuất | BM25 (bm25s), BAAI/bge-m3, BAAI/bge-reranker-v2-m3 |
| Chấm điểm | Gemini 3.5 Flash-Lite, có người chấm đối chiếu |

Dữ liệu nhóm tạo thêm dùng cùng giấy phép CC BY-NC 4.0 với ViMedAQA. ViHERMES không ghi giấy phép cho dữ liệu nên nhóm không phát lại; tải ở repo gốc rồi chạy `python -m scripts.prepare_vihermes --source <repo ViHERMES>/dataset/dataset.jsonl`. Trích dẫn đầy đủ nằm trong [`report/references.bib`](report/references.bib).

Hệ thống phục vụ nghiên cứu, không thay cho tư vấn của bác sĩ.

## Nhóm thực hiện

| Họ tên | MSSV |
|---|---|
| Nguyễn Đình Tuấn (trưởng nhóm) | 24120237 |
| Lê Thanh Phong | 24120409 |
| Nguyễn Lê Hữu Điền | 23120233 |
| Nguyễn Lê Đức Nhật | 24120403 |
