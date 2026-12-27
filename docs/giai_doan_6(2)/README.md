# Giai đoạn 6 (2): Hai phép kiểm cuối trước khi viết báo cáo

**Trạng thái:** kế hoạch bản 2 (26/12/2026), **Tuấn duyệt P và C, bỏ Q**. Phiếu P1 và code đã xong ở máy; chưa gửi phiếu. Lượt chạy thử của khối C đã đẩy lên Kaggle 26/12: `nddttt/vimedqa-13-writer14b-pilot` v1 (riêng tư, giới hạn 2,5 giờ), **chưa có kết quả**.
**Khóa thực nghiệm:** hết 31/12. Hạn nộp 07/01/2027.
**Nối tiếp:** `docs/giai_doan_6/README.md` (gọi tắt GĐ6). Nguyên tắc ở mục 2 của GĐ6 vẫn áp dụng. Dàn ý báo cáo: `docs/giai_doan_7/README.md` bản 5.

---

## 1. Vì sao cần thêm

| Khối | Câu hỏi còn hở | Nếu bỏ qua | Ưu tiên |
|---|---|---|---|
| **P** (phiếu chấm tay) | Khi cả hai ngữ cảnh đều đủ bằng chứng, tóm tắt vẫn thua 13,1 điểm (L28). Kết quả này nằm trong Abstract nhưng chỉ dựa vào nhãn máy | Nếu máy chấm "đủ" sai thì một đóng góp chính sai | 1, bắt buộc |
| **C** (cỡ model) | CLAIMS thua vì phương pháp, hay vì model 7B viết claim và tóm tắt kém? Qwen 7B và Llama 8B cùng cỡ nên chưa trả lời được | Đây là câu phản biện dễ gặp nhất. Ross et al. (2605.30790) thấy model viết 12B là cỡ nhỏ nhất ngang được bản 27B | 2, nên làm |

**Khớp đề tài:** cả hai hỏi thẳng về cơ chế tóm tắt nhiều tầng.

**Không làm:** khối Q (mục 4), dữ liệu tiếng Anh của bài gốc, model trên 14B, đưa câu hỏi vào prompt tóm tắt, bộ nén chuyên dụng. Hai ý cuối ghi ở hướng phát triển nếu còn chỗ.

---

## 2. Khối P: người kiểm "đủ bằng chứng mà vẫn sai"

### 2.1 Tập câu

Trong 600 câu (test 400 + 200 mới), 375 câu có PassagesCut và CLAIMS cùng được máy chấm là đủ:

| Nhóm | PassagesCut | CLAIMS | Số câu | Còn dùng được* |
|---|---|---|---|---|
| **A** | đúng | không đúng | 67 (40 SAI, 27 MỘT PHẦN) | 56 |
| B | không đúng | đúng | 18 | 17 |
| C | đúng | đúng | 276 | 237 |
| D | không đúng | không đúng | 14 | không dùng |

\* Sau khi bỏ câu đã có ở phiếu cũ hoặc đã nêu trong tài liệu.

### 2.2 Hai phiếu, chấm lần lượt

**Phiếu P1: ngữ cảnh có đủ không.** 40 câu nhóm A và 20 câu nhóm C, trộn ngẫu nhiên, seed 42. Người chấm chỉ thấy câu hỏi, đáp án mẫu và ngữ cảnh CLAIMS; không thấy câu trả lời, nhãn máy hay tên nhóm. Hướng dẫn giữ nguyên như các phiếu cũ (DU / KHONG_DU, loại, lý do).
- Người 1 chấm cả 60 câu. Người 2 chấm 20 câu ngẫu nhiên trong số đó, để báo mức đồng ý.
- **Đã tạo 26/12** (`python -m scripts.check_suff_wrong make p1`): `outputs/human_check/suff_p1.xlsx` (người 1), `suff_p1b.xlsx` (người 2). Đã soát: 40 A + 20 C, không trùng phiếu cũ, ngữ cảnh khớp bản máy đã chấm 60/60. Khóa `suff_key_p1*.json` **không gửi**. File chấm xong lưu vào `da_cham/` cùng tên. Script không cho tạo lại phiếu đã có.
- **Kết quả P1 (26/12):** nhóm A 32/40 được xác nhận đủ (Wilson 95% [0,652; 0,895]), nhóm C 20/20, hai phiếu đồng ý 20/20. **Đạt ngưỡng 27.** 8 câu không đủ: 5 ROI_RAC, 3 SAI_LECH.
- **Nguồn nhãn:** Tuấn xác nhận 26/12 cả hai phiếu do người chấm, không dùng AI. Tính là nhãn người. Phiếu P2 (40 mục: 32 A + 8 C) đã tạo.
- 8/60 câu thuộc danh sách lỗi dữ liệu của test; không bỏ, nhưng báo kèm số khi bỏ chúng.

