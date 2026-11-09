# ENVIRONMENT - MOI TRUONG CHAY

**Cap nhat:** 2026-11-09
**Trang thai:** Moi truong local va Colab da co; Kaggle preparation/training dang cho chay xac nhan.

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

## 4. Chi tiet training va reproducibility

- Dataset chinh: Kaggle Otoscopic Image Dataset.
- Raw data khong commit; processed data nam trong `data/processed_kaggle/`.
- Moi run phai ghi `run.log`, `config.json`, checkpoint va metrics vao `runs/<model>_<seed>/`.
- Tốc độ và VRAM cần đo lại trên Kaggle sau khi chạy; không dùng số liệu Figshare cũ làm estimate chính.

## 5. Luu y

- Pre-trained weights ConvNeXt-Tiny tải từ HF Hub lần đầu; cần internet hoặc cache hợp lệ.
- Nếu hết VRAM: giảm batch size hoặc bật mixed precision theo config.
- Ngoài Google Colab chính thức, `google.colab.drive.mount()` có thể lỗi credential propagation; dùng dataset path đã mount sẵn hoặc upload/copy vào runtime.

## 6. Notebook kernel

- Local: kernel **`venv-dl`** trỏ `.venv\Scripts\python.exe`.
- Colab: clone branch `feature/colab-reproducible`, sau đó chạy notebook `notebooks/colab/train_colab.ipynb`.
- Nếu máy khác cần đăng ký lại:

```powershell
.venv\Scripts\python.exe -m ipykernel install --user --name venv-dl --display-name "Python 3.11 (venv DL)"
```
