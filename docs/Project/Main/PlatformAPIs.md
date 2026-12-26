# 🔌 PLATFORM APIS — HF HUB & TIMM ĐÃ DÙNG

> **Trạng thái đã đối chiếu (2026-12-02, bổ sung G 2026-12-07):** run A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432; G dùng train `data/augmented_10k` và val/test MAD=1. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Cập nhật:** 2026-11-12 00:10 GMT+7

Tài liệu ghi lại các API thực tế đã dùng, để không phải mò lại.

---

## 1. timm

### 1.1 Tạo model ConvNeXt-Tiny

```python
from timm import create_model
# KẾT QUẢ CHÍNH: from scratch
model = create_model("convnext_tiny", pretrained=False, num_classes=0)
# num_classes=0 → chỉ lấy backbone (feature extractor), không head
backbone.num_features  # 768
```

> `pretrained=False` là mặc định của `src/train.py`. `--pretrained` là opt-in, **không** dùng cho kết quả chính.
> Với `pretrained=True`: weights tải từ HF Hub lần đầu (~110MB) → cache `%LOCALAPPDATA%\huggingface\hub`. Không cần token công khai, nhưng set `HF_TOKEN` nếu bị rate limit.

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

## 2. HuggingFace Hub (chỉ khi opt-in pretrained)

| Thông tin | Giá trị |
|---|---|
| Model repo | `timm/convnext_tiny.fb_in22k_ft_in1k` (timm tải ngầm) |
| Download | tự động qua `create_model(pretrained=True)` — **không dùng cho kết quả chính** |
| Cache | `%LOCALAPPDATA%\huggingface\hub\` |
| Lỗi thường gặp | `HF_TOKEN` chưa set nếu bị rate limit → set env `HF_TOKEN` |

## 3. torch / torchvision

| API | Ghi chú |
|---|---|
| `torch.optim.AdamW` | lr 1e-4, wd 5e-4 |
| `torch.optim.lr_scheduler.SequentialLR` | LinearLR(warmup 5) → CosineAnnealingLR(45) |
| `torch.utils.data.DataLoader` | **workers 0** (Windows), pin_memory |
| `torchvision.datasets.ImageFolder` | đọc `split/class/*.jpg` |
| `torchvision.transforms` | Resize/RandomResizedCrop/HFlip/Rotate ±12°/ColorJitter/Normalize — **không VFlip** |
| `numpy` (near-dup) | `np.rot90`, `a[:, ::-1]`, `a[::-1, :]` cho 6 biến đổi dihedral |
| `sklearn.metrics` | `f1_score(average="macro")`, `ConfusionMatrixDisplay` (không dùng seaborn) |

## 4. Gotcha

- `F.softmax(param, dim=0)` lỗi trên torch 2.11 → dùng `torch.softmax(t.view(-1), 0)`.
- `ImageFolder` cần cấu trúc `root/<class>/image.jpg` — đã chuẩn bị sẵn.
- Pretrained weights chỉ tải 1 lần; offline sau đó. Không cần nếu from scratch.
- `model.norm` không tồn tại trong timm 1.0.30 → dùng `model.forward_features(x)`.
- **`arr[:, ::-1]` trên mảng đã flatten = rot180, không phải hflip.** Phải `reshape(64, 64)` rồi `[:, ::-1]`. Xem [MetErrors/python.md mục 19](MetErrors/python.md).
- So MAD toàn cặp N≈3000: **không** broadcast 3 chiều (cần ~137 GB). Dùng `d2 = |a|² + |b|² − 2ab` theo block. Xem [MetErrors/python.md mục 18](MetErrors/python.md).

## 5. ipykernel (Jupyter notebooks)

```powershell
.venv\Scripts\python.exe -m ipykernel install --user --name venv-dl --display-name "Python 3.11 (venv DL)"
```

- Kernel `venv-dl` trỏ `.venv` (Python 3.11 + torch) — đã pin sẵn trong mọi notebook.
- VS Code mở notebook có thể trỏ nhầm sang kernel `Python 3 (ipykernel)` = Python 3.14 hệ thống (thiếu torch) → chọn lại `venv-dl`.

## Cập nhật 2026-12-05

- `src.common.transforms.eval_transforms(224)` là transform chuẩn cho evaluation và app demo: Resize 256 + CenterCrop 224 + normalize ImageNet. Không dùng `T.Resize((224,224))` cho kết quả chính.
- `sklearn.metrics.f1_score(average="macro", labels=allowed)` + `confusion_matrix(..., labels=allowed)` được dùng trong `scripts/eval_figshare_all_mad_all_models.py`; `allowed` là 4 lớp chung, bỏ AOM.
- Streamlit: thay `use_container_width=True` bằng `width="stretch"` cho `st.image`, `st.bar_chart`, `st.dataframe` (API mới).
- Verify app headless: `streamlit.testing.v1.AppTest` + gọi trực tiếp `app.inference_d`. Chrome DevTools không khả dụng trong môi trường này (`DevToolsActivePort` thiếu).

## Model G — public surface (2026-12-14)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G; chưa xác nhận ablation gate/no-JS.

- `ConvNeXtResNetUncertaintyFusion(num_classes=5, dropout=0.2, pretrained=False, dim=256, js_mode='js_as_modulator', lambda_js=0.25)` là signature class; constructor vẫn giữ `js_as_modulator` (gate 518) để tương thích legacy. Train/run mới qua CLI dùng `--js-mode js_as_feature` mặc định (gate 519). `none` (gate 518) dùng cho ablation; `js_as_modulator` cộng `+lambda_js*JS` vào logit semantic và `-lambda_js*JS` vào logit texture trước softmax. `js_divergence` per-sample, clamp xác suất để tránh `log(0)`. `config.json` ghi rõ `js_mode`.
- `forward(x)` hoặc `forward(x, return_aux=True)`.
- `set_temperatures(gate_branch, classifier)` dùng sau calibration. `collect` chia logits nhánh cho `gate_branch_temperature` và logits classifier cho `classifier_temperature`; branch T đọc từ checkpoint, không fit gate temperature, chỉ fit classifier T rồi set cả hai.
- Không HTTP API; dùng CLI `src.train`, `src.evaluate`, `src.calibrate_g`.