**Phiếu P2: vì sao vẫn sai.** Chỉ tạo **sau khi P1 đã nộp**, vì phiếu này cho thấy câu trả lời. Gồm mọi câu nhóm A mà người 1 ghi DU, trộn thêm 8 câu nhóm C. Mỗi câu điền hai cột:
1. `nhan`: câu trả lời DUNG / MOT_PHAN / SAI, tiêu chí như phiếu H4. Cột này bắt lỗi của judge.
2. `vi_sao`, chỉ điền khi không DUNG, chọn loại đầu tiên khớp:

| Mã | Nghĩa |
|---|---|
| MAU_THUAN | Ngữ cảnh có câu khác nói ngược với đáp án, và model theo câu đó |
| LAN | Đáp án nằm giữa các ý gần giống (liều khác, bệnh khác, đối tượng khác), model lấy nhầm |
| MO_HO | Ý đúng có nhưng viết chung chung hoặc rời nhau, phải ghép mới ra |
| DOC_SOT | Ý đúng viết rõ, không có gì gây nhiễu, model vẫn bỏ sót |

### 2.3 Cách đọc, chốt trước

Số chính: số câu nhóm A được xác nhận DU ở P1, trên 40.

| Kết quả | Làm gì |
|---|---|
| **≥ 27/40** (cận dưới Wilson 95% trên 0,5) | Giữ kết quả này trong Abstract và đóng góp 2. Báo số máy kèm số hiệu chỉnh |
| 19–26 | Bỏ khỏi Abstract và đóng góp; còn một câu ở 6.2, ghi là quan sát theo nhãn máy |
| ≤ 18 | Bỏ hẳn. Viết rằng phần còn lại chủ yếu do bộ chấm bỏ sót mất bằng chứng |

- **Số hiệu chỉnh** = (67·a − 18) / (67·a + 18 + 276·c + 14). Trong đó *a* là tỉ lệ nhóm A vừa được xác nhận đủ ở P1 vừa được xác nhận trả lời không đúng ở P2; *c* là tỉ lệ nhóm C được xác nhận đủ. Giữ trọn nhóm B nên đây là ước lượng thận trọng. Ví dụ với c = 1: a = 0,675 cho 7,7 điểm, a = 0,5 cho 4,5 điểm.
- Trong báo cáo chỉ viết là có người chấm đối chiếu; không nêu số người, số mục, mức đồng ý (Tuấn chốt 26/12).
- Báo phân bố `vi_sao` làm phần nguyên nhân ở 6.2 của báo cáo. Nhóm nào dưới 5 câu thì chỉ nêu số đếm.
- **Giới hạn phải khai:** không kiểm ngữ cảnh PassagesCut; nhóm A chọn theo kết quả nên P là kiểm nhãn, không phải phép so mới.

### 2.4 Kết quả P2 và số hiệu chỉnh (26/12)

- Phiếu đủ 40 nhãn, nội dung không bị sửa. Nhóm C: 8/8 DUNG, khớp máy.
- Nhóm A: người cũng chấm không đúng **21/32**; 11 câu người cho là DUNG (máy ghi 7 MOT_PHAN, 4 SAI). Vậy a = 21/40 = 0,525, c = 1.
- **Khoảng cách: 13,1 điểm theo máy → 5,0 điểm sau hiệu chỉnh**, KTC 95% bootstrap [0,0; 10,2] (gộp cả sai số mẫu câu và mẫu chấm). Tính lại bằng code độc lập: trùng.
- Vì sao sai (21 câu): LAN 12, MO_HO 6, MAU_THUAN 2, DOC_SOT 1.
- **Quyết định (Tuấn, 26/12): bỏ khỏi Abstract và đóng góp 2 viết nhẹ lại**, dù P1 đạt ngưỡng ở 2.3. Lý do: P2 làm bằng chứng yếu đi, khoảng tin cậy chạm 0. Khác quy tắc theo hướng nói ít đi. Mục 6.2 báo khoảng 5 điểm; số máy 13,1 và khoảng tin cậy ở Appendix B.
- Số 5,0 là thận trọng vì nhóm B (18 câu) không được chấm lại. Nếu nhóm B cũng giảm cùng tỉ lệ thì ra 7,7 điểm; số này là giả định, không đưa vào báo cáo.
- **Judge có khắt khe riêng với CLAIMS không?** Ở phiếu kiểm judge cũ (120 câu, chọn không theo kết quả so sánh), 30/30 câu trả lời từ các cấu hình tóm tắt có người và máy đồng ý, nên không thấy dấu hiệu. Nhưng chỉ 6 trong đó là câu máy chấm không đúng, nên chưa loại trừ được. Nhóm A chỉ gồm câu máy chấm CLAIMS sai và PassagesCut đúng, nên lỗi judge dồn vào đây.

