# 📁 CONNECTION INFORMATION — ĐỀ TÀI 6: CONVNEXT-TINY + FUSION

**Cập nhật:** 2026-10-27 11:30 GMT+7

> ⚠️ File này KHÔNG chứa secret. Nếu có token (HF Hub) → đặt ngoài repo, ví dụ `C:\Users\PC\.openclaw\workspace\secrets\` và gitignore.

---

## 1. Đường dẫn dữ liệu

| Thành phần | Đường dẫn |
|---|---|
| Root đồ án | `D:\Master Exers\Deep Learning\` |
| Dataset thô Figshare | `datasets\FigShare\data\Datos\{Training-validation,Testing}\<class>\*.jpg` |
| Dataset thô ENTRep | `datasets\Challenge@VNUHCM-US\data\{images,data.json}` |
| Dataset sạch (đã dedupe + split) | `data\processed\images\{train,val,test}\<class>\` |
| Split metadata | `data\processed\splits.csv` |
| Báo cáo chuẩn bị dữ liệu | `data\processed\prepare_report.md` |

## 2. Environment

| Thành phần | Giá trị |
|---|---|
| Python | 3.11.15 (venv) |
| Venv | `D:\Master Exers\Deep Learning\.venv\` |
| GPU | NVIDIA GeForce RTX 4050 Laptop — 6GB VRAM |
| Driver | 610.78 |
| torch | 2.11.0+cu128 |
| torchvision | 0.26.0+cu128 |
| timm | 1.0.30 |
| ipykernel | 7.4.0 (kernel `venv-dl`) |
| Khác | scikit-learn 1.9.1, pandas, matplotlib, Pillow |

> Python 3.14 hệ thống (`C:\Users\PC\AppData\Local\Python`) KHÔNG dùng được vì torch chưa hỗ trợ → luôn chạy bằng `.venv\Scripts\python.exe`.

## 3. Cách chạy lại pipeline từ đầu

```powershell
cd "D:\Master Exers\Deep Learning"

# 1. (Tùy chọn) tái tạo dataset sạch
python scripts/prepare_data.py            # dùng python 3.14 có sẵn (chỉ cần PIL)

# 2. Probe backbone (kiểm tra shape theo timm version)
.venv\Scripts\python.exe -m src.probe_backbone

# 3. Train 3 thí nghiệm + evaluate
.venv\Scripts\python.exe scripts\run_all.py

# hoặc từng bước:
.venv\Scripts\python.exe -m src.train --model a --seed 42
.venv\Scripts\python.exe -m src.train --model b --seed 42
.venv\Scripts\python.exe -m src.train --model c --seed 42
.venv\Scripts\python.exe -m src.evaluate --model a --seed 42

# 3b. Train tiếp tục sau khi tắt máy giữa chừng:
.venv\Scripts\python.exe -m src.train --model a --seed 42 --resume

# 4. Cách notebook (thay thế CLI): mở notebooks\01..05 + results_analysis.ipynb
#    kernel: Python 3.11 (venv DL) — đã pin sẵn trong metadata mỗi file.
```

## 4. Output runs

| File | Ý nghĩa |
|---|---|
| `runs\a_42\best.pt` | checkpoint tốt nhất theo val macro-F1 |
| `runs\a_42\last.pt` | state mới nhất (weights+optimizer+scheduler) — cho `--resume` |
| `runs\a_42\history.json` | epoch logs (loss, acc, val f1) |
| `runs\a_42\progress.json` | tiến độ: epoch, best F1, patience_left |
| `runs\a_42\config.json` | hyperparams đã dùng |
| `runs\a_42\test_result.json` | kết quả test + latency + params |

## 5. Chú ý

- `scripts\prepare_data.py` chỉ cần PIL — chạy bằng python hệ thống được.
- `src\*.py` cần venv 3.11 (torch/timm).
- HF Hub pretrained weights tải lần đầu (~110MB) — cần mạng; có thể set `HF_TOKEN` nếu bị rate limit.

## 6. Git / GitHub

| Thành phần | Giá trị |
|---|---|
| Remote | `https://github.com/StreetParkourZombie/ConvNeXt-Ear_Endoscopy-Training.git` |
| Branch chính | `main` (đã `-u` track `origin/main`) |
| License | `LICENSE` — MIT (từ initial commit GitHub) |
| Policy ignore | `.venv/`, `datasets/`, `runs/**/*.pt` bị chặn; `runs/**/*.json|csv|png` giữ (xem [.gitignore](../../../../.gitignore)) |

- Push: `git push` (upstream đã set).
- Nếu push bị reject do unrelated histories → xem [MetErrors/io.md](MetErrors/io.md) #8 (`--allow-unrelated-histories`).
