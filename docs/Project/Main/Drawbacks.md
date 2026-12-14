# Hạn Chế Và Thách Thức Dự Án (Project Drawbacks & Limitations)

> **Trạng thái đã đối chiếu (2026-12-02, bổ sung G 2026-12-07):** run A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432; G dùng train `data/augmented_10k` và val/test MAD=1. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


Tài liệu ghi nhận trung thực các hạn chế phương pháp luận, dữ liệu và kiến trúc trong hệ thống phân loại bệnh học màng nhĩ qua ảnh nội soi tai (Otoscopic Image Classification).

---

## 1. Dữ Liệu & Nguồn Gốc (Dataset Provenance & Quality)

### 1.1. Thiếu metadata lâm sàng trên tập Kaggle (Otoscopic Image Dataset)
- Dataset Kaggle gồm 3,000 ảnh gán nhãn 6 lớp nhưng **hoàn toàn thiếu metadata y tế**: không có tuổi, giới tính, tai trái/phải, tiền sử bệnh án, thiết bị chụp hoặc quy trình thu thập.
- Không có mã định danh bệnh nhân (Patient ID) gốc từ bệnh viện/phòng khám. Việc gom cụm bệnh nhân phải dựa vào thị giác máy tính thay vì hồ sơ y tế chuẩn.
- Ngược lại, tập Figshare dù có nguồn gốc bài báo bình duyệt (*PLOS ONE 2020, Livingstone et al.*) nhưng số lượng mẫu nhỏ, phân bố góc chụp và ánh sáng khác biệt đáng kể với Kaggle.

### 1.2. Kích thước mẫu độc lập thực tế nhỏ (Small Effective Sample Size)
- Dù số lượng file danh nghĩa là 3,000 ảnh (hoặc ~484 ảnh gốc trước khi tác giả bộ dữ liệu nhân bản 6 lần bằng phép biến đổi dihedral), kích thước mẫu độc lập thực sự chỉ tương đương **~404 bệnh nhân/tai độc lập**.
- Chia tập 70/15/15 theo cluster khiến tập Test chỉ có 62 cụm độc lập (tương ứng 432 file ảnh).
- Do số lượng cụm ở tập Test nhỏ, khoảng tin cậy Bootstrap 95% tương đối rộng (Cluster Bootstrap 95% CI: `[0.8753, 0.9396]` trên 5-fold CV Model A), làm tăng độ bất định thống kê khi triển khai thực tế.

---

## 2. Ngưỡng MAD = 6.0 & Hiện Tượng Gom Cụm Quá Mức (Over-clustering)

### 2.1. Đánh đổi giữa rò rỉ dữ liệu (Data Leakage) và cỡ mẫu
- Ngưỡng Mean Absolute Difference (MAD) = 6.0 được áp dụng có chủ đích nhằm ưu tiên tuyệt đối nguyên tắc **Zero Data Leakage** trong y tế:
  - Bản sao dihedral thực sự (rot90, flip) có $\text{MAD} < 1.0$ (p50 = 0.31, p95 = 0.43).
  - Khung hình liên tiếp trích xuất từ cùng video nội soi có $2.0 \le \text{MAD} \le 5.5$.
  - Đặt ngưỡng MAD = 6.0 đảm bảo chặn 100% rò rỉ ảnh biến thể từ cùng một bệnh nhân giữa Train và Val/Test.

### 2.2. Nhược điểm: Phân bố MAD liên tục và gom cụm quá đà
- Đo đạc thực nghiệm cho thấy không có khoảng trống rõ ràng (gap) giữa bản sao dihedral và ảnh của các bệnh nhân khác nhau mang bệnh lý tương đồng (màng nhĩ cùng góc chụp, viền tối tròn đồng nhất).
- Hậu quả:
  - Dự án thu được **404 cụm thay vì ~484 cụm chuẩn**.
  - Khoảng **972 / 3,000 ảnh** bị gom chung với ảnh gốc khác không cùng nguồn gốc phát sinh.
  - Xuất hiện các cụm kích thước lớn bất thường (12, 18, 24, 30 ảnh thay vì kích thước chuẩn 6 ảnh), chứng minh có từ 2 đến 5 nguồn gốc ảnh khác nhau bị dính vào một cụm.
  - Làm giảm kích thước dữ liệu độc lập khả dụng trong các tập chia K-Fold và Test.

