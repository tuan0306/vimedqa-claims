# Giai đoạn 6(3): lấp ba chỗ hở của phần lõi

**Trạng thái:** Tuấn duyệt 27/12/2026. V2 xong 28/12: qua cổng thử (mục 6), đã chọn câu cho R (mục 3.1). Lượt chính Q, R: xem mục 9.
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
| V6 | Dàn ý bản 8, dàn thử 4 trang; cập nhật `vi_tri_output.md`, Drive | 31/12 | Tuấn duyệt bản 8 |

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
