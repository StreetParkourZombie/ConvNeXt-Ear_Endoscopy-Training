# 🔌 PLATFORM APIS — HF HUB & TIMM ĐÃ DÙNG

**Cập nhật:** 2026-10-27 01:35 GMT+7

Tài liệu ghi lại các API thực tế đã dùng, để không phải mò lại.

---

## 1. timm

### 1.1 Tạo model ConvNeXt-Tiny pretrained

```python
from timm import create_model
model = create_model("convnext_tiny", pretrained=True, num_classes=0)
# num_classes=0 → chỉ lấy backbone (feature extractor), không head
backbone.num_features  # 768
```

- Weights tải từ HF Hub lần đầu (~110MB) → lưu cache `%LOCALAPPDATA%\huggingface\hub`.
- Không cần token công khai, nhưng set `HF_TOKEN` nếu bị rate limit.

### 1.2 Các thành phần backbone

```python
model.stem          # stem
model.stages        # list 4 ConvNeXtStage
model.forward_features(x)  # stem → stages → norm_pre, trả [B, 768, 7, 7]
```

⚠️ **Không có `model.norm`** trong timm 1.0.30 (bản cũ có). Dùng `forward_features`.

### 1.3 Shapes (đã probe, input 224×224)

| Block | Shape |
|---|---|
| stem | (B, 96, 56, 56) |
| stage1 | (B, 96, 56, 56) |
| stage2 | (B, 192, 28, 28) |
| stage3 | (B, 384, 14, 14) |
| stage4 | (B, 768, 7, 7) |

## 2. HuggingFace Hub (pretrained weights)

| Thông tin | Giá trị |
|---|---|
| Model repo | `timm/convnext_tiny.fb_in22k_ft_in1k` (timm tải ngầm) |
| Download | tự động qua `create_model(pretrained=True)` |
| Cache | `%LOCALAPPDATA%\huggingface\hub\` |
| Lỗi thường gặp | `HF_TOKEN` chưa set nếu bị rate limit → set env `HF_TOKEN` |

## 3. torch / torchvision

| API | Ghi chú |
|---|---|
| `torch.optim.AdamW` | lr 1e-4, wd 5e-4 |
| `torch.optim.lr_scheduler.SequentialLR` | LinearLR(warmup 5) → CosineAnnealingLR(45) |
| `torch.utils.data.DataLoader` | workers 2, pin_memory |
| `torchvision.datasets.ImageFolder` | đọc `split/class/*.jpg` |
| `torchvision.transforms` | Resize/RandomResizedCrop/Flip/Rotate/ColorJitter/Normalize |

## 4. Gotcha

- `F.softmax(param, dim=0)` lỗi trên torch 2.11 → dùng `torch.softmax(t.view(-1), 0)`.
- `ImageFolder` cần cấu trúc `root/<class>/image.jpg` — đã chuẩn bị sẵn.
- Pretrained weights chỉ tải 1 lần; offline sau đó.

## 5. ipykernel (Jupyter notebooks)

```powershell
.venv\Scripts\python.exe -m ipykernel install --user --name venv-dl --display-name "Python 3.11 (venv DL)"
```

- Kernel `venv-dl` trỏ `.venv` (Python 3.11 + torch) — đã pin sẵn trong mọi notebook.
- VS Code mở notebook có thể trỏ nhầm sang kernel `Python 3 (ipykernel)` = Python 3.14 hệ thống (thiếu torch) → chọn lại `venv-dl`.