---

## 3. Khối C: model viết lớn hơn

### 3.1 Thiết kế

Trên 200 câu mới, giữ nguyên truy xuất, prompt và model trả lời. Chỉ đổi **model viết** (claim, triple, tóm tắt).

| | Model viết | Model trả lời | Trạng thái |
|---|---|---|---|
| Gốc | Qwen2.5-7B AWQ | Qwen2.5-7B AWQ | Đã có (khối F) |
| **C chính** | **Qwen2.5-14B AWQ** | Qwen2.5-7B AWQ | Chạy mới |
| C phụ | Qwen2.5-14B AWQ | Qwen2.5-14B AWQ | Chạy mới, mô tả |

- **Model:** `Qwen/Qwen2.5-14B-Instruct-AWQ`, Apache 2.0, ghim bản `539535859b`. Cùng họ, cùng kiểu lượng tử hóa, nên khác biệt chính là cỡ model.
- **Cấu hình C chính:** Passages, PassagesCut, Claims, CLAIMS (B2, B2cut, A1, Full), hậu tố `-w14`. L tính theo bản tóm tắt của 14B, như khối M.
- **Cấu hình C phụ:** Passages, PassagesCut, CLAIMS, hậu tố `-w14r14`. Trả lời câu hỏi: model đọc lớn hơn có dùng bản tóm tắt tốt hơn không. Rẻ vì không phải dựng lại ngữ cảnh.
- Passages ở C chính trùng ngữ cảnh với khối F, dùng để đo độ lệch do sinh lại.
- Không chỉnh prompt cho 14B.

### 3.2 Phép so đặt trước

McNemar chính xác hai phía, Holm trong nhóm 2, CI bootstrap ghép cặp 95%.

| Mã | Phép so (tỉ lệ ĐÚNG, 200 câu, model trả lời 7B) | Dự đoán |
|---|---|---|
| **C1** | CLAIMS do 7B viết → CLAIMS do 14B viết | Tăng |
| **C2** | CLAIMS do 14B viết → PassagesCut cắt theo cùng L | Tăng |

**Khai báo:** nhãn của bản 7B trên 200 câu này đã biết (Passages 0,885, PassagesCut 0,860, CLAIMS 0,605). Đây là lần thứ ba dùng 200 câu này, sau F và M.

**Mô tả, không kiểm định chính:** P(đủ) của Claims và CLAIMS do 14B viết; khoảng cách Passages–CLAIMS chia theo sufficiency; toàn bộ C phụ.

**Công suất** (theo mô phỏng GĐ6, mục 5): 25% cặp lệch thì hiệu ứng 10 điểm phát hiện được 78%. C1 không có ý nghĩa thì viết "không phát hiện được", không viết "cỡ model không ảnh hưởng".

### 3.3 Cách đọc, chốt trước

| C1 | C2 | Viết trong báo cáo |
|---|---|---|
| không có ý nghĩa | PassagesCut hơn, có ý nghĩa | Kết luận chính giữ nguyên, đúng ở cả hai cỡ model viết |
| CLAIMS 14B hơn, có ý nghĩa | PassagesCut hơn, có ý nghĩa | Model viết lớn hơn thu hẹp khoảng cách (nêu bao nhiêu điểm) nhưng chưa đủ |
| CLAIMS 14B hơn, có ý nghĩa | không có ý nghĩa | **Thu hẹp kết luận:** mất bằng chứng là vấn đề của model viết 7–8B. Sửa Abstract, 1.1, 6.1, Conclusion |
| Trường hợp khác, kể cả đổi chiều | | Báo đúng số, sửa dàn ý trước khi viết |

