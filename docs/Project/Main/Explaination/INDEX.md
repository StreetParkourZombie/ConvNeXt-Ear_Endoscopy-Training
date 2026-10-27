# 🧭 PROJECT INDEX — ĐỀ TÀI 6: CONVNEXT-TINY + MULTI-SCALE FEATURE FUSION

**Môn:** IT252DLNA — Học sâu và ứng dụng
**Học viên:** Trần Khôi Nguyên (MIT26004)
**Đề tài:** Cải tiến ConvNeXt-Tiny bằng hợp nhất đặc trưng đa tỉ lệ cho phân loại ảnh nội soi tai

---

## 🗂️ CẤU TRÚC PROJECT

```
Deep Learning/
├── data/processed/          dataset sạch (510 ảnh, split chống leak)
├── datasets/                dữ liệu thô + nguồn tham khảo
├── docs/Project/Main/       documentation (file này + Explaination/*)
├── runs/                    checkpoint + log kết quả
├── scripts/                 chuẩn bị dữ liệu + chạy tự động
└── src/                     pipeline chính (models, train, evaluate)
```

## 📖 HƯỚNG DẪN ĐỌC

### Bước 1: Setup môi trường → `00_SETUP.md`
Tạo venv Python 3.11, cài torch cu128 + timm, xác minh GPU.

### Bước 2: Chuẩn bị dữ liệu → `01_Data_Preprocessing.md`
Audit 880 ảnh Figshare, phát hiện leak train/test, dedupe + cluster near-dup → 510 ảnh sạch, split 70/15/15 theo nhóm.

### Bước 3: Khám phá dữ liệu → `02_EDA.md`
Phân bố lớp, chất lượng nhãn, kích thước ảnh, đặc điểm dữ liệu nội soi tai.

### Bước 4: Chống rò rỉ bằng clustering → `03_Clustering_Analysis.md`
MD5 + dHash/MAD clustering để tìm ảnh cùng bệnh nhân/video, chọn đại diện, đảm bảo split sạch.

### Bước 5: Chọn đặc trưng → `04_Feature_Selection.md`
"Feature selection" ở mức kiến trúc: chọn stage nào của ConvNeXt để fusion (stage 2,3,4), kích thước chiếu, dựa trên shape/độ phân giải.

### Bước 6: Mô hình dự đoán → `05_Prediction_Model.md`
3 thí nghiệm A/B/C + training protocol + cách đánh giá (val macro-F1, early stop).

### Bước 7: Insights → `0A_Market_Insights.md`
Insight từ dữ liệu y khoa: nhóm bệnh dễ/nhầm lẫn, đặc trưng ảnh, hàm ý lâm sàng.

### Bước 8: Khuyến nghị → `0B_Recommendations.md`
Khuyến nghị cải tiến mô hình, dữ liệu, hướng phát triển.

## 📊 TỌA ĐỘ DỮ LIỆU

| Hạng mục | Giá trị |
|---|---|
| Dataset | Figshare Ear Imagery Database |
| Số ảnh gốc | 880 |
| Số ảnh sạch | 510 |
| Lớp | 4 (Normal, Earwax plug, Myringosclerosis, Chronic otitis media) |
| Split | train 356 / val 76 / test 78 |

## 📦 DELIVERABLES

- [x] Dataset sạch + split chống leak
- [x] Code 3 models + pipeline train/evaluate
- [x] Kết quả so sánh A/B/C (seed 42): fusion vượt baseline trên test — chi tiết Metrics.md
- [ ] Báo cáo giữa kỳ + cuối kỳ + slides

## 📝 NOTES

- Split chính thức là **split sạch 510 ảnh**; split gốc Figshare có leak, chỉ dùng tham khảo.
- Kết quả seed 42 đã hoàn tất (val + test): A 0.9190 / B 0.9838 / C 0.9838 macro-F1 trên test.