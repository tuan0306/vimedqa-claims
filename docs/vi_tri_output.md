# Vị trí output các lượt chạy

Cập nhật sau **mỗi** lượt chạy: ghi đường dẫn, ngày, phiên bản Kaggle/commit, và trạng thái (dùng được / thay thế bởi lượt nào).
`outputs/` và `data/` nằm trong `.gitignore`, nên bản dùng chung của nhóm ở Drive `NLP-final/outputs/` và `NLP-final/data/`.

## Nơi lưu

| Nơi | Nội dung |
|---|---|
| Máy Tuấn: `NLP-finalterm/outputs/` | Bản làm việc của mọi output (câu trả lời, đồ thị, judge, cache) |
| Drive `NLP-final/outputs/` | Bản dùng chung cho nhóm, đưa lên sau mỗi mốc |
| Kaggle kernel `nddttt/vimedqa-04-claims` | Notebook CLAIMS (`notebooks/04_claims.ipynb`); output mỗi version tải bằng `kaggle kernels output nddttt/vimedqa-04-claims -p <thư mục>` |
| Kaggle dataset `nddttt/vimedqa-claims-cache` (riêng tư) | Cache LLM (`llm_cache.sqlite`) và `claims/` (claim, triple, vector, question_claims, báo cáo) của lượt CLAIMS mới nhất; gắn vào notebook để lượt sau dùng lại |
| Kaggle kernel `nddttt/vimedqa-05-multihop` | Notebook multi-hop (`notebooks/05_multihop.ipynb`): sinh lại baseline bằng vLLM 0.34.0 (cache `llm_cache_multihop_v034.sqlite`), rồi CLAIMS gồm Fullg (`run_claims --top g`) |
| Kaggle dataset `nddttt/vimedqa-data` (riêng tư) | `data/` đầu vào: câu hỏi, đoạn, xếp hạng truy xuất. Từ 17/12 có thêm `multihop_final.jsonl`, `retrieved_multihop.jsonl`, `runs/{rerank,rrf}_multihop.jsonl` (chép từ Drive `outputs/multihop_baselines/`) |

## Cấu trúc trong `outputs/`

| Đường dẫn | Nội dung |
|---|---|
| `<cấu hình>_<split>[_n20].jsonl` | Câu trả lời (trường như baseline). `_n20` = chạy thử 20 câu val |
| `graphs/<cấu hình>_<split>[_n20].jsonl` | File đồ thị của A2, Full, Full-q, Full-noT, Full-10 (định dạng `docs/giai_doan_2/P10_graph.md`) |
| `judge/<cấu hình>_<split>[_n20].jsonl` | Nhãn judge (DUNG / MOT_PHAN / SAI) mỗi câu |
| `judge_cache.sqlite` | Cache judge (khóa: câu, câu trả lời, phiên bản prompt), dùng lại giữa mọi lượt |
| `llm_cache.sqlite` | Cache Qwen của baseline (cache CLAIMS ở dataset Kaggle) |
| `claims_val/` | Báo cáo S1–S9 (`report_val_k{5,10}.json`) và tín hiệu R (`r_signals_*_val.jsonl`) của val 100 |
| `logs_v11/` | Log Kaggle v11 (val 100), kể cả log worker |
| `claims_val_n20/` | Báo cáo S1–S9 (`report_val_k{5,10}_n20.json`) và tín hiệu R (`r_signals_*.jsonl`) của lượt 20 câu |
| `qa_errors_final.json` | Danh sách câu lỗi dữ liệu (106/500), để tính trên tập sạch |

## Nhật ký lượt chạy

