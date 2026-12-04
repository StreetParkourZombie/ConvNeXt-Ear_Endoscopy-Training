# 📑 DOCUMENT INDEX — ĐỀ TÀI 6: CONVNEXT-TINY + MULTI-SCALE FEATURE FUSION

> **Trạng thái đã đối chiếu (2026-12-02):** run hiện hành A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432. Các mô tả `processed_kaggle` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Cập nhật:** 2026-11-12 00:10 GMT+7

## docs/Project/Main/

| File | Mô tả |
|---|---|
| [System_Context.md](System_Context.md) | Ngữ cảnh hệ thống, workflow, dataset specs (412 ảnh), status |
| [Architecture.md](Architecture.md) | 4 lớp pipeline, shapes backbone, 3 models, training protocol, sửa lỗi nền dihedral |
| [API.md](API.md) | CLI + module public, tham số, gotcha |
| [Metrics.md](Metrics.md) | Giao thức đánh giá + anti-leakage audit + yêu cầu bootstrap CI (kết quả chưa có) |
| [Dataset_Selection.md](Dataset_Selection.md) | Giải trình chọn dataset, **sửa số liệu quy mô 2.244 → 412** |
| [Environment.md](Environment.md) | Môi trường chạy thật (venv, GPU, versions, kernel `venv-dl`) |
| [ConnectionInformation.md](ConnectionInformation.md) | Đường dẫn, cách chạy lại pipeline (`processed_kaggle`) |
| [Optimization.md](Optimization.md) | Log tối ưu: dedupe 6-dihedral, split chống leak, block-vectorized MAD, fusion design |
| [Planning.md](Planning.md) | Kế hoạch, timeline, chặn hiện tại (phải xóa split cũ + archive run leaky) |
| [PlatformAPIs.md](PlatformAPIs.md) | timm/HF/torch API đã dùng + gotcha dihedral |
| [Structure_Plan.md](Structure_Plan.md) | Cấu trúc thư mục + conventions |
| [Document_Indexing.md](Document_Indexing.md) | File này |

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
| [datasets.md](MetErrors/datasets.md) | Lỗi + xử lý dataset. **Mục 13 = lỗi leak dihedral, đọc trước tiên** |
| [io.md](MetErrors/io.md) | Lỗi + xử lý I/O (encoding, path, Jupyter cwd) |
| [python.md](MetErrors/python.md) | Lỗi Python/torch/timm. Mục 17 = chọn nhầm checkpoint; 18 = O(N²) treo; 19 = `[:, ::-1]` = rot180; 20 = assert rỗng |

> Đọc theo thứ tự nếu mới vào project: `datasets.md` mục 13 → `Metrics.md` mục 5 → `Planning.md` mục 0 → `python.md` mục 18–20.

## docs/Project/ khác

| Đường dẫn | Mô tả |
|---|---|
| `About/Đăng kí đề tài.xlsx` | Danh sách đăng ký đề tài của lớp |
| `Conversations/GPT_Chat_1.md` | Trao đổi với ChatGPT |
| `Plan/PLAN.md` | Plan chi tiết |
| `Audit/dataset_audit.md` | Kết quả audit dataset |
| `Report/` | Báo cáo (giữa kỳ/cuối kỳ) |

| `app/README.md` | App demo Streamlit cho Model D — chạy local, chọn ảnh mẫu/upload, hiện dự đoán + xác suất + attention map |
| `notebooks/jupiter/test/04_demo_inference_visualization.ipynb` | Demo inference ảnh đơn và attention map Model D; visualization không phải localization đã xác thực |
