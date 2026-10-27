# 03 — CLUSTERING ANALYSIS (CHỐNG RÒ RỈ DỮ LIỆU)

**Cập nhật:** 2026-10-26 00:30 GMT+7

## 🎯 Mục tiêu

Tìm và gom các ảnh **gần như giống hệt** (cùng bệnh nhân/video, khác frame) để chúng không rơi vào cả train lẫn test.

## BƯỚC 1: TẠI SAO CẦN

- Dataset Figshare là ảnh cắt từ video nội soi → mỗi bệnh nhân có nhiều frame gần giống nhau.
- Nếu 1 frame vào train, 1 frame vào test → mô hình chỉ cần "nhớ" frame là ăn gian → điểm test ảo.
- MD5 chỉ bắt ảnh giống y hệt; **ảnh cùng video phải dùng perceptual hash**.

## BƯỚC 2: PHƯƠNG PHÁP

1. **MD5** — ảnh trùng byte chính xác (66 nhóm).
2. **dHash (8×8)** — perceptual hash: 64-bit, Hamming distance ≤ 6 = gần trùng.
3. **MAD trên thumbnail 64×64** — mean abs diff grayscale, ngưỡng < 6.0 → nhóm.

Thực tế dùng **MAD** làm tiêu chí chính (dHash cho thêm bằng chứng; cả 2 cho kết quả tương đồng).

## BƯỚC 3: KẾT QUẢ

| Chỉ số | Giá trị |
|---|---|
| Nhóm ≥2 ảnh | 122 |
| Ảnh nằm trong nhóm | 423 |
| Nhóm lớn nhất | 14 ảnh |
| Nhóm xuyên split | 45 (test gốc lẫn train-val) |
| **Xung đột nhãn trong nhóm** | **0** |

## BƯỚC 4: CHỌN ĐẠI DIỆN

- Mỗi nhóm giữ **1 ảnh đại diện** (ưu tiên ảnh từ Training-validation để giữ dữ liệu).
- 510 ảnh sạch cuối cùng.

## BƯỚC 5: SPLIT THEO NHÓM

- Toàn bộ nhóm (gồm ảnh không trùng) đi cùng 1 split → không leak.
- 70/15/15 tầng lớp, seed 42 → train 356 / val 76 / test 78.

## KEY FINDINGS

1. Dataset gốc **leak nghiêm trọng** (65/66 nhóm trùng xuyên split) — bắt buộc xử lý.
2. Ngưỡng MAD < 6 cân bằng giữa diệt leak và giữ dữ liệu; nhãn nhất quán 100%.
3. Giới hạn: không có ID bệnh nhân thật → cluster theo ảnh là xấp xỉ; có thể còn sót cặp MAD 6–12. (Nêu trong báo cáo.)