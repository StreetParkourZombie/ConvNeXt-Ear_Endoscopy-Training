# Deep Learning — Đề tài 6: ConvNeXt-Tiny + Multi-Scale Feature Fusion

Phân loại ảnh nội soi tai với ConvNeXt-Tiny train from scratch, cải tiến bằng hợp nhất đặc trưng đa tỉ lệ. ImageNet pretrained chỉ bật tùy chọn bằng `--pretrained`.
Môn IT252DLNA — Học sâu và ứng dụng (Thạc sĩ CNTT HUFLIT).

## Cài đặt

```powershell
uv venv .venv --python 3.11
.venv\Scripts\activate
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
uv pip install timm pandas pillow scikit-learn matplotlib tqdm
```

## Chạy

```powershell
# 1. Kiểm tra shape backbone
.venv\Scripts\python.exe -m src.probe_backbone

# 2. Train cả 3 thí nghiệm + evaluate
.venv\Scripts\python.exe scripts\run_all.py

# hoặc từng cái:
.venv\Scripts\python.exe -m src.train --model a --seed 42
.venv\Scripts\python.exe -m src.train --model b --seed 42
.venv\Scripts\python.exe -m src.train --model c --seed 42
.venv\Scripts\python.exe -m src.evaluate --model a --seed 42
```

## Cấu trúc thư mục

```
data/processed_kaggle/images/{train,val,test}/<class>/   # dataset sạch 5 lớp, split 70/15/15
datasets/Kaggle/Otoscopic Image Dataset/               # dataset gốc (5 nhãn bệnh lý màng nhĩ)
notebooks/jupiter/                                     # Bộ 6 Notebook chạy Local (RTX 4050, venv-dl)
notebooks/colab/                                       # Bộ 6 Notebook chạy Google Colab (GPU Cloud)
src/common/                                            # dataset, transforms, metrics
src/models/                                            # baseline (a), concat_fusion (b), weighted_fusion (c)
src/train.py                                           # training loop chung, chọn checkpoint theo val macro-F1
src/evaluate.py                                        # đánh giá test + latency + params + confusion matrix
runs/<model>_<seed>/                                   # best.pt, last.pt, history.json, test_result.json
docs/Project/Main/                                     # Tài liệu kiến trúc, lỗi (MetErrors), API, plan
```

## Danh mục Notebooks

- **Local (`notebooks/jupiter/`)**:
  - `00_setup_and_audit.ipynb`: Kiểm tra phần cứng GPU/CPU/RAM, audit và cấu hình đường dẫn dataset.
  - `01_data_preprocessing.ipynb`: Tiền xử lý, lọc near-duplicate, chia split 70/15/15 và augment offline an toàn.
  - `02_backbone_probe.ipynb`: Phân tích kiến trúc ConvNeXt-Tiny, kích thước feature map các tầng.
  - `03_train_models.ipynb`: Huấn luyện tuần tự hoặc độc lập Model A, B, C hỗ trợ resume.
  - `04_evaluate.ipynb`: Nạp checkpoint `best.pt`, tính confusion matrix, Accuracy, Macro-F1.
  - `05_compare_runs.ipynb`: Bảng tổng hợp so sánh hiệu năng các model A, B, C và xuất báo cáo.
- **Google Colab (`notebooks/colab/`)**:
  - Tương tự bộ local, hỗ trợ mount Google Drive và chạy trên GPU đám mây.