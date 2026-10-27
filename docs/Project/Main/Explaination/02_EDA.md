# 02 — EXPLORATORY DATA ANALYSIS (EDA)

**Cập nhật:** 2026-10-26 00:30 GMT+7

## 🎯 Mục tiêu

Hiểu dữ liệu nội soi tai trước khi train: phân bố lớp, chất lượng ảnh, độ khó.

## BƯỚC 1: DATASET OVERVIEW (SAU PREPROCESSING)

| Hạng mục | Giá trị |
|---|---|
| Tổng ảnh sạch | 510 |
| Kích thước ảnh | 420 × 380 (đồng nhất) |
| Màu | RGB (JPG) |
| Lớp | 4, cân bằng (~195–212 trước cluster) |

## BƯỚC 2: PHÂN BỐ LỚP

- Sau cluster: Chronic otitis media 201, Earwax plug 212, Myringosclerosis 203, Normal 195.
- **Gần cân bằng** — cross-entropy thường là đủ; macro-F1 vẫn là chỉ số chính (đề phòng chênh lệch nhỏ).

## BƯỚC 3: CHẤT LƯỢNG NHÃN

- Nhãn 4 lớp rõ ràng, do nguồn Figshare công bố (đã dùng trong nhiều nghiên cứu).
- Cluster near-dup: **0 xung đột nhãn** — cùng nhóm ảnh luôn cùng 1 lớp → nhãn nhất quán.

## BƯỚC 4: ĐẶC ĐIỂM ẢNH NỘI SOI TAI

- Vùng quan tâm (màng nhĩ) nằm giữa, có ống soi che viền → augmentation phải nhẹ (không flip quá mạnh, không crop quá sát lề).
- Ảnh cùng bệnh nhân quay nhiều frame → gần như giống hệt (MAD 2–5) → lý do phải cluster.
- Ảnh giữa các lớp có thể rất giống nhau (ví dụ: ráy tai che màng nhĩ vs viêm mạn) → kỳ vọng confusion chủ yếu giữa vài cặp lớp.

## BƯỚC 5: ĐỘ KHÓ & HÀM Ý

| Quan sát | Hàm ý |
|---|---|
| Dataset nhỏ (510) | Pretrained backbone bắt buộc, không train từ đầu |
| Ảnh đồng nhất kích thước | Không cần resize phức tạp; 224² chuẩn |
| Gần cân bằng | Không cần class weights (chỉ bật nếu macro-F1 thấp ở lớp cụ thể) |
| Trùng lặp nội tại bệnh nhân | Split theo group (đã làm) |

## KEY FINDINGS

1. Dataset sạch, cân bằng, nhãn nhất quán ✅
2. Khó khăn chính: **số lượng nhỏ** + **ảnh cùng bệnh nhân gần giống nhau** → overfit là rủi ro số 1.
3. Augmentation ưu tiên: crop nhẹ, flip ngang, xoay 12°, color jitter nhẹ — giữ cấu trúc giải phẫu.