| Ngày | Lượt | Output | Trạng thái |
|---|---|---|---|
| 13–14/12 | Baseline B0, B1, B2, B2-10, B\* trên val 100, test 400 | `outputs/{B0,B1,B2,B2-10,Bstar}_{val,test}.jsonl`, bản 20 câu `*_val_n20.jsonl` | Dùng được |
| 17/12 | CLAIMS 20 câu val, Kaggle v9 (reranker logit) | `outputs/{A1,A2,Full,H,Full-noT,Full-10}_val_n20.jsonl`, `outputs/graphs/`, `outputs/claims_val_n20/` | Dùng được (thay v7–v8, bản sigmoid) |
| 17/12 | Full-q, H-q 20 câu val, Kaggle v10 | `outputs/{Full-q,H-q}_val_n20.jsonl`, `outputs/graphs/Full-q_val_n20.jsonl` | Dùng được |
| 17/12 | Judge 20 câu val, mọi cấu hình | `outputs/judge/*_val_n20.jsonl` | Dùng được |
| 17/12 | Judge baseline val 100 + test 400 (239 lượt gọi, xong 19:55) | `outputs/judge/{B0,B1,B2,B2-10,Bstar}_{val,test}.jsonl`, log `outputs/judge_baselines_1712.log` | Dùng được |
| 17/12 | **Đưa lên Drive:** `NLP-final/outputs/ket_qua_1712.zip` (ID `1813atJx4W5bhXTXH6Gz-Tiz7jjAXqwET`, 46 file): nhãn judge baseline val/test và 20 câu, `judge_cache.sqlite`, câu trả lời + đồ thị CLAIMS 20 câu, `claims_val_n20/`, `d10_decisions.json`, `multihop_claude_grade.json`; README trong zip | Dùng được |
| 17/12 | CLAIMS val 100 đủ cấu hình, Kaggle v11 (commit `f734e15`, xong 21:20) | `outputs/{A1,A2,Full,H,Full-q,H-q,Full-noT,Full-10}_val.jsonl`, `outputs/graphs/*_val.jsonl`, báo cáo + tín hiệu R `outputs/claims_val/`, log `outputs/logs_v11/`; cache + claim: dataset Kaggle `vimedqa-claims-cache` bản v11 | Dùng được |
| 17/12 | Judge CLAIMS val 100 (90 lượt gọi, xong 21:57) | `outputs/judge/{A1,A2,Full,H,Full-q,H-q,Full-noT,Full-10}_val.jsonl`, log `outputs/judge_claims_val_1712.log`; phân tích: `python -m scripts.analyze_val` | Dùng được |
| 17/12 | **Đưa lên Drive:** `NLP-final/outputs/ket_qua_val100_1712.zip` (ID `1pgJfQaTsEN_xCSg_SU3B2E3-Hd4Bsy4i`, 76 file): câu trả lời, đồ thị, nhãn judge val 100 (CLAIMS + baseline), `claims_val/`, `logs_v11/`, `judge_cache.sqlite` mới nhất (thay bản trong `ket_qua_1712.zip`) | Dùng được |
| 17/12 | Multi-hop 20 câu, Kaggle `vimedqa-05-multihop` v1 (commit `ab37188`, chạy 15:32–16:04 UTC): baseline sinh lại bằng vLLM 0.34.0 + CLAIMS | `outputs/{B0,B1,B2,B2-10,Bstar,B2g,A1,A2,Full,H,Full-q,Fullg}_multihop_n20.jsonl`, `outputs/graphs/*_multihop_n20.jsonl`, báo cáo + tín hiệu R `outputs/claims_multihop_n20/`, log `outputs/logs_multihop_n20/`. Không rỗng, không CJK; Fullg dùng đúng đoạn của B2g, Full và A1 đúng đoạn của B2 (20/20) | Chạy thử, dùng được |
| 17/12 | Judge multi-hop 20 câu (28 lượt gọi, hết hạn mức ngày; còn 7 câu trả lời chưa chấm, mỗi cấu hình B0, B1, B2, B2-10, A2, Full, H thiếu 1 câu) | `outputs/judge/{Bstar,B2g,A1,Full-q,Fullg}_multihop_n20.jsonl`; phần còn lại nằm trong `judge_cache.sqlite`, chạy lại lệnh trong log `outputs/judge_multihop_n20_1712.log` để chấm nốt | Chưa đủ |
| 17–18/12 | Multi-hop 180 câu, Kaggle `vimedqa-05-multihop` v2 (commit `06ebc4b`, chạy 16:10–18:55 UTC) | `outputs/{B0,B1,B2,B2-10,Bstar,B2g,A1,A2,Full,H,Full-q,Fullg}_multihop.jsonl`, `outputs/graphs/*_multihop.jsonl`, báo cáo + tín hiệu R `outputs/claims_multihop/`, log `outputs/logs_multihop/`; bản tải đủ (cache LLM có prompt, claim, vector, cache baseline v034) `outputs/kaggle05_v2_full/claims_outputs.zip` (bản giải nén đã xóa 18/12 vì trùng zip). Không rỗng, không CJK; Fullg/Full/A1/H dùng đúng đoạn của B2g/B2 (180/180). Khác bản n20 (Full 0/20 câu trả lời trùng, B2 16/20) do vLLM không tất định theo lô | Dùng được, thay bản n20 |
| 18/12 | Judge multi-hop 180 câu, 12 cấu hình (key Gemini thứ hai; 248 lượt gọi, 96 lần 503, xong 09:04) | `outputs/judge/{B0,B1,B2,B2-10,Bstar,B2g,A1,A2,Full,H,Full-q,Fullg}_multihop.jsonl`, log `outputs/judge_multihop_1812.log` | Dùng được |
| 18/12 | Kaggle `vimedqa-06-hop` v1: điểm reranker đoạn ứng viên của bước nhảy, val 100 + multi-hop 180 (02:43–~03:05 UTC) | `outputs/hop/hop_{val,multihop}[_n20].jsonl`, log `outputs/hop/kernel_06_v1.log` | Dùng được |
| 18/12 | Test 400 chạy thử 20 câu, Kaggle `vimedqa-04-claims` v12 (02:44–03:03 UTC) | `outputs/{A1,A2,Full,H,Full-q}_test_n20.jsonl`, `outputs/graphs/*_test_n20.jsonl`, `outputs/claims_test_n20/`, log `outputs/logs_test_n20/`. Không rỗng, không CJK, cùng đoạn với B2 20/20 | Chạy thử, dùng được |
| 18/12 | Đẩy Kaggle `vimedqa-04-claims` v13 (test 400 đủ câu) và `vimedqa-07-hop-answers` v1 (B2, B2+S, B2+hop, B2+hop+S trên val 100 + multi-hop dev 60; dataset `vimedqa-hop-inputs` thêm hop, đồ thị Full, multihop_split) | Đang chạy | |
| 18/12 | Bảng độ đo đầy đủ (judge + CI, ROUGE-L + CI, BLEU-4), `python -m scripts.run_metrics` | `outputs/metrics/metrics.csv` (30 dòng) | Dùng được; BERTScore chưa có |
| 18/12 | Sheet chấm tay mù thử (`python -m scripts.make_human_check`) | `outputs/human_check/sheet_{don_buoc,multihop}.csv`, `key.json` (không đưa người chấm) | Bản nháp; tạo lại khi judge xong cấu hình cuối |
| 18/12 | **Đưa lên Drive:** `NLP-final/outputs/ket_qua_1812_p1.zip` (ID `1S8Qm78Bwm6bP3hkvuWA1q-gDu030B1ht`) + `ket_qua_1812_p2.zip` (ID `1XjnAoHuDli-iHJdp4K9NQhuJHLC1yv-H`), chia hai phần vì connector giới hạn khoảng 7 MB/file. p1: câu trả lời, nhãn judge, log, `claims_multihop/`, `hop/` (GĐ3), `phan_tich/`, `judge_cache.sqlite` mới nhất; p2: `graphs/*_multihop*`, `llm_cache_multihop_v034.sqlite`; README trong zip. Cache CLAIMS và claim multi-hop (~220 MB) không đưa lên: lấy bằng `kaggle kernels output nddttt/vimedqa-05-multihop` | Dùng được |
| 18/12 | Test 400 CLAIMS, Kaggle `vimedqa-04-claims` v13 (03:21–06:08 UTC, 2 GPU) | `outputs/{A1,A2,Full,H,Full-q}_test.jsonl`, `outputs/graphs/{A2,Full,Full-q}_test.jsonl`, `outputs/claims/question_claims_T_test_k5.jsonl`, báo cáo + tín hiệu R `outputs/claims_test/`, log `outputs/logs_test/`; zip đầy đủ của kernel (claim, triple, vector, cache CLAIMS) `outputs/kaggle04_v13_claims_outputs.zip` (194 MB, chỉ ở máy Tuấn). Không rỗng, không CJK, cùng đoạn với B2 400/400 | Dùng được; chưa judge |
| 18/12 | GĐ3 câu trả lời dev, Kaggle `vimedqa-07-hop-answers` v4 (v1–v3 lỗi ở lượt thử: thiếu module, `--tag`, JAX giữ CUDA) | `outputs/{B2-gd3,B2+S-gd3,B2+hop-m5n2,B2+hop+S-m5n2,B2+hop-m10n3,B2+hop+S-m10n3}_{val,multihop_dev}.jsonl`, cache: bản ở máy đã bị ghi đè khi tải v5 (18/12), lấy lại `hop_answers.zip` ở trang Kaggle `vimedqa-07-hop-answers` Version 4, log `outputs/logs_gd3/`. Không rỗng, không CJK, giữ 5 đoạn B2 100%, đoạn hop khớp `choose_hop` ở local 100%. B2-gd3 trùng từng chữ với B2 cũ 92/100 val, 51/60 multi-hop (vLLM không tái lập tuyệt đối) nên so với B2-gd3 | Dùng được |
| 18/12 | Judge CLAIMS test 400: A1, A2, Full, H, Full-q (key 2; 263 lượt gọi qua hai lần chạy, lần đầu bị dừng vì máy hết RAM, chạy lại tiếp từ cache) | `outputs/judge/{A1,A2,Full,H,Full-q}_test.jsonl`, log `outputs/judge_claims_test_1812.log`; bảng + 4 phép so chính `python -m scripts.analyze_test` (bản in `outputs/phan_tich/analyze_test_1812.txt`) | Dùng được |
| 18/12 | Judge dev GĐ3 (110 lượt gọi, key 2) | `outputs/judge/*-gd3_*`, `*-m5n2_*`, `*-m10n3_*` (val, multihop_dev), log `outputs/judge_gd3_dev_1812.log` | Dùng được |
| 18/12 | Kaggle `vimedqa-06-hop` v2: hop cho test 400, chia 2 GPU (2 phần × 200 câu) | `outputs/hop/hop_test[_n20].jsonl`, log `outputs/hop/kernel_06_v2.log` | Dùng được |
| 18/12 | **Dọn `outputs/`** (775 MB → 501 MB): xóa `kaggle05_v2_full/outputs/` (265 MB; 16 file trả lời/đồ thị và 9 log giống hệt bản đang dùng, 46 file claim + `llm_cache.sqlite` khớp CRC với `claims_outputs.zip` cùng thư mục, zip có cả `llm_cache_multihop_v034.sqlite`), `ket_qua_1812_p{1,2}.zip` (đã trên Drive, cùng kích thước), thư mục tải tạm rỗng. Ghi chú: `llm_cache_gd3.sqlite` của lượt dev (07 v4) bị ghi đè khi tải v5; bản eval đổi tên `llm_cache_gd3_eval.sqlite`; bản dev lấy lại ở trang Kaggle `vimedqa-07-hop-answers`, Version 4 | Xong |
| 18/12 | **Eval GĐ3** (chạy một lần): Kaggle `vimedqa-07-hop-answers` v5, B2-gd3 / Ours (B2+hop M10 N3) / phụ (B2+hop+S M10 N3) trên test 400 + multi-hop eval 120; judge 108 lượt (key 2) | `outputs/{B2-gd3,B2+hop-m10n3,B2+hop+S-m10n3}_{test,multihop_eval}.jsonl`, nhãn `outputs/judge/` cùng tên, cache `outputs/llm_cache_gd3_eval.sqlite`, log `outputs/logs_gd3/kernel_07_v5.log`, `outputs/judge_gd3_eval_1812.log`; bảng `outputs/phan_tich/analyze_test_1812.txt`, `outputs/metrics/metrics.csv` | Dùng được |
| 18/12 | BERTScore F1 (xlm-roberta-large, chưa rescale) cho 53 file câu trả lời, Kaggle `vimedqa-08-bertscore` v1 (2 GPU; dataset `nddttt/vimedqa-answers`, Kaggle bỏ dấu "+" khỏi tên file nên đổi tên lại khi tải về) | `outputs/metrics/bertscore_<file>.json`, log `outputs/metrics/kernel_08_v1.log`; bảng đủ `outputs/metrics/metrics.csv`, bản in `outputs/phan_tich/metrics_1812.txt`. Kiểm tra: đủ số câu, 0 < điểm ≤ 1 (+1e-6 sai số float) | Dùng được |
| 18/12 tối | **Đưa lên Drive:** `NLP-final/outputs/ket_qua_1812_toi_p1..p6.zip` (ID p1 `1O6rd_KINwSY1zd8tg-NPxP73KPGIVSNB`, p2 `17mZ9WVxyWPbQ5qilwRwnqEeQoMpULdbI`, p3 `16_bEJFXu8W2mDARc775IQ4Mcfb8gLQni`, p4 `11PY6KKvwSPK4u-rZNxguctxAwKuZgyHV`, p5 `1yh46mRF33_G7nToD3qoZwAqIRpE31HPu`, p6 `1XOppibxLEFmcFlc1CUwGFRLRjQM2x8SV`; 248 file, kích thước khớp bản ở máy). Giải nén cả 6 phần vào `outputs/`; thay `ket_qua_1812_p1/p2`. Gồm: 53 file câu trả lời (mọi cấu hình, val/test/multi-hop, GĐ3 dev+eval), mọi nhãn judge + `judge_cache.sqlite`, CLAIMS test (đồ thị, claim, log), `hop/`, `logs_gd3/`, `llm_cache_gd3_eval.sqlite`, `metrics/` (có BERTScore), `phan_tich/`, `human_check/` (nháp); README trong mỗi zip. Không có: zip 194 MB của Kaggle 04 v13 và zip của 05 v2 (lấy từ Kaggle) | Dùng được |
| 18/12 tối | **Đưa lên Drive, bổ sung:** `NLP-final/outputs/ket_qua_1812_toi_p7_bosung.zip` (ID `1oaONSq602h9Yrq8oZAGe4XCfTfjsp2cu`, 34 file): `qa_errors_final.json`, `d10_decisions.json`, `multihop_claude_grade.json`, `llm_cache.sqlite` (baseline), `run_*.log`, `claims_multihop_n20/`, `logs_multihop_n20/`, `*_multihop_n20.jsonl`. Đối chiếu 18/12: mọi file trong `outputs/` (trừ zip Kaggle 04 v13 194 MB và 05 v2 76 MB) có trong ít nhất một zip trên Drive; mọi đường dẫn `outputs/...` trong file này tồn tại ở máy | Dùng được |
