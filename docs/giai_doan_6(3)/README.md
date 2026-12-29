# Giai đoạn 6(3): lấp ba chỗ hở của phần lõi

**Trạng thái:** Tuấn duyệt 27/12/2026. V2 xong 28/12: qua cổng thử (mục 6), đã chọn câu cho R (mục 3.1). **V3–V5 xong 28/12: kết quả ở mục 11.** V6: dàn ý bản 8 (`docs/giai_doan_7/README.md`), dàn thử 4 trang, Drive xong 28/12; Tuấn duyệt bản 9 ngày 28/12.
**Hạn:** xong hết 31/12. Từ 01/01 chỉ viết báo cáo; hạn nộp 07/01/2027.

## 1. Vì sao làm

Hướng nghiên cứu giữ nguyên: kiểm toán từng thao tác của CLAIMS trên QA y khoa tiếng Việt. Ba câu hỏi dễ gặp nhất mà bản 7 của dàn ý chưa trả lời được:

| Khối | Người đọc hỏi | Bản 7 đang trả lời |
|---|---|---|
| **Q** | "Prompt tóm tắt không có câu hỏi. Thêm vào thì hết thua?" | Chưa thử (L33) |
| **R** | "Đoạn đúng gần như luôn đứng đầu nên cắt ngắn mới thắng?" | Chỉ có 100 câu ở hạng 2–5: hơn 7,0 điểm, p 0,31 (L27) |
| **N** | "Bộ chấm 'đủ bằng chứng' có tin được không?" | Mẫu 40 câu, xác nhận 27, vừa đúng ngưỡng |

**Không làm**, vì không lấp chỗ hở nào ở trên: model lớn hơn 14B, dataset mới, gộp "cắt" với "lấy thêm", chỉnh prompt nhiều vòng.

**Không sửa được bằng thí nghiệm**, chỉ viết đúng phạm vi:
- Không đối chiếu được với code gốc: link vẫn 404 (kiểm 27/12).
- Tập hai bài được lọc theo truy xuất thất bại, nên mức tăng của Mention-Hop chỉ nói trong tập đó.

## 2. Khối Q: cho người viết tóm tắt thấy câu hỏi

### 2.1 Thiết kế

- **Dữ liệu:** 600 câu một bước (test 400 + 200 câu mới).
- **Chỉ đổi một thứ:** prompt tóm tắt. Claim, đồ thị, claim gốc và cây lấy nguyên từ file đồ thị đã lưu. Đã thử dựng lại cây từ các file này: khớp 400/400 và 200/200.
- **Prompt mới** = prompt cũ, thêm dòng `Câu hỏi cần trả lời: {question}` và một quy tắc: *"Giữ nguyên văn mọi chi tiết giúp trả lời câu hỏi; không trả lời thay, không thêm kiến thức ngoài dữ liệu."* Dùng ở mọi tầng, kể cả lúc nén cụm. Viết một lần, **không chỉnh theo kết quả**.

| Tên báo cáo | Mã | Nội dung |
|---|---|---|
| CLAIMS+Q | `Full-cq` | Tóm tắt nhiều tầng, có câu hỏi |
| PassagesCut-Q | `B2cut-cq` | Đoạn thô cắt không dài hơn các bản tóm tắt mới |
| FlatSum+Q | `A2-cq` | Tóm tắt phẳng, có câu hỏi (mô tả: khi đã có câu hỏi, nhiều tầng có hơn phẳng không) |

Không dùng tên `Full-q`: mã này đã là cấu hình khác ở GĐ3.

### 2.2 Phép so đặt trước (tỉ lệ ĐÚNG; McNemar chính xác hai phía, Holm 2; CI bootstrap ghép cặp 95%)

| Mã | Phép so | Dự đoán |
|---|---|---|
| **Q1** | CLAIMS → CLAIMS+Q | Tăng |
| **Q2** | CLAIMS+Q → PassagesCut-Q | Tăng |

Công suất với 35% cặp lệch: chênh 7 điểm phát hiện được 83%, 10 điểm 99%.
**Khai báo:** nhãn của CLAIMS trên 600 câu này đã biết (0,615).
**Mô tả:** P(đủ) của ba cấu hình mới; FlatSum+Q so với CLAIMS+Q; test và 200 câu mới tách riêng.

### 2.3 Cách đọc, chốt trước

