# ⚙️ ENVIRONMENT — MÔI TRƯỜNG CHẠY THẬT

**Cập nhật:** 2026-10-27 01:35 GMT+7
**Trạng thái:** ổn định — 3 models đã train + evaluate test xong (GPU giải phóng).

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
| matplotlib | 3.11.2 |
| Pillow | 12.3.0 |
| numpy | 2.4.6 |

> Python hệ thống là 3.14.5 — **không dùng cho torch** (chưa hỗ trợ). Chỉ dùng cho `scripts/prepare_data.py` (PIL).

## 3. Kiểm tra GPU

```powershell
.venv\Scripts\python.exe -c "import torch;print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"
# → True NVIDIA GeForce RTX 4050 Laptop GPU
```

## 4. Chi tiết training speed

- Model A: ~115s/epoch trên RTX 4050 (356 ảnh train, batch 16, 224px).
- 50 epochs ≈ 1.5–2 giờ / model.

## 5. Lưu ý

- Pre-trained weights ConvNeXt-Tiny tải từ HF Hub lần đầu (~110MB) → lưu cache tại `%LOCALAPPDATA%` (huggingface hub).
- Nếu hết VRAM: giảm batch 16 → 8.

## 6. Notebook kernel

- Kernel Jupyter **`venv-dl`** trỏ thẳng `.venv\Scripts\python.exe` (Python 3.11.15 + torch 2.11).
- Đã đăng ký vào `%USERPROFILE%\.ipykernels\` và pin sẵn trong metadata mọi notebook (`notebooks\01..05`, `results_analysis.ipynb`).
- Nếu máy khác cần đăng ký lại:

```powershell
.venv\Scripts\python.exe -m ipykernel install --user --name venv-dl --display-name "Python 3.11 (venv DL)"
```

- Đừng chọn kernel `Python 3 (ipykernel)` mặc định — VS Code trỏ nhầm sang Python 3.14 hệ thống (thiếu torch).
