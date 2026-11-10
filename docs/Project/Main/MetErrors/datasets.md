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