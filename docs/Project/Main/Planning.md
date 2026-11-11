# 📅 PLANNING — KẾ HOẠCH & TIMELINE

**Cập nhật:** 2026-11-12 00:10 GMT+7

---

## 0. Chặn hiện tại — phải xử lý trước khi train lại

Split `data/processed_kaggle` đang nằm trên đĩa **vẫn còn leak dihedral** (445/445 ảnh test có bản sao trong train). Phải làm theo thứ tự:

1. Tái sinh notebook 01: `python scripts/generate_jupiter_notebooks.py` — bản `.ipynb` hiện tại còn logic pixel thô, chưa có `DIHEDRAL`.
2. Xóa `data/processed_kaggle` và `data/augmented_10k` (đều dẫn xuất từ split cũ).
3. Archive run leaky → `runs/_archive_leaky_split/`: `a_42_baseline_seed42`, `b_42_concat_seed42`, `c_42_weighted_seed42`, `a_42_pilot_gate_g4`, `a_42_test_clean_split`, `a_42_local_jupyter_a` (nếu sinh từ split cũ).
4. Chạy notebook 01 → 02 → 03 → 04 → 05 để có split sạch và kết quả trung thực.

Lý do chi tiết: [MetErrors/datasets.md mục 13](MetErrors/datasets.md#13-rò-rỉ-tầng-sâu-hơn-dataset-chỉ-có-484-ảnh-gốc-mỗi-ảnh-nhân-6-bản-dihedral).

## 1. Mục tiêu

Hoàn thành đề tài 6: **Cải tiến ConvNeXt-Tiny bằng hợp nhất đặc trưng đa tỉ lệ cho phân loại ảnh nội soi tai** — đủ 3 thí nghiệm A/B/C + báo cáo giữa kỳ/cuối kỳ.

## 2. Ba câu hỏi & cách đo

| # | Câu hỏi | Đo bằng |
|---|---|---|
| RQ1 | Baseline ConvNeXt-Tiny đạt bao nhiêu trên ảnh nội soi tai? | Test accuracy, macro-F1 + bootstrap 95% CI |
| RQ2 | Hợp nhất đặc trưng nông+sâu (concat) có cải thiện không? | Macro-F1 vs A, so CI (không so điểm rời) |
| RQ3 | Cơ chế trọng số học được có lợi hơn concat đơn giản? | Macro-F1 B vs C, so CI |

> Test chỉ 62 ảnh → CI rộng. Nếu CI của A và B chồng lấn, **kết luận là "chưa đủ bằng chứng"**, không phải "fusion tốt hơn".

## 3. Timeline

### Giai đoạn 1 - Dataset Kaggle
- [x] Audit raw Kaggle dataset (3000 file)
- [x] Dedupe/quality check va ghi provenance
- [x] **Phát hiện + fix leak dihedral** (484 ảnh gốc × 6 bản) — commit `4b91c93`
- [x] Split group-aware, seed 42 → `data/processed_kaggle_v2` 288/62/62
- [ ] Tái sinh notebook 01, xóa split cũ, archive run leaky

### Giai đoạn 2 - Environment
- [x] venv Python 3.11 + torch + timm
- [x] Colab notebook clone branch `feature/colab-reproducible`

### Giai đoạn 3 - Code pipeline
- [x] `src/common/` dataset + transforms + metrics
- [x] `src/models/` baseline / concat / weighted
- [x] `src/train.py` + `src/evaluate.py` + run artifacts
- [x] From scratch mặc định (`pretrained=False`), `--pretrained` opt-in

### Giai đoạn 4 - Train & danh gia
- [ ] Train A (baseline) trên split sạch
- [ ] Train B (concat)
- [ ] Train C (weighted)
- [ ] Evaluate 3 models tren test + bootstrap 95% CI + dien Metrics.md
- [ ] Ablation ngưỡng MAD: 4.0 / 6.0 / 8.0 — chứng minh kết luận không phụ thuộc ngưỡng
- [ ] (Nếu còn thời gian) 3 seed × 3 model → mean ± std

### Giai đoạn 5 - Bao cao
- [ ] Khao sat ConvNeXt + multi-scale fusion
- [ ] Mo ta dataset + quy trinh lam sach **kèm lỗi dihedral và cách sửa**
- [ ] Dien ket qua baseline va fusion tu artifacts that
- [ ] Slides

## 4. Ràng buộc cần chốt

- [x] Dataset chính: Kaggle Otoscopic Image Dataset
- [x] Split: group-aware, cluster qua 6 biến đổi dihedral, seed 42
- [x] From scratch, không ImageNet pretrained
- [x] Không vertical flip khi augment
- [ ] Chạy thêm 3 seeds nếu còn thời gian
- [ ] Chốt kết quả và giới hạn sau khi có test metrics + CI

## 5. Rủi ro chính

| Rủi ro | Mức | Giảm thiểu |
|---|---|---|
| Overfit (288 ảnh train) | **Cao** | Early stop, aug mạnh (không vflip), dropout; báo cáo trung thực + train/val gap |
| Test 62 ảnh → CI rộng | Cao | Bootstrap 95% CI; không khẳng định fusion hơn baseline nếu CI chồng lấn |
| Fusion không ăn | TB | Phân tích vì sao; không khẳng định trước |
| Kết quả cũ bị leak nhiễm | **Cao** | Archive + không trích dẫn; kiểm leak độc lập trước mỗi lần train |
| Tốn thời gian train | TB | Tự động hóa (autorun), log đầy đủ |