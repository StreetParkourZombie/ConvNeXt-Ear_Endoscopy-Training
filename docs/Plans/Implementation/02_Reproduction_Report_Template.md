# Mẫu Báo cáo Đánh giá Thực nghiệm (Model Evaluation Report Template)

File này dùng để ghi nhận chi tiết mỗi lần chạy thực nghiệm cho các mô hình phân loại ảnh nội soi tai.

## 1. Thông tin mô hình & Chạy thực nghiệm
- **Mã mô hình / Run name:** (ví dụ: `a_42_baseline_seed42`, `b_42_concat_seed42`, `c_42_weighted_seed42`)
- **Kiến trúc:** ConvNeXt-Tiny (Baseline / Concat Fusion / Weighted Fusion)
- **Seed:** (42 / 2024 / 7 / ...)
- **Ngày chạy:**
- **Môi trường & Phần cứng:** (GPU, Driver, CUDA version, PyTorch version)

## 2. Dữ liệu & Huấn luyện
- **Tập dữ liệu:** Kaggle Otoscopic Image Dataset (3.000 ảnh gốc)
- **Phân chia:** Train / Val / Test (kèm kích thước tập)
- **Augmentation tập train:** (Mô tả các kỹ thuật áp dụng)
- **Siêu tham số:**
  - Batch size:
  - Learning rate & Optimizer:
  - Scheduler:
  - Epochs & Early stopping criteria:

## 3. Kết quả định lượng trên tập Test
- **Overall Accuracy:**
- **Macro-F1:**
- **Macro-Precision:**
- **Macro-Recall:**
- **Per-class Metrics (Precision / Recall / F1):**
  - Acute Otitis Media:
  - Cerumen Impaction:
  - Chronic Otitis Media:
  - Myringosclerosis:
  - Normal:
- **Confusion Matrix:**

## 4. Tài nguyên & Độ trễ
- **Số lượng tham số (Trainable Parameters):**
- **Độ trễ suy luận trung bình (Inference Latency per sample/batch, ms):**
- **Dung lượng VRAM sử dụng (Peak VRAM):**

## 5. Nhận xét & Đánh giá
- Phân tích lỗi (Error analysis từ Confusion Matrix).
- So sánh tương quan với baseline.
- Điểm bất thường hoặc lưu ý kỹ thuật.
