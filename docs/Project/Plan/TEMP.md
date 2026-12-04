# Plan thử ConvNeXt-V2 Tiny — model E

**Mục tiêu:** thêm một baseline mới để so sánh với A (ConvNeXt-T gốc) và D (SGA-Fusion). Chạy thử, không đổi kết quả A/B/C/D hiện có.

**Phạm vi:** thêm model id `e` = `ConvNeXtV2Baseline`: ConvNeXt-V2-Tiny, GAP + head 5 lớp. Không fusion, không attention mới. Giữ nguyên split MAD=1, seed 42, transform, epochs/batch/lr/warmup/patience như A để so sánh công bằng.

---

## 1. Kiểm tra trước khi code

| Mục | Giá trị đã kiểm | Nguồn |
|---|---|---|
| timm trong `.venv` | `1.0.30` | lệnh `import timm; print(timm.__version__)` |
| Model khả dụng | `convnextv2_tiny` nằm trong `timm.list_models("*convnextv2*")` | cùng lệnh trên |
| Cấu hình tiny | `depths=[3,3,9,3]`, `dims=[96,192,384,768]` | [convnextv2.py](file:///d:/Master%20Exers/Deep%20Learning/docs/References/Github/FacebookResearch/ConvNeXt-V2/models/convnextv2.py#L124-L126) |
| Khác biệt chính | block có `GRN` (Global Response Normalization), huấn luyện FCMAE | [README.md](file:///d:/Master%20Exers/Deep%20Learning/docs/References/Github/FacebookResearch/ConvNeXt-V2/README.md#L5-L9) |
| Pretrained trong timm | Có sẵn nhưng **KHÔNG dùng**. Mọi lần chạy `pretrained=False`. | default_cfg + yêu cầu người dùng |
| Params từ `create_model("convnextv2_tiny", pretrained=False, num_classes=0)` | `27,866,496` backbone; model E dự kiến ~27,87M + head | lệnh kiểm tra local |
| `forward_features` trả | tensor `[B,768,7,7]` | lệnh kiểm tra local |
| Có GRN | `stages[0].blocks[0].mlp.grn` tồn tại (`GlobalResponseNorm`) | lệnh kiểm tra local |

> **Quy tắc bắt buộc: KHÔNG dùng pretrained.** Lần chạy nào cũng `pretrained=False`; model class chặn `pretrained=True`. Không dùng weight official, không dùng `--pretrained`.

> Model E là baseline V2: chỉ đo backbone khác. Nếu muốn "V2 + cải tiến D", tạo model F riêng ở bước 6, sau khi E chạy xong.

---

## 2. Thiết kế model E

File mới: `src/models/convnextv2_baseline.py`.

```python
"""Model E — baseline ConvNeXt-V2-Tiny (GAP → classifier)."""
from __future__ import annotations
import torch
from torch import nn
from timm import create_model

BACKBONE = "convnextv2_tiny"

class ConvNeXtV2Baseline(nn.Module):
    def __init__(self, num_classes: int = 5, dropout: float = 0.2,
                 pretrained: bool = False):
        super().__init__()
        self.backbone = create_model(
            BACKBONE, pretrained=pretrained, num_classes=0)
        self.head = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(self.backbone.num_features, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.backbone.forward_features(x)   # [B,768,7,7]
        x = x.mean(dim=(2, 3))                   # [B,768]
        return self.head(x)
```

Smoke test trước khi train:

```powershell
Set-Location 'D:\Master Exers\Deep Learning'
.venv\Scripts\python.exe -c "from src.models.convnextv2_baseline import ConvNeXtV2Baseline; import torch; m=ConvNeXtV2Baseline(num_classes=5); print(m(torch.randn(2,3,224,224)).shape); print(sum(p.numel() for p in m.parameters()))"
```

Kỳ vọng: `(2,5)` và ~27,9M params. Luôn random-from-scratch; model class ném lỗi nếu `pretrained=True`.

---

## 3. Đăng ký vào train/evaluate

`src/train.py`:
- thêm `from models.convnextv2_baseline import ConvNeXtV2Baseline`
- `MODELS["e"] = ConvNeXtV2Baseline`
- đổi docstring đầu: `3 thí nghiệm` → `các thí nghiệm A–E`.

`src/evaluate.py`:
- thêm cùng import
- `MODELS["e"] = ConvNeXtV2Baseline`
- docstring: thêm ví dụ `--model e`.

Không đổi `src/common/*`, không đổi data/transforms.

---

## 4. Lệnh chạy thử

Từ `D:\Master Exers\Deep Learning`:

```powershell
$env:PYTHONIOENCODING='utf-8'
.venv\Scripts\python.exe -m src.train --model e --seed 42 --epochs 30 --batch 8 --lr 1e-4 --wd 5e-4 --warmup 5 --patience 10 --img 224 --workers 0 --tag local_jupyter_e
```

Ghi log:

```powershell
Get-Content runs\e_42_local_jupyter_e\run.log | Tee-Object -FilePath logs\03_train_e.log
.venv\Scripts\python.exe -m src.evaluate --model e --seed 42 --run-dir runs\e_42_local_jupyter_e | Tee-Object -FilePath logs\04_evaluate_e.log
```

Nếu OOM: giữ split/lr/epochs 30, đổi `--batch 4`, ghi rõ vào `config.json` và slide. Không đổi ngưỡng MAD hay tập test. A–D dùng `epochs=30`, `batch=8`, `lr=1e-4`, `warmup=5`. E dùng cùng cấu hình để so sánh công bằng.

Không dùng `--pretrained`. Model E luôn random-from-scratch.

---

## 5. Notebook 03 / 04 / 05

`scripts/generate_jupiter_notebooks.py` cần sửa tối thiểu:

1. `MODEL_CHOICE` comment dòng ~1169: thêm `"e": ConvNeXt-V2 Tiny Baseline`. Notebook hiện đã `EPOCHS = 30`, `BATCH_SIZE = 8` — giữ nguyên; generator dòng ~1170/1171 cũng đã 30/8.
2. `model_map` trong cell "GIẢI PHẪU..." (~1282): thêm `"e": ConvNeXtV2Baseline`, import class. Nhánh visualize E đi theo nhánh `a` (`sample_model.backbone.forward_features` + GAP + head). Giải phẫu block phải chỉ GRN: `sample_model.backbone.stages[0].blocks[0].mlp.grn`.
3. `MODEL_MAP` trong notebook 04 (~1604): thêm `"e": ConvNeXtV2Baseline`.
4. `EVAL_MODEL_TYPE = "e"` để evaluate E; file sinh `logs/04_evaluate_e.log` và `logs/figures/*_evaluate_e.png/json`.
5. `05_compare_runs.ipynb` tự quét `runs/*` + file evaluate → E tự vào bảng so sánh. Kiểm tra cột "Model" hiển thị `E`; nếu parser lấy prefix tên run thì `e_42_...` vẫn ra `E`.

Không cần sinh lại notebook nếu chạy train/evaluate trực tiếp bằng lệnh ở mục 4. Chỉ sinh lại khi muốn notebook hiển thị đúng architecture E.

---

## 6. Cập nhật slide so sánh (sau khi có số liệu)

`scripts/generate_presentation_slides.py`:
- thêm `INTERNAL["e"]`, `TRAIN_VAL["e"]`, `CLINICAL["e"]` từ `logs/04_evaluate_e.log`.
- slide `4.2 (1)`: thêm dòng `E ConvNeXt-V2` vào bảng A/B/C/D/E và KPI. Chú thích nguồn logs.
- slide `4.2 (1b)`: thêm cột E. Table 11×6, vẫn fit 13.333 inch.
- slide `3.3`: thêm một slide cấu trúc E (patch 4×4 → stem → 4 stage có GRN → GAP → head 5 lớp). Không vẽ attention.
- slide `3.4`: cập nhật "bài báo gốc" thành 2 dòng: ConvNeXt-T (Liu 2022) và ConvNeXt-V2-T (Woo 2023), kèm khác biệt GRN/FCMAE. Không so trực tiếp top-1 ImageNet với F1 ảnh tai.
- slide `5.x`: chỉ đổi khi có số liệu E thật.

---

## 7. Tiêu chí dừng / quyết định

| Kết quả E | Hành động |
|---|---|
| Macro-F1 E < D | Giữ D là mô hình chính. Báo cáo E là baseline mạnh hơn A/B/C hay không. |
| Macro-F1 E ≥ D | Cần chạy thêm seed 42→123/2024 trước khi đổi kết luận. Không đổi slide khi chỉ thắng 1 seed. |
| E pretrained | Không áp dụng. Yêu cầuscratch-only. |
| Muốn cải tiến hơn nữa | Tạo model F = ConvNeXt-V2 + SGA head (thay `convnext_tiny` bằng `convnextv2_tiny` trong `attention_fusion.py`), train cùng split. Chỉ làm sau khi E xong. |

---

## 8. Thứ tự thực hiện

1. Tạo `src/models/convnextv2_baseline.py`.
2. Smoke test shapes/params.
3. Đăng ký `MODELS["e"]` trong `src/train.py` và `src/evaluate.py`.
4. Train E từ scratch, seed 42, cùng hyperparameter A/D.
5. Evaluate E, lưu `logs/03_train_e.log`, `logs/04_evaluate_e.log`, figures.
6. So sánh A/B/C/D/E; quyết định giữ D hay đổi.
7. Chỉ sau khi có số liệu: sửa notebook generator và slide generator.

---

## 9. Rủi ro

- `timm 1.0.30` dùng kiến trúc V2 có GRN. Model E luôn gọi `create_model(..., pretrained=False)`; `--pretrained` bị chặn.
- `--batch 8`, `epochs 30`, `lr 1e-4`, `warmup 5` khớp cấu hình A–D trên RTX 4050 6GB. Chạy E với cấu hình này để so sánh công bằng. Nếu OOM, giảm batch và ghi rõ.
- Model E luôn gọi `create_model(..., pretrained=False)`; `--pretrained` bị chặn.
- ConvNeXt repo gốc (`docs/References/.../ConvNeXt`) chỉ là bản V1; không copy code từ đó cho V2.
- Không tải weight official; tránh vướng license CC-BY-NC.


---

# Đề xuất kiến trúc mới — ConvNeXt-V2 + Multi-Scale Spatial Fusion (MSF)

## 1. Chẩn đoán từ kết quả D và E

| Mô hình | Đúng | Macro-F1 | Lỗi chính |
|---|---:|---:|---|
| D (ConvNeXt-T + SGA) | `0,9422` | `0,9430` | Myringo → Normal `12`, Normal → Myringo `6`, COM → Normal `6` |
| E (ConvNeXt-V2-T baseline) | `0,9111` | `0,9120` | COM → Normal `15`, Myringo → Normal `11`, Cerumen → COM `5` |

- D và E cùng sai `20/450` ảnh. D sai `26` ảnh, E sai `40` ảnh; E đúng `6` ảnh D sai, D đúng `20` ảnh E sai → lỗi có phần bổ trợ. Hợp nhất có cơ sở.
- E có ROC-AUC `0,9897`, PR-AUC `0,9739`, cao hơn D (`0,9824`, `0,9391`) dù F1 thấp hơn → E xếp hạng mẫu tốt nhưng ngưỡng/classifier yếu ở lớp khó.
- Lỗi tập trung ở cặp Myringosclerosis ↔ Normal và COM → Normal. Đây là lớp tổn thương nhỏ, dễ nhầm với màng nhĩ bình thường/có vết mờ.
- ConvNeXt-V2 có GRN tăng cường cạnh tranh kênh; SGA của D dùng K/V không gian stage 3 và Q từ stage 4. Giữ cơ chế đó, bổ sung thông tin đa tỉ lệ từ stage 2.

## 2. Kiến trúc đề xuất — Model F (khuyến nghị)

Tên: `ConvNeXtV2MsfFusion`. Backbone `convnextv2_tiny`, **from scratch**.

```text
Ảnh 224×224
  → stem (patch 4×4) → stage 1
  → stage 2: (192,28,28) → GAP → LN → Linear 192→128      = f2
  → stage 3: (384,14,14) → Conv1×1+BN → K,V (196×128)     = K,V
  → stage 4: (768,7,7)   → GAP+LN+Linear → Q (1×128)       = Q
                         → GAP+LN+Linear 768→128          = f4

Spatial cross-attention: A = softmax(QKᵀ/√d) V            = [B,128]
Gated residual:          g = σ(learned_gate)
                         u = Q + g·A

Multi-scale context:     m = LayerNorm(f2 + f4)            = [B,128]
Final fusion:            z = LayerNorm(u + α·m)              = [B,128]
Classifier:              Dropout(0.2) → Linear(128→5)
```

### Thành phần mới so với D/E

1. **Stage-2 skip (multi-scale):** D chỉ dùng stage 3 làm K/V, bỏ stage 2. Thêm f2 giúp giữ chi tiết nhỏ hơn (vôi hóa, lỗ thủng) trước khi GRN/stage sâu nén thông tin. Module nhẹ: GAP + LayerNorm + Linear `192→128`.
2. **GRN-aware gating:** GRN trong V2 tăng cạnh tranh kênh; giữ gate học được như D để mạng tự quyết định mức dùng attention. Gate khởi tạo `0` như D → huấn luyện ổn định.
3. **Dual query path:** dùng cả Q từ stage 4 và f4 GAP. Q phục vụ attention; f4 phục vụ residual ngữ nghĩa.
4. `α` là tham số vô hướng học được, khởi tạo `1` để m=0 ban đầu do LayerNorm(f2+f4) có mean 0; classifier `Dropout(0.2) → Linear(128→5)`.
5. **Không dùng pretrained.** `create_model(..., pretrained=False)`; chặn `pretrained=True` như model E.

## 3. Biến thể ablation (chạy sau F)

| Biến thể | Thay đổi | Câu hỏi kiểm chứng |
|---|---|---|
| F0 | V2 + SGA y hệt D (chỉ đổi backbone) | GRN có đủ thay stage-2 skip không? |
| F1 | F0 + stage-2 skip | Stage 2 có giảm COM/Myringo → Normal không? |
| F2 | F1 + learned α cho `m` | Cân bằng tự động có tốt hơn cố định không? |
| F3 | F1 + ConvBlock `3×3` trên K/V | Local context có tốt hơn Conv1×1 không? |

Khuyến nghị chạy F1 trước. Nếu F1 thắng D và E trên macro-F1 ở cùng seed, đó là cải tiến đáng báo cáo. Nếu F1 chỉ thắng về ROC-AUC, giữ D làm mô hình chính, báo F1 là thử nghiệm phụ.

## 4. Phương án hybrid — không chọn làm chính

Có sẵn trong timm: `swin_tiny_patch4_window7_224`, `swinv2_cr_tiny_224`, `resnet18/34/50`, `convnextv2_tiny`. Hybrid kiểu V2 + Swin hoặc V2 + ViT có thể tăng global context nhưng:

- Tổng params/VRAM tăng; RTX 4050 6GB + train từ scratch với ~484 ảnh gốc dễ overfit.
- Khác feature shape/window shift → khó giải thích bằng attention map hiện có của project.
- Không đảm bảo thắng SGA-fusion đơn giản trên tập nhỏ.

Nếu thử hybrid, chọn **ResNet18 → V2-SGA** thay vì Swin/ViT: ResNet18 nhẹ, feature `C=512, 7×7` dễ nối vào head; nhưng đây là phương án dự phòng, không phải đề xuất chính.

## 5. So sánh công bằng

- Split MAD=1, seed 42, same transforms.
- `epochs=30`, `batch=8`, `lr=1e-4`, `wd=5e-4`, `warmup=5`, `patience=10`, img 224.
- All from scratch, `pretrained=False`.
- Evaluate cùng runner: `src.evaluate --model f --run-dir runs/f_42_...`.
- Tiêu chí thắng: macro-F1 > D `0,9430` và accuracy > D `0,9422` trên cùng test 450 ảnh; đồng thời không tệ hơn D quá 2 điểm về myringo F1. Nếu không đạt, không đổi slide kết luận.

## 6. Implementation map

| Việc | File |
|---|---|
| Tạo model F | `src/models/convnextv2_msf.py` |
| Đăng ký `f` | `src/train.py`, `src/evaluate.py` |
| Train/eval | `logs/03_train_f.log`, `logs/04_evaluate_f.log` |
| Kiểm tra chéo lỗi | so `runs/f_42_*/predictions.csv` với D/E |
| Cập nhật slide | chỉ sau khi có số liệu F |

Không sửa A/B/C/D/E. Không đổi runner, loss, split, augment.
