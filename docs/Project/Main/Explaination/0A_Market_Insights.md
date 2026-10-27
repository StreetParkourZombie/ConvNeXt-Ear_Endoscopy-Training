# 0A — MARKET INSIGHTS (INSIGHT TỪ DỮ LIỆU Y KHOA)

**Cập nhật:** 2026-10-26 00:30 GMT+7

## 1. Tổng quan

Phân loại ảnh nội soi tai 4 lớp: **Normal**, **Earwax plug**, **Myringosclerosis**, **Chronic otitis media**.

## 2. Insight theo lớp

| Lớp | Đặc trưng ảnh | Khó/ Dễ | Ghi chú lâm sàng |
|---|---|---|---|
| Normal | Màng nhĩ sáng, phản xạ đều | Dễ | — |
| Earwax plug | Khối màu vàng/nâu che màng nhĩ | Dễ–TB | Đặc trưng màu sắc mạnh |
| Myringosclerosis | Mảng trắng cứng trên màng nhĩ | TB | Dễ nhầm với Normal (mảng trắng ≠ phản xạ sáng) |
| Chronic otitis media | Màng nhĩ thủng/dày, dịch, mủ | TB–Khó | Đa dạng biểu hiện, dễ nhầm với Earwax |

## 3. Nhóm nhầm lẫn dự kiến

- **Normal ↔ Myringosclerosis:** cả hai đều có vùng trắng sáng → cần đặc trưng texture tinh.
- **Earwax ↔ Chronic otitis media:** khối đặc + dịch tiết → màu sắc và vị trí chồng lấn.
- → Chính là động lực của **multi-scale fusion**: stage 2/3 bắt texture, stage 4 bắt ngữ cảnh.

## 4. Hàm ý cho mô hình

- Augmentation màu nhẹ (ColorJitter 0.2) — giữ đúng tông màu chẩn đoán.
- Macro-F1 quan trọng hơn accuracy vì độ khó giữa lớp không đều.
- Confusion matrix là công cụ đọc kết quả chính (xem cặp lớp nào nhầm).

## 5. Hạn chế dữ liệu

- 510 ảnh sạch, 1 bệnh viện/nguồn → độ tổng quát hạn chế.
- Thiếu thông tin bệnh nhân, thiết bị nội soi, điều kiện ánh sáng → không tách được ảnh hưởng.

## 6. Tổng hợp

- Bài toán "vừa sức" cho CNN pretrained, nhưng đủ khó để fusion đa tỉ lệ có cơ hội thể hiện lợi ích (texture + ngữ cảnh).