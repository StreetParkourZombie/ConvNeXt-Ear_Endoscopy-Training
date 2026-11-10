# Kế hoạch Triển khai Jupyter Notebooks (Local) theo Phong cách Colab & Dựa trên Module `src`

Tài liệu này vạch ra chi tiết các bước chuyển đổi và chuẩn hóa toàn bộ luồng thực thi trong thư mục `notebooks/jupiter/`, bám sát cấu trúc từng bước như các notebook trong `notebooks/colab/` (Setup, Audit, Preprocessing & Deduplication, Augmentation, Train, Evaluate, Compare), đồng thời tích hợp và gọi trực tiếp logic từ module mã nguồn dự án `src/` nhằm đảm bảo tính nhất quán, có thể chạy lại độc lập và bảo vệ tài nguyên máy cục bộ (RTX 4050 6GB, 32GB RAM).

---

## 1. Mục tiêu và Nguyên tắc Thiết kế

1. **Tính độc lập & Nhất quán**:
   - Mỗi notebook đại diện cho một công đoạn rõ ràng (Step-by-step), có thể chạy lại từ đầu đến cuối một cách an toàn mà không làm hỏng dữ liệu gốc (`data/processed_kaggle/images`).
   - Sử dụng chung một cấu hình seed (`SEED = 42`) và các định dạng metrics chuẩn.
2. **Khai thác và Tái sử dụng Module `src/`**:
   - Thay vì duplicate lại toàn bộ code thuật toán trong các cell notebook, notebook sẽ import hoặc gọi CLI trực tiếp từ `src/` (`src.common.dataset`, `src.common.transforms`, `src.common.metrics`, `src.train`, `src.evaluate`).
   - Mọi thay đổi thuật toán cốt lõi trong `src/` sẽ tự động có hiệu lực trên cả notebook lẫn CLI.
3. **Định dạng, Trực quan hóa & Cơ chế Backup Log**:
   - Các cell được chia theo định dạng rõ ràng:
     - `## 📌 BƯỚC 1: SETUP & RESOURCE GUARD`
     - `## 📥 BƯỚC 2: LOAD DATA & VERIFY`
     - `## 🔍 BƯỚC 3: PROCESSING / EXECUTION`
     - `## 📊 BƯỚC 4: REPORT & VISUALIZATION`
   - In banner phân cách rõ ràng bằng `print("=" * 70)`.
   - **Trực quan hóa phong phú**: Mỗi notebook đều vẽ biểu đồ, bảng tóm tắt, hoặc lưới ảnh so sánh (`matplotlib`, `seaborn`) để người dùng thấy rõ kết quả từng bước.
   - **Ghi log tự động ra thư mục `logs/`**: Mỗi notebook khi chạy xong sẽ tự động ghi/ghi đè file log và báo cáo vào `logs/<notebook_name>.log` và `logs/<notebook_name>_summary.json` để người dùng backup kết quả mà không sợ mất mát.
4. **Quản lý Tài nguyên Cục bộ (Hardware Guard)**:
   - Giới hạn GPU: Sử dụng duy nhất GPU `0` (`CUDA_VISIBLE_DEVICES = "0"`).
   - DataLoader: `num_workers = 0` (tránh phân mảnh bộ nhớ và leak RAM trên Windows).
   - Batch size: Mặc định `8` hoặc `16` (an toàn với 6GB VRAM của RTX 4050).
   - Ngưỡng an toàn RAM: Dừng nếu bộ nhớ sử dụng vượt quá `70%`.

---

## 2. Danh sách và Cấu trúc Chi tiết các Notebook trong `notebooks/jupiter/`

### 📓 `00_setup_and_audit.ipynb`
- **Mục đích**: Kiểm tra môi trường cục bộ (Python, PyTorch, CUDA, RAM, CPU threads) và kiểm tra tính toàn vẹn của dataset đầu vào.
- **Dựa trên `src`**:
  - Kiểm tra `sys.path` trỏ về root project.
  - Sử dụng danh sách nhãn `CLASSES` đồng bộ từ `src/common/dataset.py`.
