# Quy trình làm việc

Việc của từng người: `phan_cong.md`. Kế hoạch: `experiment_plan.md`, `plan_giai_doan_1.md`.

## 1. Chuẩn bị (làm một lần)

```bash
git clone https://github.com/tuan0306/vimedqa-claims.git
cd vimedqa-claims
uv venv .venv
.venv\Scripts\activate          # Windows
uv pip install -r requirements.txt
pytest                          # phải chạy được
```

- Chưa có `uv` thì cài theo hướng dẫn ở trang chủ của uv.
- Tài khoản Kaggle **xác minh số điện thoại** (chưa xác minh thì không bật được GPU).
- Tuấn mời mọi người vào repo GitHub và thư mục Google Drive chung.

## 2. Mỗi việc là một Issue

- Tuấn tạo **một GitHub Issue cho mỗi mã việc** trong `phan_cong.md` (P1, Đ3, N2…). Tiêu đề: `[P1] data.py: tải, lấy mẫu, chia đoạn`. Gán người làm và hạn.
- Có câu hỏi về việc nào thì **hỏi ngay trong Issue đó**, để mọi trao đổi nằm một chỗ.
- Xong việc thì Issue được đóng (tự động khi PR được merge, xem mục 3).

## 3. Code và báo cáo LaTeX: nhánh + Pull Request

Áp dụng cho mọi thay đổi trong repo: code, test, `report/`, `docs/`.

```bash
git checkout main
git pull                                  # luôn lấy bản mới nhất trước khi bắt đầu
git checkout -b p1-data                   # tên nhánh: <mã việc>-<mô tả ngắn>
# ... làm việc ...
pytest                                    # phải qua trước khi đẩy lên
git add src/data.py tests/test_data.py    # chỉ add file mình sửa, không dùng "git add ."
git commit -m "P1: lấy mẫu phân tầng và chia đoạn"
git push -u origin p1-data
```

Sau đó mở **Pull Request** vào `main` trên GitHub:
- Mô tả: làm gì, chạy thử thế nào, còn gì chưa xong. Ghi `Closes #<số issue>`.
- **Mở PR sớm**, kể cả khi chưa xong (đánh dấu Draft), để Tuấn xem hướng làm từ đầu.
- Tuấn review: góp ý ngay trong PR, người làm sửa rồi push tiếp lên cùng nhánh.
- **Chỉ Tuấn merge.** Không ai push thẳng lên `main`.

**Không bao giờ commit:** dữ liệu (`data/`), kết quả (`outputs/`), token, `kaggle.json`, `.env`. `.gitignore` đã chặn sẵn; nếu `git status` hiện các file này thì dừng lại hỏi.

## 4. Dữ liệu và kết quả: Google Drive + Kaggle Dataset

- Dữ liệu và kết quả **không nằm trong git**.
- **Google Drive chung**, thư mục `vimedqa-claims/`:
  - `data/`: file do `scripts/prepare_data.py` sinh ra (Phong đưa lên sau khi PR P1 được merge);
  - `outputs/`: output của các lần chạy, đặt tên `<cấu hình>_<split>_<ngày>.jsonl`;
  - `cham_tay/`: các Google Sheets chấm tay;
  - `slides/`: slide seminar;
  - `nop_bai/`: file zip nộp cuối kỳ (code, dữ liệu, notebook).
- **Kaggle Dataset chung** (Tuấn quản lý): `data/`, embedding, cache LLM, để các notebook Kaggle đọc trực tiếp.
- File dữ liệu phải sinh lại được bằng script trong repo. Không sửa tay file dữ liệu.

## 5. Chấm tay: Google Sheets

1. Tuấn gửi Sheet mẫu + hướng dẫn chấm, **mỗi người một Sheet riêng**.
2. Chấm độc lập: không bàn với người cùng cặp, không mở Sheet của người kia.
3. Xong thì báo trong Issue. Tuấn tính kappa và chỉ hỏi lại những dòng hai người lệch nhau.

## 6. Chạy hộ trên Kaggle (Đ6)

1. Tuấn gửi link notebook và Kaggle Dataset cần gắn vào.
2. Mở notebook → **Copy & Edit** → bật GPU T4 và Internet → **không sửa code** → **Save Version, chọn Save & Run All**.
3. Chạy xong: tải file trong `/kaggle/working/`, đưa lên Drive `outputs/`, chụp màn hình phần log cuối, báo trong Issue.
4. Lỗi giữa chừng thì chụp lỗi gửi Tuấn, **không tự sửa**.

## 7. Slide

- Google Slides chung. Điền làm, Tuấn góp ý bằng comment. Bản cuối do Tuấn chốt.

## 8. Giao tiếp

- **Nhóm chat:** mỗi tối, mỗi người một tin ngắn:
  > Đã làm: … / Ngày mai: … / Vướng: … (hoặc "không")
- **Vướng quá nửa ngày thì báo ngay**, đừng chờ đến hạn. Nhiều việc phụ thuộc nhau (ví dụ bước 3 của Tuấn cần dữ liệu của Phong).
- **Họp 15 phút mỗi Chủ nhật:** xem tiến độ theo lịch tổng trong `experiment_plan.md`, chốt việc tuần tới.
- Quyết định thay đổi kế hoạch thì Tuấn ghi lại vào `experiment_plan.md`.
