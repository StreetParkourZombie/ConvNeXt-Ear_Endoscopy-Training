# Quy tắc Nghiên cứu cho Project Deep Learning (ConvNeXt-Tiny + Feature Fusion)

## Nguồn tài liệu bài giảng
1. `01_Tổng quan PPNCKH.pdf` - Tổng quan nghiên cứu khoa học (TS. Trần Minh Thái)
2. `02_Tong Quan Tai Lieu.pdf` - Tổng quan tài liệu  
3. `03_Phuong Phap Luan Thiet Ke NC.pdf` - Phương pháp luận thiết kế nghiên cứu

## Quy tắc tổng hợp từ 3 bài giảng

### 1. Phương pháp luận nghiên cứu (PPNCKH)
- **DIKW Model**: Data (Ảnh nội soi tai thô) → Information (Đặc trưng đa tầng từ ConvNeXt) → Knowledge (Hiệu quả và sự đánh đổi giữa các cơ chế fusion B0/B1/B2) → Wisdom (Chiến lược trích chọn đặc trưng tin cậy hỗ trợ sàng lọc bệnh lý tai).
- **Tư duy khoa học 3 cách**: Phân tích (tách các tầng biểu diễn CNN), tổng hợp (kết hợp đa tỉ lệ), đánh giá (đối chứng có kiểm soát A/B/C).
- **W5H2 Framework**:
  - What: Đánh giá tác động của feature fusion đa tầng (nông–sâu) trong ConvNeXt-Tiny.
  - Who: 5 lớp bệnh lý tai trong tập dữ liệu (không suy rộng thành quần thể lâm sàng).
  - Where: Môi trường thực nghiệm cục bộ (PyTorch, RTX 4050 GPU, fixed CUDA/seeds).
  - When: Protocol đóng băng trước khi đánh giá tập test.
  - Why: Kiểm tra xem đặc trưng mức nông (vân bề mặt, màng nhĩ) kết hợp mức sâu (ngữ cảnh) có cải thiện phân loại 5 lớp không.
  - How: Thực nghiệm đối chứng có kiểm soát A/B/C (Baseline vs Concat vs Weighted).
  - How Much: 3.000 ảnh gốc Kaggle (600/lớp); 10.000 ảnh augmented (chỉ trên train).
- **FINER Criteria**: Feasible (đã có pipeline chạy được), Interesting (cơ chế fusion đa tầng), Novel (khoảng trống hẹp: ConvNeXt-Tiny multi-level fusion trên bộ 5 lớp), Ethical (dữ liệu mở CC0, không lộ PII), Relevant (đúng chuẩn môn Deep Learning).

### 2. Thiết kế nghiên cứu và Tạo tác khoa học (DSRM)
- **4 dạng tạo tác khoa học**: Concepts, Models, Methods, Instantiations.
- **Yêu cầu ThS**: Đóng góp ít nhất dạng 2 (Models) và 3 (Methods):
  - **Models (SO2 - 40% tỷ trọng)**: Kiến trúc Concat Multi-Level Feature Fusion (B1) và Learned Weighted Multi-Level Fusion (B2) dựa trên backbone ConvNeXt-Tiny.
  - **Methods**: Giao thức kiểm soát rò rỉ dữ liệu (Audit protocol): chia train/val/test theo cấp độ ảnh gốc trước khi augment, kiểm tra exact/near-duplicate, deterministic test transforms.
  - **Instantiations**: Pipeline mã nguồn PyTorch hoàn chỉnh, logs, checkpoints (`runs/`), metrics JSON/CSV.

### 3. Đạo đức nghiên cứu & Liêm chính học thuật
- **Nguồn tài liệu**: Ưu tiên tạp chí thuộc Scopus/WoS, nhà xuất bản uy tín (Elsevier, Springer, IEEE, PLOS, Wolters Kluwer). Không sử dụng tạp chí săn mồi (predatory journals).
- **Tránh thổi phồng (No over-claiming)**:
  - Báo cáo trung thực kết quả âm (nếu B1/B2 không vượt B0).
  - Khai báo rõ 10.000 ảnh là biến thể sinh từ data augmentation, không phải 10.000 bệnh nhân độc lập.
  - Không gọi mô hình là "công cụ chẩn đoán lâm sàng" khi chưa có thử nghiệm lâm sàng độc lập.

### 4. Báo cáo khoa học
- **Cấu trúc IMRAD**: Introduction, Methods, Results, and Discussion.
- **Trích dẫn chuẩn IEEE**: Trích dẫn chính xác DOI, tên tác giả, năm và nguồn xuất bản chính thống.
- **Báo cáo định lượng**: Mean ± SD qua nhiều seed (42, 2024, 7), khoảng tin cậy (CI), per-class precision/recall/F1, confusion matrix, số lượng tham số và độ trễ (latency ms).