| Q1 | Q2 | Viết trong báo cáo |
|---|---|---|
| không có ý nghĩa | PassagesCut-Q hơn | Kết luận chính mạnh hơn: thêm câu hỏi không cứu được |
| CLAIMS+Q hơn | PassagesCut-Q hơn | Thiếu câu hỏi là **một** nguyên nhân, nêu bao nhiêu điểm; phần còn lại do viết lại qua nhiều bước |
| CLAIMS+Q hơn | không có ý nghĩa | **Đổi đóng góp 3 và Conclusion:** tìm ra nguyên nhân chính và cách sửa một dòng. Viết "không còn thấy khoảng cách", kèm CI, không viết "bằng nhau" |
| Trường hợp khác, kể cả đổi chiều | | Báo đúng số, sửa dàn ý trước khi viết |

Tên bài và hướng kiểm toán đứng được ở cả bốn trường hợp.

## 3. Khối R: khi đoạn đúng không đứng đầu

### 3.1 Dữ liệu

- **Nguồn:** câu chưa dùng của split test và validation ViMedAQA, đoạn context khác mọi câu cũ: 1.588 + 2.066 câu. Ở 600 câu cũ, 17% có đoạn đúng ở hạng 2–5, nên ước được khoảng 600 câu trước khi lọc trùng bài.
- **Chọn:** chạy truy xuất như cũ cho mọi ứng viên, giữ câu có đoạn đúng ở **hạng 2–5**, tối đa một câu mỗi bài, seed 2027, chia đều chủ đề đến khi hết câu. Lấy **500 câu**; không đủ thì lấy hết.
- **Dưới 300 câu:** cho tối đa hai câu mỗi bài và thêm bootstrap theo bài.
- Chỉ chọn theo hạng, không xem câu trả lời nào. Tập này **không** đại diện cho ViMedAQA, nên không gộp vào con số 600 câu.

**Kết quả chọn (28/12, trước lượt chính):** 3.654 ứng viên, 547 câu có đoạn đúng ở hạng 2–5, từ 464 bài. Lấy hết **464 câu, mỗi bài một câu** (`data/hard_500.jsonl`): hạng 2: 299, hạng 3: 96, hạng 4: 52, hạng 5: 17; bệnh 189, thuốc 94, dược liệu 131, cơ thể 50.
Ở 23 câu (5%), đoạn hạng 1 cũng chứa ít nhất nửa context gốc; trong 100 câu cũ có 5 câu như vậy. Giữ các câu này theo quy tắc trên, và báo thêm kết quả khi bỏ chúng (mô tả).

### 3.2 Phép so đặt trước (cùng cách kiểm định, Holm 3)

| Mã | Phép so | Dự đoán |
|---|---|---|
| **R1** | CLAIMS → Passages | Tăng |
| **R2** | CLAIMS → PassagesCut | Tăng, nhỏ hơn ở hạng 1 |
| **R3** | Passages → PassagesCut | Giảm |

Công suất với 35% cặp lệch, 500 câu: chênh 7 điểm phát hiện được 76%, 10 điểm 97%.
**Mô tả:** P(đủ) của PassagesCut và CLAIMS; tách hạng 2 với hạng 3–5; gộp với 100 câu cũ.

### 3.3 Cách đọc, chốt trước

| Kết quả | Viết trong báo cáo |
|---|---|
| R1 và R2 đều có ý nghĩa | Kết luận chính không phụ thuộc vào hạng của đoạn đúng |
| R1 có, R2 không | Đoạn thô đủ dài vẫn hơn; **cắt theo hạng** chỉ khuyên khi tin được hạng 1 (như L27, nay chắc hơn) |
| R1 không có ý nghĩa | **Thu hẹp kết luận chính:** đoạn thô chỉ hơn khi reranker xếp đúng đoạn lên đầu. Sửa Abstract, 1.1, Conclusion |
| CLAIMS hơn, có ý nghĩa | Báo là điều kiện mà CLAIMS có ích; sửa dàn ý trước khi viết |

## 4. Khối N: người chấm nốt câu bị mất bằng chứng