- **Cấu trúc các bước**:
  - `📌 BƯỚC 1: SETUP ENVIRONMENT & RESOURCE GUARD`: Import `torch`, `psutil`, in thông tin phần cứng, đặt `torch.set_num_threads(8)`, kiểm tra ngưỡng RAM (< 70%).
  - `📥 BƯỚC 2: XÁC MINH ĐƯỜNG DẪN DATASET`: Kiểm tra `data/processed_kaggle/images` hoặc raw dataset, đảm bảo có đủ 5 lớp bệnh lý tai.
  - `🔍 BƯỚC 3: KIỂM TRA CHẤT LƯỢNG ẢNH (AUDIT)`: Quét ảnh hỏng bằng `PIL.Image.verify()`, thống kê số lượng từng lớp.
  - `📊 BƯỚC 4: TRỰC QUAN HÓA & GHI LOG`: Vẽ biểu đồ cột phân bố các lớp, xuất file `logs/00_setup_and_audit.log` và `runs/local_reports/dataset_audit.json`.

---

### 📓 `01_preprocessing_and_split.ipynb`
- **Mục đích**: Loại bỏ ảnh trùng hoàn toàn (Exact Duplicates bằng MD5) và ảnh tương đồng (Near-duplicates bằng perceptual thumbnail/MAD), phân chia tập train/val/test group-aware.
- **Dựa trên `src`**:
  - Đảm bảo split metadata tương thích với logic đọc thư mục `train/val/test` của `src/common/dataset.py`.
- **Cấu trúc các bước**:
  - `📌 BƯỚC 1: SETUP ENVIRONMENT & THƯ MỤC LÀM VIỆC`: Định nghĩa đường dẫn gốc `PROJECT_ROOT`, seed ngẫu nhiên.
  - `📥 BƯỚC 2: TÌM ẢNH TRÙNG HOÀN TOÀN (EXACT DUPLICATES)`: Tính MD5 hash cho từng ảnh, nhóm các ảnh trùng.
  - `🔍 BƯỚC 3: TÌM ẢNH GẦN TRÙNG (NEAR-DUPLICATES)`: Resize ảnh về 64x64 grayscale, tính khoảng cách MAD, gom nhóm bằng Union-Find.
  - `✂️ BƯỚC 4: PHÂN CHIA TẬP TRAIN / VAL / TEST (STRATIFIED SPLIT)`: Chia theo tỷ lệ 70/15/15 theo từng nhóm để tránh rò rỉ dữ liệu (data leakage).
  - `📊 BƯỚC 5: TRỰC QUAN HÓA & GHI LOG`: Vẽ biểu đồ phân bố split theo từng lớp, ghi kết quả vào `logs/01_preprocessing_and_split.log` và `runs/local_reports/split_summary.json`.

---

### 📓 `02_data_augmentation.ipynb`
- **Mục đích**: 
  - Khám phá các kỹ thuật tăng cường dữ liệu an toàn cho ảnh soi tai (xoay 10-12°, lật ngang, chỉnh độ sáng/tương phản nhẹ, KHÔNG lật dọc).
  - **Sinh 10.000 ảnh offline lưu vào thư mục `data/augmented_10k/` CHỈ DÀNH CHO TẬP TRAIN** (tập Val/Test giữ nguyên bản để đánh giá khách quan).
  - **Cơ chế Idempotent (Bỏ qua nếu đã tồn tại)**: Kiểm tra nếu thư mục `data/augmented_10k/train` đã có đủ ~10.000 ảnh thì tự động bỏ qua quá trình sinh, chỉ in thống kê trực quan.
- **Dựa trên `src`**:
  - Tái sử dụng logic biến đổi từ `src.common.transforms` (`RandomHorizontalFlip`, `RandomRotation(12)`, `ColorJitter`).
