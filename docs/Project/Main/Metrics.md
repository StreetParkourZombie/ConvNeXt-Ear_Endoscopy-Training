# METRICS - KET QUA THUC NGHIEM A/B/C/D/E/F/G

> **Trạng thái đã đối chiếu (2026-12-02, bổ sung G 2026-12-07):** run A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432; G dùng train `data/augmented_10k` và val/test MAD=1. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Cập nhật:** 2026-12-05
**Trạng thái:** Đã có kết quả train/evaluate A–F; Model G có test MAD=1 từ checkpoint epoch 9; Figshare MAD=1..6 mới chỉ có A–F.

> Mọi kết quả chính phải đối chiếu với `runs/*/config.json`. Run hiện hành dùng `data/processed_kaggle/images` (2.100/468/432). Các số liệu cũ từ `data/processed_kaggle_v2` 288/62/62 là snapshot lịch sử, không trộn vào bảng hiện hành.

> [!WARNING]
> **F1 ~0.98-0.99 lich su la DATA LEAKAGE, khong phai overfit.** Split cu de 441/445 (99.1%) anh test co ban sao dihedral nam trong train. Chi tiet: [MetErrors/datasets.md muc 13](MetErrors/datasets.md#13-rò-rỉ-tầng-sâu-hơn-dataset-chỉ-có-484-ảnh-gốc-mỗi-ảnh-nhân-6-bản-dihedral). Khong duoc trich dan bat ky F1 > 0.9 nao tu `runs/a_42_baseline_seed42`, `b_42_concat_seed42`, `c_42_weighted_seed42`, `a_42_pilot_gate_g4`.

## 1. Giao thức đánh giá — snapshot lịch sử 288/62/62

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
| G - Uncertainty Fusion | ConvNeXt-Tiny + ResNet-18 + uncertainty gate + JS | Thich nghi co trich dan, from scratch |
| D - SGA-Fusion | Cross-attention stage 4 Q / stage 3 K,V | Baseline cai tien tren ConvNeXt-T |

## 3. Bảng kết quả lịch sử — snapshot 288/62/62, không dùng cho báo cáo hiện hành

Bảng dưới là snapshot lịch sử. Số liệu hiện hành nằm ở mục **Cập nhật kết quả chạy** và mục **Figshare external validation**.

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
| A | 27,823,973 | 90,44% | 0,906 | 0,909 | 7,79 ms |
| B | 28,008,229 | 86,44% | 0,869 | 0,790 | 33,73 ms |
| C | 28,006,952 | 86,44% | 0,868 | 0,800 | 37,59 ms |
| D (spatial cross-attention) | 28,035,046 | 94,22% | 0,943 | 0,897 | 10,33 ms |
| E (ConvNeXt-V2 baseline) | 27,870,341 | 91,11% | 0,912 | 0,908 | 17,01 ms |
| F (ConvNeXt-V2 MSF) | 28,206,727 | 92,22% | 0,923 | 0,890 | chưa đo |

Nguồn hiện hành: `logs/backup/mad_1/figures/clinical_metrics_evaluate_{a..f}.json`, `best_meta.json`, `metrics.json`. F có best val macro-F1 `0,9515` ở epoch 27; `pretrained=false`, `epochs=30`, `batch=8`. Kết quả là phân loại ảnh mức lớp, không phải bằng chứng định vị tổn thương. Dataset không có bbox/mask; attention map trong app Streamlit chỉ trực quan hóa trọng số chú ý.

## Figshare external validation (2026-12-05)

Script: `scripts/eval_figshare_all_mad_all_models.py`.
Artifacts: `logs/backup/figshare_all_mad_all_models.csv`, `runs/local_reports/figshare_all_mad_all_models.json`. Ảnh: `datasets/Figshare/Testing` — 160 ảnh / 4 lớp (Cerumen, COM, Myringosclerosis, Normal), bỏ AOM bằng cách lấy argmax trong 4 lớp được map.

| MAD | A Acc / F1 | B Acc / F1 | C Acc / F1 | D Acc / F1 | E Acc / F1 | F Acc / F1 |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 86,88% / 0,870 | 80,63% / 0,809 | 78,13% / 0,786 | 90,63% / 0,907 | 85,00% / 0,852 | 84,38% / 0,844 |
| 2 | 84,38% / 0,845 | 81,25% / 0,814 | 83,75% / 0,840 | 90,00% / 0,900 | 82,50% / 0,825 | 85,63% / 0,857 |
| 3 | 84,38% / 0,839 | 79,38% / 0,798 | 78,75% / 0,790 | 83,75% / 0,838 | 81,88% / 0,821 | 81,25% / 0,812 |
| 4 | 88,13% / 0,882 | 76,88% / 0,771 | 81,88% / 0,821 | 87,50% / 0,876 | 81,88% / 0,822 | 84,38% / 0,844 |
| 5 | 83,75% / 0,837 | 85,00% / 0,852 | 86,88% / 0,869 | 88,13% / 0,881 | 85,00% / 0,849 | 81,25% / 0,812 |
| 6 | 63,13% / 0,625 | 83,13% / 0,833 | 85,00% / 0,852 | 80,63% / 0,809 | 81,88% / 0,816 | 78,75% / 0,779 |

Kết luận ngắn: D thắng ở MAD=1; F thắng ở MAD=2; A tụt mạnh ở MAD=6. Không dùng Figshare để chọn ngưỡng; ngưỡng chốt vẫn MAD=1 từ audit leakage nội bộ.

## 8. Ket qua Model G (2026-12-14, MAD=1)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G; chưa xác nhận ablation gate/no-JS.

| Run | Best val macro-F1 | Test accuracy | Test macro-F1 | ROC-AUC macro | Params | Latency |
|---|---:|---:|---:|---:|---:|---:|
| `g_42_local_jupyter_g` | 0.9373 @ epoch 9 | 0.9005 | 0.8947 | 0.9969 | 39,531,569 | 25.00 ms |

> Run trên là legacy `js_as_modulator` (gate 518). New run `js_as_feature` dùng gate 519 và ghi `js_mode` trong `config.json`; chưa có số liệu mới được xác nhận.

- Test confusion chính: Myringosclerosis 24/72 bị đoán thành Chronic Otitis Media; Normal 13/90 → Chronic, 6/90 → Myringosclerosis.
- Calibration sau sửa `src/calibrate_g.py` trên `g_42_local_jupyter_g`: gate/brach T cố định 1.0 từ checkpoint, classifier T=1.7343268840470452; classifier ECE `0.012996198601192856 → 0.0186747333738539` (tăng). Không có gate ECE hợp lệ. Artifact: `calibration.json`; bản cũ lưu `calibration.json.bak_2026-12-14`.
- Có artifact Figshare G MAD=1..6 trong `logs/test/figshare_all_mad_all_models_test.csv`; chưa báo ablation G, CI, hay `full 30 epoch`.

## 9. JavaScript vs Non-JavaScript Model G Comparison

So sánh accuracy Model G across MAD=1..6: không-JS từ logs/backup/mad_*/05_compare_runs.log, JS (js_as_modulator) từ logs/backup/Others/model_g_before_regularization/mad_*/04_evaluate_g.log.

| MAD | Non-JS Accuracy | JS Accuracy | Difference (JS - Non-JS) |
|:---:|:---:|:---:|:---:|
| 1 | 0.966667 | 0.9577777777777777 | -0.008889 |
| 2 | 0.993333 | 0.9955555555555555 | +0.002222 |
| 3 | 0.952703 | 0.9572072072072072 | +0.004504 |
| 4 | 0.977778 | 0.9955555555555555 | +0.017778 |
| 5 | 0.942786 | 0.8557213930348259 | -0.087064 |
| 6 | 0.972222 | 0.9652777777777778 | -0.006944 |

Nhận xét:
- JS regularization không cải thiện consistent accuracy.
- MAD2/MAD4: JS vượt non-JS (+0.0022, +0.0178).
- MAD5: JS tụt mạnh (-0.0871).
- MAD1/MAD3/MAD6: JS hơi thấp hơn (-0.0089 đến -0.0069).
- JS không phải silver bullet: performance tùy ngưỡng MAD.

Source logs:
- Non-JS: `logs/backup/mad_{1..6}/05_compare_runs.log` grep "g_42_local_jupyter_g"
- JS: `logs/backup/Others/model_g_before_regularization/mad_{1..6}/04_evaluate_g.log` grep "accuracy"
