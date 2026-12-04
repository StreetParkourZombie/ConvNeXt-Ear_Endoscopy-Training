# METRICS - KET QUA THUC NGHIEM A/B/C/D/E/F

> **Trạng thái đã đối chiếu (2026-12-02):** run hiện hành A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Cap nhat:** 2026-11-12
**Trang thai:** Chua co ket qua train/evaluate hop le. Moi ket qua sinh tu split CU (con leak) da bi vo hieu.

> Moi ket qua chinh phai duoc sinh tu **`data/processed_kaggle_v2/`** (412 anh: 288 train / 62 val / 62 test) va luu trong `runs/`. So lieu Figshare cu va moi run sinh tu `data/processed_kaggle` (split cu) khong dung lam ket qua chinh.

> [!WARNING]
> **F1 ~0.98-0.99 lich su la DATA LEAKAGE, khong phai overfit.** Split cu de 441/445 (99.1%) anh test co ban sao dihedral nam trong train. Chi tiet: [MetErrors/datasets.md muc 13](MetErrors/datasets.md#13-rò-rỉ-tầng-sâu-hơn-dataset-chỉ-có-484-ảnh-gốc-mỗi-ảnh-nhân-6-bản-dihedral). Khong duoc trich dan bat ky F1 > 0.9 nao tu `runs/a_42_baseline_seed42`, `b_42_concat_seed42`, `c_42_weighted_seed42`, `a_42_pilot_gate_g4`.

## 1. Giao thuc danh gia

- Dataset: Kaggle Otoscopic Image Dataset, 5 lop, **412 anh goc that** (484 anh goc x 6 bien doi dihedral, da gop cum).
- Split: group-aware train/val/test = 288/62/62, seed 42.
- Checkpoint: chon theo validation macro-F1; test chi chay sau khi chot checkpoint.
- Metrics bat buoc: accuracy, macro-F1, weighted-F1, per-class precision/recall/F1, confusion matrix, parameter count, latency.
- **Bat buoc them: bootstrap 95% CI cho macro-F1 tren test.** Test chi 62 anh ~ 12 anh/lop; 1 du doan sai = 1.6% macro-F1. Bao cao F1 diem roi la khong trung thuc ve do bat dinh.

## 2. Mo hinh

| Model | Mo ta | Muc dich |
|---|---|---|
| A - Baseline | ConvNeXt-Tiny, classifier tren stage cuoi | Baseline |
| B - Concat | Fusion stage 2/3/4 bang phep noi | Kiem tra loi ich multi-scale |
| C - Weighted | Fusion stage 2/3/4 voi trong so hoc duoc | Kiem tra co che cai tien |
| D - SGA-Fusion | Cross-attention stage 4 Q / stage 3 K,V | Baseline cai tien tren ConvNeXt-T |
| E - ConvNeXt-V2 Baseline | `convnextv2_tiny`, GAP -> head | So sanh backbone V2, from scratch |
| F - ConvNeXt-V2 MSF | V2 + f2/f4 skip + cross-attention | Cai tien V2, from scratch |
| D - SGA-Fusion | Cross-attention stage 4 Q / stage 3 K,V | Baseline cai tien tren ConvNeXt-T |

## 3. Bang ket qua chinh

Dien tu `runs/<model>_<seed>/test_result.json` sau khi chay:

| Model | Params | Val macro-F1 | Test accuracy | Test macro-F1 | Myringosclerosis F1 | Latency |
|---|---:|---:|---:|---:|---:|---:|
| **A - Baseline (70/15/15)** | 27.8M | 0.9302 | 0.9167 | 0.9121 | 0.8000 | 8.80 ms |
| **A - 5-Fold Baseline (CV)** | 27.8M | 0.9463 (mean) | 0.9100 (pooled) | 0.9096 (pooled) | - | - |
| **B - Concat Fusion** | 28.0M | 0.8932 | 0.9120 | 0.9079 | 0.8163 | 9.45 ms |
| **C - Weighted Fusion** | 28.0M | 0.9231 | 0.9167 | 0.9122 | 0.8000 | 8.95 ms |
| **D - SGA-Fusion (Cải tiến)** | **28.0M** | **0.9388** | **0.9537** | **0.9521** | **0.9412 (+14.1%)** | **8.35 ms** |

*Ghi chú 5-Fold:* Fold Macro-F1 = 0.9081 ± 0.0438; Cluster Bootstrap 95% CI = [0.8753, 0.9396] (trên 404 cụm độc lập). Split 70/15/15 đạt 0.9121 nằm hoàn toàn trong khoảng tin cậy này.
*Ghi chú Model B & C:* Hợp nhất sau GAP không cải thiện đáng kể so với baseline (B: 0.9079, C: 0.9122 vs Baseline: 0.9121). Trọng số Softmax của Model C xấp xỉ cân bằng [0.318, 0.333, 0.350] chứng minh đặc trưng toàn cục sau GAP không đủ sức bóc tách tổn thương nhỏ.
*Ghi chú Model D (SGA-Fusion):* Đột phá ở lớp tổn thương màng nhĩ nhỏ `Myringosclerosis` (F1 tăng từ 0.8000 lên 0.9412, +14.12%), `Chronic Otitis Media` (0.9032 -> 0.9412), `Normal` (0.8571 -> 0.8780).



## 4. Phan tich

- So sanh chinh: `macro-F1(B) - macro-F1(A)` va `macro-F1(C) - macro-F1(A)`.
- Neu fusion khong vuot baseline, ghi nhan ket qua am va phan tich nguyen nhan.
- Neu ket qua chenh lech nho, dung them 3 seed de bao cao mean +/- std.
- Phan tich rieng AOM va cac lop kho bang per-class recall, confusion matrix.
- Khong ket luan tu test neu test da duoc dung de chon hyperparameter.

## 5. Kiem soat chat luong & Phong chong ro ri du lieu (Anti-Leakage Audit)

- **Canh bao F1 bao hoa bat thuong:** Doi voi bai toan y khoa huan luyen *from-scratch*, neu Val Macro-F1 vuot qua **0.98**, day la tin hieu canh bao cua **Data Leakage**. Nhung luu y: leak kieu dihedral **khong** tao spike o epoch 1 — duong hoi tu van muot. Vi vay khong duoc dung hinh dang duong cong lam bang chung sach leak.
- **Chi so kiem dinh ro ri (Cross-split Near-duplicate Pairs):**
  - Tinh MAD giua cac cap anh xuyen tap:
    $$\text{MAD}(A, B) = \frac{1}{H \times W} \sum_{i,j} |A_{i,j} - B_{i,j}|$$
  - Nguong canh bao: $\text{MAD} < 6.0$.
  - Tieu chuan hop le: so cap $\text{MAD} < 6.0$ xuyen tap phai bang 0.
- **Phep kiem PHAI doc lap voi thuat toan cluster, va PHAI so qua 6 bien doi dihedral.** So tung anh val/test voi **ca 6 bien doi cua toan bo train** (identity, rot90, rot180, rot270, hflip, vflip), khong dua vao danh sach `near_dup_pairs` do chinh buoc cluster sinh ra. Assert chi manh bang dinh nghia "trung" ma no dung — day chinh la loi da mac (xem datasets.md muc 13.3).
- **Tinh trung thuc hoc thuat:** Khong cong bo F1 diem roi khi test = 62 anh. Bat buoc kem bootstrap 95% CI va per-class F1.

## 6. Artifact bat buoc moi run

`runs/<model>_<seed>/` can co `run.log`, `config.json`, `best.pt`, `last.pt`, `history.json`, `test_result.json`, confusion matrix va classification report.

## 7. Lenh tham chieu

```powershell
python scripts/prepare_data_kaggle.py --threshold 6.0 --out data/processed_kaggle_v2
python -m src.train --data-root data/processed_kaggle_v2/images --model baseline --seed 42
python -m src.evaluate --data-root data/processed_kaggle_v2/images --model baseline --run-dir runs/a_42
```


## Cập nhật kết quả chạy (2026-11-14)

Các artifacts hiện tại xác nhận split `data/processed_kaggle/images`: 2.100 train / 468 validation / 432 test. Điều này thay thế split v2 288/62/62 nêu ở phần lịch sử phía trên. Nguồn: `logs/01_preprocessing_and_split.log`, `runs/{a,b,c,d,e,f}_*/config.json`, `metrics.json` và `best_meta.json`.

| Model | Params | Test accuracy | Test macro-F1 | Myringosclerosis F1 | Latency artifact |
|---|---:|---:|---:|---:|---:|
| A | 27,823,973 | 0.9167 | 0.9121 | 0.8000 | 7.79 ms |
| B | 28,008,229 | 0.9120 | 0.9079 | 0.8163 | 33.73 ms |
| C | 28,006,952 | 0.9167 | 0.9122 | 0.8000 | 37.59 ms |
| D (spatial cross-attention) | 28,035,046 | 0.9537 | 0.9521 | 0.9412 | 10.03 ms |
| E (ConvNeXt-V2 baseline) | 27,870,341 | 0.9111 | 0.9120 | 0.9080 | 17.01 ms |
| F (ConvNeXt-V2 MSF) | 28,206,727 | chưa evaluate | chưa evaluate | chưa evaluate | chưa evaluate |

F có artifact train hoàn chỉnh: best val macro-F1 `0.9515` ở epoch 27, `pretrained=false`, `epochs=30`, `batch=8`. Chưa có `metrics.json` test nên không ghi test accuracy/F1 cho F. Latency phụ thuộc thiết bị và protocol; không so trực tiếp nếu môi trường đo khác. Kết quả là phân loại ảnh mức lớp, không phải bằng chứng định vị tổn thương. Dataset không có bbox/mask; attention map trong `notebooks/jupiter/test/04_demo_inference_visualization.ipynb` chỉ trực quan hóa trọng số chú ý, chưa được xác thực localization. Bootstrap CI, multi-seed, external validation và localization evaluation vẫn cần làm.
