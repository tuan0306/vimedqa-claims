# Ví dụ định tính (GĐ3 T9, GĐ4 R4 và Q6)

**Tái lập:** `python -m scripts.vi_du_dinh_tinh`, bản in đủ `outputs/phan_tich/vi_du_dinh_tinh_1812.txt` (18/12).

**Cách chọn.** Mỗi nhóm có luật cố định viết trong script. Câu ví dụ được lấy ngẫu nhiên trong các câu thỏa luật (seed 42), không chọn tay, để không chọn câu có lợi cho câu chuyện. Riêng mhf_009 đã được chỉ định từ GĐ3 (mục 1.4) để dò claim qua các tầng; câu đối chiếu cùng nhóm vẫn lấy ngẫu nhiên. Mọi nhãn là nhãn judge-v2. Đây là phân tích sau khóa, không dùng để chọn hay sửa gì.

| Nhóm | Luật | Số câu thỏa | Câu chọn |
|---|---|---|---|
| 1. Mất ở tóm tắt | test 400: B2 ĐÚNG, Full SAI, độ phủ đáp án ngữ cảnh B2 ≥ 0,8, tóm tắt Full < 0,5 | 18 | drug_3751 |
| 2. Có đủ hai bài vẫn mất | multi-hop 180: B2g ĐÚNG, Fullg SAI | 34 | mhf_009 (dò claim), mhf_017 (đối chiếu) |
| 3. Bước nhảy sửa đúng | multi-hop eval 120: B2-gd3 SAI, Ours ĐÚNG, đoạn ẩn trong 3 đoạn hop | 4 | mhf_112 |
| 4. Bước nhảy kéo sai | test 400: B2-gd3 ĐÚNG, Ours SAI | 16 | disease_15617 |
| 5. Chỉ đoạn gốc tìm ra cầu nối | multi-hop dev 60: bài ẩn trong 10 ứng viên đầu của P-hop, không trong 10 ứng viên đầu của claim | 4 | mhf_068 |

Nhóm 2 đếm Fullg = SAI (34 câu). Con số 71 ở GĐ4 Q13 là số câu chỉ B2g ĐÚNG, gồm cả Fullg MỘT PHẦN.

Nhóm 3 chỉ 4 câu vì đòi cả ba điều kiện. Trên eval, Ours thắng B2-gd3 ở 36 câu (tính cả B2-gd3 MỘT PHẦN, và cả câu mà đoạn hop là đoạn khác của bài ẩn chứ không phải đúng đoạn ẩn).

## 1. Mất ở tóm tắt: drug_3751 (test)

- **Câu hỏi:** Có thể sử dụng kem Atopiclair cho thành phần bơ hạt mỡ (B. parkii) hay không?
- **Đáp án mẫu:** Không, không thể dùng kem Atopiclair nếu bạn bị dị ứng bơ hạt mỡ (B. parkii).
- **B2 (ĐÚNG):** "Không thể sử dụng kem Atopiclair cho người có tiền sử dị ứng bơ hạt mỡ (B. parkii)…"
- **Full (SAI):** "Có thể sử dụng… vì bơ hạt mỡ được liệt kê trong danh sách các hoạt chất chính của Atopiclair Lotion."

Độ phủ đáp án theo bước: đoạn văn 1,00 → mọi claim 0,83 → top-10 claim 0,50 → cây quanh claim of interest 0,83 → claim gốc 0,00 → tóm tắt 0,33.

Bản tóm tắt đưa vào LLM có "shea butter" trong danh sách hoạt chất nhưng không còn câu chống chỉ định khi dị ứng. LLM ghép phần còn lại thành câu trả lời ngược với đáp án mẫu. Thông tin còn trong cây (0,83) nhưng mất khi tóm tắt xoay quanh claim of interest. Claim gốc không chứa ý chống chỉ định (0,00), khớp với mục 1.3–1.4.

## 2. Có đủ đoạn của hai bài vẫn mất (GĐ4 Q13)

### mhf_009: dò claim qua các tầng (Fullg)

