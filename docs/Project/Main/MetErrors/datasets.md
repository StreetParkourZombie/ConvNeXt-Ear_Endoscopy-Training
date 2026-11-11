# 🐛 PROBLEMS MET & SOLUTIONS — DATASETS

**Cập nhật:** 2026-10-27 01:35 GMT+7

Các vấn đề gặp phải khi xử lý dataset + cách giải quyết.

---

## 1. Figshare split sẵn bị LEAK train/test

- **Vấn đề:** 65 nhóm ảnh trùng MD5 xuyên qua `Training-validation` và `Testing` (68/160 ảnh test lặp trong train-val). Dùng nguyên = data leakage.
- **Giải pháp:** không tin split sẵn; tự MD5 dedupe + cluster near-dup + split theo nhóm (`scripts/prepare_data.py`).
- **Kết quả:** 510 ảnh sạch, 0 nhóm xuyên split.

## 2. Near-duplicate cùng bệnh nhân (nhiều frame/video)

- **Vấn đề:** 122 nhóm ảnh gần giống (MAD<6) — cùng bệnh nhân quay nhiều frame; random split sẽ để chúng rải cả train/test.
- **Giải pháp:** cluster bằng MAD trên thumbnail 64×64; mỗi nhóm giữ 1 đại diện; split theo nhóm.
- **Kết quả:** không còn ảnh cùng nhóm nằm 2 split; xung đột nhãn = 0.

## 3. ENTRep không có nhãn bệnh tai

- **Vấn đề:** Challenge@VNUHCM-US (566 ảnh) chỉ có `Classification` = vị trí giải phẫu (ear-left/right, nose, vc, throat) + `Type` = abnormal/normal — **thiếu 4 nhãn bệnh**.
- **Giải pháp:** loại khỏi pipeline chính; giữ làm tài liệu tham khảo.

## 4. Tên file trùng giữa 2 nguồn (Testing vs Training-validation)

- **Vấn đề:** ví dụ `o1.jpg` tồn tại ở cả `Testing/Chronic otitis media/` lẫn `Training-validation/Chronic otitis media/` — copy flat sẽ đè file.
- **Giải pháp:** đổi tên `<idx>_<tên gốc>` + copy vào cấu trúc `split/class/` (ImageFolder).
- **Kết quả:** 510 file unique, không đè, đúng chuẩn ImageFolder.

## 5. data.json ENTRep encode UTF-8 + console cp1252

- **Vấn đề:** in JSON có ký tự tiếng Việt ra PowerShell → `UnicodeEncodeError: 'charmap'`.
- **Giải pháp:** set `$env:PYTHONIOENCODING="utf-8"` trước khi chạy, hoặc ghi thẳng ra file.

## 6. ImageFolder cần cấu trúc split/class/ (bug bản đầu)

- **Vấn đề:** bản đầu copy ảnh flat vào `split/` → ImageFolder chỉ thấy 1 class.
- **Giải pháp:** copy vào `split/<class>/`.

## 7. PIL đọc nhanh 880 ảnh

- **Vấn đề:** audit lần đầu mở từng ảnh kiểm size/mode khá chậm.
- **Giải pháp:** chỉ mở ảnh unique sau MD5; thumbnail 64×64 cho clustering (nhanh, đủ độ nhạy).

## 8. Jupyter kernel cwd = `C:\` làm script audit fail