Cả ba khả năng đều giữ được tên bài và hướng kiểm toán. **Abstract chỉ chốt sau khi có C.**

### 3.4 Bộ nhớ và thời gian

Đã tính trước khi viết code, vì cách chạy cũ **không chạy được** với 14B:
- Trọng số 14B là 9,29 GB. Bước tóm tắt (S4–S9) chỉ cho vLLM 70% một T4, khoảng 10,2 GB, vì bge-m3 và reranker nằm chung GPU. Phần còn lại dưới 1 GB, trong khi một chuỗi 8.192 token cần 1,5 GB KV cache.
- **Cách làm:** mọi bước 14B (S1–S2, S4–S9, 14B trả lời) trải một model lên cả hai GPU (`tensor_parallel_size=2`), phần cho KV cache tăng lên khoảng 9–10 GB. Vẫn dùng đủ 2 T4. Bản đầu để S1–S2 mỗi GPU một model ở mức 90%: hỏng ở lượt thử 1.
- **Đã cài:** `scripts/run_claims.py --tensor-parallel 2`.
- **Thời gian:** bản 7B mất 34 phút (S1–S2) và 42 phút (S4–S9, gồm cả FlatSum) cho 200 câu này. Bản 14B ước 2,5–4 giờ. Lượt chạy thử sẽ cho số thật.

### 3.5 Cổng chạy thử (20 câu val)

| Điều kiện | Ngưỡng |
|---|---|
| Hai kiểu nạp model đều chạy, không hết bộ nhớ | bắt buộc |
| Đoạn tách được claim | ≥ 95% |
| Triple phải dùng cách dự phòng | ≤ 10% |
| Câu trả lời hoặc tóm tắt rỗng, còn chữ Hán | 0 |
| Thời gian ngoại suy cho 200 câu (tính cả lúc nạp model, nên là cận trên) | ≤ 10 giờ |

**Lượt thử 1 (phiên bản 5, đêm 26/12): hỏng kỹ thuật, chưa sinh câu nào.** S1–S2 nạp 14B lên từng T4: model và đồ thị CUDA chiếm hết, chỉ còn 1,22 GiB KV cache, trong khi 8.192 token cần 1,5 GiB. Đã sửa cho mọi bước 14B trải hai GPU; đẩy lại 27/12 ở kernel mới `nddttt/vimedqa-14-writer14b-tp2-pilot` (phiên bản 1 đã hủy, phiên bản 2 là lượt thử 2); kernel `vimedqa-13-writer14b-pilot` không dùng nữa.

**Lượt thử 2 (kernel 14, phiên bản 2, sáng 27/12): S1–S2 chạy được, hỏng ở đầu S3 do lỗi code, chưa xét được cổng.** Notebook truyền `--tensor-parallel 2` cho cả S3; bước này không gọi LLM và chỉ được giao một GPU, nên bị phép kiểm số GPU của `run_claims.py` chặn. Đã sửa (phép kiểm bỏ qua S3) và thêm test. Soát tiếp thì thấy lỗi thứ hai chưa kịp lộ: báo cáo S4–S9 ở chế độ trải hai GPU thiếu tổng số giây, bảng cổng sẽ hỏng ở cuối; cũng đã sửa và thêm test. Số đo được trên 100 đoạn: 14B trải hai GPU còn 5,91 GiB KV cache mỗi GPU; 100/100 đoạn tách được claim (15,5 claim mỗi đoạn); triple dự phòng 1,5%; claim còn chữ Hán 0; S1–S2 mất 912 giây, ngoại suy khoảng 2,5 giờ cho 986 đoạn của lượt chính. Chưa biết: S4–S9, câu trả lời và tổng thời gian. 

**Lượt thử 3 (kernel 14, phiên bản 3, trưa 27/12): ĐẠT cả cổng.** Chạy 43 phút, không tính lúc chờ GPU.

| Điều kiện | Kết quả | |
|---|---|---|
| Hai kiểu nạp model đều chạy | 14B trải hai GPU và 7B mỗi GPU một model đều chạy hết, không hết bộ nhớ | Đạt |
| Đoạn tách được claim | 100/100 | Đạt |
| Triple dự phòng | 1,4% (22/1542) | Đạt |
| Rỗng, còn chữ Hán | 0 và 0 trên 62 tóm tắt, 140 câu trả lời | Đạt |
| Thời gian ngoại suy | 4,7 giờ (S1–S2 khoảng 2,4; S4–S9 khoảng 2,3) | Đạt |

