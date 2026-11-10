# 📁 CONNECTION INFORMATION — ĐỀ TÀI 6: CONVNEXT-TINY + FUSION

**Cập nhật:** 2026-10-27 11:30 GMT+7

> ⚠️ File này KHÔNG chứa secret. Nếu có token (HF Hub) → đặt ngoài repo, ví dụ `C:\Users\PC\.openclaw\workspace\secrets\` và gitignore.

---

## 1. Đường dẫn dữ liệu

| Thành phần | Đường dẫn |
|---|---|
| Root đồ án | `D:\Master Exers\Deep Learning\` |
| Dataset thô Kaggle (Local) | `datasets\Kaggle\Otoscopic Image Dataset\` hoặc `data\raw_kaggle\Otoscopic Image Dataset\` |
| Dataset chuẩn hóa | `data\processed_kaggle\images\{train,val,test}\<class>\` |
| Split metadata | `data\processed_kaggle\splits.csv` |
| Báo cáo chuẩn bị dữ liệu | `data\processed_kaggle\prepare_report.md` |
| Notebooks Local | `notebooks\jupiter\00_setup_and_audit.ipynb` - `05_compare_runs.ipynb` |
| Notebooks Colab | `notebooks\colab\00_setup_and_audit.ipynb` - `05_compare_runs.ipynb` |
| Dataset Figshare/ENTRep | historical/reference only; không dùng pipeline chính |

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

```powershell
# 1. Create normalized Kaggle dataset
python scripts/prepare_data_kaggle.py

# 2. Probe backbone
.venv\Scripts\python.exe -m src.probe_backbone

# 3. Train/evaluate A/B/C
.venv\Scripts\python.exe scripts\run_all.py

# Or run models separately
.venv\Scripts\python.exe -m src.train --model a --seed 42
.venv\Scripts\python.exe -m src.train --model b --seed 42
.venv\Scripts\python.exe -m src.train --model c --seed 42
.venv\Scripts\python.exe -m src.evaluate --model a --seed 42

# Resume after interruption
.venv\Scripts\python.exe -m src.train --model a --seed 42 --resume

# Colab notebook: notebooks\colab\train_colab.ipynb
# Extension/local Jupyter: do not call drive.mount(); set RAW_DATA to mounted dataset path.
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

| Remote | `https://github.com/StreetParkourZombie/ConvNeXt-Ear_Endoscopy-Training.git` |
| Branch reproducible | `feature/colab-reproducible` |
| Branch chính | `main` |
| License | `LICENSE` — MIT |
| Ignore policy | raw data, `.venv/`, checkpoints `.pt` không push; metadata run được giữ |

- Colab notebook clone branch reproducible, không phụ thuộc code copy thủ công.
- `drive.mount` lỗi `MessageError`/`FAILED_PRECONDITION` trên extension vì thiếu credential propagation; dùng path đã mount sẵn.
