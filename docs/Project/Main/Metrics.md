# 📊 METRICS — KẾT QUẢ THỰC NGHIỆM A/B/C

**Cập nhật:** 2026-10-27 01:35 GMT+7 (đã điền đầy đủ số liệu val + test)

> Dữ liệu đo thật trên máy local. Không chép từ paper.
> Môi trường: RTX 4050 Laptop 6GB / Python 3.11 venv / torch 2.11.0+cu128 / timm 1.0.30.

---

## 1. Giao thức đánh giá

- Dataset: **510 ảnh sạch** (Figshare sau dedupe + cluster near-dup).
- Split theo nhóm: train 356 / val 76 / test 78.
- Checkpoint chọn theo **val macro-F1**; test chỉ dùng 1 lần cuối.
- Metrics: Accuracy, Macro-F1, per-class P/R, confusion matrix, params, latency.

## 2. Bảng kết quả (cập nhật 2026-10-26 03:20 — đầy đủ val + test)

| Model | Params | Val Acc | Val Macro-F1 (best ep) | Test Acc | Test Macro-F1 | Latency (ms) |
|---|---:|---:|---:|---:|---:|---:|
| A — Baseline | 27,823,204 | 0.9605 | **0.9495** (ep 4) | 0.9359 | 0.9190 | 58.99 |
| B — Concat | 28,007,844 | 0.9474 | 0.9321 (ep 5) | **0.9872** | **0.9838** | 61.50 |
| C — Weighted | 28,006,823 | 0.9605 | 0.9495 (ep 7) | **0.9872** | **0.9838** | 64.23 |

> **Kết luận chính**: cả 2 biến thể fusion đều vượt baseline trên test (+6.5% macro-F1: 0.919 → 0.984), dù trên val chỉ ngang bằng. Fusion cải thiện khái quát hóa trên dữ liệu mới (Myringosclerosis 0.80→0.93 recall; Normal 0.875→1.0 recall).

## 3. Per-class trên test (seed 42)

| Model | Lớp | Precision | Recall | F1 |
|---|---|---:|---:|---:|
| A | Chronic otitis media | 1.0000 | 1.0000 | 1.0000 |
| A | Earwax plug | 1.0000 | 1.0000 | 1.0000 |
| A | Myringosclerosis | 0.8571 | 0.8000 | 0.8276 |
| A | Normal | 0.8235 | 0.8750 | 0.8485 |
| B | Chronic otitis media | 1.0000 | 1.0000 | 1.0000 |
| B | Earwax plug | 1.0000 | 1.0000 | 1.0000 |
| B | Myringosclerosis | 1.0000 | 0.9333 | 0.9655 |
| B | Normal | 0.9412 | 1.0000 | 0.9697 |
| C | Chronic otitis media | 1.0000 | 1.0000 | 1.0000 |
| C | Earwax plug | 1.0000 | 1.0000 | 1.0000 |
| C | Myringosclerosis | 1.0000 | 0.9333 | 0.9655 |
| C | Normal | 0.9412 | 1.0000 | 0.9697 |

> Lớp khó nhất là **Myringosclerosis** (mảng trắng nhỏ, dễ nhầm với Normal) — fusion nâng recall 0.80 → 0.93.
> **Normal** cũng được cải thiện: recall 0.875 → 1.0 nhờ fusion.

## 4. Confusion matrix trên test (rows=truth, cols=pred)

### A — Baseline

```
                Chronic otit   Earwax plug  Myringoscler        Normal
Chronic otit             21             0             0             0
Earwax plug              0            26             0             0
Myringoscler             0             0            12             3
Normal                   0             0             2            14
```

### B — Concat

```
                Chronic otit   Earwax plug  Myringoscler        Normal
Chronic otit             21             0             0             0
Earwax plug              0            26             0             0
Myringoscler             0             0            14             1
Normal                   0             0             0            16
```

### C — Weighted

```
                Chronic otit   Earwax plug  Myringoscler        Normal
Chronic otit             21             0             0             0
Earwax plug              0            26             0             0
Myringoscler             0             0            14             1
Normal                   0             0             0            16
```

> A nhầm 5 ảnh (3 Myringosclerosis→Normal + 2 Normal→Myringosclerosis); B và C chỉ nhầm **1 ảnh** (Myringosclerosis→Normal).

## 5. Loss curves

- Đã có `runs/*/history.json` đủ cả 3 model.
- Tạo biểu đồ bằng `notebooks/results_analysis.ipynb` (cell 6) → xuất `runs/loss_curves.png` → copy vào `docs/Project/Main/Report/Figures/`.

## 6. Ghi chú

- Baseline (A): val F1 **0.9495 @ ep4**, test F1 0.9190 — nhầm Myringosclerosis (R=0.80) và Normal (R=0.875).
- Concat (B): val F1 0.9321, test F1 **0.9838** — chỉ nhầm 1 ảnh Myringosclerosis→Normal. Fusion cải thiện rõ trên test.
- Weighted (C): val F1 **0.9495 @ ep7**, test F1 **0.9838** — giống B trên test.
- **Phát hiện chính**: val không phản ánh hết lợi ích của fusion; trên test cả B và C đều +6.5% macro-F1 so với A.
- Giải thích hợp lý: fusion đa tỉ lệ (stage 2,3,4) cung cấp đặc trưng bổ sung giúp phân biệt Myringosclerosis (mảng trắng nhỏ) và Normal — 2 lớp khó nhất.
- Chi tiết per-class + confusion matrix trong `runs/*/test_result.json`; loss curves + CM png có thể tạo bằng `notebooks/results_analysis.ipynb`.
- Tái lập: chạy `notebooks/04_train_model.ipynb` (kernel `venv-dl`); train đứt giữa chừng → `--resume` tiếp tục từ `last.pt` mà không mất scheduler/patience.
