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

### Giai đoạn 1 — Dataset (25/10) ✅
- [x] Audit Figshare + ENTRep (`docs/Project/Audit/dataset_audit.md`)
- [x] Dedupe + cluster near-dup → 510 ảnh sạch
- [x] Split theo nhóm 70/15/15 (`data/processed/`)

### Giai đoạn 2 — Environment (25/10) ✅
- [x] venv Python 3.11 + torch 2.11 cu128 + timm
- [x] Probe backbone → shapes chuẩn

### Giai đoạn 3 — Code pipeline (25/10) ✅
- [x] `src/common/` dataset + transforms + metrics
- [x] `src/models/` baseline / concat / weighted
- [x] `src/train.py` + `src/evaluate.py` + run scripts

### Giai đoạn 4 — Train & đánh giá (25/10 → 26/10) ✅
- [x] Train A (baseline)
- [x] Train B (concat)
- [x] Train C (weighted)
- [x] Evaluate 3 models trên test → bảng so sánh (Metrics.md)

> Train đứt giữa chừng → `--resume` tiếp tục từ `last.pt`, không mất epoch (xem python.md).

### Giai đoạn 5 — Báo cáo giữa kỳ (trước deadline thầy)
- [ ] Khảo sát ConvNeXt + multi-scale fusion (lý thuyết)
- [ ] Mô tả dataset + quy trình làm sạch
- [ ] Pipeline + kết quả baseline + thiết kế fusion B/C
- [ ] Slides

### Giai đoạn 6 — Báo cáo cuối kỳ
- [ ] Hoàn thiện so sánh A/B/C
- [ ] Phân tích trường hợp đúng/sai, confusion matrix
- [ ] Giới hạn dữ liệu + hướng phát triển

## 4. Deadline cần xác nhận

- [ ] Deadline báo cáo giữa kỳ + format (docx/pdf? trang?)
- [ ] Chạy 1 seed hay 3 seeds (mean±std)?
- [ ] Split 510 ảnh làm chính thức?
- [ ] Cách so sánh với công bố (nội bộ A/B/C + trích dẫn)

## 5. Rủi ro chính

| Rủi ro | Mức | Giảm thiểu |
|---|---|---|
| Overfit (510 ảnh) | Cao | Early stop, aug, dropout; báo cáo trung thực |
| Fusion không ăn | TB | Phân tích vì sao; không khẳng định trước |
| Tốn thời gian train | TB | Tự động hóa (autorun), log đầy đủ |