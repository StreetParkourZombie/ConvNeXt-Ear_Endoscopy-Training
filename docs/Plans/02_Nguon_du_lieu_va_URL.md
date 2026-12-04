# 02 — Nguồn dữ liệu, URL và kiểm soát rò rỉ

## 1. Dataset hiện có

| Thuộc tính | Trạng thái đã kiểm tra |
|---|---|
| Project | `D:\Master Exers\Deep Learning` |
| Số lớp | 5: Acute Otitis Media, Cerumen Impaction, Chronic Otitis Media, Myringosclerosis, Normal |
| Dataset gốc | Folder có 3.000 file (600/lớp); manifest audit hiện có 2.922 nội dung byte-unique, trùng chính xác 78 file ở Acute Otitis Media. Chưa chứng minh các bản trùng là cùng patient/source hay cùng nguồn gốc; dùng 3.000 làm file count, không gọi 2.922 là số bệnh nhân/đơn vị độc lập |
| Augmented train | `data/augmented_10k/train/`: 5 lớp × 2.000 file = 10.000 file |
| Augmentation log | `logs/02_data_augmentation.log` |
| Loader hiện tại | `src/common/dataset.py`; mặc định `data/processed_kaggle/images`, override bằng `OTOSCOPE_DATA_ROOT` |
| Loader splits | Đọc `{root}/train`, `{root}/val`, `{root}/test` bằng ImageFolder |
| Kaggle source | `ucimachinelearning/otoscopic-image-dataset`, ID `6933021`, v1; CC0; 3,000 JPEG/5 classes; matching local folder |

**Cảnh báo số lượng:** 10.000 là số file train sau augmentation, không phải 10.000 ảnh độc lập. Biến thể từ cùng ảnh gốc có tương quan và không được coi là đơn vị mẫu độc lập. Không tuyên bố đáp ứng yêu cầu 10.000 rows nếu chưa được giảng viên đồng ý bằng văn bản.

## 2. URL nguồn

Nguồn được xác minh 2026-11-11 từ Kaggle public API: dataset `ucimachinelearning/otoscopic-image-dataset`, ID `6933021`, version `1`, owner UCI Machine Learning, license `CC0: Public Domain`; record mô tả 3.000 JPEG, 5 lớp × 600 và khớp tên lớp/số file trong thư mục local. Trang: https://www.kaggle.com/datasets/ucimachinelearning/otoscopic-image-dataset . Bằng chứng metadata trực tiếp: https://www.kaggle.com/api/v1/datasets/view/ucimachinelearning/otoscopic-image-dataset . Bản cập nhật hiển thị 2025-03-21.

**Giới hạn provenance:** Kaggle record này xác nhận dataset listing và license, nhưng chưa xác định nguồn gốc từng ảnh, source paper, patient IDs hay quan hệ ảnh theo video/bệnh nhân. Kaggle candidate `mahmoudelkhateeb/...` tra trước đó là sai owner và trả 404; không dùng URL đó nữa. Không được gọi 2.922 MD5-unique files là 2.922 bệnh nhân/mẫu độc lập.

**Local audit 2026-11-11:** thư mục có 3.000 file, 600/lớp. Manifest `docs/Plans/kaggle_otoscopic_image_manifest.jsonl` ghi path/class/bytes/MD5/dHash/kích thước/mode/format; 2.922 nội dung byte-unique, với 78 exact duplicate files trong Acute Otitis Media. Trùng byte không tự cho biết quan hệ patient/source. Prep log ghi 78 exact-duplicate groups và 1.175 near-duplicate pairs; cần rà soát thuật toán, các nhóm và split.

**Việc cần làm:** lưu Kaggle metadata JSON snapshot hoặc hash/citation manifest; xác minh nhãn/nguồn ảnh và khả năng truy nguyên source/patient IDs. Ghi bằng chứng vào kế hoạch; nếu không có IDs thì giới hạn claim generalization thành image-level, không patient-independent.

## 3. Data leakage protocol

1. Xác định ảnh gốc và `source_id`; nếu có patient/study ID, dùng ID đó làm nhóm split.
2. Chia train/validation/test theo source/patient trước mọi augmentation.
3. Tạo augmented variants chỉ từ train sources; val/test giữ ảnh gốc, dùng deterministic evaluation transforms.
4. Kiểm tra duplicate/near-duplicate qua hash và perceptual hash; mọi sibling phải ở cùng split.
5. Lưu manifest: `path, class, source_id, patient_id_if_available, split, parent_path, augmentation, seed`.
6. Tách test khóa kín; tuning và early stopping chỉ dùng validation.
7. Ghi rõ nếu patient/source ID không tồn tại: đây là limitation; không tuyên bố patient-independent generalization.

## 4. Determinism và provenance

Notebook `rotebooks/jupiter/02_data_augmentation.ipynb` chưa cố định seed và chưa lưu provenance theo từng ảnh (theo lần kiểm tra trước). Cần cập nhật pipeline để lưu seed, parent/source path, transform parameters, package versions, input/output hashes. Chỉ ghi seed tổng thể là chưa đủ nếu augmentation random state không được khống chế.

## 5. Ngưỡng dữ liệu và câu hỏi giảng viên

Hỏi trực tiếp:

- “10.000 rows” có nghĩa 10.000 ảnh nguồn độc lập hay chấp nhận ảnh train sau augmentation?
- Nếu chấp nhận augmented files, cần tính theo số file hay số source images?
- Có yêu cầu tối thiểu theo từng lớp, patient, hay split không?

Cho tới khi có câu trả lời, báo cáo song song: số ảnh nguồn; số ảnh train sau augmentation; số source ID/patient ID độc lập; số ảnh mỗi lớp và split.