- **Cấu trúc các bước**:
  - `📌 BƯỚC 1: SETUP & LOAD TRANSFORMS TỪ SRC`: Import module biến đổi từ `src.common.transforms`.
  - `📥 BƯỚC 2: KIỂM TRA ĐIỀU KIỆN (IDEMPOTENCY CHECK)`: Kiểm tra nếu thư mục `data/augmented_10k/train` đã chứa >= 10.000 ảnh hợp lệ:
    - Nếu CÓ: Thông báo đã tồn tại, bỏ qua bước sinh ảnh, đọc thống kê trực tiếp.
    - Nếu CHƯA: Bắt đầu tiến trình sinh ảnh augment có kiểm soát.
  - `🔄 BƯỚC 3: TIẾN HÀNH SINH 10.000 ẢNH OFFLINE (CHỈ TẬP TRAIN)`:
    - Áp dụng xoay ngẫu nhiên (-12° đến +12°), lật ngang (p=0.5), thay đổi độ sáng/tương phản.
    - Lưu ra đĩa `data/augmented_10k/train/<class_name>/aug_<idx>.jpg`.
  - `📊 BƯỚC 4: TRỰC QUAN HÓA SO SÁNH (VISUALIZATION)`: Hiển thị lưới ảnh 4x4 so sánh ảnh gốc vs các biến thể augment vừa tạo.
  - `💾 BƯỚC 5: GHI LOG BACKUP`: Ghi tóm tắt số lượng ảnh trước và sau augment vào `logs/02_data_augmentation.log`.

---

### 📓 `03_train.ipynb`
- **Mục đích**: Thực hiện huấn luyện các kiến trúc ConvNeXt-Tiny (Baseline A, Concat Fusion B, Weighted Fusion C) từ đầu (from scratch) trên phần cứng local.
- **Hỗ trợ chọn nguồn dữ liệu**: Có cờ chuyển đổi giữa Dataset gốc (`data/processed_kaggle/images`) và Dataset đã augment 10k (`data/augmented_10k`).
- **Dựa trên `src`**:
  - Gọi thực thi qua `src.train` bằng subprocess/Python module để bảo vệ memory space của Jupyter kernel, hoặc import trực tiếp `make_loaders`, `MODELS`, `train_epoch`, `evaluate`.
- **Cấu trúc các bước**:
  - `📌 BƯỚC 1: CẤU HÌNH THÍ NGHIỆM & TÀI NGUYÊN`:
    - Chọn model: `a`, `b`, hoặc `c`.
    - Chọn data: `use_augmented_10k = True / False`.
    - Đặt tham số: `EPOCHS = 30`, `BATCH = 8`, `WORKERS = 0`, `SEED = 42`, `LR = 1e-4`, `RESUME = False`.
    - Kiểm tra bảo vệ RAM (< 70%).
  - `📥 BƯỚC 2: XÁC ĐỊNH MÔI TRƯỜNG HUẤN LUYỆN`: Đặt biến môi trường `CUDA_VISIBLE_DEVICES = "0"`, số luồng CPU `OMP_NUM_THREADS = "8"`.
  - `🚀 BƯỚC 3: TIẾN HÀNH HUẤN LUYỆN`:
    - Chạy huấn luyện qua `src.train` có ghi log trực tiếp ra console và file `logs/03_train_<model>.log`.
    - Lưu checkpoint `best.pt`, `last.pt`, và tiến trình `history.json` sau mỗi epoch.
  - `📈 BƯỚC 4: VẼ BIỂU ĐỒ TIẾN TRÌNH (LOSS & ACCURACY & F1)`: Đọc file `history.json` và vẽ biểu đồ Loss / Macro-F1 theo từng epoch ngay trong cell output.

---

### 📓 `04_evaluate.ipynb`
- **Mục đích**: Đánh giá chi tiết mô hình đã huấn luyện trên tập Test độc lập, tính toán đầy đủ các chỉ số y tế.
- **Dựa trên `src`**:
  - Sử dụng module `src.evaluate` hoặc `src.common.metrics` (`accuracy`, `macro_f1`, `per_class_f1`, `confusion_matrix`).