- **Câu hỏi:** Ngoài đỏ bừng mặt và tăng đường huyết, tiêm corticosteroid còn có thể gây một triệu chứng khác; triệu chứng này ảnh hưởng thế nào đến sức khỏe và tinh thần lúc thức?
- **Đáp án mẫu:** mất ngủ, kèm mệt mỏi, giảm năng lượng, rối loạn khí sắc ban ngày, khó duy trì tập trung và trí nhớ.
- **Fullg (SAI, `thuc_the` SAI):** trả lời "bùng phát sau tiêm".

Ngữ cảnh có đủ đoạn của hai bài, và có 8 claim nhắc "mất ngủ", gồm cả cầu nối c19 "Corticosteroid đường tiêm có thể gây mất ngủ". Nhưng:
- không claim nào trong số đó vào top-10 claim hay thành claim of interest;
- trong cây quanh c14 (gốc "tác dụng phụ tạm thời gần vị trí tiêm"), c19 ở tầng 1, các claim về hậu quả mất ngủ ở tầng 2;
- trong cây quanh c21 (gốc "đỏ bừng mặt"), c19 ở tầng 2, các claim còn lại ở tầng 3;
- cây quanh c12 không chứa claim nào trong số đó;
- **không bản tóm tắt nào còn chữ "mất ngủ"**.

Tóm tắt xoay quanh claim of interest nên thông tin ở tầng xa rơi mất. Dữ liệu được truyền đúng qua pipeline, nên chỗ mất nằm ở cơ chế tóm tắt (GĐ3 mục 1.4).

**Lỗi judge phát hiện khi đọc ví dụ.** Câu trả lời của B2g cho mhf_009 nói "ức chế trục hạ đồi – tuyến yên", không hề nêu "mất ngủ", nhưng judge chấm `thuc_the` = DUNG, nhãn ĐÚNG. Vì vậy mhf_009 không dùng làm cặp đối chiếu B2g/Fullg. Lỗi này là loại mà chấm tay mù (GĐ4 R1) cần đo: judge chấp nhận câu trả lời "nghe đúng" phần hậu quả khi thực thể sai.

### mhf_017: đối chiếu B2g/Fullg (chọn ngẫu nhiên)

- **Câu hỏi:** Albendazol có một tác dụng phụ ít gặp được xếp ở hệ thận; tác dụng phụ này nếu xảy ra có thể gây hậu quả gì?
- **Đáp án mẫu:** suy thận cấp; hậu quả gồm ứ đọng dịch, đau ngực, yếu cơ, tổn thương thận vĩnh viễn, tử vong.
- **B2g (ĐÚNG):** "…đó là suy thận cấp. Nếu xảy ra, tác dụng này có thể dẫn đến tổn thương thận vĩnh viễn hoặc thậm chí gây tử vong."
- **Fullg (SAI):** "Albendazol không có tác dụng phụ được xếp ở hệ thận…"

Cùng đoạn văn, nhưng sau tóm tắt LLM khẳng định ngược lại. Thông tin **vẫn còn** trong ngữ cảnh: bản tóm tắt [2] bắt đầu bằng "Ít gặp thận: Suy thận cấp. Suy thận cấp có thể dẫn đến… tích tụ dịch trong phổi, đau ngực, yếu cơ và tổn thương thận vĩnh viễn…". Nhưng câu đó **không còn nói đây là tác dụng phụ của Albendazol**: tóm tắt giữ mảnh danh sách mà cắt mất chủ thể, trong khi các bản tóm tắt khác nhắc Albendazol gắn với gan. LLM không nối lại được hai mảnh. Đây là kiểu mất khác với mhf_009: không mất chữ, mà mất **liên kết** giữa thực thể trong câu hỏi và thực thể cầu nối. Độ phủ từ vựng (mục 1.3) không bắt được kiểu mất này.

## 3. Bước nhảy sửa đúng: mhf_112 (multi-hop eval)