Số trong bảng đã tính lại từ file thô, khớp. Con số 4,7 giờ chưa gồm cài đặt, S3 và hai lượt trả lời của `run_contexts`, nên không hẳn là cận trên; dự trù cả kernel khoảng 5–5,5 giờ. Chưa xem tỉ lệ ĐÚNG của lượt thử.

Notebook chạy thử tự in bảng này. Không xem tỉ lệ ĐÚNG của lượt thử để quyết định đi tiếp hay chỉnh gì.

**Trượt cổng:** hết bộ nhớ thì giảm số chuỗi chạy cùng lúc (`max_num_seqs`). Quá thời gian thì chia hai phiên, cache cho phép chạy tiếp. Vẫn không được trước hết 29/12 thì bỏ C và ghi vào Limitations: "model viết chỉ ở cỡ 7–8B".

---

### 3.6 Kết quả (27/12)

Lượt chính chạy một lần ở kernel `nddttt/vimedqa-15-writer14b`, đúng commit khóa. Mọi số dưới đây đã tính lại bằng code độc lập, khớp.

| Mã | Phép so (ĐÚNG, 200 câu) | Kết quả | Hiệu, KTC 95% | Câu lệch | p (Holm) |
|---|---|---|---|---|---|
| **C1** | CLAIMS 7B viết → 14B viết | 0,605 → 0,725 | +12,0 điểm [4,5; 19,5] | 22/46 | 0,0049 |
| **C2** | CLAIMS 14B viết → PassagesCut cùng L | 0,725 → 0,875 | +15,0 điểm [9,0; 21,0] | 7/37 | 0,00001 |

**Rơi vào dòng 2 của bảng 3.3:** model viết lớn hơn thu hẹp khoảng cách nhưng chưa đủ. Khoảng cách với PassagesCut còn 15,0 điểm (7B: 25,5); với Passages còn 16,5 điểm (7B: 28,0).

Mô tả, p chưa hiệu chỉnh:
- P(đủ) của CLAIMS: 0,670 → 0,830 (p 0,0002); Passages vẫn 0,960.
- Claims: ĐÚNG 0,780 → 0,835 (p 0,11), P(đủ) 0,880 → 0,915 (p 0,26). Từ Claims sang CLAIMS, P(đủ) mất 21,0 điểm ở 7B và 8,5 điểm ở 14B, nên phần cải thiện nằm chủ yếu ở bước tóm tắt.
- 14B cũng trả lời: Passages 0,905, PassagesCut 0,885, CLAIMS 0,715. Model đọc lớn hơn không kéo CLAIMS lên (7B đọc: 0,725; p 0,87).
- Sinh lại Passages: 0,885 → 0,890, lệch 1 câu, nên nhiễu do sinh lại không đáng kể.
- CLAIMS 14B thua PassagesCut ở cả bốn chủ đề.

## 4. Khối Q: đã bỏ (Tuấn chốt 26/12)

Ý định là gộp "cắt" và "lấy thêm" thành một cấu hình. Bỏ vì xa đề tài nhất và báo cáo không còn chỗ. Mục 8 của báo cáo ghi rõ là **chưa thử gộp**.

Giữ lại một kết quả đo rẻ để khỏi làm lại (độ phủ từ vựng, hai bài dev 60 / val 100, cắt ở độ dài bản tóm tắt): nối đoạn lấy thêm vào cuối rồi cắt là vô ích (0,436 / 0,868, bằng đúng PassagesCut); xen kẽ đoạn gốc và đoạn thêm rồi cắt được 0,686 / 0,838; CLAIMS 0,467 / 0,764. Không đưa số này vào báo cáo.

---

## 5. Code đã sửa (26–27/12)

| File | Thay đổi |
|---|---|
| `scripts/check_suff_wrong.py` (mới) | Phiếu P1, P2, tính ngưỡng và số hiệu chỉnh. P2 chỉ tạo được khi P1 đã nộp đủ nhãn |
| `scripts/run_claims.py` | `--tensor-parallel N`, cho mọi bước gọi LLM; `scripts/run_contexts.py` có cùng tham số |
| `scripts/run_sufficiency.py` | Tập chấm `gd6-c` |
| `scripts/analyze_gd6.py` | Khối C: C1, C2 và các số mô tả |
| `scripts/make_notebook_contexts.py` | Sinh `13_writer14b_pilot.ipynb` và `13_writer14b.ipynb`; cho phép sinh riêng từng notebook, để không đụng notebook 09–12 đã khóa |
| `tests/` | Chia nhóm, ngưỡng, công thức hiệu chỉnh, thứ tự P1 → P2, tham số trải GPU |