- Trên test, máy nói Passages đủ mà CLAIMS không đủ ở **113 câu**. Người đã chấm 43 (xác nhận 28), còn **70**.
- **Phiếu:** 70 câu đó + 30 câu cả hai đều đủ (chưa chấm), trộn seed 42. Hướng dẫn y như phiếu `lost`. Người chấm không biết nhãn máy, tỉ lệ nhãn, mục đích trộn.
- **Người chấm:** chưa xem nhãn máy của các câu này, không phải Tuấn (đã biết tỉ lệ nhãn). Nên chia hai người, mỗi người 50 mục, ước 2–2,5 giờ mỗi người.
- **Số báo cáo:** số câu người xác nhận trên cả 113, **thay cho** con số suy từ mẫu (76 [59, 90]). Tính lại phần khoảng cách nằm ở câu mất bằng chứng (hiện 12,5/19,5 điểm theo máy) bằng nhãn người.
- **Cách đọc:** xác nhận trên 113 câu ≥ 50% thì giữ L3, L4 với số của người. Dưới 50% thì L3, L4 xuống mức mô tả, bỏ khỏi Abstract.
- Giới hạn: chỉ kiểm câu máy nói mất; 30 câu trộn thêm cho ước lượng thô về câu máy bỏ sót.

## 5. Code

| File | Thay đổi |
|---|---|
| `src/prompts.py` | `layer_prompt`, `flat_prompt` nhận thêm `question=None`; không truyền thì prompt giữ nguyên từng ký tự (có test) |
| `src/contexts.py` | `tree_plans` dựng cây có con từ `edges`; tách khỏi `graph_state` để đường cũ không đổi |
| `src/claims/pipeline.py` | `layer_summaries`, `flat_summaries`, `compress_children` nhận cờ dùng câu hỏi |
| `scripts/run_contexts.py` | `--question-aware`: tóm tắt lại từ file đồ thị rồi trả lời, hậu tố `-cq` |
| `scripts/prepare_hard.py` (mới) | Tạo ứng viên; sau truy xuất thì chọn câu hạng 2–5, ghi `data/hard_500.jsonl` |
| `scripts/check_sufficiency.py` | Phiếu `lost2` |
| `scripts/analyze_gd6.py` | Khối Q, R |
| `scripts/make_notebook_contexts.py` | Notebook thử, notebook Q, notebook R; mọi bước chia đủ 2 GPU |

## 6. Cổng chạy thử (20 câu val)

| Điều kiện | Ngưỡng |
|---|---|
| Không truyền câu hỏi: prompt trùng bản cũ | 100% |
| Tóm tắt, câu trả lời rỗng hoặc còn chữ Hán | 0 |
| PassagesCut-Q không dài hơn CLAIMS+Q | 20/20 |
| Thời gian ngoại suy của mỗi kernel | ≤ 8 giờ |

**Kết quả (Kaggle `vimedqa-16-question-pilot` v1, 27/12): đạt cả bốn.** Prompt không có câu hỏi: test trong repo giữ từng ký tự, và chạy lại trên cache cũ trùng 196/196 câu mới (4 câu có nén chưa kiểm được ở máy). Rỗng 0, chữ Hán 0 trên 152 tóm tắt và 60 câu trả lời. PassagesCut-Q không dài hơn 20/20. Ngoại suy khối Q 4,3 giờ (cận trên). Truy xuất val trùng bản khóa 100/100.

Không xem tỉ lệ ĐÚNG của lượt thử để chỉnh gì. Trượt vì lỗi kỹ thuật thì sửa, ghi lý do, chạy lại.

## 7. Chi phí

| Khối | GPU (2 × T4) | Gemini (lượt gọi) | Người |
|---|---|---|---|
| Q | khoảng 1,5–2 giờ | đúng/sai 180, đủ/không đủ 600 | 0 |
| R | truy xuất khoảng 0,5 giờ, chính 3–4 giờ | đúng/sai 150, đủ/không đủ 335 | 0 |
| N | 0 | 0 | 100 mục |
| Chạy thử | khoảng 0,5 giờ | 0 | 0 |
| **Tổng** | **khoảng 6–7 giờ** | **khoảng 1.265** | **4–5 giờ công** |

Quota Kaggle còn **24,8 giờ** tới 02/01 (kiểm 27/12). Gemini chia ba key, 1–2 ngày.

## 8. Lịch