- **Câu hỏi:** Chiết xuất bơ/đậu nành không xà phòng hóa đặc biệt có lợi cho người thoái hóa ở đầu gối và ở một khớp khác; nguyên nhân chủ yếu gây thoái hóa ở khớp khác đó là gì?
- **Đáp án mẫu:** thoái hóa khớp háng; nguyên nhân chủ yếu là tuổi già.
- **B2-gd3 (SAI, `thuc_the` KHONG_NEU):** không gọi tên khớp, đưa nguyên nhân chung "tổn thương cơ học".
- **Ours (ĐÚNG):** "…thoái hóa ở khớp háng là tuổi già và bất thường bẩm sinh…"

Claim cầu nối: "Dầu bơ đặc biệt có lợi cho những người bị thoái hóa khớp háng và đầu gối." Bài ẩn (disease_399) đứng hạng 8 trong 10 ứng viên; đoạn disease_399_s02_c00 được chọn vào 3 đoạn hop. Tên bài ẩn xuất hiện nguyên văn trong văn bản đã truy xuất. Đúng loại cầu nối mà P-hop cũng tìm được (GĐ4 2.1).

## 4. Bước nhảy kéo sai: disease_15617 (test)

- **Câu hỏi:** Tại sao cần trang bị kiến thức về nguyên nhân, triệu chứng và cách điều trị về đứt dây chằng chéo trước?
- **Đáp án mẫu:** vì nếu không điều trị phù hợp có thể dẫn đến teo cơ, thoái hóa khớp, giảm chất lượng cuộc sống.
- **B2-gd3 (ĐÚNG):** nêu biến chứng teo cơ, thoái hóa khớp.
- **Ours (SAI):** chỉ nói "nhận diện sớm, xử lý kịp thời, chọn phương pháp điều trị", mất phần biến chứng.

Ba đoạn hop đều từ bài "Khớp gối và kiến thức căn bản" (cấu tạo khớp gối, triệu chứng khớp gối): liên quan chủ đề nhưng không chứa đáp án. Câu một bước vốn đã đủ bằng chứng trong 5 đoạn B2; thêm đoạn hop đổi trọng tâm câu trả lời. Trên test 400, 16 câu đổi từ ĐÚNG sang SAI kiểu này, bù lại bằng các câu đổi ngược chiều: Ours và B2-gd3 cùng 0,818 (23/23 câu đổi nhãn ĐÚNG, p 1,0).

## 5. Chỉ đoạn gốc tìm ra cầu nối: mhf_068 (multi-hop dev, GĐ4 Q6)

- **Câu hỏi:** Bài về mầm đậu nành nêu tỉ lệ mất chất xương có thể lên 5–10% mỗi năm ở một giai đoạn trong đời người phụ nữ; đó là giai đoạn nào, và khi đó nên tránh những thói quen nào?
- **Thực thể ẩn:** tiền mãn kinh (keyword của bài disease_421).

Đoạn B2 medicine_425_s04_c02 có nguyên văn "…trong thời kì **tiền mãn kinh** tỉ lệ này có thể cao đến 5 hay 10% mỗi năm…". Quét đoạn gốc (P-hop) đưa bài ẩn lên hạng 3. Nhưng trong 81 claim tách từ 5 đoạn B2, **không claim nào chứa "tiền mãn kinh"** trọn cụm, nên liên kết qua claim không thấy bài ẩn. Bước tách claim có thể làm rơi đúng thực thể cầu nối: lớp claim không thêm được gì mà văn bản gốc không có, còn có lúc bớt đi (GĐ4 2.1: 4 câu dev chỉ đoạn gốc tìm ra, 1 câu chỉ claim tìm ra).

## Gợi ý dùng trong báo cáo

- Phần chính (4 trang): nhóm 1 (lỗi chính của CLAIMS trên câu một bước) và nhóm 2 với mhf_009 (dò theo tầng) hoặc mhf_017. Thêm nhóm 3 nếu còn chỗ.
- Appendix: nhóm 4, nhóm 5, và lỗi judge ở mhf_009 (liên hệ kết quả chấm tay R1).
