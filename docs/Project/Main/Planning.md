# 📅 PLANNING — KẾ HOẠCH & TIMELINE

**Cập nhật:** 2026-10-27 01:35 GMT+7

---

## 1. Mục tiêu

Hoàn thành đề tài 6: **Cải tiến ConvNeXt-Tiny bằng hợp nhất đặc trưng đa tỉ lệ cho phân loại ảnh nội soi tai** — đủ 3 thí nghiệm A/B/C + báo cáo giữa kỳ/cuối kỳ.

## 2. Ba câu hỏi & cách đo

| # | Câu hỏi | Đo bằng |
|---|---|---|
| RQ1 | Baseline ConvNeXt-Tiny đạt bao nhiêu trên ảnh nội soi tai? | Test accuracy, macro-F1 |
| RQ2 | Hợp nhất đặc trưng nông+sâu (concat) có cải thiện không? | Macro-F1 vs A |
| RQ3 | Cơ chế trọng số học được có lợi hơn concat đơn giản? | Macro-F1 B vs C |

## 3. Timeline

### Giai đoạn 1 - Dataset Kaggle
- [ ] Audit raw Kaggle dataset
- [ ] Dedupe/quality check va ghi provenance
- [ ] Split group-aware 70/15/15, seed 42

### Giai đoạn 2 - Environment
- [x] venv Python 3.11 + torch + timm
- [x] Colab notebook clone branch `feature/colab-reproducible`

### Giai đoạn 3 - Code pipeline
- [x] `src/common/` dataset + transforms + metrics
- [x] `src/models/` baseline / concat / weighted
- [x] `src/train.py` + `src/evaluate.py` + run artifacts

### Giai đoạn 4 - Train & danh gia
- [ ] Train A (baseline)
- [ ] Train B (concat)
- [ ] Train C (weighted)
- [ ] Evaluate 3 models tren test va dien Metrics.md

### Giai đoạn 5 - Bao cao
- [ ] Khao sat ConvNeXt + multi-scale fusion
- [ ] Mo ta dataset + quy trinh lam sach
- [ ] Dien ket qua baseline va fusion tu artifacts that
- [ ] Slides

## 4. Ràng buộc cần chốt

- [x] Dataset chính: Kaggle Otoscopic Image Dataset
- [x] Split mục tiêu: group-aware 70/15/15, seed 42
- [ ] Chạy thêm 3 seeds nếu còn thời gian
- [ ] Chốt kết quả và giới hạn sau khi có test metrics

## 5. Rủi ro chính

| Rủi ro | Mức | Giảm thiểu |
|---|---|---|
| Overfit (510 ảnh) | Cao | Early stop, aug, dropout; báo cáo trung thực |
| Fusion không ăn | TB | Phân tích vì sao; không khẳng định trước |
| Tốn thời gian train | TB | Tự động hóa (autorun), log đầy đủ |