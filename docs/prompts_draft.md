# Bản nháp Prompt tiếng Việt cho CLAIMS (`Đ12`)

- **Người soạn:** Điền (`denny188`)
- **Người duyệt & chuyển vào `src/prompts.py`:** Tuấn
- **Tài liệu gốc đối chiếu:** Phụ lục A bài báo CLAIMS (`docs/2026.acl-long.743.md`), `docs/experiment_plan.md`, `docs/phan_cong.md`, `src/data.py`, `src/llm.py`
- **Trạng thái hiện tại:** **HOÀN TẤT ĐỦ BỘ `Đ12` (Đợt 1 + Đợt 2)** — gồm **Prompt 1 (bản T v2.1 & bản không-T)** đã chạy thử thực tế 2 vòng (15 lần gọi) trên `Qwen/Qwen2.5-7B-Instruct-AWQ` + `vllm==0.34.0` (Kaggle GPU T4), cùng **Prompt 2, Prompt 4, Prompt 5, Prompt 6** (kèm mẫu fallback tách triple theo Phụ lục A.3). Mọi prompt đều có đủ **2 ví dụ tốt + 1 ví dụ xấu** lấy từ các đoạn thật trong `data/chunks.jsonl` nằm ngoài cả `test_400.jsonl` và `val_100.jsonl`.

## Phạm vi `Đ12` (tránh chồng việc với Tuấn)

| Prompt | Vai trò trong pipeline CLAIMS | Đợt nộp | Trạng thái |
|---|---|---|---|
| **Prompt 1 — bản T (mặc định)** | Tách claim nguyên tử, neo tiêu đề (`heading` + `keyword` + `section_title`), viết lại cho bài sức khỏe tiếng Việt | Đợt 1 (12/12) | **Hoàn tất (v2.1)** — đã thử 2 vòng trên Qwen2.5-7B-AWQ |
| **Prompt 1 — bản không-T (ablation)** | Tách claim không có tiêu đề, dịch sát Prompt 1 bài báo gốc (dùng cho ablation T ở mốc 17/12) | Đợt 1 (12/12) | **Hoàn tất** — đã chạy đối chứng 5 đoạn trên Qwen2.5-7B-AWQ |
| **Prompt 2** | Tách claim bổ sung (*gleaning* lượt 2, có biến thể T và ghi chú không-T) | Đợt 2 (14/12) | **Hoàn tất** (kèm 2 ví dụ tốt + 1 xấu) |
| **Prompt 4** | Claim of Interest (tóm tắt thử 1-hop để `bge-reranker-v2-m3` chấm lại) | Đợt 2 (14/12) | **Hoàn tất** (kèm 2 ví dụ tốt + 1 xấu) |
| **Prompt 5** | Tóm tắt theo tầng (*layerwise summarization* từ ngoài vào trong) | Đợt 2 (14/12) | **Hoàn tất** (kèm 2 ví dụ tốt + 1 xấu) |
| **Prompt 6** | Tách RDF Triple (`SUBJECT` / `PREDICATE` / `OBJECT`) + 2 mẫu fallback (Phụ lục A.3) | Đợt 2 (14/12) | **Hoàn tất** (kèm 2 ví dụ tốt + 1 xấu) |

> **Không nằm trong file này:** Prompt 3 (HyDE — đã cắt ngày 09/12), Prompt 7 (prompt trả lời dùng chung — Tuấn làm ở Bước 5), prompt tóm tắt phẳng cho A2 (Tuấn làm), tiêu chí và prompt LLM-as-a-judge (Tuấn làm).

---

## Quy ước kỹ thuật & Lưu ý triển khai cho `src/prompts.py`

1. **System prompt và cấu hình sinh (`src/llm.py`):**
   - Dùng đúng `SYSTEM_PROMPT = "Bạn là trợ lý y khoa, trả lời bằng tiếng Việt."` của `src/llm.py`.
   - Khuyến nghị giải mã cho bước tách claim: `temperature = 0.0` (greedy), `max_tokens = 768` (theo `docs/experiment_plan.md`, tránh bị cắt cụt ở 512 token như lần chạy thử 06/12).
2. **Phát hiện quan trọng về cấu trúc `data/chunks.jsonl` (ảnh hưởng trực tiếp đến ablation T vs không-T):**
   - Kiểm tra toàn bộ **29.322 / 29.322 đoạn** trong `data/chunks.jsonl` (`src/data.py::_format_chunk_text`):
     - 100% đoạn có đủ 8 trường không rỗng: `chunk_id`, `doc_id`, `url`, `topic`, `heading`, `keyword`, `section_title`, `text`.
     - 100% trường `text` đã được `src/data.py` ghép sẵn phần đầu theo mẫu `f"{heading}\n{section_title}\n\n{body}"`.
   - **Hệ quả triển khai:**
     - Với **Prompt 1 — bản T:** nên tách phần thân `{body}` (bỏ tiền tố `f"{heading}\n{section_title}\n\n"` khỏi `chunk["text"]`) rồi điền rõ vào 4 biến `{heading}`, `{keyword}`, `{section_title}`, `{body}` để không lặp tiêu đề 2 lần và tiết kiệm token đầu vào.
     - Với **Prompt 1 — bản không-T (ablation):** **bắt buộc phải truyền `{body}` (đã bỏ dòng `heading` và `section_title` ghép sẵn)** vào biến `{text}`. Nếu truyền nguyên `chunk["text"]`, tiêu đề bài viết vẫn rò rỉ vào bản không-T, làm mất ý nghĩa của thí nghiệm ablation T.
3. **Quy tắc chống rò rỉ dữ liệu (*no test/val leakage*):**
   - Toàn bộ các đoạn thật dùng làm ví dụ và kiểm thử trong file này (11 đoạn ở Đợt 1 và 22 đoạn ở Đợt 2) đều được chọn từ các bài viết trong `data/chunks.jsonl` **không xuất hiện trong `data/test_400.jsonl` và cũng không xuất hiện trong `data/val_100.jsonl`**.
4. **Điểm cần Tuấn xác nhận sớm (`[Đ12]`):**
   - Giữ nguyên tiền tố tiếng Anh `CLAIM:`, `NO_ADDITIONAL_CLAIMS` (cho Prompt 2) và `SUBJECT:` / `PREDICATE:` / `OBJECT:` (còn nội dung phía sau 100% tiếng Việt) để dễ parse đồng bộ với bài báo gốc? *(Lưu ý: đã **bỏ `NO_CLAIMS`** khỏi Prompt 1 vì chạy thử thật cho thấy `Qwen2.5-7B-AWQ` lạm dụng lối thoát này trên đoạn giải phẫu `T3`.)*
   - Xác nhận tách `{body}` khỏi `chunk["text"]` cho bản không-T (đúng tinh thần ablation "không có tiêu đề") và cho bản T (tránh lặp tiêu đề)?
   - Xác nhận Prompt 2 (gleaning ở Đợt 2) cũng có 2 biến thể tương ứng: bản T nhận thêm `{heading}`, `{keyword}`, `{section_title}` để claim bổ sung không bị thiếu thực thể chính?

---

## 1. Prompt 1 — Bản T (Mặc định, neo tiêu đề cho bài sức khỏe tiếng Việt)

### 1.1. Điều chỉnh so với Prompt 1 của bài báo gốc (Phụ lục A)

| Khía cạnh | Prompt 1 gốc (`2026.acl-long.743.md`) | Prompt 1 — Bản T (nhóm) | Lý do |
|---|---|---|---|
| Ngữ cảnh đầu vào | Chỉ `{text}` | `{heading}`, `{keyword}`, `{section_title}`, `{body}` | Chống lỗi claim thiếu tên thuốc/bệnh/dược liệu khi thân đoạn chỉ dùng đại từ (*"thuốc"*, *"tình trạng này"*, *"vị thuốc này"*) — đã gặp ở lần chạy thử 06/12 |
| Loại chi tiết ngữ cảnh bắt buộc | Loại nghiên cứu, thời gian, cỡ mẫu, bệnh viện, p-value, 95% CI | Thực thể chính (thuốc/bệnh/bộ phận/vị thuốc), đối tượng áp dụng, liều lượng, đường dùng, điều kiện/chống chỉ định | Bài trên `youmed.vn` là bài sức khỏe phổ thông, hầu như không có cỡ mẫu hay p-value |
| Lọc nhiễu đặc thù kho dữ liệu | Không có | Bỏ qua khối *"Xem thêm:"*, *"Có thể bạn quan tâm:"*, *"Đọc thêm:"*, câu dẫn bài/hỏi tu từ, số chú thích thừa, tiêu đề cụt ở cuối đoạn | Khảo sát `chunks.jsonl` cho thấy nhiều đoạn dính liên kết bài viết khác và câu dẫn nhập blog; nếu tách claim sẽ tạo nút/cạnh sai trên đồ thị CLAIMS |
| Ràng buộc ngôn ngữ & độ trung thực | Tiếng Anh | Bắt buộc 100% tiếng Việt (giữ tên thuốc/thuật ngữ chuẩn có trong gốc), cấm suy diễn ngoài đoạn | Chống lỗi chuyển sang tiếng Anh (1/64 output ngày 06/12) hoặc lẫn tiếng Trung ở bài Y học cổ truyền, và giảm nguy cơ bịa thông tin |

### 1.2. Mẫu Prompt 1 — Bản T *(bản chốt v2.1 sau 2 vòng thử nghiệm trên `Qwen2.5-7B-Instruct-AWQ`)*

- **Biến đầu vào:** `{heading}`, `{keyword}`, `{section_title}`, `{body}` *(đặt toàn bộ biến động ở cuối prompt để tận dụng 100% prefix caching của vLLM và giúp Qwen2.5-7B chú ý sát tiêu đề/từ khóa ngay trước đoạn văn)*
- **Định dạng đầu ra:** mỗi dòng `CLAIM: <một mệnh đề hoàn chỉnh>` (không dùng nhãn `NO_CLAIMS` để tránh model 7B bỏ qua đoạn giải phẫu/sinh lý như đã thấy ở vòng 1).

```text
Hãy trích xuất TOÀN BỘ các mệnh đề thông tin (claim) từ đoạn văn y khoa - sức khỏe tiếng Việt dưới đây (bao gồm giải phẫu, sinh lý, công dụng, liều dùng, triệu chứng, biến chứng, chẩn đoán, điều trị, lưu ý) thành các câu khẳng định độc lập.

Mỗi mệnh đề (claim) BẮT BUỘC tuân thủ 4 nguyên tắc sau:
1. Nguyên tử nhưng trọn nghĩa: Phải tách riêng từng mục trong danh sách liệt kê (kể cả các mục nối nhau bằng dấu phẩy hoặc "và"/"hoặc" như nhiều triệu chứng, tác dụng phụ, bệnh lý, nhóm thuốc, tác dụng sinh lý) thành từng dòng CLAIM riêng biệt. Tuy nhiên, không cắt vụn làm mất động từ điều kiện hoặc ngữ cảnh cảnh báo (ví dụ: giữ nguyên "Cần theo dõi chặt chẽ khi dùng thuốc X nếu xuất hiện ý đồ tự sát", không cắt cụt thành "Có ý đồ tự sát khi dùng thuốc X"). Phải trích xuất đầy đủ từ đầu đến hết tiểu mục cuối cùng của đoạn văn, không dừng giữa chừng.
2. Neo thực thể chính ở MỌI dòng CLAIM: MỌI dòng CLAIM (không chỉ dòng đầu tiên) ĐỀU PHẢI nêu rõ tên thực thể chính lấy từ mục "Chủ thể chính" bên dưới một cách tự nhiên, đúng ngữ pháp tiếng Việt (không ghép máy móc cụm "của X" vào cuối câu không hợp nghĩa). Thay thế toàn bộ đại từ và cách gọi tắt mơ hồ ("thuốc này", "thuốc", "bệnh này", "tình trạng này", "vị thuốc này", "cây này", "cơ quan này", "mẫu", "nó", "chúng") bằng tên cụ thể. Ngay cả khi câu gốc không có đại từ (ví dụ "Liều ban đầu là 75 mg/ngày", "Triệu chứng quá liều gồm nhức đầu"), vẫn BẮT BUỘC chèn tên chủ thể chính vào câu. Không thay tên bộ phận con hoặc hoạt chất bằng tên chủ thể chung làm sai nghĩa y khoa (ví dụ: nếu đoạn nói về "tủy thượng thận" trong bài "Tuyến thượng thận", hãy viết "Tủy thượng thận (thuộc tuyến thượng thận)..." thay vì đổi thành "Tuyến thượng thận"). Giữ nguyên đầy đủ liều lượng, đối tượng, độ tuổi, mốc thời gian, vị trí giải phẫu và điều kiện đi kèm.
3. 100% tiếng Việt chuẩn và trung thực tuyệt đối: Viết hoàn toàn bằng tiếng Việt dưới dạng câu hoàn chỉnh (chỉ giữ tên thuốc, hoạt chất, tên khoa học, đơn vị/ký hiệu có sẵn trong đoạn gốc). Không chuyển sang tiếng Anh hay tiếng Trung. Không suy diễn, không đổi bản chất thông tin (ví dụ không gán biện pháp điều trị như "ghép tim" thành "biến chứng"), không thêm kiến thức ngoài đoạn văn. Không dùng cụm dẫn thừa như "Đoạn văn cho biết".
4. Chỉ bỏ qua phần điều hướng/rác bài viết: Không trích xuất từ câu hỏi tu từ dẫn bài, tên tác giả, lời miễn trừ chung chung ("thông tin chỉ mang tính tham khảo"), khối liên kết bài khác ("Xem thêm:", "Có thể bạn quan tâm:", "Đọc thêm:"), số chú thích thừa dính cuối câu, hay tiêu đề cụt ở cuối đoạn không có nội dung.

Ví dụ minh họa (bài "Acecyst® là thuốc gì?" — Chủ thể chính: Acecyst; bài "Dấu hiệu nhiễm nấm Candida miệng" — Chủ thể chính: Nấm miệng):

Claim XẤU (KHÔNG viết như sau):
CLAIM: Thuốc gây đau đầu, buồn ngủ. (Sai: thiếu tên "Acecyst" và gộp 2 tác dụng phụ vào 1 dòng)
CLAIM: Cần tham khảo ý kiến bác sĩ trước khi dùng cho phụ nữ mang thai. (Sai: câu không có đại từ nhưng vẫn thiếu tên "Acecyst")
CLAIM: Mẫu sẽ được gửi đến phòng thí nghiệm để xét nghiệm. (Sai: không rõ mẫu gì, của bệnh nào)
CLAIM: Bài viết Tiêm insulin ở người bệnh đái tháo đường cung cấp thông tin về tiêm insulin. (Sai: trích nhầm khối "Có thể bạn quan tâm:")

Claim TỐT (HÃY viết như sau):
CLAIM: Thuốc Acecyst có thể gây đau đầu.
CLAIM: Thuốc Acecyst có thể gây buồn ngủ.
CLAIM: Cần tham khảo ý kiến bác sĩ trước khi sử dụng thuốc Acecyst cho phụ nữ mang thai.
CLAIM: Thuốc Acecyst an toàn khi dùng cho phụ nữ cho con bú.
CLAIM: Mẫu cạo tổn thương ở miệng của bệnh nhân nghi ngờ nhiễm nấm Candida miệng (nấm miệng) được gửi đến phòng thí nghiệm để xét nghiệm nấm C. albicans.

Định dạng đầu ra:
- Mỗi mệnh đề viết trên một dòng riêng, bắt đầu chính xác bằng "CLAIM: ".
- Không đánh số, không gạch đầu dòng, không thêm lời mở đầu hay giải thích.

Thông tin bài viết:
- Tiêu đề bài viết: {heading}
- Chủ thể chính (BẮT BUỘC nêu rõ hoặc gắn liên hệ trong MỌI dòng CLAIM): {keyword}
- Tiêu đề mục: {section_title}

Đoạn văn:
{body}

Hãy trích xuất ĐẦY ĐỦ tất cả các ý từ đầu đến hết đoạn văn (không bỏ sót tiểu mục ở cuối), tách rời từng ý trong danh sách dấu phẩy nhưng giữ trọn ngữ cảnh, và đảm bảo MỌI dòng "CLAIM: " đều nêu rõ hoặc gắn liên hệ tự nhiên với "{keyword}":
```

