# Deep Learning — Đề tài 6: ConvNeXt-Tiny + Multi-Scale Feature Fusion

Phân loại ảnh nội soi tai với **ConvNeXt-Tiny** huấn luyện từ đầu (*train from scratch*), nghiên cứu và cải tiến bằng kỹ thuật hợp nhất đặc trưng đa tỉ lệ (Multi-Scale Feature Fusion). Tùy chọn ImageNet pretrained có thể kích hoạt bằng cờ `--pretrained`.
Thuộc học phần **IT252DLNA — Học sâu và ứng dụng** (Chương trình Thạc sĩ CNTT HUFLIT).

---

## 🎯 Mục tiêu & Câu hỏi nghiên cứu (RQ)
- **Câu hỏi:** Hợp nhất đặc trưng nông (shallow details) và sâu (deep semantics) có giúp mô hình phân biệt tốt hơn các tổn thương nhỏ trên màng nhĩ hay không?
- **Đóng góp kiến trúc:**
  - **Model A (Baseline):** ConvNeXt-Tiny tiêu chuẩn (GAP $\to$ Classifier).
  - **Model B (Concat Fusion):** Nối đặc trưng đa tầng sau khi chiếu (Stage 2, 3, 4).
  - **Model C (Weighted Fusion):** Kết hợp đa tầng bằng trọng số học được (Softmax Attention).
  - **Model D (SGA-Fusion — Cải tiến độc lập):** *Spatial-Guided Cross-Attention Fusion*. Khắc phục hạn chế của việc nén GAP sớm ở tầng nông, sử dụng ngữ nghĩa toàn cục của Stage 4 làm Query để định vị và trích chọn tổn thương cục bộ trên bản đồ không gian của Stage 3.

---

## 📊 Kết quả Thực nghiệm Nổi bật (Clean Split 70/15/15)

Dữ liệu được lọc chống rò rỉ triệt để bằng kiểm tra tương đồng thị giác 6 biến đổi dihedral (Zero-Leakage):

| Mô hình | Số tham số | Val Macro-F1 | Test Acc | Test Macro-F1 | Myringosclerosis F1 | Normal F1 | Latency (GPU) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **ConvNeXt Baseline (A)** | 27.8M | 0.9302 | 0.9167 | 0.9121 | 0.8000 | 0.8571 | 8.80 ms |
| **5-Fold Baseline (CV)** | 27.8M | 0.9463 (mean) | 0.9100 (pooled)| 0.9096 (pooled)| - | - | - |
| **SGA-Fusion Cải tiến (D)** | **28.0M** | **0.9388** | **0.9537** | **0.9521** | **0.9412 (+14.1%)** | **0.8780** | **8.35 ms** |

> *Ghi chú 5-Fold:* Đánh giá gộp trên 404 cụm độc lập cho Macro-F1 trung bình `0.9081 ± 0.0438` với 95% Cluster Bootstrap CI là `[0.8753, 0.9396]`. Kết quả split 70/15/15 nằm trọn vẹn trong khoảng tin cậy này, chứng minh tính vững chắc của thực nghiệm.

---

## ⚙️ Cài đặt môi trường

```powershell
uv venv .venv --python 3.11
.venv\Scripts\activate
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
uv pip install timm pandas pillow scikit-learn matplotlib tqdm
```

---

## 🚀 Huấn luyện & Đánh giá (CLI)

```powershell
# 1. Huấn luyện từng mô hình (from scratch, batch 8, early stopping patience 10)
.venv\Scripts\python.exe -m src.train --model a --seed 42
.venv\Scripts\python.exe -m src.train --model b --seed 42
.venv\Scripts\python.exe -m src.train --model c --seed 42
.venv\Scripts\python.exe -m src.train --model d --seed 42

# 2. Đánh giá trên Test Set độc lập
.venv\Scripts\python.exe -m src.evaluate --model a --seed 42
.venv\Scripts\python.exe -m src.evaluate --model d --seed 42

# 3. Chạy kiểm chứng 5-Fold Cross-Validation
.venv\Scripts\python.exe scripts\run_kfold.py --epochs 30 --folds 5
```

---

## 📂 Cấu trúc Dự án

```
data/processed_kaggle/images/            # Dataset sạch 5 lớp sau kiểm định chống leak (70/15/15)
datasets/Kaggle/Otoscopic Image Dataset/ # Dataset gốc 5 lớp (Acute Otitis Media, Cerumen, COM, Myringo, Normal)
notebooks/jupiter/                       # Bộ Notebooks chính huấn luyện trên máy cá nhân
  ├── 00_setup_and_audit.ipynb           # Cấu hình môi trường & Hardware Guard (RTX 4050, 8 threads, RAM Guard)
  ├── 01_preprocessing_and_split.ipynb   # Tiền xử lý, lọc trùng lặp dihedral & Stratified Group Split
  ├── 01_b_kfold_split_and_audit.ipynb   # Tạo và kiểm chứng 5-Fold Cross-Validation
  ├── 02_data_augmentation.ipynb         # Offline Data Augmentation (an toàn cấu trúc màng nhĩ)
  ├── 03_train.ipynb                     # Huấn luyện mô hình ConvNeXt (A, B, C)
  ├── 04_evaluate.ipynb                  # Đánh giá checkpoint, xuất ma trận nhầm lẫn & classification report
  ├── 05_compare_runs.ipynb              # Tổng hợp bảng so sánh benchmark giữa các run
  └── test/
      └── 01_test_spatial_attention_fusion.ipynb # Thử nghiệm & so sánh mô hình cải tiến Model D (SGA-Fusion)
src/
  ├── common/                            # dataset.py, transforms.py, metrics.py
  ├── models/                            # baseline.py (A), concat_fusion.py (B), weighted_fusion.py (C), attention_fusion.py (D)
  ├── train.py                           # Training pipeline chung
  └── evaluate.py                        # Pipeline đánh giá độc lập
runs/                                    # Lưu trữ checkpoint (best.pt, last.pt), progress.json, metrics.json
docs/Project/Main/                       # Toàn bộ tài liệu kỹ thuật, kiến trúc, metrics, nhật ký lỗi (MetErrors)
```
