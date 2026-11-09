# 📑 DOCUMENT INDEX — ĐỀ TÀI 6: CONVNEXT-TINY + MULTI-SCALE FEATURE FUSION

**Cập nhật:** 2026-10-27 11:30 GMT+7

## docs/Project/Main/

| File | Bytes | Mô tả |
|---|---:|---|
| [System_Context.md](System_Context.md) | ~3.5K | Ngữ cảnh hệ thống, workflow, dataset specs, status |
| [Architecture.md](Architecture.md) | ~3.8K | 4 lớp pipeline, shapes backbone, 3 models, training protocol |
| [API.md](API.md) | ~4K | CLI + module public, tham số, gotcha |
| [Metrics.md](Metrics.md) | ~6K | Kết quả thực nghiệm A/B/C (đã điền đầy đủ val + test) |
| [Dataset_Selection.md](Dataset_Selection.md) | ~4K | Giải trình chọn dataset (so sánh 7 nguồn, lý do chọn Ear Imagery, cách xử lý leak) |
| [Environment.md](Environment.md) | ~2.5K | Môi trường chạy thật (venv, GPU, versions, kernel `venv-dl`) |
| [ConnectionInformation.md](ConnectionInformation.md) | ~2K | Đường dẫn, cách chạy lại pipeline |
| [Optimization.md](Optimization.md) | ~3K | Log tối ưu: dedupe, split chống leak, fusion design |
| [Planning.md](Planning.md) | ~3K | Kế hoạch, timeline, deadline |
| [PlatformAPIs.md](PlatformAPIs.md) | ~2K | HF/timm API đã dùng |
| [Structure_Plan.md](Structure_Plan.md) | ~3K | Cấu trúc thư mục + conventions |
| [Document_Indexing.md](Document_Indexing.md) | ~2K | File này |

## docs/Project/Main/Explaination/

| File | Mô tả |
|---|---|
| [INDEX.md](Explaination/INDEX.md) | Chỉ mục + cách đọc |
| [00_SETUP.md](Explaination/00_SETUP.md) | Setup môi trường (venv 3.11, torch cu128) |
| [01_Data_Preprocessing.md](Explaination/01_Data_Preprocessing.md) | Audit + dedupe + split chống leak |
| [02_EDA.md](Explaination/02_EDA.md) | Khám phá dữ liệu (phân bố lớp, trùng lặp, chất lượng nhãn) |
| [03_Clustering_Analysis.md](Explaination/03_Clustering_Analysis.md) | Cluster near-duplicate → chống rò rỉ |
| [04_Feature_Selection.md](Explaination/04_Feature_Selection.md) | "Feature selection" cho CNN: chọn stage nào để fusion |
| [05_Prediction_Model.md](Explaination/05_Prediction_Model.md) | 3 mô hình + training protocol + so sánh |
| [0A_Market_Insights.md](Explaination/0A_Market_Insights.md) | Insight từ dữ liệu y khoa (tỷ lệ bệnh, đặc trưng ảnh) |
| [0B_Recommendations.md](Explaination/0B_Recommendations.md) | Khuyến nghị cải tiến + hướng phát triển |

## docs/Project/Main/MetErrors/

| File | Mô tả |
|---|---|
| [datasets.md](MetErrors/datasets.md) | Lỗi + xử lý liên quan dataset |
| [io.md](MetErrors/io.md) | Lỗi + xử lý liên quan I/O (encoding, path — gồm Jupyter cwd) |
| [python.md](MetErrors/python.md) | Lỗi + xử lý liên quan Python/torch/timm (gồm 3.14 thiếu torch, resume) |

## docs/Project/ khác

| Đường dẫn | Mô tả |
|---|---|
| `About/Đăng kí đề tài.xlsx` | Danh sách đăng ký đề tài của lớp |
| `Conversations/GPT_Chat_1.md` | Trao đổi với ChatGPT |
| `Plan/PLAN.md` | Plan chi tiết |
| `Audit/dataset_audit.md` | Kết quả audit dataset |
| `Report/` | Báo cáo (giữa kỳ/cuối kỳ) |
