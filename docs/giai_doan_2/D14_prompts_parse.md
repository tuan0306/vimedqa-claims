# Đ14: đưa prompt CLAIMS vào code và đọc đầu ra LLM (Điền)

**Hạn:** PR 17/12 (mở Draft PR ngay 15/12). Tuấn ghép code từ nhánh Draft để chạy mốc 17/12, nên **giữ đúng tên hàm trong đặc tả ngay từ commit đầu** và đẩy code lên nhánh mỗi tối. **Nhánh:** `d14-prompts-parse`. **Người duyệt:** Tuấn.

**Vì sao giao cho Điền:** Điền viết các prompt này (Đ12) nên nắm rõ biến đầu vào và định dạng đầu ra nhất. Việc này trước đây Tuấn định làm (`phan_cong.md`, dòng GĐ2 của Tuấn); chuyển sang Điền để Tuấn dồn thời gian ghép pipeline trước mốc 17/12. Phần lớn là chép prompt và viết hàm đọc chuỗi, không cần GPU.

Đọc trước: `docs/prompts_draft.md` (bản của chính Điền, nhất là mục "Quy ước kỹ thuật" và mục 8), `docs/giai_doan_2/README.md` (quyết định 1–4 và 7, đã chốt 14/12).

## 1. `src/prompts.py`: thêm prompt và hàm dựng prompt

- **Chép nguyên văn** từ `prompts_draft.md` các bản chốt: Prompt 1 bản T v2.1 (mục 1.2), Prompt 1 bản không-T (2.2), Prompt 2 bản T (4.2), Prompt 4 (5.2), Prompt 5 (6.2), Prompt 6 (7.2), fallback 6A, 6B-1, 6B-2 (7.4).
- **Prompt 2 bản không-T chưa có mẫu viết sẵn**, chỉ có ghi chú ở mục 4.1: giữ phần hướng dẫn cốt lõi của bản T, **bỏ khối "Thông tin bài viết"** và **bỏ yêu cầu nêu `{keyword}`**, chỉ truyền `{claims}` và `{text}`. Điền viết bản này theo đúng ghi chú đó và dán toàn văn vào mô tả PR để Tuấn duyệt riêng. Bản này chỉ dùng cho ablation T trên val.
- **Không sửa câu chữ** khi chép. Thấy cần sửa thì ghi vào mô tả PR để Tuấn quyết. Sau khi merge, `src/prompts.py` là bản duy nhất; `prompts_draft.md` chỉ còn là tài liệu lịch sử.
- **Giữ phần biến đổi ở cuối prompt** đúng như bản nháp, để vLLM dùng lại phần đầu chung (prefix caching). Đây là điều kiện để chạy kịp quota (xem mục Ngân sách trong README).
- Làm theo kiểu của `answer_prompt` đã có trong file: hằng số chuỗi bắt đầu bằng `_`, hàm dựng prompt công khai.

```python
CLAIM_MAX_TOKENS = 768      # Prompt 1
GLEAN_MAX_TOKENS = 512      # Prompt 2
COI_MAX_TOKENS = 256        # Prompt 4
LAYER_MAX_TOKENS = 384      # Prompt 5 (pipeline tự dùng 512 khi tóm tắt cụm lúc nén KMeans)
TRIPLE_MAX_TOKENS = 96      # Prompt 6, 6A, 6B-1, 6B-2

def claim_prompt(chunk: dict, variant: str) -> str             # variant "T" hoặc "noT"
def glean_prompt(chunk: dict, claims: list[str], variant: str) -> str
def coi_prompt(question: str, claim: str, neighbors: list[str]) -> str
def layer_prompt(child_summaries: list[str], claim: str) -> str
def triple_prompt(claim: str) -> str
def triple_fix_prompt(claim: str, faulty_output: str) -> str    # 6A
def entity_prompt(claim: str) -> str                            # 6B-1
def relation_prompt(claim: str, entity_1: str, entity_2: str) -> str  # 6B-2
```

Cách điền biến:
- `chunk` là một dòng của `data/chunks.jsonl` (có `heading`, `keyword`, `section_title`, `text`). Bản T: `{heading}`, `{keyword}`, `{section_title}` lấy từ trường cùng tên, `{body}` = `chunk_body(chunk)`. Bản không-T: `{text}` = `chunk_body(chunk)`, **không** đưa tiêu đề vào.
- `{claims}` của Prompt 2: mỗi claim một dòng `CLAIM: <claim>`, đúng định dạng model đã sinh.
- `{unique_contexts}` của Prompt 4: mỗi claim láng giềng một dòng `- <claim>`. Danh sách rỗng thì `coi_prompt` tự điền đúng dòng `(Không có mệnh đề liên quan.)` (quyết định 7 trong README).
- `{context_summaries}` của Prompt 5: mỗi tóm tắt một dòng `- <tóm tắt>`. `{claims}`: văn bản của claim hiện tại.