### 1.3. Ví dụ từ đoạn thật trong kho cho Prompt 1 — Bản T (2 ví dụ tốt + 1 ví dụ xấu)

> Tất cả các đoạn dưới đây được trích nguyên văn từ `data/chunks.jsonl`, thuộc các bài viết nằm ngoài `test_400.jsonl` và `val_100.jsonl`.

#### Ví dụ tốt 1 (`drug` — `drug_3_s06_c00`)

- **Metadata:** `chunk_id = drug_3_s06_c00` | `topic = drug` | `heading = Acecyst® là thuốc gì? Công dụng, cách dùng và lưu ý` | `keyword = Acecyst` | `section_title = Đối tượng đặc biệt khi sử dụng` | Độ dài `{body}`: 475 ký tự (`keyword` xuất hiện **0 lần** trong thân đoạn)
- **Đầu vào `{body}`:**
  > Phụ nữ mang thai và cho con bú
  > - Đánh giá tình trạng của thai phụ trước khi quyết định dùng thuốc.
  > - Cân nhắc giữa lợi ích và nguy cơ trước khi dùng ở phụ nữ mang thai. Cần tham khảo ý kiến của bác sĩ trước khi sử dụng thuốc cho đối tượng này.
  > - Thuốc an toàn khi dùng cho phụ nữ cho con bú.
  > Đối tượng lái xe và vận hành máy móc
  > Vì thuốc có gây tác động lên hệ thần kinh bao gồm đau đầu, buồn ngủ,… Do đó, cần thận trọng khi dùng ở những đối tượng lái xe và vận hành máy móc.
- **Đầu ra đạt chuẩn:**
  ```text
  CLAIM: Cần đánh giá tình trạng của phụ nữ mang thai trước khi quyết định dùng thuốc Acecyst.
  CLAIM: Cần cân nhắc giữa lợi ích và nguy cơ trước khi dùng thuốc Acecyst cho phụ nữ mang thai.
  CLAIM: Cần tham khảo ý kiến của bác sĩ trước khi sử dụng thuốc Acecyst cho phụ nữ mang thai.
  CLAIM: Thuốc Acecyst an toàn khi dùng cho phụ nữ cho con bú.
  CLAIM: Thuốc Acecyst có thể gây tác động lên hệ thần kinh là đau đầu.
  CLAIM: Thuốc Acecyst có thể gây tác động lên hệ thần kinh là buồn ngủ.
  CLAIM: Cần thận trọng khi dùng thuốc Acecyst cho người lái xe và vận hành máy móc vì thuốc có tác động lên hệ thần kinh.
  ```
- **Điểm đạt:** Dù thân đoạn không hề nhắc chữ *"Acecyst"*, mọi mệnh đề đều được neo tên `thuốc Acecyst`, giải tham chiếu cụm `"đối tượng này"` → `"phụ nữ mang thai"`, và tách nguyên tử 2 tác dụng trên hệ thần kinh (`đau đầu`, `buồn ngủ`).

#### Ví dụ tốt 2 (`disease` — `disease_261_s06_c00`)

- **Metadata:** `chunk_id = disease_261_s06_c00` | `topic = disease` | `heading = Dấu hiệu nhiễm nấm Candida miệng và phương pháp điều trị` | `keyword = Nấm miệng` | `section_title = Chẩn đoán nhiễm nấm Candida ở miệng bằng cách nào?` | Độ dài `{body}`: 525 ký tự
- **Đầu vào `{body}`:**
  > Chẩn đoán bệnh tưa miệng chủ yếu là nhờ vào thăm khám những sang thương ở miệng của bạn để tìm các tổn thương đặc trưng mà nấm Candida gây ra. Trong một số trường hợp, bác sĩ có thể lấy sinh thiết vùng bị ảnh hưởng để xác định chẩn đoán.2
  > Để tiến hành sinh thiết, sẽ cần cạo một phần nhỏ tổn thương ở miệng của bệnh nhân. Sau đó, mẫu sẽ được gửi đến phòng thí nghiệm để xét nghiệm C. albicans. Nếu có biến chứng nấm Candida lan đến thực quản, có thể sử dụng phương pháp nuôi cấy phết họng hoặc nội soi để xác định chẩn đoán.2
- **Đầu ra đạt chuẩn:**
  ```text
  CLAIM: Chẩn đoán bệnh tưa miệng (nhiễm nấm Candida miệng) chủ yếu dựa vào thăm khám các sang thương ở miệng để tìm tổn thương đặc trưng do nấm Candida gây ra.
  CLAIM: Trong một số trường hợp nhiễm nấm Candida miệng, bác sĩ có thể lấy sinh thiết vùng bị ảnh hưởng để xác định chẩn đoán.
  CLAIM: Để tiến hành sinh thiết chẩn đoán nhiễm nấm Candida miệng, cần cạo một phần nhỏ tổn thương ở miệng của bệnh nhân.
  CLAIM: Mẫu cạo tổn thương ở miệng của bệnh nhân nghi ngờ nhiễm nấm Candida miệng được gửi đến phòng thí nghiệm để xét nghiệm nấm C. albicans.
  CLAIM: Khi nhiễm nấm Candida miệng có biến chứng lan đến thực quản, có thể sử dụng phương pháp nuôi cấy phết họng để xác định chẩn đoán.
  CLAIM: Khi nhiễm nấm Candida miệng có biến chứng lan đến thực quản, có thể sử dụng phương pháp nội soi để xác định chẩn đoán.
  ```
- **Điểm đạt:** Giải quyết triệt để lỗi `"mẫu sẽ được gửi đến phòng thí nghiệm"` (neo rõ bệnh và loại mẫu), bỏ số chú thích thừa `.2`, tách riêng hai phương pháp `nuôi cấy phết họng` và `nội soi`, giữ nguyên tên khoa học chuẩn `Candida` và `C. albicans`.

#### Ví dụ xấu 1 (`drug` — `drug_0_s02_c00`)

- **Metadata:** `chunk_id = drug_0_s02_c00` | `topic = drug` | `heading = Thuốc Acarbose: Công dụng, cách dùng và những điều cần lưu ý` | `keyword = Acarbose` | `section_title = Công dụng của thuốc Acarbose là gì?` | Độ dài `{body}`: 659 ký tự (`keyword` xuất hiện **0 lần** trong thân đoạn; có khối điều hướng `"Có thể bạn quan tâm:"`)
- **Đầu vào `{body}`:**
  > Thuốc hỗ trợ chế độ ăn và tập luyện để điều trị đái tháo đường tuýp 2 (không phụ thuộc insulin) ở người tăng glucose máu (đặc biệt sau khi ăn) không kiểm soát được chỉ bằng chế độ ăn và tập luyện.
  > Thuốc có thể phối hợp với các nhóm thuốc khác (insulin hoặc sulfonylurea hoặc biguanid) kết hợp với chế độ ăn và tập luyện để đạt được mục tiêu điều trị đái tháo đường tuýp 2.
  > Có thể bạn quan tâm: Đối với nhiều bệnh nhân đái tháo đường, tiêm insulin trở thành việc làm hằng ngày để kiểm soát đường huyết theo chỉ định của bác sĩ. Bài viết: Tiêm insulin ở người bệnh đái tháo đường: Những điều cần biết sẽ cung cấp đến bạn các thông tin cần thiết về tiêm insulin.
- **Đầu ra XẤU (minh họa 5 lỗi điển hình cần tránh):**
  ```text
  CLAIM: Thuốc hỗ trợ chế độ ăn và tập luyện để điều trị đái tháo đường tuýp 2.
  CLAIM: Thuốc Acarbose có thể phối hợp với insulin, sulfonylurea hoặc biguanid kết hợp với chế độ ăn và tập luyện để điều trị đái tháo đường tuýp 2.
  CLAIM: Bài viết Tiêm insulin ở người bệnh đái tháo đường: Những điều cần biết sẽ cung cấp các thông tin cần thiết về tiêm insulin.
  CLAIM: Acarbose helps control postprandial blood glucose levels in patients with type 2 diabetes.
  CLAIM: Thuốc Acarbose gây hạ đường huyết nặng nếu uống lúc đói.
  ```
- **Phân tích lỗi:**
  1. Dòng 1: **Thiếu thực thể chính** (`"Thuốc"` thay vì `"Thuốc Acarbose"`) và **làm rơi điều kiện quan trọng** (*người tăng glucose máu đặc biệt sau khi ăn không kiểm soát được chỉ bằng chế độ ăn và tập luyện*).
  2. Dòng 2: **Chưa nguyên tử** — gộp 3 nhóm thuốc phối hợp (`insulin`, `sulfonylurea`, `biguanid`) vào chung một mệnh đề, khiến bước tách triple ở Prompt 6 bị sót liên kết.
  3. Dòng 3: **Trích nhầm nội dung điều hướng bài khác** (`"Có thể bạn quan tâm: ... Bài viết: ..."`) không thuộc công dụng của Acarbose.
  4. Dòng 4: **Lẫn tiếng Anh** dù yêu cầu 100% tiếng Việt.
  5. Dòng 5: **Bịa / suy diễn ngoài đoạn văn** (đoạn gốc không hề nhắc đến tác dụng phụ hạ đường huyết khi uống lúc đói).
- **Bản sửa đạt chuẩn cho đoạn `drug_0_s02_c00`:**
  ```text
  CLAIM: Thuốc Acarbose hỗ trợ chế độ ăn và tập luyện để điều trị đái tháo đường tuýp 2 (không phụ thuộc insulin) ở người tăng glucose máu, đặc biệt sau khi ăn, không kiểm soát được chỉ bằng chế độ ăn và tập luyện.
  CLAIM: Thuốc Acarbose có thể phối hợp với insulin kết hợp với chế độ ăn và tập luyện để đạt được mục tiêu điều trị đái tháo đường tuýp 2.
  CLAIM: Thuốc Acarbose có thể phối hợp với nhóm thuốc sulfonylurea kết hợp với chế độ ăn và tập luyện để đạt được mục tiêu điều trị đái tháo đường tuýp 2.
  CLAIM: Thuốc Acarbose có thể phối hợp với nhóm thuốc biguanid kết hợp với chế độ ăn và tập luyện để đạt được mục tiêu điều trị đái tháo đường tuýp 2.
  ```

---

## 2. Prompt 1 — Bản không-T (Ablation, dịch sát bài báo gốc, không có tiêu đề)

### 2.1. Mục đích và lưu ý thiết kế cho ablation T

- Dùng làm cấu hình đối chứng **không-T** ở mốc quyết định 17/12 (`docs/experiment_plan.md`, đề xuất **T**): so sánh với **Prompt 1 — bản T** bằng (1) chấm tay chất lượng claim trên khoảng 20 đoạn (tỉ lệ claim thiếu thực thể chính, tỉ lệ claim sai) và (2) điểm trả lời của Full trên `val_100`.
- **Dịch sát Prompt 1 gốc trong Phụ lục A** (`docs/2026.acl-long.743.md`, dòng 378–412) sang tiếng Việt, giữ nguyên cấu trúc 3 yêu cầu, các mục ngữ cảnh nghiên cứu và bộ ví dụ biến đổi XẤU/TỐT của bài báo; **không truyền `{heading}`, `{keyword}`, `{section_title}`** và không có quy tắc neo tiêu đề hay lọc khối điều hướng `youmed.vn`.
- **Lưu ý khi gọi trong `src/prompts.py`:** biến `{text}` truyền vào bản này phải là **phần thân `{body}` đã gỡ dòng `heading` và `section_title` ghép sẵn ở đầu `chunk["text"]`** để tránh rò rỉ tiêu đề vào cấu hình đối chứng. *(Ghi chú phương pháp luận cho báo cáo: vì bản T đồng thời bổ sung neo tiêu đề và chuyển thể sang văn bản sức khỏe phổ thông tiếng Việt, chênh lệch giữa bản T và bản không-T phản ánh tổng hợp của cải tiến prompt tiếng Việt có neo tiêu đề so với prompt bài báo dịch thẳng.)*

### 2.2. Mẫu Prompt 1 — Bản không-T

- **Biến đầu vào:** `{text}` (phần thân đoạn `{body}`, không kèm tiêu đề bài hay từ khóa)
- **Định dạng đầu ra:** mỗi dòng bắt đầu bằng `CLAIM: `.

