# 📁 CONNECTION INFORMATION — ĐỀ TÀI 6: CONVNEXT-TINY + FUSION

> **Trạng thái đã đối chiếu (2026-12-02, bổ sung G 2026-12-07):** run A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432; G dùng train `data/augmented_10k` và val/test MAD=1. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Cập nhật:** 2026-11-12 00:10 GMT+7

> ⚠️ File này KHÔNG chứa secret. Nếu có token (HF Hub) → đặt ngoài repo, ví dụ `C:\Users\PC\.openclaw\workspace\secrets\` và gitignore.

---

## 1. Đường dẫn dữ liệu

| Thành phần | Đường dẫn |
|---|---|
| Root đồ án | `D:\Master Exers\Deep Learning\` |
| Dataset thô Kaggle (Local) | `datasets\Kaggle\Otoscopic Image Dataset\` hoặc `data\raw_kaggle\Otoscopic Image Dataset\` |
| Dataset trong run đã xác minh | `data\processed_kaggle\images\{train,val,test}\<class>\` (2.100/468/432) |
| Snapshot v2 lịch sử | `data\processed_kaggle_v2\...` — không đại diện run hiện tại; kiểm tra config trước dùng |
| Split metadata | `data\processed_kaggle_v2\splits.csv` |
| Báo cáo chuẩn bị dữ liệu | `data\processed_kaggle_v2\prepare_report.md` |
| Run archive (split leak) | `runs\_archive_leaky_split\` — chỉ đối chiếu, không trích dẫn |
| Notebooks Local | `notebooks\jupiter\00_setup_and_audit.ipynb` - `05_compare_runs.ipynb` |
| Notebooks Colab | `notebooks\colab\00_setup_and_audit.ipynb` - `05_compare_runs.ipynb` |
| Notebook generator (nguồn) | `scripts\generate_jupiter_notebooks.py` |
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
# 1. Create normalized Kaggle dataset (cluster qua 6 bien doi dihedral)
python scripts/prepare_data_kaggle.py --threshold 6.0 --out data/processed_kaggle_v2

# 2. Probe backbone
.venv\Scripts\python.exe -m src.probe_backbone

# 3. Train/evaluate A/B/C — PHẢI trỏ split sạch v2
.venv\Scripts\python.exe scripts\run_all.py

# Or run models separately (from scratch, không --pretrained)
.venv\Scripts\python.exe -m src.train --model a --seed 42 --data-root data/processed_kaggle_v2/images
.venv\Scripts\python.exe -m src.train --model b --seed 42 --data-root data/processed_kaggle_v2/images
.venv\Scripts\python.exe -m src.train --model c --seed 42 --data-root data/processed_kaggle_v2/images
.venv\Scripts\python.exe -m src.evaluate --model a --seed 42 --data-root data/processed_kaggle_v2/images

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

- `scripts\prepare_data.py` chỉ cần PIL + numpy — chạy bằng python hệ thống được.
- `src\*.py` cần venv 3.11 (torch/timm).
- HF Hub pretrained weights tải lần đầu (~110MB) — **không cần** với kết quả chính, vì mặc định train from scratch (`pretrained=False`).
- **Split `data\processed_kaggle` cũ còn leak dihedral** — xem [MetErrors/datasets.md mục 13](MetErrors/datasets.md#13-rò-rỉ-tầng-sâu-hơn-dataset-chỉ-có-484-ảnh-gốc-mỗi-ảnh-nhân-6-bản-dihedral).

| Remote | `https://github.com/StreetParkourZombie/ConvNeXt-Ear_Endoscopy-Training.git` |
| Branch reproducible | `feature/colab-reproducible` |
| Branch chính | `main` |
| License | `LICENSE` — MIT |
| Ignore policy | raw data, `.venv/`, checkpoints `.pt` không push; metadata run được giữ |

- Colab notebook clone branch reproducible, không phụ thuộc code copy thủ công.
- `drive.mount` lỗi `MessageError`/`FAILED_PRECONDITION` trên extension vì thiếu credential propagation; dùng path đã mount sẵn.


## Trạng thái data/run hiện tại

Run artifacts xác nhận dataset root `data/processed_kaggle/images`, split 2.100/468/432. Các hướng dẫn cũ trỏ `data/processed_kaggle_v2` với 288/62/62 là thông tin lịch sử, không khớp các run hiện tại. Kiểm tra `config.json` của từng run trước khi tái lập.

Figshare là bộ kiểm chứng ngoài nguồn, 160 ảnh / 4 lớp trong `datasets/Figshare/Testing`. Kết quả A–F theo MAD=1..6 nằm ở `logs/backup/figshare_all_mad_all_models.csv`; script tương ứng là `scripts/eval_figshare_all_mad_all_models.py`.

## Model G — connection information (2026-12-07)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G; chưa xác nhận ablation gate/no-JS.

- Train: `data/augmented_10k/train`; val/test: `data/processed_kaggle/images/{val,test}`; 5 lớp.
- CLI: `python -m src.train --model g --data-root data\processed_kaggle\images --train-root data\augmented_10k ...`.
- Figshare 4 lớp: artifact G MAD=1..6 nằm ở `logs/test/figshare_all_mad_all_models_test.csv`.
