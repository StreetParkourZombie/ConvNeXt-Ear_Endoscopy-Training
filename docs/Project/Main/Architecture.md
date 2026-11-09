# 🏗️ ARCHITECTURE — ĐỀ TÀI 6: CONVNEXT-TINY + MULTI-SCALE FEATURE FUSION

**Cập nhật:** 2026-11-09
**Trạng thái:** Pipeline A/B/C đã sẵn sàng; kết quả chính phải sinh từ run Kaggle hiện hành và lưu trong `runs/`. Kết quả Figshare cũ chỉ là phụ lục.

---

## 1. Kiến trúc tổng thể

Pipeline 4 lớp, chạy tuần tự, offline:

```
data/processed_kaggle/images/{train,val,test}/<class>/
   │  (ImageFolder, 5 lớp; số lượng theo prepare_report.md)
   ▼
LỚP 1 — DATA: src/common/
   dataset.py        (make_loaders: train/val/test DataLoader)
   transforms.py     (train aug vs eval transform)
   metrics.py        (accuracy, macro-F1, per-class PR, confusion matrix)
   ▼
LỚP 2 — MODEL: src/models/
   baseline.py       (A) ConvNeXt-Tiny gốc
   concat_fusion.py  (B) Concatenation fusion 3 stage
   weighted_fusion.py(C) Weighted fusion (trọng số học được)
   ▼
LỚP 3 — TRAIN: src/train.py
   AdamW + Cosine + warmup 5 + early stop (patience 10)
   Chọn checkpoint theo VAL macro-F1
   ▼
   ▼
LỚP 4 — EVAL: src/evaluate.py
   Test metrics + params + latency → runs/<model>_<seed>/test_result.json

Mỗi run lưu thêm `run.log`, `config.json`, checkpoint và metrics. Raw dataset nằm ngoài Git.

## 2. Thí nghiệm & câu hỏi nghiên cứu

| # | Model | Ý tưởng |
|---|---|---|
| A | Baseline | ConvNeXt-Tiny gốc, GAP → classifier. Mốc so sánh. |
| B | Concatenation | GAP từng stage (2,3,4) → LayerNorm → Linear chiếu 128 → concat 384 → classifier. |
| C | Weighted | GAP từng stage → chiếu 128 → trọng số học được (softmax) → tổng có trọng số → classifier. |

**RQ:** Hợp nhất đặc trưng nông + sâu có cải thiện phân loại ảnh nội soi tai so với chỉ dùng đặc trưng tầng cuối?

## 3. Shapes ConvNeXt-Tiny (timm 1.0.30, đã probe)

| Khối | Output shape @224px | Ghi chú |
|---|---|---|
| stem | (B, 96, 56, 56) | ConvNeXt stem |
| stage1 | (B, 96, 56, 56) | — |
| **stage2** | (B, **192**, 28, 28) | fused (B) |
| **stage3** | (B, **384**, 14, 14) | fused (B) |
| **stage4** | (B, **768**, 7, 7) | fused (B) |
| forward_features | (B, 768, 7, 7) | gồm norm_pre |

> ⚠️ timm 1.0.30 không có thuộc tính `model.norm` riêng — `forward_features()` đã gồm `norm_pre`.

## 4. Chi tiết 3 models

### 4.1 A — Baseline (`ConvNeXtBaseline`)
```

img 224 → backbone.forward_features → GAP(768) → Dropout(0.2) → Linear(768→5)
Params: phụ thuộc phiên bản backbone/head; ghi trong `config.json` và `test_result.json`

```

### 4.2 B — Concat (`ConvNeXtConcatFusion`)
```

img → stem → stage1 → stage2 → [GAP→LN(192)→L(192→128)]
                    → stage3 → [GAP→LN(384)→L(384→128)]
                    → stage4 → [GAP→LN(768)→L(768→128)]
concat [128*3=384] → Dropout → Linear(384→4)
Params: 28,007,844

```

### 4.3 C — Weighted (`ConvNeXtWeightedFusion`)
```

img → stem → stage1 → stage2 → [GAP→LN(192)→L(192→128)]
                    → stage3 → [GAP→LN(384)→L(384→128)]
                    → stage4 → [GAP→LN(768)→L(768→128)]
stack [B,3,128] → trọng số học được w=[w2,w3,w4] (softmax) → Σ w_i·h_i → Dropout → Linear(128→4)
Params: 28,006,823

```

## 5. Training protocol (kiểm soát thực nghiệm)

| Hạng mục | Giá trị |
|---|---|
| Optimizer | AdamW, lr 1e-4, weight decay 5e-4 |
| Scheduler | CosineAnnealing (T_max=45) + warmup 5 epoch |
| Epochs | 50 (early stop patience 10) |
| Batch | 16 |
| Loss | CrossEntropy |
| Image size | 224×224 |
| Seed | 42 (có thể mở rộng 3 seeds) |
| Dataset / split | Kaggle Otoscopic, group-aware 70/15/15; số lượng chính thức lấy từ `prepare_report.md` |
| Raw data | Không commit; truyền qua `OTOSCOPE_DATA_ROOT` hoặc `RAW_DATA` trong Colab |
| Reproducibility | seed, config, log, checkpoint, metrics lưu từng run |

## 7. Output schema

- `runs/<model>_<seed>/best.pt` — state_dict checkpoint
- `runs/<model>_<seed>/last.pt` — weights + optimizer + scheduler + epoch (cho `--resume`)
- `runs/<model>_<seed>/history.json` — epoch logs
- `runs/<model>_<seed>/progress.json` — epoch, best F1, patience_left, lr
- `runs/<model>_<seed>/config.json` — hyperparams
- `runs/<model>_<seed>/test_result.json` — `{model, seed, n_params, latency_ms, metrics:{accuracy, macro_f1, macro_precision, macro_recall, per_class_*, confusion_matrix, class_names}}`

## 7. Rủi ro

| Rủi ro | Phương án |
|---|---|
| Dataset chỉ 510 ảnh → overfit | Early stop, theo dõi train/val gap, augmentation; báo cáo trung thực |
| Fusion không cải thiện | Chấp nhận được — phân tích nguyên nhân (dữ liệu nhỏ, đặc trưng nông ít giá trị) |
| Near-dup còn sót (MAD 6–12) | Nâng ngưỡng cluster nếu cần; ghi chú giới hạn |
```