```text
Hãy trích xuất TOÀN BỘ các mệnh đề (claim) từ văn bản y khoa này thành các câu khẳng định độc lập bằng tiếng Việt. Với mỗi mệnh đề:
1. Làm cho mệnh đề mang tính nguyên tử - tách rời mọi phát hiện/chỉ số được gộp chung thành các mệnh đề riêng lẻ, ngay cả khi chúng được trình bày cùng nhau trong văn bản (ví dụ: nếu văn bản nêu "các chỉ số A, B và C đều cải thiện", hãy tạo ba mệnh đề riêng biệt).
2. Làm cho mệnh đề đứng độc lập bằng cách đưa TOÀN BỘ ngữ cảnh cần thiết vào bên trong mỗi mệnh đề:
- Loại nghiên cứu và khoảng thời gian
- Đặc điểm quần thể và cỡ mẫu
- Bối cảnh nghiên cứu
- Các điều kiện liên quan
- Ý nghĩa thống kê nếu được nêu
3. Cấu trúc mỗi mệnh đề thành một câu hoàn chỉnh sao cho:
- Tránh các cụm từ như "nghiên cứu phát hiện" hoặc "kết quả cho thấy"
- Bao gồm đầy đủ thuật ngữ chuyên môn kèm từ viết tắt
- Có thể hiểu được mà không cần bất kỳ ngữ cảnh nào khác
- Chứa đầy đủ mọi thông tin điều kiện đi kèm

Ví dụ chuyển đổi:
Các mệnh đề XẤU (thiếu ngữ cảnh, nguồn mơ hồ hoặc chưa đầy đủ):
CLAIM: Huyết áp và nhịp tim đã cải thiện.
CLAIM: Nghiên cứu phát hiện sự cải thiện các dấu hiệu sinh tồn.
CLAIM: 30% bệnh nhân cho thấy kết quả tích cực.
CLAIM: Thử nghiệm ngẫu nhiên này chứng minh hiệu quả điều trị.
CLAIM: Trong nghiên cứu này, chỉ số BMI giảm đáng kể.
CLAIM: Phân tích hiện tại cho thấy kết quả được cải thiện.

Các mệnh đề TỐT:
CLAIM: Thử nghiệm đối chứng ngẫu nhiên giai đoạn 2010-2015 tại Mayo Clinic trên 100 bệnh nhân tăng huyết áp từ 45-65 tuổi chứng minh huyết áp tâm thu giảm 15 mmHg (95% CI: 10-20 mmHg, p<0.001) sau 6 tuần điều trị.
CLAIM: Thử nghiệm đối chứng ngẫu nhiên giai đoạn 2010-2015 tại Mayo Clinic trên 100 bệnh nhân tăng huyết áp từ 45-65 tuổi cho thấy nhịp tim lúc nghỉ giảm 8 nhịp/phút (95% CI: 5-11 nhịp/phút, p<0.001) sau 6 tuần điều trị.
CLAIM: Nghiên cứu đoàn hệ tiến cứu giai đoạn 2018-2020 tại Cleveland Clinic trên 250 bệnh nhân đái tháo đường từ 30-50 tuổi chứng minh nồng độ hemoglobin A1C giảm 1,2% (95% CI: 0,8-1,6%, p<0.01) ở nhóm can thiệp áp dụng thay đổi lối sống tích cực.
CLAIM: Thử nghiệm mù đôi có đối chứng giả dược giai đoạn 2015-2017 tại Bệnh viện Johns Hopkins trên 180 bệnh nhân viêm khớp từ 50-75 tuổi cho thấy thời gian cứng khớp buổi sáng giảm 45 phút (95% CI: 30-60 phút, p<0.005) ở bệnh nhân sử dụng phác đồ thử nghiệm.
CLAIM: Phân tích hồi cứu giai đoạn 2012-2014 tại Trung tâm Y tế Stanford trên 300 bệnh nhân phòng khám béo phì từ 18-40 tuổi chứng minh chỉ số khối cơ thể giảm 2,5 kg/m² (95% CI: 1,8-3,2 kg/m², p<0.001) sau 12 tháng quản lý cân nặng có cấu trúc.

Định dạng mỗi mệnh đề bắt đầu bằng 'CLAIM:' trên một dòng mới. Đưa vào mọi phát hiện được đề cập trong văn bản, dù nhỏ.

Văn bản: {text}
```

### 2.3. Ví dụ từ đoạn thật trong kho cho Prompt 1 — Bản không-T (2 ví dụ tốt + 1 ví dụ xấu)

> Các đoạn dưới đây thuộc 3 bài viết riêng biệt ngoài `test_400.jsonl`, `val_100.jsonl` và khác hoàn toàn các đoạn đã dùng ở Mục 1.3.

#### Ví dụ tốt 1 (`drug` — `drug_4_s01_c00`, thân đoạn có sẵn tên thuốc)

- **Metadata (chỉ để tra cứu, KHÔNG truyền vào bản không-T):** `chunk_id = drug_4_s01_c00` | `topic = drug` | `heading = Acehasan là thuốc gì? Công dụng, cách dùng và lưu ý` | Độ dài `{text}`: 453 ký tự
- **Đầu vào `{text}`:**
  > Thuốc Acehasan được sản xuất bởi Công ty TNHH Ha San (Dermapharm). Thuốc chứa hoạt chất Acetylcystein (N-Acetylcystein) là dẫn chất N-acetyl của L-cystein, một acid amin tự nhiên. Thuốc có tác dụng long đờm, làm thông đường hô hấp trong các bệnh lý viêm phế quản cấp và mạn, viêm khí quản và viêm phổi. Ngoài ra, thuốc còn dùng làm thuốc giải độc trong quá liều paracetamol.
  > Thuốc được bào chế dạng thuốc cốm, gói 100 mg hoặc 200 mg. Một hộp gồm 30 gói.
- **Đầu ra đạt chuẩn:**
  ```text
  CLAIM: Thuốc Acehasan được sản xuất bởi Công ty TNHH Ha San (Dermapharm).
  CLAIM: Thuốc Acehasan chứa hoạt chất Acetylcystein (N-Acetylcystein), là dẫn chất N-acetyl của acid amin tự nhiên L-cystein.
  CLAIM: Thuốc Acehasan có tác dụng long đờm, làm thông đường hô hấp trong bệnh lý viêm phế quản cấp.
  CLAIM: Thuốc Acehasan có tác dụng long đờm, làm thông đường hô hấp trong bệnh lý viêm phế quản mạn.
  CLAIM: Thuốc Acehasan có tác dụng long đờm, làm thông đường hô hấp trong bệnh lý viêm khí quản.
  CLAIM: Thuốc Acehasan có tác dụng long đờm, làm thông đường hô hấp trong bệnh lý viêm phổi.
  CLAIM: Thuốc Acehasan được dùng làm thuốc giải độc trong trường hợp quá liều paracetamol.
  CLAIM: Thuốc Acehasan được bào chế dưới dạng thuốc cốm đóng gói hàm lượng 100 mg hoặc 200 mg.
  CLAIM: Một hộp thuốc Acehasan gồm 30 gói.
  ```
- **Nhận xét:** Khi câu mở đầu thân đoạn đã nêu rõ `Thuốc Acehasan`, bản không-T vẫn có thể giải tham chiếu nội đoạn (`"Thuốc"` → `"Thuốc Acehasan"`) để cho kết quả tốt.

#### Ví dụ tốt 2 (`disease` — `disease_203_s06_c00`, thân đoạn có sẵn tên bệnh và số liệu)

- **Metadata (chỉ để tra cứu, KHÔNG truyền vào bản không-T):** `chunk_id = disease_203_s06_c00` | `topic = disease` | `heading = Lichen xơ hóa: nguyên nhân, chẩn đoán và điều trị.` | Độ dài `{text}`: 748 ký tự
- **Đầu vào `{text}`:**
  > Lichen xơ hoá có thể xuất hiện ở mọi lứa tuổi, mặc dù thường được chẩn đoán ở phụ nữ trên 50 tuổi. Trẻ em trước tuổi dậy thì cũng có thể bị mắc phải. Lichen xơ hoá phổ biến ở phụ nữ gấp mười lần so với nam giới.
  > Bệnh này có thể xảy ra sau hoặc cùng tồn tại với một tình trạng bất thường trên da khác, thường gặp nhất là bệnh vẩy nến.
  > Những người mắc bệnh lichen xơ hoá thường có tiền sử cá nhân hoặc gia đình mắc một bệnh tự miễn khác như bệnh lí tuyến giáp (khoảng 20% bệnh nhân), bệnh thiếu máu ác tính hoặc rụng tóc từng mảng.
  > Bác sĩ sẽ chẩn đoán thông qua thăm khám cũng như sinh thiết một mẫu mô từ tổn thương trên da của bạn sau đó gửi đến phòng thí nghiệm để xem dưới kính hiển vi. Kết quả giải phẫu bệnh sẽ xác định hoặc loại trừ chẩn đoán.
- **Đầu ra đạt chuẩn:**
  ```text
  CLAIM: Bệnh lichen xơ hóa có thể xuất hiện ở mọi lứa tuổi, nhưng thường được chẩn đoán ở phụ nữ trên 50 tuổi.
  CLAIM: Trẻ em trước tuổi dậy thì cũng có thể mắc bệnh lichen xơ hóa.
  CLAIM: Bệnh lichen xơ hóa phổ biến ở phụ nữ gấp mười lần so với nam giới.
  CLAIM: Bệnh lichen xơ hóa có thể xảy ra sau hoặc cùng tồn tại với một tình trạng bất thường trên da khác, thường gặp nhất là bệnh vẩy nến.
  CLAIM: Người mắc bệnh lichen xơ hóa thường có tiền sử cá nhân hoặc gia đình mắc bệnh tự miễn khác như bệnh lý tuyến giáp (gặp ở khoảng 20% bệnh nhân).
  CLAIM: Người mắc bệnh lichen xơ hóa thường có tiền sử cá nhân hoặc gia đình mắc bệnh tự miễn khác như bệnh thiếu máu ác tính.
  CLAIM: Người mắc bệnh lichen xơ hóa thường có tiền sử cá nhân hoặc gia đình mắc bệnh tự miễn khác như rụng tóc từng mảng.
  CLAIM: Bác sĩ chẩn đoán bệnh lichen xơ hóa thông qua thăm khám lâm sàng và sinh thiết một mẫu mô từ tổn thương trên da để gửi đến phòng thí nghiệm xem dưới kính hiển vi.
  CLAIM: Kết quả giải phẫu bệnh từ mẫu mô sinh thiết da giúp xác định hoặc loại trừ chẩn đoán bệnh lichen xơ hóa.
  ```
- **Nhận xét:** Giữ nguyên các con số định lượng (`trên 50 tuổi`, `gấp mười lần`, `khoảng 20% bệnh nhân`), tách nguyên tử các bệnh tự miễn đi kèm và tự giải tham chiếu `"Bệnh này"` → `"Bệnh lichen xơ hóa"` nhờ tên bệnh xuất hiện trong thân đoạn.

#### Ví dụ xấu 1 (`medicine` — `medicine_15_s04_c00`, minh họa hạn chế cố hữu của bản không-T)

- **Metadata (chỉ để tra cứu, KHÔNG truyền vào bản không-T):** `chunk_id = medicine_15_s04_c00` | `topic = medicine` | `heading = Bá tử nhân: Vị thuốc an thần và nhuận tràng` | `keyword = Bá tử nhân` | Độ dài `{text}`: 454 ký tự (`keyword` xuất hiện **0 lần** trong thân đoạn)
- **Đầu vào `{text}`:**
  > Đây là vị thuốc ngọt, tính bình, quy vào 2 kinh Tâm, Tỳ. Chính vì đặc tính có nhiều chất nhờn béo, nên nó có thể tu bổ, dưỡng được tâm, bổ tâm huyết từ đó mà có công dụng chữa mất ngủ, hồi hộp kinh sợ do nguyên nhân tim bị thiếu máu.
  > Ở những trường hợp người cao tuổi, người bị bệnh lâu ngày dẫn đến đại tràng bị khô chất dịch mà không đi tiêu được, nó cũng được dùng chữa táo bón trong những tình huống ấy. Đó là do tính chất nhu nhuận của vị thuốc này.
- **Đầu ra XẤU thường gặp ở bản không-T:**
  ```text
  CLAIM: Đây là vị thuốc có vị ngọt, tính bình, quy vào 2 kinh Tâm và Tỳ.
  CLAIM: Nó có thể tu bổ tâm, bổ tâm huyết để chữa mất ngủ, hồi hộp kinh sợ do tim bị thiếu máu và chữa táo bón ở người cao tuổi hoặc người bị bệnh lâu ngày.
  CLAIM: This herbal medicine has laxative effects due to its moisturizing nature.
  ```
- **Phân tích lỗi & đối chiếu với bản T:**
  1. **Lỗi cấu trúc của bản không-T (không thể khắc phục nếu không truyền tiêu đề):** vì thân đoạn chỉ dùng `"Đây là vị thuốc"`, `"nó"`, `"vị thuốc này"`, mô hình không có cách nào biết chủ thể là **Bá tử nhân**. Khi tách triple ở Prompt 6, các claim này tạo ra nút chung chung như `"vị thuốc này"` / `"nó"`, dễ nối nhầm nhiều bài dược liệu khác nhau.
  2. **Lỗi gộp ý & lẫn tiếng Anh:** dòng 2 gộp nhiều công dụng và hai nhóm đối tượng vào một câu; dòng 3 tự chuyển sang tiếng Anh.
  3. **Đối chiếu khi chuyển sang Bản T** (có `heading` + `keyword = Bá tử nhân`): các mệnh đề được neo rõ chủ thể (*"Vị thuốc Bá tử nhân có vị ngọt, tính bình."*, *"Vị thuốc Bá tử nhân quy vào kinh Tâm và kinh Tỳ."*, *"Vị thuốc Bá tử nhân có công dụng chữa mất ngủ do tim bị thiếu máu."*, *"Vị thuốc Bá tử nhân được dùng chữa táo bón ở người cao tuổi bị khô chất dịch đại tràng."*, …).

---

## 3. Bộ 5 đoạn test sẵn sàng chạy thử với `Qwen2.5-7B-Instruct`

### 3.1. Tổng quan 5 đoạn test (phủ đủ 4 chủ đề + 1 đoạn dài ~1.100 ký tự)

Toàn bộ 5 đoạn test thuộc 5 bài viết hoàn toàn khác nhau, **nằm ngoài cả `test_400.jsonl` và `val_100.jsonl`**, không trùng với 6 đoạn ví dụ ở trên. Cả 5 đoạn đều có `keyword` xuất hiện **0 lần** trong thân đoạn để kiểm tra trực tiếp khả năng neo thực thể của **bản T** so với **bản không-T**.

