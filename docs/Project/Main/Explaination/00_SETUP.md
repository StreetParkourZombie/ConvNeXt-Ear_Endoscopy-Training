# 00 — SETUP & MÔI TRƯỜNG

**Cập nhật:** 2026-10-26 00:30 GMT+7

## 🎯 Mục tiêu

Dựng môi trường huấn luyện cục bộ với GPU cho pipeline ConvNeXt-Tiny.

## BƯỚC 1: VENV PYTHON 3.11

Python hệ thống là 3.14 — **torch chưa hỗ trợ**. Tạo venv riêng bằng uv:

```powershell
cd "D:\Master Exers\Deep Learning"
uv venv .venv --python 3.11
```

## BƯỚC 2: CÀI PACKAGES

```powershell
.venv\Scripts\python.exe -m pip install --upgrade pip

# torch bản CUDA 12.8 (khớp driver 610.78)
.venv\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128

.venv\Scripts\python.exe -m pip install timm scikit-learn matplotlib pandas tqdm pillow
```

> Nếu không có uv: `C:\Users\PC\.local\bin\python3.11.exe -m venv .venv`

## BƯỚC 3: XÁC MINH GPU

```powershell
.venv\Scripts\python.exe -c "import torch;print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
# → 2.11.0+cu128 True NVIDIA GeForce RTX 4050 Laptop GPU
```

## BƯỚC 4: KIỂM TRA BACKBONE

```powershell
.venv\Scripts\python.exe -m src.probe_backbone
```

Kỳ vọng:
```
stem      -> (2, 96, 56, 56)
stage1    -> (2, 96, 56, 56)
stage2    -> (2, 192, 28, 28)
stage3    -> (2, 384, 14, 14)
stage4    -> (2, 768, 7, 7)
forward_features -> (2, 768, 7, 7)
```

> ⚠️ timm 1.0.30: không có `model.norm`; `forward_features()` đã gồm norm_pre.

## TROUBLESHOOTING

| Lỗi | Cách xử lý |
|---|---|
| `ModuleNotFoundError: No module named 'torch'` | Đang chạy python 3.14 → dùng `.venv\Scripts\python.exe` |
| `AttributeError: 'ConvNeXt' object has no attribute 'norm'` | Dùng `forward_features()` thay vì `model.norm` |
| `softmax() received an invalid combination of arguments` | `torch.softmax(w.view(-1), 0)` thay `F.softmax(w, dim=0)` |
| HF Hub rate limit | Set env `HF_TOKEN` |
| UnicodeEncodeError khi in tiếng Việt trong script nền | Chỉ in ASCII trong script autorun |

## CHECKLIST

- [x] venv 3.11 hoạt động
- [x] torch 2.11.0+cu128 + GPU True
- [x] timm 1.0.30 + probe backbone OK
- [x] dataset + transforms + metrics import OK