- **Vấn đề:** chạy `01_dataset_audit.ipynb` — kernel khởi động với cwd `C:\` → gọi `!python scripts/...` và `Path.cwd()` tìm root fail → `The system cannot find the path specified`.
- **Giải pháp:** notebook dùng path tuyệt đối `{ROOT.as_posix()}/scripts/...` + hardcoded fallback `ROOT = Path(r"D:\Master Exers\Deep Learning")` nếu không thấy `src/`.
- **Kết quả:** notebook chạy được dù VS Code mở kernel từ đâu.

## 9. `scripts/audit_dataset.py` in tiếng Việt crash trên console

- **Vấn đề:** print ký tự tiếng Việt → stdout Windows cp1252 → `UnicodeEncodeError`.
- **Giải pháp:** `sys.stdout.reconfigure(encoding="utf-8")` đầu script (đã patch).

## 10. Mất thư mục `data/processed_kaggle` do xóa nhầm

- **Vấn đề:** Khi thư mục dữ liệu đã qua tiền xử lý bị xóa, notebook báo lỗi `AssertionError: Không tìm thấy thư mục dataset`.
- **Giải pháp:** Bổ sung cơ chế dò tìm đa điểm `DATA_CANDIDATES` trong notebook (ưu tiên `processed_kaggle`, tự động fallback sang dataset thô tại `datasets/Kaggle/Otoscopic Image Dataset` hoặc `data/raw_kaggle`). Đồng thời notebook tiền xử lý có code xuất vật lý `shutil.copy2` tự tái tạo cây thư mục split.

## 11. Quy tắc Augmentation chuyên biệt cho ảnh màng nhĩ tai

- **Vấn đề:** Lật dọc (Vertical Flip) ảnh nội soi tai làm đảo lộn cấu trúc giải phẫu trên/dưới của cán búa (malleus handle) và tam giác sáng (cone of light), làm mô hình học sai tri thức y khoa.
- **Giải pháp:** Chỉ áp dụng xoay nhẹ (±12°), lật ngang (RandomHorizontalFlip p=0.5), điều chỉnh nhẹ độ sáng/tương phản (ColorJitter 0.2). Đồng thời áp dụng kiểm tra Idempotency (kiểm tra nếu đã đủ 10.000 ảnh thì bỏ qua để tránh sinh trùng lặp tốn tài nguyên).

## 12. Lỗi rò rỉ dữ liệu xuyên split (Cross-Split Data Leakage) do cửa sổ 40 trong Near-Duplicate Search

- **Vấn đề:** 
  - Mô hình đạt Val F1 và Test F1 cao bất thường (~0.99 - 1.00) ở 3 lớp `Acute Otitis Media`, `Cerumen Impaction`, `Chronic Otitis Media` dù huấn luyện *from scratch*.
  - Kiểm tra tương đồng thị giác chéo giữa các tập phát hiện **64 cặp ảnh gần trùng** (MAD < 6.0) giữa Train và Val, và **49 cặp** giữa Train và Test.
  - Điển hình: `ci (598).jpg` (Train) và `ci (1).jpg` (Val) có độ sai khác pixel MAD chỉ là 2.67 (cùng một bệnh nhân/cảnh chụp).
  - **Nguyên nhân gốc:** Ở Bước 3 của notebook tiền xử lý, thuật toán tìm ảnh gần trùng dùng cửa sổ chặn `min(i + 40, n)` trên giả định các ảnh cùng bệnh nhân sẽ nằm kề nhau theo tên file sau khi sắp xếp. Tuy nhiên, `ci (1).jpg` nằm ở vị trí index 0 còn `ci (598).jpg` ở index 553 (khoảng cách 553 > 40), khiến hai ảnh này không bao giờ được so sánh với nhau. Union-Find không gom chúng chung cụm, dẫn đến một ảnh bị gán vào Train và một ảnh rơi vào Val.
- **Giải pháp:**
  1. Loại bỏ cửa sổ chặn 40: quét toàn bộ các cặp ảnh trong cùng lớp ($O(n^2)$ cho từng lớp). Với mỗi lớp tối đa 600 ảnh, việc so sánh toàn bộ ma trận thumbnail 64×64 chỉ mất dưới 3 giây qua vectorized broadcasting của NumPy.
  2. Bổ sung cơ chế **Stratified Group Split theo từng lớp** để đảm bảo tỷ lệ phân chia 70/15/15 đồng đều cho mọi lớp bệnh lý, tránh hiện tượng lệch tỷ lệ do bốc thăm cụm thuần ngẫu nhiên.
  3. Thêm assert/kiểm định chéo tự động MAD giữa các tập sau khi chia: cảnh báo ngay lập tức nếu còn tồn tại bất kỳ cặp ảnh nào có MAD < 6.0 xuyên tập.