| # | `chunk_id` | Chủ đề | Tiêu đề bài (`heading`) | Từ khóa (`keyword`) | Độ dài `{body}` | Mục tiêu kiểm thử chính |
|---|---|---|---|---|---|---|
| **T1** | `drug_2_s10_c00` | `drug` | Aceclofenac STADA 100mg là thuốc gì? giá, công dụng, cách dùng hiệu quả | `Aceclofenac` | 655 ký tự | Tách nguyên tử danh sách triệu chứng quá liều + giữ mốc thời gian (`trong vòng 1 giờ`) + neo tên thuốc |
| **T2** | `disease_181_s05_c00` | `disease` | Hội chứng thiểu sản tim trái: Nguyên nhân, triệu chứng và điều trị | `Hội chứng thiểu sản tim trái` | 605 ký tự | Giải tham chiếu `"tình trạng này"` + tách nguyên tử 7 nhóm biến chứng phức hợp |
| **T3** | `body-part_129_s02_c03` | `body-part` | Tuyến thượng thận: Cấu tạo và chức năng | `Tuyến thượng thận` | 724 ký tự | Đoạn giữa mục (`_c03`), chuỗi đại từ (`"nó"`, `"các tế bào tuyến"`, `"Các Hormon này"`, `"chúng"`), chi tiết giải phẫu (`T5 đến T11`, `mười lần`), tách 6 tác dụng sinh lý |
| **T4** | `medicine_479_s02_c01` | `medicine` | Nhục thung dung: không chỉ là dược liệu cho sinh lý phái mạnh | `Nhục thung dung` | 565 ký tự | Đoạn giữa mục (`_c01`), đại từ `"dược liệu này"` / `"Cây"`, thuật ngữ Y học cổ truyền (kiểm tra lẫn tiếng Trung/Anh ở Qwen2.5), tách chỉ định theo giới tính |
| **T5** | `drug_100_s04_c00` | `drug` *(đoạn dài)* | Thuốc Amilavil: Thuốc cho người trầm cảm cần biết | `Amilavil` | **1.092 ký tự** | Stress-test ~1.100 ký tự, mật độ liều lượng/cảnh báo rất dày (~15–20 ý), **0 lần** nhắc tên thuốc (`"thuốc chống trầm cảm này"`): kiểm tra rõ giá trị T vs không-T và ngưỡng `max_tokens=768` |

### 3.2. Hướng dẫn chạy thử

- **System prompt bắt buộc (cả 2 cách):** `Bạn là trợ lý y khoa, trả lời bằng tiếng Việt.`
- **Cách A (nhanh — Qwen Chat / HuggingChat, đúng gợi ý `phan_cong.md`):** Chọn model `Qwen2.5-7B-Instruct`, tạo phiên chat mới cho mỗi đoạn (để không dính lịch sử giữa các đoạn), dán toàn bộ Prompt 1 — bản T đã điền sẵn 4 trường bên dưới (và chạy thêm 5 lần với Prompt 1 — bản không-T chỉ điền `{body}` để so trực tiếp T vs không-T).
- **Cách B (sát 100% môi trường thực nghiệm — Kaggle T4, ~2 phút):** Chạy `Qwen/Qwen2.5-7B-Instruct-AWQ` qua `vllm` (`temperature=0.0`, `max_tokens=768`) với batch 10 prompt (5 bản T + 5 bản không-T) cùng lúc để đo luôn số token ra thực tế cho đoạn dài `T5`.

### 3.3. Nguyên văn 5 đoạn test (dữ liệu đầu vào chuẩn)

#### Đoạn test 1 — `drug_2_s10_c00` (`drug`, 655 ký tự)

- **Tiêu đề bài viết (`{heading}`):** `Aceclofenac STADA 100mg là thuốc gì? giá, công dụng, cách dùng hiệu quả`
- **Chủ thể/Từ khóa chính (`{keyword}`):** `Aceclofenac`
- **Tiêu đề mục (`{section_title}`):** `Xử trí khi quá liều Aceclofenac STADA`
- **Đoạn văn (`{body}` / `{text}` cho bản không-T):**

```text
Triệu chứng
Triệu chứng khi quá liều bao gồm các tình trạng:
- Nhức đầu.
- Buồn nôn, nôn.
- Đau vùng thượng vị, kích ứng tiêu hóa, xuất huyết tiêu hóa, hiếm khi xảy ra tình trạng tiêu chảy.
- Bị mất phương hướng, kích động, hôn mê, buồn ngủ, choáng váng, ù tai.
- Hạ huyết áp.
- Suy hô hấp, ngất.
- Thỉnh thoảng co giật.
Trong trường hợp ngộ độc nặng, có thể xảy ra tình trạng suy thận cấp và tổn thương gan.
Điều trị
- Tập trung điều trị triệu chứng.
- Lưu ý, nên dùng than hoạt tính trong vòng 1 giờ sau khi uống quá liều.
- Đối với người lớn, nên lựa chọn biện pháp rửa dạ dày trong vòng 1 giờ sau khi uống quá liều có khả năng gây nguy hiểm tính mạng.
```

#### Đoạn test 2 — `disease_181_s05_c00` (`disease`, 605 ký tự)

- **Tiêu đề bài viết (`{heading}`):** `Hội chứng thiểu sản tim trái: Nguyên nhân, triệu chứng và điều trị`
- **Chủ thể/Từ khóa chính (`{keyword}`):** `Hội chứng thiểu sản tim trái`
- **Tiêu đề mục (`{section_title}`):** `Biến chứng`
- **Đoạn văn (`{body}` / `{text}` cho bản không-T):**

```text
Nếu không được phẫu thuật, tình trạng này có thể gây tử vong, thường là trong vài tuần đầu sau sinh.
Thông qua việc điều trị, nhiều bé đã sống, mặc dù hầu hết sẽ có biến chứng sau này. Một số biến chứng có thể kể đến, bao gồm:
- Dễ mệt mỏi khi chơi thể thao hoặc thực hiện các bài tập thể dục;
- Nhịp tim bất thường (rối loạn nhịp);
- Tích tụ dịch tại phổi, bụng, chân và bàn chân (phù);
- Hạn chế phát triển về thể chất;
- Hình thành cục máu đông có thể dẫn đến thuyên tắc phổi hoặc đột quỵ;
- Các vấn đề về phát triển liên quan đến não và hệ thống thần kinh;
- Cần phải phẫu thuật tim lại hoặc ghép tim.
```

#### Đoạn test 3 — `body-part_129_s02_c03` (`body-part`, 724 ký tự)

- **Tiêu đề bài viết (`{heading}`):** `Tuyến thượng thận: Cấu tạo và chức năng`
- **Chủ thể/Từ khóa chính (`{keyword}`):** `Tuyến thượng thận`
- **Tiêu đề mục (`{section_title}`):** `Cấu trúc giải phẫu của tuyến thượng thận`
- **Đoạn văn (`{body}` / `{text}` cho bản không-T):**

```text
Tủy thượng thận được điều khiển bởi hệ thống thần kinh giao cảm thông qua các sợi có nguồn gốc từ tủy sống ngực , từ đốt sống T5 đến T11. Vì vậy nó được coi là một hạch giao cảm chuyên biệt . Tuy nhiên, không giống như các hạch giao cảm khác, tủy thượng thận thiếu các khớp thần kinh riêng biệt và giải phóng dịch tiết trực tiếp vào máu. Khi bị kích thích, các tế bào tuyến tiết ra adrenalin và noradenalin. Các Hormon này có tác dụng giống với thần kinh giao cảm. Nhưng hiệu quả có tác dụng kéo dài hơn khoảng mười lần. Nguyên do vì chúng bị phân hủy chậm hơn chất dẫn truyền thần kinh. Tác dụng của hormon tủy thượng thận là làm tăng nhịp tim, tăng lực co tim, tăng nhịp thở, dãn phế quản, tăng huyết áp, tăng đường huyết.
```

#### Đoạn test 4 — `medicine_479_s02_c01` (`medicine`, 565 ký tự)

- **Tiêu đề bài viết (`{heading}`):** `Nhục thung dung: không chỉ là dược liệu cho sinh lý phái mạnh`
- **Chủ thể/Từ khóa chính (`{keyword}`):** `Nhục thung dung`
- **Tiêu đề mục (`{section_title}`):** `Tác dụng của Nhục thung dung`
- **Đoạn văn (`{body}` / `{text}` cho bản không-T):**

```text
Đồng thời, dược liệu này cũng kích hoạt chức năng thực bào của đại thực bào và tăng cường khả năng miễn dịch của cơ thể. Tác dụng dược lý theo Y học cổ truyền Cây có vị ngọt, chua tính hơi ôn ấm, không độc. Quy vào kinh Thận. Theo Y học cổ truyền, cây có tác dụng tư dưỡng phần âm trong cơ thể, bổ thận, ích tinh huyết, tráng dương hoạt trường (mạnh dương tăng nhu động ruột). Dùng trong những trường hợp liệt dương, thận dương yếu, lưng đau gối lạnh ở nam giới, vô sinh bạch đới khí hư ở phụ nữ, táo bón. Ngoài ra còn hỗ trợ cải thiện trí nhớ, suy nhược thần kinh.
```

#### Đoạn test 5 — `drug_100_s04_c00` (`drug` — đoạn dài stress-test, 1.092 ký tự)

- **Tiêu đề bài viết (`{heading}`):** `Thuốc Amilavil: Thuốc cho người trầm cảm cần biết`
- **Chủ thể/Từ khóa chính (`{keyword}`):** `Amilavil`
- **Tiêu đề mục (`{section_title}`):** `Hướng dẫn dùng thuốc Amilavil`
- **Đoạn văn (`{body}` / `{text}` cho bản không-T):**

```text
Có thể dùng thuốc chống trầm cảm này theo đường tiêm bắp nếu không thể bắt đầu bằng đường uống, nhưng phải chuyển sang đường uống khi có thể với cùng liều dùng. Theo dõi chặt chẽ, phát hiện sớm nếu tình trạng trầm cảm tăng lên, có ý đồ tự sát, hành vi thay đổi bất thường, nhất là lúc bắt đầu trị liệu hoặc khi thay đổi liều. Dùng thuốc theo chỉ định của bác sĩ, thường bắt đầu với liều thấp, tăng liều từ từ. Liều tham khảo Liều ban đầu cho ngoại trú: 75 mg/ngày, chia 3 lần. Nếu cần, có thể tăng tới 150 mg/ngày. Có thể uống một lần vào lúc ngủ. Nếu trong 1 tháng thấy không cải thiện, cần đi khám lại với bác sĩ chuyên khoa. Liều duy trì ngoại trú: 50 – 100 mg/ngày. Nếu thể trạng tốt, dưới 60 tuổi, có thể tăng đến 150 mg/ngày, uống một lần vào buổi tối. Khi tình trạng bệnh cải thiện, nên giảm liều. Tiếp tục duy trì trong 3 tháng hoặc lâu hơn. Muốn ngừng điều trị phải thực hiện dần từng bước và theo dõi chặt chẽ. Đối với điều trị tại bệnh viện: Liều ban đầu lên đến 100 mg/ngày, có thể 200-300 mg/ngày nếu cần thiết. Người cao tuổi dùng liều thấp hơn, 50 mg/ngày, chia thành liều nhỏ.
```

### 3.4. Kết quả chạy thử thực tế trên `Qwen/Qwen2.5-7B-Instruct-AWQ` (Kaggle GPU T4, 2 vòng)

- **Môi trường chạy thật (khớp 100% `src/llm.py` và `notebooks/01_llm_check.ipynb`):** Kaggle GPU T4 x2 (`CUDA_VISIBLE_DEVICES=0`), `vllm==0.34.0`, `nvidia-cutlass-dsl==4.8.0`, model `Qwen/Qwen2.5-7B-Instruct-AWQ` (`quantization="awq"`, `dtype="half"`, `max_model_len=4096`, `seed=42`), `SYSTEM_PROMPT = "Bạn là trợ lý y khoa, trả lời bằng tiếng Việt."`, `temperature=0.0`, `max_tokens=768`.
- **Tổng số lần chạy thử:** 15 lời gọi trong 2 vòng:
  - **Vòng 1 (10 prompt trong 1 batch — `gen_s = 21,03s`, `116,8 tok/s`):** chạy song song **Bản không-T** và **Bản T (v1)** trên `T1`–`T5`.
  - **Vòng 2 (5 prompt trong 1 batch — `gen_s = 19,55s`, `94,3 tok/s`):** chạy **Bản T (v2)** sau khi sửa 3 lỗi nặng phát hiện ở vòng 1 (bỏ `NO_CLAIMS`, ép neo `{keyword}` ở mọi dòng kể cả câu không có đại từ, yêu cầu tách hết đến tiểu mục cuối và tách liệt kê dấu phẩy).

#### Bảng đối chiếu 5 tiêu chí lỗi trên `T1`–`T5`