## 2. `src/claims/parse.py`: đọc đầu ra

```python
def chunk_body(chunk: dict) -> str
    # Bỏ tiền tố f"{heading}\n{section_title}\n\n" mà src/data.py::_format_chunk_text đã ghép vào text.
    # assert text bắt đầu đúng bằng tiền tố đó (đã kiểm 29.322/29.322 đoạn trong prompts_draft.md).

def parse_claims(output: str) -> list[str]
    # Lấy các dòng có dạng "CLAIM: <nội dung>" (chấp nhận khoảng trắng, gạch đầu dòng, ** đứng trước).
    # Bỏ dòng khác, bỏ nội dung rỗng, bỏ claim trùng hệt trong cùng output (giữ thứ tự xuất hiện).

def parse_gleaning(output: str) -> list[str]
    # Như parse_claims. Có CLAIM thì lấy CLAIM (kể cả khi lẫn NO_ADDITIONAL_CLAIMS); chỉ có NO_ADDITIONAL_CLAIMS thì [].

def parse_triple(output: str) -> tuple[str, str, str] | None
    # Ba trường SUBJECT, PREDICATE, OBJECT (không phân biệt hoa thường, chấp nhận ** và gạch đầu dòng).
    # Lấy lần xuất hiện đầu tiên của mỗi trường. Thiếu trường hoặc trường rỗng thì None.

def parse_entities(output: str) -> tuple[str, str] | None   # ENTITY_1, ENTITY_2 (6B-1); nhiều hơn 2 thì lấy 2 đầu
def parse_relation(output: str) -> str | None               # dòng PREDICATE: (6B-2)

def rule_triple(keyword: str) -> tuple[str, str, str]
    # Luật cuối thay SciSpaCy (quyết định 4): (keyword, "liên quan đến", keyword), vòng tự thân ở nút chủ thể của bài.
```

Thứ tự thử khi tách triple (Tuấn gọi trong pipeline, mỗi bước là một lô): Prompt 6 → 6A với output lỗi → 6B-1 rồi 6B-2 → `rule_triple`. Nguồn triple ghi vào `triple_source`: `p6`, `6a`, `6b`, `rule`.

## Test bắt buộc (`tests/test_claims_parse.py`)

Dùng **output thật** đã ghi trong `prompts_draft.md` (mục 1.3, 2.3, 4.3, 5.3, 6.3, 7.3 và kết quả chạy thử mục 3.4) làm dữ liệu test, chép vào file test dưới dạng chuỗi. Không gọi model.

1. Mọi hàm dựng prompt chạy được với dữ liệu mẫu, kết quả **không còn dấu `{` hay `}` chưa điền**, và chứa đúng biến đã truyền (ví dụ `keyword` xuất hiện ở bản T).
2. Bản không-T **không chứa** `heading` của đoạn (kiểm bằng một đoạn mẫu có tiêu đề đặc trưng).
3. Prefix caching: hai lời gọi `claim_prompt` với hai đoạn khác nhau có **phần đầu giống hệt nhau** cho tới chỗ biến đầu tiên; tương tự với `triple_prompt`.
4. `chunk_body`: trả đúng phần thân; đoạn sai tiền tố thì lỗi `AssertionError`.
5. `parse_claims`: output thật của ví dụ tốt; output có dòng mở đầu thừa, gạch đầu dòng, `**CLAIM:**`, dòng trống, claim lặp.
6. `parse_gleaning`: chỉ `NO_ADDITIONAL_CLAIMS` cho `[]`; có cả CLAIM và `NO_ADDITIONAL_CLAIMS` thì lấy CLAIM.
7. `parse_triple`: ví dụ chuẩn; thiếu `OBJECT` cho `None`; `OBJECT:` rỗng cho `None`; chữ thường `subject:`; có dòng giải thích thừa ở cuối.
8. `parse_entities`, `parse_relation`, `rule_triple`: mỗi hàm ít nhất một ví dụ đúng và một ví dụ lỗi.
9. `coi_prompt` với `neighbors=[]` chứa đúng dòng `(Không có mệnh đề liên quan.)`.

## Ghi chú

- Tạo `src/claims/__init__.py` (file rỗng) trong PR này. Phong tạo `graph.py` cùng thư mục ở nhánh khác. Nếu PR của Phong merge trước thì `git pull` rồi giải xung đột (chỉ có thể trùng `__init__.py`).
- Mọi lời gọi dùng `SYSTEM_PROMPT` và nhiệt độ 0 của `src/llm.py`, không cần thêm tham số.
- Không thêm thư viện mới.
- Prompt tóm tắt phẳng cho A2 do Tuấn viết, không thuộc Đ14.
