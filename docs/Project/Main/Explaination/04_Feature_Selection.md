# 04 — FEATURE SELECTION (CHỌN STAGE CHO FUSION)

**Cập nhật:** 2026-10-26 00:30 GMT+7

## 🎯 Mục tiêu

Với bài toán CNN, "feature selection" = chọn **stage nào của backbone** đưa vào fusion và **kích thước chiếu** bao nhiêu.

## 1. Ứng viên: 4 stage của ConvNeXt-Tiny

| Stage | Channel | Resolution @224 | Đặc trưng |
|---|---:|---:|---|
| 1 | 96 | 56×56 | Viền, texture rất thô (quá nông) |
| 2 | 192 | 28×28 | Cạnh, vân, hình dạng cục bộ |
| 3 | 384 | 14×14 | Cấu trúc vùng (màng nhĩ, ráy tai) |
| 4 | 768 | 7×7 | Ngữ nghĩa toàn cảnh |

## 2. Quyết định

- **Dùng stage 2, 3, 4** — bỏ stage 1 vì:
  - Quá nông: đặc trưng gần như raw pixels, ít giá trị phân biệt bệnh lý.
  - Tốn compute (56×56 × 96 = lớn nhất).
- **GAP từng stage** → vector channel-wise.
- **LayerNorm** trên vector trước khi trộn (chuẩn hóa thang đo giữa các stage khác chiều).
- **Chiếu về 128D** bằng Linear:
  - Stage 2: 192 → 128
  - Stage 3: 384 → 128
  - Stage 4: 768 → 128
  - Mục đích: cân bằng đóng góp, giảm tham số head.

## 3. So sánh 2 cách hợp nhất

| Cách | Công thức | Ưu | Nhược |
|---|---|---|---|
| Concatenation (B) | `[h2; h3; h4]` → Linear(384→4) | Giữ đủ thông tin, đơn giản | Head lớn hơn (384) |
| Weighted (C) | `Σ w_i·h_i`, w học được (softmax) | Chỉ 128D, mô hình hóa tầm quan trọng stage | Ít tham số biểu diễn hơn |

## 4. Tổng params head

| Model | Params | Ghi chú |
|---|---:|---|
| A baseline | 27,823,204 | head Linear(768→4) |
| B concat | 28,007,844 | 3 projector (192/384/768→128) + Linear(384→4) |
| C weighted | 28,006,823 | 3 projector + 3 weights + Linear(128→4) |

Sai khác ~0.7% params so với baseline — đủ "nhẹ" để so sánh công bằng về chất lượng fusion.

## 5. Kết luận

- Chọn stage (2,3,4), PROJECT_DIM=128, LayerNorm trước khi trộn.
- Đây là thiết kế cố định cho cả B và C → so sánh đúng câu hỏi "concat vs weighted".
- (Tùy chọn mở rộng sau: thử stage (1,2,3,4) hoặc PROJECT_DIM 64/256 — ghi vào hướng phát triển.)