| Đoạn test | Bản prompt | Token vào / ra | Số claim | (1) Thiếu thực thể chính / còn đại từ | (2) Chưa nguyên tử (gộp ý) | (3) Bịa / lệch nghĩa hoặc sót ý chính | (4) Lẫn EN / ZH | (5) Sai format `CLAIM:` / cắt cụt | Ghi chú lỗi cụ thể |
|---|---|---|---|---|---|---|---|---|---|
| **T1** (`drug_2_s10_c00`) | Không-T | 1.147 / 201 | 9 | **9/9** | 4 | Sót 3 ý mục *Điều trị* | 0 | 0 | 0% nêu `Aceclofenac`; dừng sau *tổn thương gan*, bỏ toàn bộ mục *Điều trị* |
| **T1** (`drug_2_s10_c00`) | T (v1) | 1.289 / 203 | 9 | **9/9** | 4 | Sót 3 ý mục *Điều trị* | 0 | 0 | Do thân đoạn không có đại từ *"thuốc này"*, model vẫn quên chèn `Aceclofenac` và sót mục *Điều trị* |
| **T1** (`drug_2_s10_c00`) | **T (v2)** | 1.362 / 385 | **20** | **0/20** | 2 *(nhẹ)* | **0** *(đủ cả 3 ý Điều trị)* | 0 | 0 | **20/20** nêu `Aceclofenac`; tách đủ 17 triệu chứng + 3 bước *Điều trị* (giữ đúng mốc *1 giờ*); chỉ còn 2 cặp gộp nhẹ (*buồn nôn, nôn*; *xuất huyết tiêu hóa..., hiếm khi tiêu chảy*) |
| **T2** (`disease_181_s05_c00`) | Không-T | 1.122 / 235 | 10 | **10/10** | 3 | 0 | 0 | 0 | Toàn bộ dùng *"tình trạng này"*, *"các bé sau điều trị"* |
| **T2** (`disease_181_s05_c00`) | T (v1) | 1.248 / 254 | 9 | **0/9** | 3 | 0 | 0 | 0 | 9/9 neo `hội chứng thiểu sản tim trái`, văn phong tự nhiên |
| **T2** (`disease_181_s05_c00`) | **T (v2)** | 1.324 / 446 | **20** | **0/20** | **0** | 1 *(nhẹ)* | 0 | 0 | 20/20 neo rõ tên bệnh, tách nguyên tử sâu; có 1 dòng gọi *"Ghép tim là một biến chứng..."* (lệch nhẹ so với *"cần phải phẫu thuật tim lại hoặc ghép tim"*) |
| **T3** (`body-part_129_s02_c03`) | Không-T | 1.147 / 293 | 13 | 0/13 *(giữ `Tủy thượng thận`)* | 1 | 0 | 0 | 0 | Đoạn gốc đã nêu `Tủy thượng thận` nên không-T tách tốt, giữ nguyên `đốt sống T5 đến T11` |
| **T3** (`body-part_129_s02_c03`) | T (v1) | 1.272 / 5 | **0** | — | — | **Mất toàn bộ đoạn** | 0 | **1 (`NO_CLAIMS`)** | **Lỗi nặng:** model lạm dụng lối thoát `NO_CLAIMS` cho đoạn giải phẫu/sinh lý |
| **T3** (`body-part_129_s02_c03`) | **T (v2)** | 1.345 / 267 | **14** | **0/14** *(6 `tuyến thượng thận`, 6 `tủy thượng thận`, 2 `adrenalin/noradenalin`)* | **0** | **5 câu đổi nhầm tên + rơi `T5–T11`** | 0 | 0 | Khắc phục hoàn toàn `NO_CLAIMS`, tách sạch 6 tác dụng sinh lý; nhưng do ép cứng `{keyword}`, 5 câu đầu đổi *"Tủy thượng thận"* → *"Tuyến thượng thận"* (chưa chính xác về giải phẫu) và rơi chi tiết `T5 đến T11` |
| **T4** (`medicine_479_s02_c01`) | Không-T | 1.112 / 238 | 15 | **15/15** | 1 | Sót *táo bón* (gộp/mất) | 0 | 0 | Toàn bộ dùng *"Dược liệu này"*, *"Cây"*, *"Dùng cây"* |
| **T4** (`medicine_479_s02_c01`) | T (v1) | 1.246 / 271 | 16 | **0/16** | 0 | Sót *táo bón* (1 ý) | 0 | 0 | 16/16 neo `Nhục thung dung`, không lẫn tiếng Trung/Anh |
| **T4** (`medicine_479_s02_c01`) | **T (v2)** | 1.320 / 270 | **17** | **0/17** | 0 | **0** *(đủ cả `táo bón`)* | 0 | 0 | **Xuất sắc:** 17/17 neo `Nhục thung dung`, giữ trọn *"vô sinh bạch đới khí hư ở phụ nữ"* và *"táo bón"*, 0% lẫn tiếng Trung/Anh |
| **T5** (`drug_100_s04_c00`, 1.092 ký tự) | Không-T | 1.284 / 392 | 20 | **20/20** | 0 | 0 | 0 | 0 | 0/20 nêu `Amilavil` (*"Thuốc chống trầm cảm này"*, *"Liều ban đầu..."*) |
| **T5** (`drug_100_s04_c00`, 1.092 ký tự) | T (v1) | 1.413 / 365 | 16 | **15/16** | 1 | 0 | 0 | 0 | Chỉ câu 1 nêu `Amilavil`; từ câu 2 đến câu 16 quên lặp tên thuốc |
| **T5** (`drug_100_s04_c00`, 1.092 ký tự) | **T (v2)** | 1.486 / **475** | **23** | **0/23** | 0 | **2 câu cảnh báo cắt cụt + ghép máy móc `"của Amilavil"`** | 0 | **0** *(dư 293 tok)* | **23/23** nêu `Amilavil`, không chạm 768 token; nhưng tách vụn câu cảnh báo thành *"Có ý đồ tự sát khi dùng Amilavil"* (mất *"cần theo dõi chặt chẽ"*) và nối máy móc *"bác sĩ chuyên khoa của Amilavil"*, *"Chia thành liều nhỏ của Amilavil"* |

#### Tổng hợp phát hiện & tinh chỉnh từ V1 → V2 → V2.1 (bản chốt ở Mục 1.2)

1. **Hiệu quả rõ rệt của Đề xuất T (neo tiêu đề):** Trên 4 đoạn không lặp tên chủ thể trong thân đoạn (`T1`, `T2`, `T4`, `T5`), tỉ lệ claim nêu rõ thực thể chính tăng từ **0/54 (0%) ở bản không-T** → **26/50 (52,0%) ở T-v1** → **80/80 (100%) ở T-v2** (và tổng cộng **94/94 claim không còn đại từ treo** trên cả 5 đoạn).
2. **Bài học thực nghiệm quan trọng cho `Qwen2.5-7B-Instruct-AWQ`:**
   - **Tuyệt đối không đặt lối thoát `NO_CLAIMS` trong Prompt 1:** model 7B sẽ chọn `NO_CLAIMS` cho các đoạn giải phẫu/sinh lý thuần túy (`T3`). Bỏ `NO_CLAIMS` giúp `T3` khôi phục ngay 14 claim.
   - **Phải nhắc lại `{keyword}` và yêu cầu đọc hết đến tiểu mục cuối ngay dòng cuối prompt:** giúp `T1` từ 0/9 → 20/20 (lấy lại đủ cả mục *Điều trị* bị sót ở cả không-T lẫn T-v1) và `T5` từ 1/16 → 23/23.
   - **Ngôn ngữ & ngân sách token rất an toàn:** **0/15** lần chạy bị lẫn tiếng Anh hay tiếng Trung (kể cả đoạn Y học cổ truyền `Nhục thung dung`); **0/15** lần chạy chạm trần `max_tokens=768` (đoạn dài nhất `T5` 1.092 ký tự chỉ dùng tối đa **475 token ra**, còn dư 293 token).
3. **3 điểm tinh chỉnh nhẹ đã đưa vào bản chốt V2.1 (Mục 1.2) để xử lý các tác dụng phụ lộ ra ở V2:**
   - Cấm thay tên **bộ phận con/hoạt chất** bằng tên chủ thể chung (hướng dẫn viết *"Tủy thượng thận (thuộc tuyến thượng thận)..."* thay vì đổi thành *"Tuyến thượng thận"*) và giữ chi tiết vị trí giải phẫu (`T5 đến T11`).
   - Cấm cắt cụt làm mất động từ cảnh báo (*"Cần theo dõi chặt chẽ khi dùng thuốc X nếu có ý đồ tự sát"* thay vì *"Có ý đồ tự sát khi dùng thuốc X"*) và cấm gắn máy móc *"của X"* vào cuối câu không hợp ngữ pháp tiếng Việt.
   - Cấm gán nhầm biện pháp điều trị (*"ghép tim"*) thành *"biến chứng"*.
   - *(Lưu ý cho mốc 17/12: nếu Tuấn cần kiểm chứng lại riêng 3 tinh chỉnh nhỏ của V2.1 trên 20 đoạn val trước khi chạy toàn bộ, prompt ở Mục 1.2 đã sẵn sàng dùng trực tiếp.)*

---

## 4. Prompt 2 — Tách claim bổ sung (*Claim Extraction Verification / Gleaning*)

### 4.1. Vai trò & thiết kế (đối chiếu Phụ lục A, dòng 414–439)

- **Vai trò:** Lượt rà soát thứ 2 (*gleaning*) sau Prompt 1. Nhận danh sách claim đã tách ở lượt 1 (`{claims}`) và đoạn văn gốc (`{body}`), chỉ trích xuất **những thông tin y khoa còn bị sót** — đặc biệt hữu ích khi lượt 1 dừng sớm trước tiểu mục cuối (như hiện tượng sót mục *Điều trị* ở `T1` vòng 1) hoặc bỏ qua một mục liệt kê nhỏ (như *táo bón* ở `T4` vòng 1).
- **Đồng bộ với Đề xuất T vs không-T:**
  - **Bản T (mặc định, mẫu bên dưới):** truyền thêm `{heading}`, `{keyword}`, `{section_title}` để mọi claim bổ sung cũng neo rõ thực thể chính, tránh làm rò rỉ đại từ mơ hồ ở lượt 2.
  - **Bản không-T (ablation):** giữ nguyên phần hướng dẫn cốt lõi nhưng **bỏ khối `Thông tin bài viết`** và **bỏ yêu cầu chèn `{keyword}`**, chỉ truyền `{claims}` và `{text}` (= `{body}`).
- **Tối ưu prefix caching:** đặt toàn bộ hướng dẫn tĩnh lên đầu; đưa `{heading}`, `{keyword}`, `{section_title}`, `{claims}`, `{body}` xuống cuối prompt.
- **Tham số sinh khuyến nghị:** `temperature = 0.0`, `max_tokens = 512`.

### 4.2. Mẫu Prompt 2 (bản T — mặc định)

- **Biến đầu vào:** `{heading}`, `{keyword}`, `{section_title}`, `{claims}`, `{body}`
- **Định dạng đầu ra:** mỗi claim mới một dòng bắt đầu bằng `CLAIM: `, **hoặc** duy nhất đúng một dòng `NO_ADDITIONAL_CLAIMS`.

```text
Bạn được cung cấp một đoạn văn sức khỏe tiếng Việt và danh sách các mệnh đề (claim) đã được trích xuất ở lượt 1. Nhiệm vụ của bạn là đối chiếu kỹ từ đầu đến cuối đoạn văn để tìm CHỈ NHỮNG thông tin y khoa còn BỊ SÓT mà chưa xuất hiện trong danh sách mệnh đề hiện có.

Quy tắc BẮT BUỘC:
1. KHÔNG lặp lại, KHÔNG diễn đạt lại bằng từ khác và KHÔNG chỉnh sửa bất kỳ mệnh đề nào đã có trong danh sách hiện có.
2. Chỉ trích xuất các thông tin y khoa thực sự bị bỏ sót (đặc biệt kiểm tra kỹ các tiểu mục ở nửa sau đoạn văn như Cách dùng, Liều dùng, Điều trị, Chống chỉ định, Tác dụng phụ, Lưu ý và các mục liệt kê nhỏ).
3. Mọi mệnh đề mới phải tuân thủ đúng chuẩn:
   - Nguyên tử (tách riêng từng ý liệt kê, nhưng không cắt cụt làm mất điều kiện hay ngữ cảnh cảnh báo).
   - Độc lập ngữ cảnh và nêu rõ hoặc gắn liên hệ tự nhiên với thực thể chính lấy từ mục "Chủ thể chính" bên dưới (không dùng đại từ mơ hồ như "thuốc này", "bệnh này", "nó", "chúng"; không thay tên bộ phận con bằng tên cơ quan mẹ làm sai nghĩa y khoa).
   - 100% tiếng Việt chuẩn (chỉ giữ tên thuốc, hoạt chất, tên khoa học, đơn vị có trong đoạn gốc), tuyệt đối không suy diễn hay thêm kiến thức ngoài đoạn văn.
   - Bỏ qua câu dẫn bài, tên tác giả, lời miễn trừ trách nhiệm chung chung ("chỉ mang tính tham khảo", "hãy hỏi ý kiến bác sĩ"), khối "Xem thêm:" / "Có thể bạn quan tâm:" / "Đọc thêm:", số chú thích thừa.
4. Nếu toàn bộ thông tin y khoa thực tế trong đoạn văn ĐÃ được bao phủ đầy đủ trong danh sách hiện có, CHỈ trả về duy nhất đúng một dòng: NO_ADDITIONAL_CLAIMS (không thêm lời giải thích, không trộn lẫn với CLAIM:).

Định dạng đầu ra:
- Nếu có thông tin bị sót: liệt kê CHỈ các mệnh đề MỚI, mỗi mệnh đề một dòng bắt đầu chính xác bằng "CLAIM: " (không đánh số, không gạch đầu dòng, không mở đầu/giải thích).
- Nếu không còn thông tin y khoa nào bị sót: trả về chính xác "NO_ADDITIONAL_CLAIMS".

Thông tin bài viết:
- Tiêu đề bài viết: {heading}
- Chủ thể chính: {keyword}
- Tiêu đề mục: {section_title}

Các mệnh đề đã có:
{claims}

Đoạn văn gốc:
{body}

Liệt kê CHỈ các mệnh đề MỚI còn bị sót bắt đầu bằng "CLAIM: " (hoặc trả về duy nhất "NO_ADDITIONAL_CLAIMS"):
```

### 4.3. Ví dụ từ đoạn thật trong kho cho Prompt 2 (2 ví dụ tốt + 1 ví dụ xấu)

#### Ví dụ tốt 1 — Có thông tin bị sót (`drug` — `drug_599_s04_c00`, Febuxostat)

- **Metadata:** `chunk_id = drug_599_s04_c00` | `heading = Thuốc điều trị bệnh gout Febuxostat: liều dùng và lưu ý khi sử dụng` | `keyword = Febuxostat` | `section_title = Hướng dẫn dùng thuốc Febuxostat`
- **Đầu vào `{body}`:**
  > Liều dùng
  > Febuxostat là thuốc được chỉ định theo đơn của bác sĩ. Liều lượng cần được điều chỉnh phù hợp với độ tuổi và triệu chứng bệnh của từng bệnh nhân. Tùy theo từng đối tượng sử dụng mà liều dùng của thuốc sẽ khác nhau.
  > Liều khởi đầu: uống 40 mg một lần mỗi ngày.
  > Liều duy trì: uống 40 mg hoặc 80 một lần mỗi ngày.
  > Lưu ý rằng, liều trình bày dưới đây chỉ mang tính chất tham khảo. Do đó, không được tự ý dùng mà phải tuân thủ chính xác liều lượng mà bác sĩ hướng dẫn.
  > Cách dùng
  > Thuốc được sử dụng bằng đường uống. Thức ăn không ảnh hưởng đến sự hấp thu thuốc trong cơ thể, vì vậy, có thể uống trước hay sau ăn đều được.
- **Đầu vào `{claims}` (giả định lượt 1 dừng sớm sau liều khởi đầu):**
  ```text
  CLAIM: Thuốc Febuxostat được chỉ định theo đơn của bác sĩ và cần điều chỉnh liều phù hợp với độ tuổi và triệu chứng bệnh của từng bệnh nhân.
  CLAIM: Liều khởi đầu của thuốc Febuxostat là uống 40 mg một lần mỗi ngày.
  ```