`scripts/run_contexts.py` không phải sửa: `--model` của nó chỉ là model trả lời, còn đồ thị lấy từ `--in-dir`, nên tách được model viết và model trả lời.

**Bẫy đã biết:** 14B phải có `--out-dir outputs/w14` và cache riêng, nếu không claim của hai model trộn vào nhau; `JAX_PLATFORMS=cpu`; mọi bước chia đủ 2 GPU.

---

## 6. Chi phí

| Khối | GPU (2 × T4) | Gemini (lượt gọi) | Người |
|---|---|---|---|
| P | 0 | 0 | P1: 60 + 20 mục; P2: tối đa 48 mục |
| C | chạy thử khoảng 45 phút, chính 2,5–4 giờ | đúng/sai 140, đủ/không đủ 201 | 0 |
| **Tổng** | **khoảng 3–5 giờ** | **khoảng 341** | |

Phần đủ/không đủ của Passages lấy lại nhãn khối F vì cùng ngữ cảnh. Ba key Gemini dư sức.

## 7. Lịch và việc

| Mã | Việc | Ngày | Xong khi |
|---|---|---|---|
| U0 | Tuấn duyệt plan (xong 26/12); chọn hai người chấm chưa xem nhãn; xem quota Kaggle còn lại | 27/12 | Đủ quota 6 giờ |
| U1 | Tạo phiếu P1 (xong 26/12) và gửi | 27/12 | Hai người nhận phiếu |
| U2 | Code mục 5, test, notebook chạy thử (xong 26/12) | 27/12 | Tuấn xem notebook |
| U3 | Chạy thử 20 câu val, xét cổng 3.5 | 28/12 | Ghi kết quả vào 3.5 |
| U4 | **Ghi commit khóa vào mục 8**, chạy C | 28–29/12 | Đủ câu, không rỗng, không vượt L |
| U5 | P1 nộp, tạo và chấm P2 | 29–30/12 | Nhãn đủ |
| U6 | Chấm bằng Gemini, phân tích, tính lại bằng code độc lập | 30/12 | Hai cách tính trùng nhau |
| U7 | Sửa dàn ý GĐ7 thành bản 6 theo 2.3, 3.3; thêm nhận định 12B của Ross et al.; dàn thử lại 4 trang; cập nhật `vi_tri_output.md`, Drive. *27/12: xong, bản 7 đã duyệt, đã lên Drive* | 31/12 | Tuấn duyệt bản 6 |

**Trễ thì cắt** C phụ trước, rồi C. **Không cắt P.**

**Chỗ trong báo cáo:** C thêm một cột vào Bảng 1 (bỏ hàng LayerCut nếu tràn) và một câu ở 6.1. P thêm hai câu ở 6.2. Bản 5 chỉ còn dư khoảng 3% chỗ, nên thêm câu nào phải bớt câu khác.

## 8. Đăng ký trước

**Commit khóa:** `6171300f90` (27/12, nhánh `gd6-model-viet-14b`), ghi trước khi chạy lượt chính của C. Ngưỡng của P có hiệu lực từ 26/12, trước khi gửi P1.

Tóm tắt: P1 ngưỡng 27/40; C1, C2 (Holm 2). Mọi so sánh khác là mô tả. Mỗi khối chạy một lần; chạy lại chỉ khi lỗi kỹ thuật và phải ghi lý do.

## 9. Rủi ro

| Rủi ro | Xử lý |
|---|---|
| 14B trải hai GPU không chạy trên T4 | Phát hiện ở chạy thử, xử lý theo 3.5 |
| C làm đổi kết luận chính | Đã có bảng 3.3; đây là lý do phải làm trước khi viết |
| 14B vẫn bị cho là nhỏ | Khai ở Limitations; không chạy lớn hơn vì GPU miễn phí |
| P1 không đạt ngưỡng | Theo 2.3; câu chuyện "mất bằng chứng chiếm hai phần ba" không phụ thuộc vào P |
| Người chấm trễ | P1 không cần GPU nên gửi ngay ngày đầu |