- **Cấu trúc các bước**:
  - `📌 BƯỚC 1: SETUP & CHỌN CHECKPOINT`: Trỏ đến thư mục run mong muốn (ví dụ `runs/a_42_local_rtx4050_seed42/best.pt`).
  - `📥 BƯỚC 2: LOAD MÔ HÌNH VÀ DATASET TEST`: Gọi hàm load loader từ `src/common/dataset.py` và model từ `src/models/`.
  - `🔍 BƯỚC 3: TÍNH TOÁN CÁC CHỈ SỐ METRICS`: Chạy inference trên tập test, tính Macro-F1, Precision, Recall, Accuracy.
  - `📊 BƯỚC 4: TRỰC QUAN HÓA MA TRẬN NHẦM LẪN (CONFUSION MATRIX)`: Vẽ biểu đồ nhiệt (Heatmap) Confusion Matrix cho 5 lớp bệnh lý tai.
  - `💾 BƯỚC 5: GHI LOG & LƯU KẾT QUẢ`: Xuất `metrics.json` và ghi log ra `logs/04_evaluate_<model>.log`.

---

### 📓 `05_compare_runs.ipynb`
- **Mục đích**: Tổng hợp và so sánh hiệu năng giữa các kiến trúc (A: Baseline, B: Concat Fusion, C: Weighted Fusion) trên cùng một bảng thống kê.
- **Dựa trên `src`**:
  - Đọc các file `metrics.json` và `config.json` sinh ra từ các lần chạy của `src.train` và `src.evaluate`.
- **Cấu trúc các bước**:
  - `📌 BƯỚC 1: SETUP & QUÉT THƯ MỤC RUNS`: Tự động tìm tất cả các thư mục con trong `runs/` có chứa `metrics.json`.
  - `📊 BƯỚC 2: TỔNG HỢP VÀO BẢNG PANDAS DATAFRAME`: Trích xuất Model, Seed, Accuracy, Macro-F1, Epoch tốt nhất, Thời gian chạy.
  - `📈 BƯỚC 3: BIỂU ĐỒ SO SÁNH HIỆU NĂNG`: Vẽ bar plot so sánh Macro-F1 và Accuracy giữa các mô hình A, B, C.
  - `💾 BƯỚC 4: XUẤT BẢNG SO SÁNH & GHI LOG`: Lưu `runs/local_reports/model_comparison.csv` và `logs/05_compare_runs.log`.

---

## 3. Lộ trình Triển khai (Action Plan)

1. **Giai đoạn 1: Chuẩn bị & Đồng bộ Code Base**:
   - Đảm bảo các module trong `src/common/` (`dataset.py`, `transforms.py`, `metrics.py`) và `src/models/` có thể được import mượt mà từ `notebooks/jupiter/`.
2. **Giai đoạn 2: Tạo chuỗi Notebooks theo đúng định dạng HUFLIT PTDLKD**:
   - Viết lần lượt:
     - `00_setup_and_audit.ipynb`
     - `01_preprocessing_and_split.ipynb`
     - `02_data_augmentation.ipynb` (có cơ chế kiểm tra nếu đã có 10k ảnh thì bỏ qua + hiển thị lưới ảnh + ghi log)
     - `03_train.ipynb` (vẽ loss/f1 curve + ghi log)
     - `04_evaluate.ipynb` (vẽ confusion matrix + per-class metrics + ghi log)
     - `05_compare_runs.ipynb` (vẽ bảng so sánh + bar chart + ghi log)
3. **Giai đoạn 3: Kiểm định cú pháp & Kiểm tra an toàn tài nguyên**:
   - Chạy script kiểm tra compile toàn bộ code cell trong các file `.ipynb`.
   - Xác nhận cơ chế `RAM Guard`, `num_workers = 0`, cơ chế ghi đè log trong `logs/` hoạt động chuẩn.
4. **Giai đoạn 4: Cập nhật tài liệu hướng dẫn**:
   - Cập nhật `notebooks/jupiter/README.md` hướng dẫn tuần tự từng bước cho người dùng.
