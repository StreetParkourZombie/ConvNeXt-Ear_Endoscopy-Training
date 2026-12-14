# 📅 PLANNING — KẾ HOẠCH & TIMELINE

> **Trạng thái đã đối chiếu (2026-12-02, bổ sung G 2026-12-07):** run A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432; G dùng train `data/augmented_10k` và val/test MAD=1. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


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
- [x] Train/evaluate A/B/C/D/E/F đã có artifacts; kết quả nằm trong `Metrics.md`
- [x] Ablation ngưỡng MAD=1..6 cho A–F; kết quả nội bộ + Figshare nằm trong `Metrics.md`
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

## Trạng thái cập nhật 2026-11-14

- [x] Train artifacts A/B/C/D/E/F; E/F from scratch
- [x] Đã evaluate A–F, điền `Metrics.md`; Figshare MAD=1..6 đã chạy
- [x] Slides + figure A–F + app Streamlit Model D

Split trong run hiện hành là 2.100/468/432 tại `data/processed_kaggle/images`; các mốc 288/62/62 là snapshot cũ.

## Model G — kế hoạch còn lại (2026-12-14)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G; chưa xác nhận ablation gate/no-JS.

- [x] Code Model G, registry `g`, notebook 03_g/04_g, figure, smoke/eval/calibration MAD=1.
- [ ] Train đủ 30 epoch hoặc quyết định dừng ở epoch 9.
- [ ] Ablation concat/average/learnable gate có/không JS.
- [x] Figshare MAD 1..6 cho G.
- [ ] `docs/Project/Main/Synthesis_Matrix.md` với trích dẫn Panicker/UAGF/DBCANet/Hao2023/Liu2022.
