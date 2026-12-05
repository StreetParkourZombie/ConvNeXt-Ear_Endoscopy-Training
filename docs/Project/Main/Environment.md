# ENVIRONMENT - MOI TRUONG CHAY

> **Trạng thái đã đối chiếu (2026-12-02):** run hiện hành A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Cap nhat:** 2026-11-12
**Trạng thái:** Môi trường local và Colab sẵn sàng. Run hiện hành dùng `data/processed_kaggle/images` (2.100/468/432); A–F đã train/evaluate.

---

## 1. Phần cứng + OS

| Thành phần | Giá trị |
|---|---|
| OS | Windows-11-10.0.26200-SP0 |
| CPU | (chưa capture — i7 laptop) |
| GPU | **NVIDIA GeForce RTX 4050 Laptop — 6.0 GB VRAM** |
| Driver GPU | 610.78 |
| RAM | (chưa capture) |
| Disk D: | ~57 GB trống |

## 2. Python & packages

| Package | Version |
|---|---|
| Python (venv) | 3.11.15 — `D:\Master Exers\Deep Learning\.venv\` |
| torch | 2.11.0+cu128 |
| torchvision | 0.26.0+cu128 |
| timm | 1.0.30 |
| ipykernel | 7.4.0 (kernel `venv-dl`) |
| scikit-learn | 1.9.1 |
| pandas | 3.1.0 |
| streamlit | đã cài trong `.venv`; app chạy cổng 8501 |
| matplotlib | 3.11.2 |
| Pillow | 12.3.0 |
| numpy | 2.4.6 |

> Python hệ thống là 3.14.5 — **không dùng cho torch** (chưa hỗ trợ). Chỉ dùng cho `scripts/prepare_data.py` (PIL).

## 4. Chi tiet training va reproducibility

- Dataset chính cho run hiện tại: `data/processed_kaggle/images` (2.100 train / 468 val / 432 test). Đường dẫn `data/processed_kaggle_v2` (288/62/62) là snapshot lịch sử.
- **Init: from scratch** — `pretrained=False` la mac dinh cua `src/train.py`; `--pretrained` la opt-in, khong dung cho ket qua chinh.
- Moi run phai ghi `run.log`, `config.json`, checkpoint va metrics vao `runs/<model>_<seed>/`.
- Thoi gian train: do lai tren may that; khong dung so lieu Figshare cu lam estimate.

## 5. Luu y

- **Khong can** HF Hub weights cho ket qua chinh (from scratch). Neu bat `--pretrained` thi lan dau tai ~110MB; can internet hoac cache hop le.
- Neu het VRAM (6GB): giam batch size (dang dung 8) hoac bat mixed precision theo config.
- `num_workers=0` trên Windows — dataloader da process gay loi/treo tren Windows.
- Ngoai Google Colab chinh thuc, `google.colab.drive.mount()` co the loi credential propagation; dung dataset path da mount san hoac upload/copy vao runtime.
- **Khong bat vertical flip** khi augment: lat doc dao cau truc giai phau mang nhi (can bua, tam giac sang).

## 6. Notebook kernel

- Local: kernel **`venv-dl`** trỏ `.venv\Scripts\python.exe`.
- Colab: clone branch `feature/colab-reproducible`, sau đó chạy notebook `notebooks/colab/train_colab.ipynb`.
- Nếu máy khác cần đăng ký lại:

```powershell
.venv\Scripts\python.exe -m ipykernel install --user --name venv-dl --display-name "Python 3.11 (venv DL)"
```


## Dataset snapshot của các run hiện tại

Artifacts ghi nhận data root `data/processed_kaggle/images`, split 2.100/468/432. Các đường dẫn v2 và split 288/62/62 trong ghi chú cũ không đại diện cho run hiện tại.