- **Đầu ra đạt chuẩn:**
  ```text
  CLAIM: Liều duy trì của thuốc Febuxostat là uống 40 mg hoặc 80 mg một lần mỗi ngày.
  CLAIM: Thuốc Febuxostat được sử dụng bằng đường uống.
  CLAIM: Thức ăn không ảnh hưởng đến sự hấp thu của thuốc Febuxostat nên có thể uống thuốc trước hay sau ăn đều được.
  ```
- **Điểm đạt:** Không lặp lại 2 claim đã có; bổ sung đúng 3 thông tin bị sót ở nửa sau đoạn (liều duy trì, đường uống, ảnh hưởng của thức ăn); mọi claim mới đều neo rõ `thuốc Febuxostat`; bỏ qua câu miễn trừ *"liều trình bày dưới đây chỉ mang tính chất tham khảo"*.

#### Ví dụ tốt 2 — Đã trích xuất đủ (`drug` — `drug_71_s03_c00`, Allopurinol → `NO_ADDITIONAL_CLAIMS`)

- **Metadata:** `chunk_id = drug_71_s03_c00` | `heading = Bạn có biết gì về thuốc Allopurinol trong điều trị Gout?` | `keyword = Allopurinol` | `section_title = Không nên dùng thuốc Allopurinol nếu`
- **Đầu vào `{body}`:**
  > - Dị ứng với allopurinol hoặc dị ứng với bất cứ thành phần nào có trong công thức của thuốc
  > - Phụ nữ có thai và cho con bú.
  > - Không được kết hợp với xanturic.
  > - Ngoài ra, không dùng Allopurinol trong điều trị cơn gút cấp.
- **Đầu vào `{claims}` (lượt 1 đã trích xuất đầy đủ):**
  ```text
  CLAIM: Không nên dùng thuốc Allopurinol cho người dị ứng với allopurinol hoặc bất cứ thành phần nào trong công thức của thuốc.
  CLAIM: Không nên dùng thuốc Allopurinol cho phụ nữ có thai.
  CLAIM: Không nên dùng thuốc Allopurinol cho phụ nữ đang cho con bú.
  CLAIM: Không được kết hợp thuốc Allopurinol với xanturic.
  CLAIM: Không dùng thuốc Allopurinol trong điều trị cơn gút cấp.
  ```
- **Đầu ra đạt chuẩn:**
  ```text
  NO_ADDITIONAL_CLAIMS
  ```
- **Điểm đạt:** Nhận diện chính xác không còn thông tin nào bị sót và trả về đúng chuỗi cờ `NO_ADDITIONAL_CLAIMS` mà không giải thích thừa.

#### Ví dụ xấu 1 (`drug` — `drug_954_s03_c00`, Salbutamol)

- **Metadata:** `chunk_id = drug_954_s03_c00` | `heading = Thuốc Salbutamol (Salbules, Ventolin): Dùng như thế nào để điều trị hiệu quả bệnh hen suyễn?` | `keyword = Salbutamol` | `section_title = Chống chỉ định`
- **Đầu vào `{body}`:**
  > Bạn không được dùng Salbutamol nếu thuộc một trong cách trường hợp sau:
  > - Dị ứng với một trong các thành phần của thuốc.
  > - Chống chỉ định dùng phối hợp salbutamol và ipratropium bromid cho người có tiền sử mẫn cảm với lecithin đậu nành hoặc thực phẩm có liên quan đến đậu nành, đậu phộng.
  > - Phụ nữ mang thai bị động thai trong 3 – 6 tháng đầu thai kì.
- **Đầu vào `{claims}` (chỉ còn sót gạch đầu dòng thứ 3):**
  ```text
  CLAIM: Không được dùng thuốc Salbutamol nếu bị dị ứng với một trong các thành phần của thuốc.
  CLAIM: Chống chỉ định dùng phối hợp Salbutamol và ipratropium bromid cho người có tiền sử mẫn cảm với lecithin đậu nành hoặc thực phẩm liên quan đến đậu nành, đậu phộng.
  ```
- **Đầu ra XẤU (minh họa 4 lỗi điển hình ở bước gleaning):**
  ```text
  Dưới đây là các mệnh đề bổ sung:
  CLAIM: Người mẫn cảm với các thành phần của thuốc Salbutamol không được sử dụng thuốc này.
  CLAIM: Không dùng cho phụ nữ mang thai bị động thai trong 3 – 6 tháng đầu thai kỳ.
  CLAIM: Không dùng thuốc Salbutamol cho người bệnh tăng huyết áp nặng hoặc cường giáp.
  NO_ADDITIONAL_CLAIMS
  ```
- **Phân tích lỗi:**
  1. Dòng 1 & dòng 5: thêm lời mở đầu thừa và **trộn `NO_ADDITIONAL_CLAIMS` cùng với `CLAIM:`** (làm sai logic kiểm tra cờ dừng).
  2. Dòng 2: **diễn đạt lại claim đã có** trong `{claims}` (tạo claim trùng, làm phồng đồ thị).
  3. Dòng 3: claim bổ sung **thiếu thực thể chính `Salbutamol`**.
  4. Dòng 4: **bịa thêm chống chỉ định ngoài đoạn văn** (*tăng huyết áp nặng*, *cường giáp* không có trong `drug_954_s03_c00`).
- **Bản sửa đạt chuẩn cho đoạn `drug_954_s03_c00`:**
  ```text
  CLAIM: Không được dùng thuốc Salbutamol cho phụ nữ mang thai bị động thai trong 3 – 6 tháng đầu thai kỳ.
  ```

---

## 5. Prompt 4 — Claim of Interest (*Tóm tắt thử 1-hop để rerank*)

### 5.1. Vai trò & thiết kế (đối chiếu Mục 3.3 & Phụ lục A, dòng 452–463)

- **Vai trò:** Từ top-10 claim ứng viên có điểm liên quan cao nhất trong đồ thị *G*, với mỗi claim chính (`{claim}`), hệ thống gom các claim lân cận 1-hop (`{unique_contexts}`) và dùng Prompt 4 sinh một **bản phân tích/tóm tắt thử ngắn gọn**. Bản tóm tắt này được đưa qua `bge-reranker-v2-m3` để chấm lại độ liên quan với `{question}`, xếp hạng chọn các *claims of interest* giàu thông tin nhất (và loại claim 1-hop của claim xếp trên).
- **Yêu cầu cốt lõi để `bge-reranker-v2-m3` chấm chính xác:**
  1. **Giữ trọng tâm vào Claim chính (`{claim}`):** không để các claim lân cận 1-hop lấn át hay làm lệch khỏi nội dung trung tâm của `{claim}`.
  2. **Chỉ tích hợp các claim lân cận liên quan trực tiếp đến `{question}`**, chủ động lọc bỏ các claim 1-hop nhiễu (ví dụ giá bán, bảo quản, công dụng bệnh khác không liên quan câu hỏi).
  3. **Ngắn gọn (2–4 câu tiếng Việt), rõ ràng, trung thực tuyệt đối**, không thêm lời mở đầu sáo rỗng, không suy diễn ngoài ngữ cảnh đã cung cấp.
- **Tham số sinh khuyến nghị:** `temperature = 0.0`, `max_tokens = 256`.

### 5.2. Mẫu Prompt 4

- **Biến đầu vào:** `{question}`, `{claim}`, `{unique_contexts}`
- **Định dạng đầu ra:** 1 đoạn văn tiếng Việt ngắn gọn (2–4 câu) phân tích cách claim chính (kèm ngữ cảnh 1-hop liên quan) trả lời câu hỏi.

```text
Hãy viết một đoạn phân tích ngắn gọn bằng tiếng Việt (2–4 câu) giải thích cách Mệnh đề chính liên quan và giúp trả lời Câu hỏi dưới đây, có kết hợp ngữ cảnh hỗ trợ từ các Mệnh đề liên quan trong cụm lân cận 1-hop.

Quy tắc BẮT BUỘC:
1. Đặt trọng tâm vào Mệnh đề chính; không để các mệnh đề liên quan lấn át hoặc làm lệch khỏi ý cốt lõi của Mệnh đề chính.
2. Chỉ sử dụng các Mệnh đề liên quan trực tiếp hỗ trợ làm rõ câu hỏi (nối nguyên nhân, cơ chế, liều lượng, chống chỉ định hoặc chẩn đoán liên quan); chủ động bỏ qua các mệnh đề nhiễu không liên quan đến câu hỏi.
3. Bảo toàn chính xác tên thuốc, bệnh, hoạt chất, triệu chứng và con số có trong dữ liệu; tuyệt đối không suy diễn hay thêm kiến thức y khoa ngoài các mệnh đề được cung cấp.
4. Viết 100% tiếng Việt mạch lạc, đi thẳng vào nội dung (không mở đầu bằng "Dưới đây là phân tích...").

Câu hỏi: {question}
Mệnh đề chính: {claim}
Các mệnh đề liên quan (lân cận 1-hop):
{unique_contexts}

Phân tích ngắn gọn:
```

### 5.3. Ví dụ từ đoạn thật trong kho cho Prompt 4 (2 ví dụ tốt + 1 ví dụ xấu)

#### Ví dụ tốt 1 — Xuyên bài `drug_1021` (Symbicort) + `disease_261` (Nấm miệng)

- **Nguồn thật:** `drug_1021_s06_c00`, `drug_1021_s01_c00`, `drug_1021_s08_c00`, `drug_1021_s13_c00` *(nhiễu)*, `disease_261_s06_c00`
- **Đầu vào:**
  - `{question}`: `Vì sao người bệnh hen suyễn dùng bình hít Symbicort cần súc miệng sau khi hít, và nếu nấm lan đến thực quản thì chẩn đoán bằng cách nào?`
  - `{claim}`: `Người bệnh cần súc miệng sau khi hít liều duy trì thuốc Symbicort để giảm thiểu nguy cơ nhiễm nấm ở hầu họng.`
  - `{unique_contexts}`:
    ```text
    - Thuốc Symbicort chứa budesonide và formoterol fumarat, được dùng để điều trị bệnh hen suyễn và COPD.
    - Nhiễm nấm Candida ở hầu họng là tác dụng phụ thường gặp khi sử dụng thuốc Symbicort.
    - Khi nhiễm nấm Candida miệng có biến chứng lan đến thực quản, có thể sử dụng phương pháp nuôi cấy phết họng hoặc nội soi để xác định chẩn đoán.
    - Thuốc Symbicort 160/4.5 có giá bán tham khảo khoảng 520.000 đồng/hộp 120 liều.
    ```
- **Đầu ra đạt chuẩn:**
  ```text
  Người bệnh hen suyễn sử dụng bình hít Symbicort (chứa budesonide và formoterol fumarat) cần súc miệng sau khi hít liều duy trì để giảm nguy cơ nhiễm nấm hầu họng, vì nhiễm nấm Candida ở hầu họng là tác dụng phụ thường gặp của thuốc này. Trong trường hợp nhiễm nấm Candida miệng xảy ra biến chứng lan đến thực quản, bác sĩ có thể xác định chẩn đoán bằng phương pháp nuôi cấy phết họng hoặc nội soi.
  ```
- **Điểm đạt:** Giữ đúng trọng tâm mệnh đề chính (súc miệng sau hít Symbicort để phòng nhiễm nấm hầu họng), nối mượt qua bài `disease_261` để trả lời vế chẩn đoán thực quản, **lọc sạch mệnh đề nhiễu về giá 520.000 đồng**.

#### Ví dụ tốt 2 — Xuyên bài `medicine_92` (Cây hoa Cứt lợn) + `disease_564` (Viêm mũi xoang)

- **Nguồn thật:** `medicine_92_s02_c01`, `medicine_92_s05_c00`, `disease_564_s03_c00`
- **Đầu vào:**
  - `{question}`: `Cây hoa Cứt lợn có phù hợp để điều trị viêm mũi xoang có mủ đặc không, và đối tượng nào không nên dùng?`
  - `{claim}`: `Cây hoa Cứt lợn có tác dụng kém đối với viêm mũi xoang có mủ đặc dù là cấp tính hay mạn tính.`
  - `{unique_contexts}`:
    ```text
    - Cây hoa Cứt lợn có tác dụng tốt trong điều trị viêm mũi xoang mạn và viêm mũi xoang dị ứng, giúp giảm nghẹt mũi, giảm viêm, giảm tiết dịch, giảm hắt hơi và sổ mũi nhức đầu.
    - Không dùng cây hoa Cứt lợn cho các trường hợp bị dị ứng với thành phần của cây.
    - Triệu chứng chính của viêm xoang mạn gồm nghẹt mũi, chảy dịch nhầy đục đôi khi có mùi hôi, đau nặng mặt và giảm hoặc mất mùi.
    - Nhân dân thường dùng cây hoa Cứt lợn để điều trị rong huyết ở phụ nữ sau sinh.
    ```
- **Đầu ra đạt chuẩn:**
  ```text
  Cây hoa Cứt lợn không phù hợp để điều trị viêm mũi xoang có mủ đặc (dù cấp hay mạn tính) vì dược liệu này có tác dụng kém trong thể bệnh đó, dù có tác dụng tốt với viêm mũi xoang mạn không mủ đặc và viêm mũi xoang dị ứng (giúp giảm nghẹt mũi, viêm, tiết dịch, hắt hơi và sổ mũi nhức đầu). Ngoài ra, không được dùng cây hoa Cứt lợn cho những người bị dị ứng với thành phần của cây.
  ```
- **Điểm đạt:** Trả lời trúng cả 2 vế câu hỏi, giữ mệnh đề chính ở câu mở đầu, loại bỏ câu nhiễu về rong huyết sau sinh.

#### Ví dụ xấu 1 (`drug_954` — Salbutamol)

- **Nguồn thật:** `drug_954_s07_c00`, `drug_954_s06_c00`, `drug_954_s10_c00`, `drug_954_s11_c00`
- **Đầu vào:**
  - `{question}`: `Làm cách nào để giảm nguy cơ co thắt phế quản nghịch thường khi dùng thuốc Salbutamol dạng khí dung?`
  - `{claim}`: `Có thể giảm nguy cơ gây co thắt phế quản nghịch thường khi dùng Salbutamol bằng cách điều trị phối hợp với corticosteroid hít.`
  - `{unique_contexts}`:
    ```text
    - Khi dùng Salbutamol dạng khí dung, người bệnh có thể gặp tác dụng phụ hiếm gặp là co thắt phế quản.
    - Salbutamol có khả năng làm giảm nồng độ digoxin huyết tương.
    - Nhiệt độ bảo quản Salbutamol dạng khí dung là 15 – 25°C, cần tránh ánh sáng.
    ```
