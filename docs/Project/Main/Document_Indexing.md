# 📑 DOCUMENT INDEX — ĐỀ TÀI 6: CONVNEXT-TINY + MULTI-SCALE FEATURE FUSION

> **Trạng thái đã đối chiếu (2026-12-02, bổ sung G 2026-12-07):** run A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432; G dùng train `data/augmented_10k` và val/test MAD=1. Các mô tả `processed_kaggle` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Cập nhật:** 2026-12-05

## docs/Project/Main/

| File | Mô tả |
|---|---|
| [System_Context.md](System_Context.md) | Ngữ cảnh hệ thống, workflow, dataset specs, trạng thái A–F |
| [Architecture.md](Architecture.md) | 4 lớp pipeline, shapes backbone, 6 models (A–F), training protocol, sửa lỗi nền dihedral |
| [API.md](API.md) | CLI + module public, tham số, gotcha |
| [Metrics.md](Metrics.md) | Giao thức đánh giá, anti-leakage audit, kết quả A–F nội bộ + Figshare MAD=1..6 |
| [Dataset_Selection.md](Dataset_Selection.md) | Giải trình chọn dataset, sửa số liệu 2.244 → 412; Figshare là external validation |
| [Environment.md](Environment.md) | Môi trường chạy thật (venv, GPU, versions, kernel `venv-dl`) |
| [ConnectionInformation.md](ConnectionInformation.md) | Đường dẫn, cách chạy lại pipeline (`processed_kaggle`) |
| [Optimization.md](Optimization.md) | Log tối ưu: dedupe 6-dihedral, split chống leak, block-vectorized MAD, fusion design |
| [Planning.md](Planning.md) | Kế hoạch, timeline, chặn hiện tại (phải xóa split cũ + archive run leaky) |
| [PlatformAPIs.md](PlatformAPIs.md) | timm/HF/torch API đã dùng + gotcha dihedral |
| [Structure_Plan.md](Structure_Plan.md) | Cấu trúc thư mục + conventions |
| [Document_Indexing.md](Document_Indexing.md) | File này |
| [Synthesis_Matrix.md](Synthesis_Matrix.md) | Ma trận prior art D+G: bài trùng cơ chế, khoảng trống được lấp, risk, reserve papers, nguồn có PDF local |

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
| [presentation_app.md](MetErrors/presentation_app.md) | Lỗi slide/figure/app đã sửa: output bị cắt, PPT bị khóa, checkpoint app sai, metrics path, transform, `use_container_width` |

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
| `scripts/eval_figshare_mad1_all.py` | Đánh giá A–F trên Figshare tại MAD=1 |
| `scripts/eval_figshare_all_mad_all_models.py` | Đánh giá A–F trên Figshare cho MAD=1..6 |
| `scripts/generate_presentation_architecture_figures.py` | Sinh figure kiến trúc A–F (PNG/SVG) cho slide |
| `scripts/generate_presentation_slides.py` | Sinh deck thuyết trình, đọc kết quả Figshare MAD=1..6 |
| `notebooks/jupiter/test/04_demo_inference_visualization.ipynb` | Demo inference ảnh đơn và attention map Model D; visualization không phải localization đã xác thực |

## Model G — tài liệu và artifact mới (2026-12-07)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G; chưa xác nhận ablation gate/no-JS.

- Code: `src/models/model_g.py`, `src/calibrate_g.py`.
- Scripts: `scripts/generate_jupiter_notebooks.py`, `scripts/generate_architecture_figures.py`.
- Notebooks: `03_g_train.ipynb`, `04_g_evaluate.ipynb`; compare gồm A–G.
- Figures: `logs/figures/architecture_g_uncertainty_fusion.png/.svg`.
- Run: `runs/g_42_local_jupyter_g/`.
