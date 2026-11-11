# Dataset Selection — Chuyển sang Kaggle Otoscopic Image Dataset

**Cập nhật:** 2026-11-08
**Trạng thái:** THAY ĐỔI QUYẾT ĐỊNH — dataset chính đổi từ Figshare Ear Imagery sang Kaggle Otoscopic Image Dataset.
**Tài liệu cũ (Figshare rationale):** [Dataset_Selection_Figshare.md](file:///d:/Master%20Exers/Deep%20Learning/docs/Project/Main/Dataset_Selection_Figshare.md) — giữ làm phụ lục đối chứng.

---

## 1. Lý do đổi

| Tiêu chí | Figshare Ear Imagery | Kaggle Otoscopic |
|---|---:|---:|
| Ảnh gốc | 880 | 3.000 |
| Ảnh sau dedupe MD5 | 811 | 2.922 |
| **Ảnh sạch sau near-dup** | **510** | **2.244** |
| Lớp | 4 | 5 |
| Cân bằng lớp | lệch (52–193) | 600/lớp gốc, 244–365/lớp sau gộp |
| Resolution | không đều | đồng nhất 500x500 |
| Nhãn xung đột trong nhóm gộp | 0 | 0 |

Bộ 510 ảnh khiến val F1 bão hòa (~0.98) sau epoch thứ 10 — không còn dư địa để chứng minh fusion tốt hơn baseline một cách có ý nghĩa thống kê. 2.244 ảnh sạch đủ để:
- Đo khoảng tin cậy (bootstrap CI) hẹp hơn trên test.
- Chạy 3 seed × 3 model mà không sợ nhiễu split.
- Ablation theo stage (2,3,4) / (3,4) / (4) có ý nghĩa hơn.

## 2. Pipeline chuẩn bị dữ liệu

Script: [prepare_data_kaggle.py](file:///d:/Master%20Exers/Deep%20Learning/scripts/prepare_data_kaggle.py)

```
python scripts/prepare_data_kaggle.py                  # threshold MAD 6.0
python scripts/prepare_data_kaggle.py --threshold 4.0  # chặt hơn (khuyến nghị cho báo cáo cuối)
```

Các bước (giống pipeline Figshare nhưng sửa 2 điểm yếu):

1. **MD5 dedupe:** 3000 → 2922 (bỏ 78 bản trùng byte — frame video trùng nguyên).
2. **Near-dup union-find** trên thumbnail 64x64 xám, MAD < 6.0: 366 nhóm, 1044 ảnh.
3. **Gán nhãn nhóm theo ĐA SỐ** (pipeline Figshare lấy theo ảnh đại diện — sai tiềm ẩn nếu ảnh đại diện mang nhãn thiểu số). Nhóm xung đột nhãn: 0.
4. **Split 70/15/15 tầng lớp THEO NHÓM** → không leak train/val/test.

## 3. Phân bố sau làm sạch (threshold 6.0, seed 42)

| Split | AOM | Cerumen | COM | Myringo | Normal | Tổng |
|---|---:|---:|---:|---:|---:|---:|
| train | 365 | 365 | 344 | 252 | 244 | **1570** |
| val | 78 | 78 | 74 | 54 | 52 | **336** |
| test | 79 | 79 | 74 | 54 | 52 | **338** |

Gộp mạnh nhất ở Myringosclerosis (600 → 360) và Normal (600 → 348): hai lớp này gốc là frame video lặp. AOM/Cerumen/COM gần như nguyên vẹn.

## 4. Bài học về Cửa sổ tìm kiếm Near-Duplicate (Lessons Learned)

- Thuật toán tìm kiếm ảnh gần trùng bắt buộc phải thực hiện trên **toàn bộ cặp ảnh trong cùng lớp ($O(n^2)$ pairwise matrix)**.
- **Tuyệt đối không dùng cửa sổ chặn $k$ lân cận** (ví dụ $k=40$) vì các frame gần trùng của cùng một bệnh nhân có thể nằm cách xa nhau hàng trăm chỉ số (như trường hợp `ci (1).jpg` và `ci (598).jpg` cách nhau 553 vị trí).
- Việc quét toàn bộ ma trận MAD kết hợp **Stratified Group Split theo từng lớp** là yêu cầu bắt buộc để triệt tiêu hoàn toàn rò rỉ dữ liệu xuyên split.

## 4. Ảnh hưởng lên đề tài

- Đề tài vẫn là **ConvNeXt-Tiny + fusion đa tỉ lệ**. Không đổi kiến trúc, không đổi A/B/C.
- Số lớp đổi 4 → 5. Model đã dùng `num_classes=len(classes)` → tự thích nghi, không cần sửa code.
- [dataset.py](file:///d:/Master%20Exers/Deep%20Learning/src/common/dataset.py) đọc env `OTOSCOPE_DATA_ROOT` (mặc định `data/processed_kaggle/images`). Chạy lại Figshare: `$env:OTOSCOPE_DATA_ROOT="data/processed/images"`.
- Runs Figshare cũ đã chuyển sang `runs_figshare/` để không bị ghi đè.

## 5. Rủi ro cần nêu trung thực trong báo cáo

1. **Provenance yếu.** Trang Kaggle không có Authors/paper gốc → không trích dẫn được nguồn gán nhãn. Figshare có paper PLOS ONE 2020 (Viscaino et al.) với ENT specialist validate. **Dùng Figshare làm phụ lục đối chứng để bù điểm yếu này.**
2. **Frame video.** Dataset là chuỗi frame từ video otoscope → near-dup nhiều. Báo cáo phải nêu rõ đã gộp bằng `MAD < threshold` trên thumbnail; nếu hội đồng hỏi sâu, hạ về 4.0 và chạy lại.
3. **Không cluster theo bệnh nhân.** Cùng bệnh nhân khác góc chụp vẫn có thể nằm khác split. Đã nêu ở phần limitation.
4. **AOM là lớp mới** không có trong Figshare. AOM vẫn thuộc phổ bệnh tai giữa → chấp nhận, nhưng phải ghi rõ trong mục "phạm vi".

## 6. Trả lời nhanh nếu thầy hỏi

> **"Sao đổi dataset?"** — Bộ Figshare chỉ còn 510 ảnh sạch sau khi loại trùng; val F1 bão hòa ở epoch 10, không đủ để đánh giá fusion một cách thuyết phục. Kaggle Otoscopic cho 2.244 ảnh sạch qua cùng pipeline → gap baseline vs fusion đo được với độ tin cậy cao hơn.

> **"Kaggle không có paper gốc, sao dùng?"** — Dùng làm dataset chính vì quy mô + cân bằng; giữ Figshare (có paper + ENT validate) làm phụ lục so sánh kiến trúc trên tập nhỏ. Toàn bộ kết quả Figshare trình bày trong phụ lục, kết quả Kaggle là kết quả chính.

> **"Near-dup xử lý thế nào?"** — MD5 chính xác → 2922; MAD trên thumbnail 64x64 + union-find → 2244 đại diện; split theo nhóm, không leak. 0 nhóm xung đột nhãn.
