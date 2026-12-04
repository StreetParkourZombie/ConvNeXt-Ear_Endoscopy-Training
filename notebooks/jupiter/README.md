# Jupyter Local Notebooks (ConvNeXt Ear Endoscopy Training)

Bộ 6 Jupyter Notebooks huấn luyện cục bộ trên máy tính cá nhân (GPU NVIDIA RTX 4050 6GB VRAM, 32GB RAM).
Mỗi notebook được thiết kế theo cấu trúc bài bản (tương tự phong cách PTDLKD), trực tiếp gọi các module chuẩn trong `src/`, trực quan hóa biểu đồ/ảnh/heatmap và tự động ghi đè log backup vào thư mục `logs/`.

---

## 📋 Danh sách Notebook & Thứ tự chạy

1. **[00_setup_and_audit.ipynb](file:///d:/Master%20Exers/Deep%20Learning/notebooks/jupiter/00_setup_and_audit.ipynb)**:
   - Kiểm tra GPU RTX 4050, PyTorch, giới hạn CPU threads (8 threads), RAM Guard (<75%).
   - Quét toàn bộ ảnh thô trong `data/raw_kaggle/images/`, kiểm tra tính toàn vẹn (corrupted files).
   - Vẽ biểu đồ phân bố 5 nhãn bệnh học và ghi backup log vào `logs/00_setup_and_audit.log`.

2. **[01_preprocessing_and_split.ipynb](file:///d:/Master%20Exers/Deep%20Learning/notebooks/jupiter/01_preprocessing_and_split.ipynb)**:
   - Stratified Split chia tập dữ liệu theo tỷ lệ chuẩn 70% Train, 15% Validation, 15% Test.
   - Resize ảnh về 224x224, chuẩn hóa dải màu RGB và xuất cấu trúc thư mục `data/processed_kaggle/{train, val, test}`.
   - Kiểm tra rò rỉ dữ liệu (leakage check) và vẽ biểu đồ phân bố 3 tập dữ liệu. Ghi log backup vào `logs/01_preprocessing_and_split.log`.

3. **[02_data_augmentation.ipynb](file:///d:/Master%20Exers/Deep%20Learning/notebooks/jupiter/02_data_augmentation.ipynb)**:
   - **Offline Augmentation 10.000 ảnh** (chỉ áp dụng cho tập Train).
   - **An toàn y khoa**: Tuyệt đối **không xoay dọc** (`RandomVerticalFlip`) để giữ cấu trúc giải phẫu màng nhĩ. Chỉ xoay nhẹ ±12 độ, lật ngang (`HorizontalFlip`) và điều chỉnh ColorJitter.
   - **Idempotency Check**: Tự động kiểm tra số lượng ảnh hiện có. Nếu đã tạo đủ ~10k ảnh thì bỏ qua tạo mới để tiết kiệm thời gian.
   - Hiển thị trực quan lưới so sánh ảnh gốc vs ảnh sau augment. Ghi log backup vào `logs/02_data_augmentation.log`.

4. **[03_train.ipynb](file:///d:/Master%20Exers/Deep%20Learning/notebooks/jupiter/03_train.ipynb)**:
   - Huấn luyện mô hình ConvNeXt (chọn variant `a`, `b`, hoặc `c`):
     - Model A: ConvNeXt Baseline (GAP + Classifier)
     - Model B: Concat Multi-stage Fusion
     - Model C: Weighted Multi-stage Fusion
   - Cấu hình an toàn: `batch_size=8` hoặc `16`, `num_workers=0` (tránh phân mảnh/nhân bản RAM trên Windows), AMP FP16.
   - Vẽ đồ thị Loss & Accuracy theo từng Epoch thời gian thực. Checkpoint lưu tại `runs/`. Ghi log backup vào `logs/03_train_{model}.log`.

5. **[04_evaluate.ipynb](file:///d:/Master%20Exers/Deep%20Learning/notebooks/jupiter/04_evaluate.ipynb)**:
   - Đánh giá checkpoint tốt nhất (`best.pt`) trên tập Test độc lập.
   - Tính toán Accuracy, Macro-F1, Precision, Recall và Per-class F1.
   - Vẽ Heatmap Ma trận nhầm lẫn (Confusion Matrix). Ghi log backup vào `logs/04_evaluate_{model}.log`.

6. **[05_compare_runs.ipynb](file:///d:/Master%20Exers/Deep%20Learning/notebooks/jupiter/05_compare_runs.ipynb)**:
   - Tự động quét toàn bộ thư mục `runs/`, tổng hợp kết quả của các model (A, B, C) vào bảng dữ liệu Pandas.
   - Vẽ biểu đồ cột so sánh hiệu năng (Accuracy, Macro-F1) giữa các mô hình.
   - Xuất file báo cáo `runs/local_reports/model_comparison.csv` và ghi log backup vào `logs/05_compare_runs.log`.

---

## ⚙️ Lưu ý Phần cứng Local (RTX 4050 6GB VRAM, 32GB RAM)
- Luôn giữ `num_workers=0` trong PyTorch DataLoader khi chạy trên Windows Jupyter Notebook để tránh treo kernel hoặc tràn RAM do cơ chế đa tiến trình (multiprocessing spawn).
- Nếu phát hiện nhiệt độ GPU tăng cao hoặc bộ nhớ RAM vượt ngưỡng 75%, giảm `batch_size` xuống 4.
- Dự án ưu tiên huấn luyện từ đầu (Train from scratch, `pretrained=False`) theo yêu cầu đánh giá độ nhạy của kiến trúc đối với bài toán nội soi tai.
