# 05 — PREDICTION MODEL (3 THÍ NGHIỆM A/B/C)

**Cập nhật:** 2026-10-26 00:30 GMT+7

## 🎯 Mục tiêu

Trả lời câu hỏi nghiên cứu: hợp nhất đặc trưng đa tỉ lệ có cải thiện phân loại ảnh nội soi tai?

## 1. Chuẩn bị

- Dataset: 510 ảnh sạch, ImageFolder.
- Transforms:
  - Train: Resize 256 → RandomResizedCrop 224 (0.8–1.0), Flip, Rotate 12°, ColorJitter nhẹ, Normalize ImageNet.
  - Val/Test: Resize 256 → CenterCrop 224, Normalize.

## 2. Ba mô hình

### Model 1 — A: Baseline (`ConvNeXtBaseline`)
```
backbone.forward_features → GAP(768) → Dropout(0.2) → Linear(768→4)
```

### Model 2 — B: Concatenation (`ConvNeXtConcatFusion`)
```
stage2 (192) → GAP → LN → Linear→128 ┐
stage3 (384) → GAP → LN → Linear→128 ├─ concat(384) → Dropout → Linear(384→4)
stage4 (768) → GAP → LN → Linear→128 ┘
```

### Model 3 — C: Weighted (`ConvNeXtWeightedFusion`)
```
stage2/3/4 → GAP → LN → Linear→128 → stack [3,128]
w = softmax(3 weights học được) → Σ w_i·h_i → Dropout → Linear(128→4)
```

## 3. Training protocol (chung cho cả 3)

| Hạng mục | Giá trị |
|---|---|
| Optimizer | AdamW (lr 1e-4, wd 5e-4) |
| Scheduler | LinearLR warmup 5 → CosineAnnealing 45 |
| Epochs | 50 (early stop patience 10) |
| Batch | 16 |
| Loss | CrossEntropy |
| Seed | 42 |
| Checkpoint | **val macro-F1** tốt nhất |
| Test | chỉ dùng 1 lần cuối |

## 4. Đánh giá

- `src/evaluate.py`: accuracy, macro-F1, per-class P/R, confusion matrix, params, latency.
- Output: `runs/<model>_<seed>/test_result.json`.

## 5. Kết quả (CẬP NHẬT SAU KHI TRAIN XONG)

| Model | Params | Val F1 | Test Acc | Test F1 | Latency |
|---|---:|---:|---:|---:|---:|
| A | 27,823,204 | ⏳ | ⏳ | ⏳ | ⏳ |
| B | 28,007,844 | ⏳ | ⏳ | ⏳ | ⏳ |
| C | 28,006,823 | ⏳ | ⏳ | ⏳ | ⏳ |

## 6. Kết luận (sẽ viết)

- So sánh B vs A → fusion có lợi không?
- So sánh C vs B → cơ chế trọng số có lợi không?
- Báo cáo cả trường hợp cải thiện lẫn không cải thiện.

## 7. Rủi ro overfit

- Dataset 356 ảnh train + model 28M params → overfit dễ xảy ra.
- Theo dõi: train loss giảm mạnh ~0 trong khi val ngừng cải thiện → early stop đã kích hoạt.
- Nếu cần: tăng dropout, thêm label smoothing, giảm lr. Ghi vào Optimization.md.