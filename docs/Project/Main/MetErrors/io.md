# 🐛 PROBLEMS MET & SOLUTIONS — I/O

**Cập nhật:** 2026-11-12 00:10 GMT+7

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

## 7. Colab credential propagation

`google.colab.drive.mount()` yêu cầu official Colab runtime. Chạy từ VS Code/Jupyter extension có thể trả:

```text
MessageError: Failed to issue request ... credential-propagation:enable
FAILED_PRECONDITION
```

Đây là giới hạn runtime, không phải lỗi dataset. Dùng raw dataset path đã mount sẵn, đặt `RAW_DATA`, rồi chạy các cell prepare/train. Official Colab vẫn dùng mount + auto-discovery.

## 8. `git push` bị reject — hai lịch sử không liên quan (unrelated histories)

- **Vấn đề:** `git push origin -u main` → `! [rejected] main -> main (fetch first)` rồi `(non-fast-forward)` dù local không thiếu commit. `git merge` với branch khác báo `Already up to date`.
- **Nguyên nhân:** repo tạo trên GitHub kèm "Initial commit" tự động (chỉ chứa `LICENSE`, committer = GitHub) — **root commit riêng, không chung tổ tiên** với local commit đầu (local cũng root commit orphan). `git merge-base` rỗng → 2 lịch sử độc lập → push bị từ chối.
- **Chẩn đoán:**
  ```powershell
  git fetch origin
  git merge-base main origin/main          # rỗng → unrelated histories
  git diff --name-status origin/main main  # remote chỉ khác LICENSE
  ```
- **Giải pháp:** hợp 2 lịch sử rồi push (không cần force):
  ```powershell
  git pull origin main --allow-unrelated-histories --no-edit
  git push -u origin main
  ```
- **Kết quả:** `LICENSE` (21 dòng, MIT) merge vào local, không conflict; push thành công `c40fbc5..d553539 main -> main`.
- **⚠️ Không dùng `git push --force` khi remote có commit local không có** — sẽ xóa lịch sử remote (mất `LICENSE`), nhất là repo shared.

## 9. `git add -A scripts` quét 35 file không liên quan vào commit

- **Vấn đề:** `git add -A scripts` trong commit `4b91c93` kéo theo 35 file research tạm (`check_*.py`, `search_*.py`, `download_*.py`, `verify_dois.py`…) chưa từng track. Commit đúng phần logic (2 file) nhưng diff phình 1218 dòng.
- **Nguyên nhân:** dùng `-A` trên cả thư mục thay vì liệt kê đường dẫn cụ thể. Thư mục `scripts/` có nhiều file scratch tích tụ từ các phiên trước.
- **Giải pháp:** `git add scripts/prepare_data_kaggle.py scripts/generate_jupiter_notebooks.py` — chỉ định rõ từng file. Trước khi commit, luôn xem `git status --short` và `git diff --cached --stat`.
- **Bài học:** `git add -A <dir>` = "add mọi thứ chưa track trong dir". Không bao giờ dùng khi thư mục có file scratch.