- **Đầu ra XẤU (minh họa 4 lỗi làm hỏng điểm reranker):**
  ```text
  Dưới đây là phân tích chi tiết: Thuốc Salbutamol dạng khí dung cần được bảo quản ở nhiệt độ 15 – 25°C, tránh ánh sáng và có thể làm giảm nồng độ digoxin huyết tương. Bên cạnh đó, bệnh nhân nên xịt 2 nhát mỗi 4 giờ để kiểm soát triệu chứng tốt hơn. Salbutamol may rarely cause paradoxical bronchospasm which can be reduced with inhaled corticosteroids.
  ```
- **Phân tích lỗi:** (1) để 2 claim nhiễu (bảo quản `15–25°C`, tương tác `digoxin`) chiếm vị trí đầu và lấn át mệnh đề chính; (2) **bịa liều lượng** (*"xịt 2 nhát mỗi 4 giờ"* không có trong dữ liệu); (3) mở đầu sáo rỗng; (4) lẫn câu tiếng Anh ở cuối.
- **Bản sửa đạt chuẩn:**
  ```text
  Khi dùng thuốc Salbutamol dạng khí dung, người bệnh có thể gặp tác dụng phụ hiếm gặp là co thắt phế quản nghịch thường. Để giảm nguy cơ xảy ra tình trạng này, có thể điều trị phối hợp Salbutamol với corticosteroid hít.
  ```

---

## 6. Prompt 5 — Tóm tắt theo tầng (*Layerwise Summarization*)

### 6.1. Vai trò & thiết kế (đối chiếu Mục 3.3, Phụ lục A dòng 465–493 & Đề xuất H)

- **Vai trò:** Tóm tắt thành phần liên thông quanh mỗi *claim of interest* theo hướng **từ tầng ngoài vào trong**. Ở mỗi bước, Prompt 5 kết hợp bản tóm tắt của các nút/cạnh ở tầng dưới (`{context_summaries}`) để làm giàu và mở rộng ý nghĩa cho các claim ở tầng hiện tại (`{claims}`). Đồng thời, Prompt 5 cũng được dùng lại khi nén từng cụm KMeans nếu ngữ cảnh vượt ngưỡng 2k token (Phụ lục A.5).
- **Trọng tâm đặc biệt cho bài toán tiếng Việt của nhóm (RQ1 & RQ2):**
  - Như phân tích ở `docs/experiment_plan.md`, rủi ro lớn nhất của bước tóm tắt trên ViMedAQA là **làm rơi chi tiết chính xác** (liều lượng, đơn vị, độ tuổi, mốc thời gian, danh sách thuốc chống chỉ định). Do đó Prompt 5 nhấn mạnh **bảo toàn tuyệt đối các chi tiết định lượng và thực thể y khoa**, đồng thời làm rõ các mối liên kết nhân quả xuyên bài viết (thế mạnh của CLAIMS ở RQ2) mà không suy diễn ngoài ngữ cảnh.
- **Tham số sinh khuyến nghị:** `temperature = 0.0`, `max_tokens = 384` (có thể tăng lên `512` ở bước cuối hoặc khi nén cụm lớn).

### 6.2. Mẫu Prompt 5

- **Biến đầu vào:** `{context_summaries}`, `{claims}`
- **Định dạng đầu ra:** 1 đoạn tóm tắt tiếng Việt ngắn gọn, giàu thông tin, mạch lạc (không lời mở đầu thừa).

```text
Bạn được giao nhiệm vụ làm giàu ngữ cảnh và tổng hợp các mệnh đề y khoa hiện tại bằng cách tích hợp thông tin từ các bản tóm tắt ngữ cảnh ở tầng dưới.

Mục tiêu của bản tóm tắt:
1. BẮT BUỘC bảo toàn trọn vẹn ý nghĩa và TOÀN BỘ chi tiết chính xác của các mệnh đề hiện tại — tuyệt đối không lược bỏ hay làm tròn tên thuốc, hoạt chất, bệnh lý, liều lượng, đơn vị, độ tuổi, mốc thời gian, đối tượng và chống chỉ định.
2. Tích hợp các thông tin hỗ trợ có liên quan từ các bản tóm tắt ngữ cảnh ở tầng dưới để mở rộng và củng cố mệnh đề hiện tại.
3. Làm rõ các mối liên kết nhân quả hoặc liên kết y khoa ngầm giữa nhiều nguồn (ví dụ: thuốc A chứa hoạt chất B gây tác dụng phụ C dẫn đến biến chứng D), nhưng CHỈ dựa trên dữ liệu đã cho, tuyệt đối không suy diễn hay thêm kiến thức ngoài văn bản.
4. Lọc bỏ thông tin trùng lặp hoặc hoàn toàn lạc đề từ phần ngữ cảnh; tuy nhiên, khi phân vân một chi tiết y khoa có quan trọng hay không thì ưu tiên giữ lại thay vì xóa mất.
5. Viết 100% bằng tiếng Việt rõ ràng, chính xác, súc tích thành một đoạn văn mạch lạc (không mở đầu bằng "Bản tóm tắt như sau:", không chuyển sang tiếng Anh).

Các bản tóm tắt ngữ cảnh từ tầng dưới (hỗ trợ hoặc dẫn đến các mệnh đề hiện tại):
{context_summaries}

Các mệnh đề hiện tại cần được làm giàu ngữ cảnh:
{claims}

Bản tóm tắt:
```

### 6.3. Ví dụ từ đoạn thật trong kho cho Prompt 5 (2 ví dụ tốt + 1 ví dụ xấu)

#### Ví dụ tốt 1 — Tích hợp 2 tầng xuyên 3 bài (`drug_1021` Symbicort + `disease_586` Viêm thực quản + `disease_261` Nấm miệng)

- **Nguồn thật:** `drug_1021_s01_c00`, `drug_1021_s06_c00`, `drug_1021_s08_c00`, `drug_1021_s13_c00` *(nhiễu)*, `disease_586_s04_c02`, `disease_261_s06_c00`
- **Đầu vào `{context_summaries}` (tầng dưới):**
  ```text
  - Nấm Candida albicans thường xuất hiện ở miệng là nguyên nhân phổ biến gây bệnh viêm thực quản do nhiễm trùng, thường gặp ở người suy giảm miễn dịch (HIV/AIDS, ung thư, tiểu đường không kiểm soát) hoặc sử dụng corticoid lâu ngày.
  - Khi nhiễm nấm Candida miệng có biến chứng lan đến thực quản, có thể xác định chẩn đoán bằng phương pháp nuôi cấy phết họng hoặc nội soi.
  - Thuốc Symbicort 160/4.5 có giá bán tham khảo khoảng 520.000 đồng/hộp 120 liều.
  ```
- **Đầu vào `{claims}` (tầng hiện tại):**
  ```text
  - Thuốc Symbicort là bình hít bột khô chứa budesonide (80/160 mcg) và formoterol fumarat (4,5 mcg), dùng điều trị hen suyễn và bệnh phổi tắc nghẽn mãn tính (COPD).
  - Nhiễm nấm Candida ở hầu họng là tác dụng phụ thường gặp khi sử dụng thuốc Symbicort.
  - Người bệnh cần súc miệng sau khi hít liều duy trì thuốc Symbicort để giảm thiểu nguy cơ nhiễm nấm ở hầu họng.
  ```
- **Đầu ra đạt chuẩn:**
  ```text
  Thuốc Symbicort là bình hít bột khô chứa budesonide (80/160 mcg) và formoterol fumarat (4,5 mcg), dùng điều trị hen suyễn và bệnh phổi tắc nghẽn mãn tính (COPD). Một tác dụng phụ thường gặp khi dùng Symbicort là nhiễm nấm Candida ở hầu họng; để giảm nguy cơ này, người bệnh cần súc miệng sau khi hít liều duy trì. Nếu nấm Candida (đặc biệt là Candida albicans) từ miệng lan xuống thực quản — tình trạng hay gặp ở người dùng corticoid lâu ngày hoặc suy giảm miễn dịch (như HIV/AIDS, ung thư, tiểu đường không kiểm soát) — có thể gây viêm thực quản do nhiễm trùng, và được chẩn đoán bằng phương pháp nuôi cấy phết họng hoặc nội soi.
  ```
- **Điểm đạt:** Bảo toàn trọn vẹn hàm lượng (`budesonide 80/160 mcg`, `formoterol fumarat 4,5 mcg`), làm sáng tỏ mạch nhân quả xuyên 3 bài (*Symbicort → nấm Candida hầu họng → lan xuống thực quản gây viêm thực quản → chẩn đoán nội soi/phết họng*), lọc sạch thông tin giá bán 520.000 đồng.

#### Ví dụ tốt 2 — Tích hợp 2 tầng xuyên 3 bài (`body-part_0` Acid dạ dày + `disease_430` Trào ngược + `disease_586` Viêm thực quản)

- **Nguồn thật:** `body-part_0_s01_c01`, `disease_430_s03_c00`, `disease_586_s02_c00`, `disease_586_s03_c00`, `disease_586_s06_c00`
- **Đầu vào `{context_summaries}` (tầng dưới):**
  ```text
  - Acid dạ dày là acid Chlorhidric (HCl) có tính ăn mòn mạnh do tế bào thành ở dạ dày tiết ra, với nồng độ khoảng 0,0150–0,0001 mol/L (tương ứng độ pH từ 1,5 đến 3).
  - Trào ngược dạ dày thực quản có thể do nguyên nhân sinh lý (thoát vị dạ dày, mang thai, béo phì) hoặc lối sống không lành mạnh (đồ uống có gas, rượu bia, ăn quá no, nằm ngay sau khi ăn, stress kéo dài).
  ```
- **Đầu vào `{claims}` (tầng hiện tại):**
  ```text
  - Trào ngược dạ dày thực quản là một nguyên nhân gây viêm thực quản, làm tổn thương các lớp niêm mạc thực quản.
  - Triệu chứng phổ biến của viêm thực quản gồm khó nuốt, nuốt đau, đau sau xương ức khi ăn, cảm giác thức ăn mắc kẹt, ợ chua, ợ nóng và bỏng rát khi acid dạ dày trào ngược.
  - Nếu không điều trị, viêm thực quản có thể gây biến chứng sẹo hẹp thực quản, rách mô lót thực quản và Barrett thực quản (làm tăng nguy cơ ung thư thực quản).
  ```
- **Đầu ra đạt chuẩn:**
  ```text
  Acid dạ dày (acid Chlorhidric — HCl do tế bào thành tiết ra, nồng độ 0,0150–0,0001 mol/L, pH 1,5–3) có tính ăn mòn mạnh; khi xảy ra trào ngược dạ dày thực quản (do thoát vị dạ dày, mang thai, béo phì hoặc thói quen như ăn quá no, nằm ngay sau ăn, dùng rượu bia, đồ uống có gas, stress), acid trào ngược sẽ làm tổn thương niêm mạc và gây viêm thực quản. Bệnh biểu hiện qua các triệu chứng khó nuốt, nuốt đau, đau sau xương ức khi ăn, cảm giác thức ăn mắc kẹt, ợ chua, ợ nóng và bỏng rát. Nếu không được điều trị, viêm thực quản có thể dẫn đến các biến chứng nghiêm trọng gồm sẹo hẹp thực quản, rách mô lót thực quản và Barrett thực quản làm tăng nguy cơ ung thư thực quản.
  ```
- **Điểm đạt:** Nối chặt cơ chế từ độ acid ăn mòn (`0,0150–0,0001 mol/L`, `pH 1,5–3`) → yếu tố gây trào ngược → tổn thương niêm mạc viêm thực quản → triệu chứng & biến chứng Barrett, không rơi bất kỳ chi tiết định lượng nào.

#### Ví dụ xấu 1 (`drug_599` Febuxostat + `drug_71` Allopurinol)

- **Nguồn thật:** `drug_599_s03_c00`, `drug_599_s04_c00`, `drug_71_s03_c00`
- **Đầu vào `{context_summaries}`:**
  ```text
  - Thuốc Allopurinol không được dùng trong điều trị cơn gút cấp và không dùng cho phụ nữ có thai hoặc đang cho con bú.
  ```
- **Đầu vào `{claims}`:**
  ```text
  - Liều khởi đầu của thuốc Febuxostat là uống 40 mg một lần mỗi ngày và liều duy trì là 40 mg hoặc 80 mg một lần mỗi ngày.
  - Thuốc Febuxostat chống chỉ định cho bệnh nhân đang sử dụng thuốc có chứa azathioprine, didanosine hoặc mercaptopurine.
  ```
- **Đầu ra XẤU (minh họa 4 lỗi nghiêm trọng thường gặp ở bước tóm tắt):**
  ```text
  Bản tóm tắt như sau: Febuxostat là thuốc uống hằng ngày dùng để điều trị bệnh gout, nhưng bệnh nhân cần tránh dùng chung với một số loại thuốc khác. Khác với Allopurinol không dùng cho cơn gút cấp, Febuxostat có thể dùng để cắt cơn gút cấp nhanh chóng cho phụ nữ mang thai.
  ```
- **Phân tích lỗi:** (1) **làm rơi toàn bộ chi tiết định lượng** (`40 mg`, `80 mg`, `một lần mỗi ngày`); (2) **làm mờ tên 3 hoạt chất chống chỉ định** (`azathioprine`, `didanosine`, `mercaptopurine`) thành *"một số loại thuốc khác"*; (3) **suy diễn sai nguy hiểm** khi gán Febuxostat dùng được cho cơn gút cấp và phụ nữ mang thai (hoàn toàn không có trong ngữ cảnh — thực tế trái ngược); (4) mở đầu rườm rà.
- **Bản sửa đạt chuẩn:**
  ```text
  Thuốc Febuxostat được dùng theo đường uống với liều khởi đầu 40 mg một lần mỗi ngày và liều duy trì 40 mg hoặc 80 mg một lần mỗi ngày. Thuốc Febuxostat chống chỉ định cho người đang sử dụng các thuốc chứa azathioprine, didanosine hoặc mercaptopurine. Trong khi đó, thuốc Allopurinol (cùng nhóm điều trị gout) không được dùng trong điều trị cơn gút cấp cũng như không dùng cho phụ nữ có thai hoặc đang cho con bú.
  ```