| Mã | Việc | Ngày | Xong khi |
|---|---|---|---|
| V0 | Tuấn duyệt; chọn hai người chấm N | 27–28/12 | |
| V1 | Tạo và gửi phiếu N | 28/12 | Hai người nhận phiếu |
| V2 | Code, test, chạy thử, truy xuất ứng viên R | 28/12 | Qua cổng mục 6; có `hard_500.jsonl` |
| V3 | Ghi commit khóa vào mục 9, chạy Q và R | 29/12 | Đủ câu |
| V4 | Chấm bằng Gemini | 29–30/12 | Đủ nhãn |
| V5 | Phân tích, tính lại bằng code độc lập; nhận phiếu N | 30–31/12 | Hai cách tính khớp |
| V6 | Dàn ý bản 8 (nay là bản 9), dàn thử 4 trang; cập nhật `vi_tri_output.md`, Drive | 31/12 | Xong 28/12, Tuấn duyệt bản 9 |

**Trễ thì cắt:** FlatSum+Q trước, rồi R còn 300 câu. **Không cắt Q.**

**Chỗ trong báo cáo:** Q một hàng ở Bảng 1 và hai câu ở 6.1; R một câu ở 6.1; N thay số ở 6.2. Lấy chỗ bằng cách chuyển bớt cột của Bảng 1 xuống Appendix, để bảng dùng cỡ chữ và khoảng cách mặc định của template.

## 9. Đăng ký trước

**Commit khóa:** `f6da310` (28/12, ghi trước khi đẩy lượt chính): code, `notebooks/17_question.ipynb` cho Q, `notebooks/18_hard.ipynb` cho R.

Q1, Q2 (Holm 2); R1, R2, R3 (Holm 3); ngưỡng của N là 50% trên 113 câu. Mọi so sánh khác là mô tả. Mỗi khối chạy một lần; chỉ chạy lại khi lỗi kỹ thuật và phải ghi lý do. Kết quả nào cũng báo.

## 10. Rủi ro

| Rủi ro | Xử lý |
|---|---|
| Q hoặc R đổi kết luận chính | Đã có bảng 2.3 và 3.3; đây là lý do làm trước khi viết |
| Có câu hỏi, model trả lời luôn trong bản tóm tắt | Prompt cấm; đọc 20 bản tóm tắt để mô tả. Vẫn là thiết lập hợp lệ vì bước tóm tắt thử của bài gốc cũng thấy câu hỏi |
| "Chỉ thử một prompt" | Khai ở Limitations. Chỉnh theo kết quả thì hỏng tập test |
| Câu hỏi ViMedAQA có lỗi dữ liệu | R không lọc tay, giống 200 câu mới; so ghép cặp trên cùng câu |
| Người chấm trễ | N không chặn Q, R; tới 31/12 chưa xong thì giữ số cũ 27/40 |

## 11. Kết quả (28/12, mỗi khối chạy một lần)

Bản in: `outputs/phan_tich/analyze_gd6_2812.txt` (mọi dòng cũ giữ nguyên so với bản 27/12), `check_sufficiency_lost2.txt`. Mọi phép so đặt trước và số của khối N đã tính lại bằng code riêng từ file nhãn thô, khớp.

### 11.1 Phép so đặt trước (tỉ lệ ĐÚNG)

| Mã | Phép so | n | Trước → sau | Chênh (điểm) [CI 95%] | Mất / được | p Holm |
|---|---|---|---|---|---|---|
| **Q1** | CLAIMS → CLAIMS+Q | 600 | 0,615 → 0,620 | +0,5 [−4,0; +5,0] | 98/101 | 0,89 |
| **Q2** | CLAIMS+Q → PassagesCut-Q | 600 | 0,620 → 0,787 | **+16,7** [+12,3; +20,8] | 50/150 | < 0,0001 |
| **R1** | CLAIMS → Passages | 464 | 0,629 → 0,703 | **+7,3** [+2,4; +12,7] | 59/93 | 0,014 |
| **R2** | CLAIMS → PassagesCut | 464 | 0,629 → 0,610 | −1,9 [−6,9; +3,0] | 77/68 | 0,51 |
| **R3** | Passages → PassagesCut | 464 | 0,703 → 0,610 | **−9,3** [−13,1; −5,4] | 69/26 | < 0,0001 |

- **Q trúng hàng 1 của bảng 2.3:** thêm câu hỏi không cứu được pipeline.
- **R trúng hàng 2 của bảng 3.3:** đoạn thô đủ dài vẫn hơn; cắt theo hạng chỉ nên khuyên khi tin được hạng 1.
- **N đạt:** người xác nhận 85/113 = 75%, trên ngưỡng 50%. L3, L4 giữ, dùng số của người.

