# Bộ chạy LLM-judge `scripts/run_judge.py` (Tuấn)

**Người làm:** Tuấn (viết và chạy; giữ key API và hạn mức Gemini).

Đầu vào: `outputs/<cấu hình>_<split>.jsonl` cùng định dạng với baseline (xem `N6_evaluate.md`); câu multi-hop lấy thêm `hidden_entity` từ `src/data.py::load_multihop`.


**Lịch:** viết 18/12; thử trên 20 câu P4/N2 ngày 19/12; chấm mọi baseline 19–20/12. Không nằm trên đường găng của mốc 17/12, nên làm sau mốc.

Đọc trước: `docs/judge.md` (tiêu chí và mục "Vận hành") và `src/prompts.py` (`judge_prompt`, `multihop_label`, `JUDGE_LABELS`, `ENTITY_VALUES`, `JUDGE_VERSION`). Sửa prompt trong `src/prompts.py` thì phải tăng `JUDGE_VERSION` (cache cũ tự hết hiệu lực).

### Cách chạy

```bash
set GEMINI_API_KEY=...          # Windows; KHÔNG ghi key vào file nào trong repo
python -m scripts.run_judge --model <tên model> --files outputs/B2_val.jsonl outputs/B0_val.jsonl --batch-size 10 --max-calls 450
```

- `--model`: tên model Gemini 3.5 Flash-Lite đúng như API yêu cầu. **Kiểm tra tên ở lần gọi đầu**, ghi tên chính xác vào `docs/judge.md`.
- `--max-calls`: dừng khi đã gọi đủ số lần trong lượt chạy (kể cả gọi lại). Hạn mức là 500 yêu cầu/ngày; để dư cho lượt chạy khác trong ngày.
- Chạy lại cùng lệnh thì chỉ chấm câu chưa có trong cache (chạy tiếp được sau khi hết hạn mức ngày).

### Yêu cầu (theo `docs/judge.md`)

1. **Gom việc:** đọc mọi file đầu vào; câu trả lời rỗng thì nhãn `SAI`, không gọi judge; bỏ câu đã có trong cache.
2. **Khóa cache:** `sha256(question_idx + "\n" + prediction + "\n" + JUDGE_VERSION)`. **Không có tên cấu hình trong khóa**, nên hai cấu hình cho cùng câu trả lời chỉ chấm một lần. Cache là SQLite `outputs/judge_cache.sqlite` (giống cách `src/llm.py` làm), lưu cả output thô của model.
3. **Xếp lô:** câu một bước và câu multi-hop xếp lô riêng (`judge_prompt(items, multihop=...)`). Trộn bằng `random.Random(42)`, rồi chia lô `--batch-size` sao cho **không lô nào có hai câu trả lời cho cùng một câu hỏi** (`judge_prompt` sẽ báo lỗi nếu có).
4. **Gọi model:** gói `google-genai`, nhiệt độ 0, yêu cầu trả JSON. Giãn cách tối thiểu 4 giây giữa hai lần gọi (15 lần/phút).
5. **Kiểm tra output:** là mảng JSON; đủ id `"1"`..`"n"`, mỗi id một lần; giá trị nằm trong `JUDGE_LABELS` (câu một bước, trường `nhan`) hoặc `ENTITY_VALUES` và `JUDGE_LABELS` (multi-hop, trường `thuc_the`, `noi_dung`). Sai thì gọi lại cả lô một lần; vẫn sai thì chấm từng câu riêng (lô 1 câu). Mọi lần gọi đều tính vào `--max-calls`.
6. **Nhãn cuối:** câu một bước lấy `nhan`; câu multi-hop dùng `multihop_label(thuc_the, noi_dung)`.
7. **Ghi kết quả:** `outputs/judge/<cấu hình>_<split>.jsonl`, mỗi dòng: `question_idx`, `config`, `label` (`DUNG` / `MOT_PHAN` / `SAI`), `ly_do`, `judge_version`; multi-hop thêm `thuc_the`, `noi_dung`. Đủ một dòng cho mỗi dòng của file đầu vào, kể cả câu lấy từ cache.

### Thiết kế để test được

Tách phần gọi API ra một hàm truyền vào, như `src/llm.py` làm với `backend`:

```python
def judge_items(items: list[dict], call: Callable[[str], str], batch_size: int, max_calls: int, cache_path) -> dict[str, dict]
    # items: question_idx, question, reference, prediction (+ hidden_entity nếu multi-hop).
    # call: nhận prompt, trả chuỗi output của model. Trong test dùng hàm giả.
```

### Test bắt buộc (`tests/test_judge_runner.py`, không gọi API)

1. Xếp lô: 3 cấu hình cùng 4 câu hỏi, cỡ lô 3, không lô nào trùng câu hỏi; mọi câu trả lời đều được xếp.
2. Cache: hai cấu hình có câu trả lời giống hệt chỉ tạo một lần gọi; chạy lại lần hai không gọi thêm.
3. Output hỏng (thiếu id, nhãn lạ, không phải JSON): gọi lại cả lô một lần rồi chấm từng câu; đếm đúng số lần gọi.
4. `--max-calls` đạt ngưỡng thì dừng, câu chưa chấm không bị ghi nhãn giả.
5. Câu trả lời rỗng ra `SAI` không gọi hàm `call`.
6. Multi-hop: nhãn cuối đúng theo bảng `multihop_label`.

### Sau khi viết xong (19/12 – 20/12)

1. **Thử trên 20 câu của P4/N2:** chấm cùng 20 câu với cỡ lô 1 và cỡ lô 10 (khoảng 22 lần gọi). So với nhãn chấm tay bằng `cohen_kappa` (N6 của Nhật) và tỉ lệ đồng ý. Nếu cỡ 10 không kém rõ rệt so với cỡ 1 thì giữ cỡ 10; ghi số liệu vào `docs/judge.md`.
2. **Chấm mọi baseline:** val (B0, B1, B2, B2-10, Bstar: 500 câu trả lời), test (B0, B1, B2, B2-10, Bstar: 2.000; B2-10 đã chạy đủ 400 câu ở bước 5, chấm hết dù so với Full-10 chỉ cần 200), multi-hop (6 cấu hình × 180 = 1.080). Khoảng 3.600 câu trả lời, ở cỡ lô 10 là khoảng 360 lần gọi, vừa trong một ngày hạn mức.
3. Đưa `outputs/judge/` và `outputs/judge_cache.sqlite` lên Drive `outputs/`.