---

## 7. Prompt 6 — Tách RDF Triple (`SUBJECT` / `PREDICATE` / `OBJECT`)

### 7.1. Vai trò & thiết kế (đối chiếu Mục 3.1–3.2 & Phụ lục A dòng 495–532)

- **Vai trò:** Chuyển mỗi mệnh đề nguyên tử `{claim}` thành **đúng 1 bộ ba RDF (`SUBJECT`, `PREDICATE`, `OBJECT`)** để dựng đồ thị tri thức cục bộ *G* (mỗi thực thể `SUBJECT` / `OBJECT` là một nút được gộp trùng bằng UPGMA ở ngưỡng cosine 0,8 trên embedding `bge-m3`, còn cạnh mang mệnh đề gốc `{claim}` và điểm rerank *s*).
- **Quy tắc sống còn cho chất lượng đồ thị (RQ2 & RQ3):**
  1. **Giữ nguyên 3 nhãn khóa tiếng Anh `SUBJECT:`, `PREDICATE:`, `OBJECT:`** trên 3 dòng riêng biệt để khớp trực tiếp parser; nội dung bên phải **100% tiếng Việt** trích trực tiếp từ `{claim}`, tuyệt đối không để trống bất kỳ dòng nào.
  2. **`SUBJECT` và `OBJECT` phải là cụm danh từ thực thể súc tích** (tên thuốc/hoạt chất, bệnh lý, triệu chứng, bộ phận cơ thể, nhóm đối tượng, biện pháp chẩn đoán/điều trị), **không nhồi cả mệnh đề dài vào nút** — vì nút quá dài sẽ làm giảm độ tương đồng cosine giữa các bài viết khác nhau, khiến UPGMA không gộp được nút chung và làm mất cạnh liên bài.
  3. **`PREDICATE` là cụm quan hệ ngắn gọn, rõ nghĩa** (VD: `điều trị`, `gây tác dụng phụ`, `chống chỉ định cho`, `là nguyên nhân gây`, `có liều khởi đầu`, `chẩn đoán bằng`).
  4. **Không biến con số trơ thành nút** (VD: thay vì `OBJECT: 40`, phải viết `OBJECT: liều 40 mg một lần mỗi ngày` — phù hợp quy tắc Phụ lục A.4 không gộp cụm nút >50% ký tự số).
- **Tham số sinh khuyến nghị:** `temperature = 0.0`, `max_tokens = 96`.

### 7.2. Mẫu Prompt 6

- **Biến đầu vào:** `{claim}`
- **Định dạng đầu ra:** chính xác 3 dòng `SUBJECT: ...`, `PREDICATE: ...`, `OBJECT: ...`.

```text
Hãy trích xuất đúng MỘT bộ ba quan hệ (RDF triple) quan trọng nhất dạng SUBJECT - PREDICATE - OBJECT từ mệnh đề y khoa tiếng Việt dưới đây để dựng đồ thị tri thức.

Quy tắc BẮT BUỘC:
1. Chỉ trích xuất ĐÚNG 1 bộ ba phản ánh mối quan hệ trung tâm của mệnh đề.
2. Giữ nguyên chính xác 3 nhãn tiếng Anh "SUBJECT:", "PREDICATE:", "OBJECT:" trên 3 dòng riêng biệt; nội dung phía sau viết bằng tiếng Việt, trích trực tiếp từ mệnh đề (không tự bịa thực thể ngoài mệnh đề, không để trống trường nào).
3. SUBJECT và OBJECT phải là cụm danh từ thực thể súc tích (tên thuốc/hoạt chất, bệnh lý, triệu chứng, cơ quan, phương pháp chẩn đoán/điều trị, nhóm đối tượng hoặc mức liều kèm đơn vị), không chép nguyên cả câu dài làm thực thể và không tách con số đứng trơ không có đơn vị.
4. PREDICATE là cụm động từ hoặc quan hệ ngắn gọn nối SUBJECT với OBJECT.
5. Không đánh số, không gạch đầu dòng, không thêm lời mở đầu hay giải thích.

Ví dụ minh họa:

Mệnh đề: Nhiễm nấm Candida ở hầu họng là tác dụng phụ thường gặp khi sử dụng thuốc Symbicort.
SUBJECT: thuốc Symbicort
PREDICATE: gây tác dụng phụ
OBJECT: nhiễm nấm Candida ở hầu họng

Mệnh đề: Nấm Candida albicans là nguyên nhân phổ biến gây bệnh viêm thực quản.
SUBJECT: nấm Candida albicans
PREDICATE: là nguyên nhân gây
OBJECT: bệnh viêm thực quản

Mệnh đề: Liều khởi đầu của thuốc Febuxostat là uống 40 mg một lần mỗi ngày.
SUBJECT: thuốc Febuxostat
PREDICATE: có liều khởi đầu
OBJECT: uống 40 mg một lần mỗi ngày

Mệnh đề: Không dùng thuốc Allopurinol trong điều trị cơn gút cấp.
SUBJECT: thuốc Allopurinol
PREDICATE: chống chỉ định trong điều trị
OBJECT: cơn gút cấp

Mệnh đề cần trích xuất:
{claim}
```

### 7.3. Ví dụ từ đoạn thật trong kho cho Prompt 6 (2 ví dụ tốt + 1 ví dụ xấu)

#### Ví dụ tốt 1 — Hai claim xuyên bài tạo cầu nối chung nút (`drug_1021_s08_c00` & `disease_586_s04_c02`)

- **Claim 1a** *(từ `drug_1021_s08_c00` — Symbicort)*: `Nhiễm nấm Candida ở hầu họng là tác dụng phụ thường gặp khi sử dụng thuốc Symbicort.`
  ```text
  SUBJECT: thuốc Symbicort
  PREDICATE: gây tác dụng phụ
  OBJECT: nhiễm nấm Candida ở hầu họng
  ```
- **Claim 1b** *(từ `disease_586_s04_c02` — Viêm thực quản)*: `Nấm Candida albicans là nguyên nhân phổ biến gây bệnh viêm thực quản.`
  ```text
  SUBJECT: nấm Candida albicans
  PREDICATE: là nguyên nhân gây
  OBJECT: bệnh viêm thực quản
  ```
- **Điểm đạt:** Hai thực thể `nhiễm nấm Candida ở hầu họng` và `nấm Candida albicans` ngắn gọn, giữ đúng tên khoa học `Candida`, có độ tương đồng ngữ nghĩa cao trên `bge-m3` giúp UPGMA dễ nối thành cầu liên bài giữa bài thuốc *Symbicort* và bài bệnh *Viêm thực quản*.

#### Ví dụ tốt 2 — Claim có liều lượng định lượng và chống chỉ định (`drug_599_s04_c00` & `drug_71_s03_c00`)

- **Claim 2a** *(từ `drug_599_s04_c00` — Febuxostat)*: `Liều khởi đầu của thuốc Febuxostat là uống 40 mg một lần mỗi ngày.`
  ```text
  SUBJECT: thuốc Febuxostat
  PREDICATE: có liều khởi đầu
  OBJECT: uống 40 mg một lần mỗi ngày
  ```
- **Claim 2b** *(từ `drug_71_s03_c00` — Allopurinol)*: `Không dùng thuốc Allopurinol trong điều trị cơn gút cấp.`
  ```text
  SUBJECT: thuốc Allopurinol
  PREDICATE: chống chỉ định trong điều trị
  OBJECT: cơn gút cấp
  ```
- **Điểm đạt:** Giữ đầy đủ đơn vị và tần suất trong `OBJECT` (không rút thành con số trơ `40`), bảo toàn rõ nghĩa phủ định ở `PREDICATE` (`chống chỉ định trong điều trị` thay vì viết nhầm thành `điều trị`).

#### Ví dụ xấu 1 (`drug_954_s07_c00` — Salbutamol & `medicine_92_s02_c01` — Cây hoa Cứt lợn)

- **Claim đầu vào** *(từ `drug_954_s07_c00`)*: `Có thể giảm nguy cơ gây co thắt phế quản nghịch thường khi dùng thuốc Salbutamol bằng cách điều trị phối hợp với corticosteroid hít.`
- **Các dạng đầu ra XẤU phá vỡ parser hoặc đồ thị:**
  - *Lỗi 1 — Bỏ trống trường / sai nhãn tiếng Việt:*
    ```text
    Chủ ngữ: corticosteroid hít
    Vị ngữ: giảm nguy cơ
    OBJECT:
    ```
  - *Lỗi 2 — Nhồi cả mệnh đề dài vào nút (phá vỡ gom cụm UPGMA cosine 0,8):*
    ```text
    SUBJECT: việc điều trị phối hợp thuốc Salbutamol với corticosteroid hít ở bệnh nhân hen
    PREDICATE: có thể
    OBJECT: làm giảm nguy cơ gây ra tình trạng co thắt phế quản nghịch thường khi dùng dạng khí dung
    ```
  - *Lỗi 3 — Tách >1 triple hoặc bịa thực thể ngoài claim:*
    ```text
    1. SUBJECT: Salbutamol | PREDICATE: điều trị | OBJECT: hen suyễn nặng
    2. SUBJECT: corticosteroid hít | PREDICATE: giảm nguy cơ | OBJECT: co thắt phế quản nghịch thường
    ```
    *(Vi phạm: thêm số thứ tự, gộp trên 1 dòng với `|`, xuất 2 triple và bịa *"hen suyễn nặng"* không có trong claim.)*
- **Bản sửa đạt chuẩn cho claim `drug_954_s07_c00`:**
  ```text
  SUBJECT: phối hợp thuốc Salbutamol với corticosteroid hít
  PREDICATE: giảm nguy cơ gây
  OBJECT: co thắt phế quản nghịch thường
  ```

### 7.4. Mẫu Fallback tách Triple khi Prompt 6 lỗi định dạng *(theo Phụ lục A.3 & `experiment_plan.md` dòng 100)*

> Theo bài báo CLAIMS, khi Prompt 6 trả về thiếu trường hoặc sai định dạng, pipeline thử lần lượt: **Fallback 1 (sửa lại từ output lỗi)** → **Fallback 2 (tách 2 thực thể rồi tách quan hệ)** → **Fallback cuối (tách thực thể bằng rule/spaCy với quan hệ `"liên quan đến"`)**.

#### Fallback 6A — Thử lại sửa định dạng từ output lỗi (`{claim}`, `{faulty_output}`)

```text
Đầu ra trích xuất RDF triple trước đó bị thiếu trường hoặc sai định dạng. Hãy sửa lại và trả về CHÍNH XÁC 3 dòng theo mẫu sau (mỗi trường đều phải có nội dung tiếng Việt trích trực tiếp từ mệnh đề, không bỏ trống, không giải thích thêm):
SUBJECT: <thực thể chủ thể súc tích>
PREDICATE: <quan hệ ngắn gọn>
OBJECT: <thực thể đối tượng súc tích>

Mệnh đề gốc: {claim}
Đầu ra bị lỗi trước đó:
{faulty_output}
```

#### Fallback 6B — Tách 2 thực thể chính (`{claim}`) và tách quan hệ (`{claim}`, `{entity_1}`, `{entity_2}`)

- **Bước 6B-1 (tách 2 thực thể):**
  ```text
  Hãy trích xuất đúng 2 thực thể y khoa quan trọng nhất từ mệnh đề sau, mỗi thực thể là một cụm danh từ ngắn gọn bằng tiếng Việt (không giải thích thêm):
  ENTITY_1: <thực thể thứ nhất>
  ENTITY_2: <thực thể thứ hai>

  Mệnh đề: {claim}
  ```
- **Bước 6B-2 (tách quan hệ giữa 2 thực thể):**
  ```text
  Dựa trên mệnh đề dưới đây, hãy nêu ngắn gọn mối quan hệ bằng tiếng Việt giữa "{entity_1}" và "{entity_2}" trên đúng 1 dòng bắt đầu bằng "PREDICATE: " (không giải thích thêm).

  Mệnh đề: {claim}
  ```

---

## 8. Bảng tổng hợp biến đầu vào, định dạng đầu ra & tham số cho `src/prompts.py`

> Dùng làm bảng tra cứu nhanh khi Tuấn chuyển các prompt trên vào `src/prompts.py`. Tất cả lời gọi đều dùng chung `SYSTEM_PROMPT = "Bạn là trợ lý y khoa, trả lời bằng tiếng Việt."` và `temperature = 0.0` (`src/llm.py`).

| Prompt | Biến đầu vào (`str.format`) | Định dạng đầu ra cần parse | `max_tokens` khuyến nghị | Prefix caching vLLM? |
|---|---|---|---|---|
| **Prompt 1 — bản T (mặc định)** | `{heading}`, `{keyword}`, `{section_title}`, `{body}` | Nhiều dòng `CLAIM: ...` | `768` *(đã kiểm chứng trên T5: tối đa 475 tok)* | **Có** (biến động ở cuối) |
| **Prompt 1 — bản không-T (ablation)** | `{text}` *(bắt buộc tách `{body}`, bỏ header)* | Nhiều dòng `CLAIM: ...` | `768` | **Có** (biến động ở cuối) |
| **Prompt 2 — bản T (gleaning)** | `{heading}`, `{keyword}`, `{section_title}`, `{claims}`, `{body}` *(bản không-T chỉ giữ `{claims}`, `{text}`)* | Nhiều dòng `CLAIM: ...` **hoặc** `NO_ADDITIONAL_CLAIMS` | `512` | **Có** (biến động ở cuối) |
| **Prompt 4 (Claim of Interest)** | `{question}`, `{claim}`, `{unique_contexts}` | Đoạn văn tiếng Việt 2–4 câu (đưa vào `bge-reranker-v2-m3`) | `256` | **Có** (biến động ở cuối) |
| **Prompt 5 (Layerwise Summary)** | `{context_summaries}`, `{claims}` | Đoạn tóm tắt tiếng Việt mạch lạc | `384` *(hoặc `512` khi nén KMeans)* | **Có** (biến động ở cuối) |
| **Prompt 6 (RDF Triple)** | `{claim}` | Đúng 3 dòng `SUBJECT:`, `PREDICATE:`, `OBJECT:` | `96` | **Có** (biến động ở cuối) |
| **Fallback 6A / 6B** | `{claim}`, `{faulty_output}` / `{claim}`, `{entity_1}`, `{entity_2}` | 3 dòng `SUBJECT`/`PREDICATE`/`OBJECT` hoặc `ENTITY_1`/`ENTITY_2`/`PREDICATE` | `96` | **Có** (biến động ở cuối) |