### 11.2 Mô tả, khối Q (p chưa hiệu chỉnh)

- **P(đủ):** CLAIMS 0,675 → CLAIMS+Q 0,722 (74/102, p 0,04); PassagesCut-Q 0,837 (53/122, p < 0,0001). Có câu hỏi thì giữ được thêm bằng chứng, nhưng độ đúng không tăng theo.
- **Vì sao:** thấy câu hỏi, model viết hay trả lời luôn trong bản tóm tắt, và trả lời sai. Ngữ cảnh **nói ngược** đáp án mẫu tăng từ 4 lên 60 trong 600 câu (tóm tắt phẳng: 5 lên 37), dù prompt cấm trả lời thay; ngữ cảnh **thiếu** giảm từ 178 còn 105. Theo bộ chấm tự động, chưa có người kiểm. Đọc 12 trong 60 câu: phần lớn đúng là nói ngược (ví dụ `body-part_2215`, `disease_6105`), nhưng có câu chỉ là "không có thông tin" (`medicine_856`).
- **Nhiều tầng so với phẳng, cùng có câu hỏi:** CLAIMS+Q kém FlatSum+Q 7,3 điểm ĐÚNG (0,620 so với 0,693; 101/57, p 0,0006) và 7,0 điểm P(đủ).
- **Hai phần của 600 câu lệch nhau ở Q1:** test −4,3 (75/58, p 0,17), 200 câu mới +10,0 (23/43, p 0,02); hoán vị nhãn tập cho p 0,006, tính sau khi thấy số. Q2 cùng chiều ở cả hai: +18,8 và +12,5. Đã tìm lỗi kỹ thuật và không thấy: dựng lại mọi prompt theo tầng từ cache, 592/600 bản tóm tắt trùng từng chữ (8 câu còn lại có bước nén, không dựng lại được ở máy), 1.800 câu trả lời trùng. Nhãn CLAIMS cũ chấm ngày 25–26/12, nên đã chấm lại riêng 600 câu trả lời đó (`outputs/gd6_3/rejudge/`, không thay nhãn chính thức): 45/600 nhãn đổi, test 248 → 249 câu đúng, câu mới 121 → 129. Với nhãn chấm lại, Q1 gộp là −1,0 điểm (101/95, p 0,72), test −4,5, câu mới +6,0 (24/36, p 0,16): kết luận Q1 không đổi, và một phần độ lệch giữa hai tập là nhiễu của bộ chấm. Số chính vẫn là số gộp như đã đặt trước; **không** viết là câu hỏi giúp hay hại ở riêng tập nào.

### 11.3 Mô tả, khối R (p chưa hiệu chỉnh)

| Nhóm | n | R1 CLAIMS → Passages | R2 CLAIMS → PassagesCut | R3 Passages → PassagesCut |
|---|---|---|---|---|
| Hạng 2 | 299 | +11,4 (30/64, p 0,0006) | +2,0 (43/49) | −9,4 (40/12) |
| Hạng 3–5 | 165 | 0,0 (29/29) | −9,1 (34/19, p 0,05) | −9,1 (29/14) |
| Bỏ 23 câu ở mục 3.1 | 441 | +6,8 (59/89, p 0,02) | −2,3 (75/65) | −9,1 (66/26) |
| Gộp 100 câu cũ | 564 | +9,8 (67/122) | −0,4 (91/89) | −10,1 (87/30) |

P(đủ): CLAIMS 0,744, PassagesCut 0,713 (75/61, p 0,26). Phần hơn của đoạn thô nằm ở hạng 2; từ hạng 3 trở xuống không thấy khác biệt với CLAIMS.

### 11.4 Khối N

- Phiếu `lost2` (100 mục): máy nói không đủ, người xác nhận 57/70; máy nói đủ, người đồng ý 28/30. Gộp 43 câu đã chấm trước (28 xác nhận): **85/113**.
- Tức 85/379 = **22%** ngữ cảnh đủ trên test bị hỏng, thay cho 76 [59, 90] suy từ mẫu. Con số này chỉ kiểm câu máy nói mất; trong 30 câu máy nói cả hai đều đủ, người thấy 2 câu CLAIMS không đủ.
- Khoảng cách Passages − CLAIMS trên test 19,5 điểm: câu máy nói mất 12,5, trong đó câu người xác nhận **11,25** (58%).
- Nguồn nhãn: Tuấn xác nhận 28/12 là 100% do người chấm.