### 2.3. Thiếu thực nghiệm độ nhạy đa ngưỡng (Sensitivity Analysis on MAD)
Đã chạy ablation MAD=1..6 cho A–F. Kết quả nội bộ và Figshare nằm trong `Metrics.md`; MAD=1 vẫn là ngưỡng chốt từ audit leakage, không chọn theo điểm test.

---

## 3. Kiến Trúc Mô Hình & Đánh Đổi Hiệu Năng (Architecture Trade-offs)

### 3.1. Độ phức tạp tính toán của cơ chế Attention (Model D - SGA-Fusion)
- Mô hình D (Spatial-Guided Cross-Attention Fusion) bổ sung cơ chế Cross-Attention tại Stage 3 của ConvNeXt-Tiny:
  - Dù cải thiện F1-score đáng kể trên lớp khó *Myringosclerosis* (0.9412 so với 0.8250 ở Baseline A, +14.1%), số lượng phép tính FLOPs và tham số tăng nhẹ so với mạng trích xuất đơn.
  - Độ trễ suy luận trên GPU đạt **8.35 ms** (đáp ứng realtime lâm sàng), nhưng trên thiết bị biên (Edge Device / Smartphone không có GPU chuyên dụng) sẽ đòi hỏi tối ưu lượng tử hóa (INT8 Quantization / TensorRT) bổ sung.

### 3.2. Mất cân bằng dữ liệu tự nhiên và lớp khó phân biệt
- Lớp *Myringosclerosis* (vôi hóa màng nhĩ) và *Tympanostomy Tube* (ống thông nhĩ) có tổn thương cục bộ rất nhỏ trên màng nhĩ. Baseline đơn luồng toàn cục (Model A) dễ bỏ sót các đốm vôi hóa nhỏ nếu không có nhánh phóng to/chú ý không gian.
- Các góc chụp màng nhĩ bị ráy tai che khuất một phần vẫn gây nhầm lẫn phân loại giữa *Normal* và *Otitis Media*.

---

## 4. Kiểm Thử Ngoại Kiểm (External Validation)

- Đã có external validation trên Figshare: 160 ảnh / 4 lớp, A–F theo MAD=1..6. Chưa có prospective clinical validation trên luồng video bệnh viện thực tế.



## Hạn chế đã xác nhận sau demo inference

Inference demo trả nhãn lớp và xác suất; attention map chỉ cho biết trọng số chú ý của mô hình. Chưa có ground truth bbox/mask hoặc đánh giá IoU/pointing-game, nên không được kết luận mô hình xác định được vị trí, kích thước hay hình thái tổn thương nhỏ. Cần localization dataset và đánh giá độc lập trước khi đưa ra output vị trí tổn thương. Kết quả cũng chưa có multi-seed, bootstrap CI cho tất cả model; external validation Figshare đã có trong `logs/backup/figshare_all_mad_all_models.csv`, nhưng localization vẫn chưa có mask GT.

## 5. Hạn chế riêng của Model G (2026-12-14)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G; chưa xác nhận ablation gate/no-JS.

- Train không hoàn tất 30 epoch: server restart và CUDA/CUDNN crash; dùng checkpoint epoch 9.
- ECE classifier gần như không giảm sau temperature scaling; gate ECE không đổi — kết quả trước sửa `src/calibrate_g.py` trên `g_42_local_jupyter_g`. Flow hiện tại: `collect` chia logits nhánh cho `gate_branch_temperature`, logits classifier cho `classifier_temperature`, fit+áp `t_gate` rồi fit `t_cls`; chưa có số liệu sau sửa được xác nhận.
- Chưa có bootstrap CI, ablation gate/no-JS được xác nhận, hoặc ma trận prior art riêng. Figshare MAD=1..6 cho G có artifact trong `logs/test/figshare_all_mad_all_models_test.csv`.
- Gate uncertainty thích nghi từ UAGF (3 backbone ConvNeXt-Base/Swin-Tiny/EfficientNet-B3, SE, z-score, Optuna-XGBoost, ISIC, không dùng JS); JS là mở rộng riêng của project. Model G giữ 2 backbone train từ đầu, không SE/z-score/XGBoost. Không được trình bày là phát minh mới.
