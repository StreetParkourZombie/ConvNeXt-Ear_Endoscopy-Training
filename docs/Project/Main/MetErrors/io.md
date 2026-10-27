# 🐛 PROBLEMS MET & SOLUTIONS — I/O

**Cập nhật:** 2026-10-27 01:35 GMT+7

---

## 1. UnicodeEncodeError 'charmap' khi in tiếng Việt

- **Vấn đề:** script in ký tự tiếng Việt (`ở`, `được`…) ra stdout PowerShell → `UnicodeEncodeError: 'charmap' codec can't encode character`.
- **Xảy ra:** `autorun_bc.py` (print log tiếng Việt), đọc `data.json` in ra console.
- **Giải pháp:**
  - Script nền: chỉ in **ASCII** (bỏ dấu).
  - Hoặc set `$env:PYTHONIOENCODING="utf-8"` trước khi chạy.
  - Hoặc ghi log ra file UTF-8 thay vì stdout.

## 2. PowerShell không hiểu `--version` sau `&` gọi exe

- **Vấn đề:** `& ".venv\Scripts\python.exe" --version` → PowerShell báo lỗi cú pháp (toán tử `--`).
- **Giải pháp:** `& ".venv\Scripts\python.exe" --version` viết thành `& ".venv\Scripts\python.exe" --version` — thực ra phải đặt cờ sau dấu cách đúng; dùng `cmd /c` không khuyến khích; đơn giản nhất: gọi trực tiếp `.venv\Scripts\python.exe --version` không cần `&`.

## 3. Path có dấu tiếng Việt (Đăng kí đề tài.xlsx)

- **Vấn đề:** `openpyxl.load_workbook('docs/Project/About/Dang kí đề tài.xlsx')` — tên file thật là `Đăng kí đề tài.xlsx` (chữ Đ hoa, dấu), gõ thiếu dấu → FileNotFoundError.
- **Giải pháp:** dùng `glob.glob('docs/Project/About/*.xlsx')` để không phụ thuộc tên chính xác.

## 4. Tải torch từ PyPI mặc định (CPU) — lãng phí

- **Vấn đề:** pip install torch mặc định tải bản CPU (không dùng GPU).
- **Giải pháp:** `--index-url https://download.pytorch.org/whl/cu128` → torch 2.11.0+cu128.
- **Lưu ý:** bản cu128 ~2.6GB, tải lâu; cache pip ~2.8GB.

## 5. HF Hub tải weights lần đầu

- **Vấn đề:** lần đầu `create_model(pretrained=True)` tải ~110MB từ HF Hub; không có token → rate limit có thể xảy ra.
- **Giải pháp:** set `HF_TOKEN` nếu lỗi; hoặc chờ retry.

## 6. Ghi chú chạy nền + log

- **Vấn đề:** exec chạy nền (background) không tự in output khi dùng PowerShell pipe `2>&1` bị nuốt.
- **Giải pháp:** dùng `process log/poll` để đọc; hoặc redirect ra file log (`> runs/a_42/train.log 2>&1`).

## 7. Jupyter kernel cwd sai — `The system cannot find the path specified`

- **Vấn đề:** kernel notebook từ VS Code khởi động với cwd `C:\` (không phải project root) → mọi relative path (`scripts/...`, `Path.cwd()/src`) fail.
- **Giải pháp:** mọi notebook dùng path tuyệt đối + hardcoded fallback root `Path(r"D:\Master Exers\Deep Learning")`; không dựa `cwd`.
- **Kết quả:** notebook chạy ổn định dù kernel start từ thư mục bất kỳ.