### 11.5 Vận hành

- R còn 464 câu (hết nguồn). Q, R đủ câu, không rỗng, không chữ Hán, đoạn cắt không dài hơn tóm tắt ở mọi câu.
- Ba lượt chấm Gemini bị dừng giữa chừng vì máy thiếu RAM, chạy tiếp từ cache; không chấm lại câu nào đã có nhãn.

## 12. Chạy lại trọn CLAIMS trên test (viết 28/12, trước khi chạy)

**Lý do.** Chạy demo trên Colab, `drug_8906` ra đáp án đúng, còn lượt chính thức sai. Đoạn truy xuất và prompt giống hệt; một đoạn tách ra số claim khác (22 so với 16). vLLM giải mã greedy vẫn có thể khác khi GPU gom lô khác. Trên test, Full mới chạy trọn S1–S9 đúng một lần: `Full-gd6` chỉ sinh lại bước trả lời (nhãn ĐÚNG lệch 2/400 câu), nên chưa biết các bước trước dao động bao nhiêu.

**Cách chạy.** Kaggle `nddttt/vimedqa-20-rerun` (`notebooks/20_rerun.ipynb`): chỉ Full, test 400, cache trống, cùng code, prompt, model, phiên bản vLLM. Khác đúng một điều: thứ tự câu đảo ngược, để các lô khác lượt cũ. Chấm bằng cùng judge và cùng bộ chấm đủ/không đủ. Chạy một lần.

**Báo gì.** Tỉ lệ ĐÚNG và P(đủ) của lượt mới; số câu đổi nhãn mỗi chiều; khoảng cách tới Passages (`B2-gd6`, 0,810), McNemar. Đây là phép kiểm độ ổn định, mô tả, không thay phép so đặt trước nào.

| Kết quả | Làm gì |
|---|---|
| Kém Passages, p < 0,05, và lệch lượt cũ không quá 5 điểm | Số chính thức giữ nguyên; một câu ở Appendix |
| Kém Passages, p < 0,05, nhưng lệch hơn 5 điểm | Ghi cả hai số ngay dưới Bảng 1 |
| Không còn kém Passages có ý nghĩa | Dừng viết báo cáo, sửa kết luận chính trước |

Nhãn mỗi câu gồm cả nhiễu của judge (chấm lại cùng câu trả lời: 45/600 nhãn đổi), nên số câu đổi nhãn là cận trên của dao động do pipeline.

### 12.1 Kết quả (29/12): trúng hàng 1, số chính thức giữ nguyên

`python -m scripts.analyze_rerun`, bản in `outputs/phan_tich/analyze_rerun_2912.txt`; đã tính lại bằng code riêng, khớp.

| Test 400 | Lượt chính thức | Chạy lại | Chênh, mất/được, p |
|---|---|---|---|
| CLAIMS, ĐÚNG | 0,620 | 0,625 | +0,5 điểm [−4,3; +5,0], 47/49, 0,92 |
| CLAIMS, P(đủ) | 0,678 | 0,660 | −1,8 điểm [−6,0; +2,5], 41/34, 0,49 |
| Passages (0,810) − CLAIMS | 19,0 điểm | 18,5 điểm [13,5; 23,5] | 25/99, p < 0,0001 |
| PassagesCut (0,803) − CLAIMS | 18,25 điểm | 17,75 điểm [12,7; 22,8] | 27/98, p < 0,0001 |
| Ngữ cảnh đủ bị mất | 113/379 | 118/379 | chiếm 12,75 trong 18,5 điểm ở lượt chạy lại |

- Tập sạch (316 câu): 0,687 → 0,671; Passages 0,889.
- Trung bình ổn định, từng câu thì không: 10/400 bản tóm tắt và 45/400 câu trả lời trùng từng chữ; 96 câu đổi nhãn đúng, tất cả ở câu có câu trả lời khác chữ.
- **Hệ quả cho ví dụ:** mọi ca định tính của test phải sai (hoặc đúng) cùng kiểu ở cả hai lượt. `drug_5630`, `medicine_5992`, `drug_2648` đạt; bỏ `drug_8906`, `drug_9595`, `medicine_3101`.
- **Câu cho Appendix:** *"A full rerun of CLAIMS on the 400 test questions in reversed order gives 62.5% (vs. 62.0%), so the gap to passages does not depend on one run, although individual summaries vary."*
