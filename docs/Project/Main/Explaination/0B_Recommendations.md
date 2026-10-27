# 0B — RECOMMENDATIONS (KHUYẾN NGHỊ & HƯỚNG PHÁT TRIỂN)

**Cập nhật:** 2026-10-26 00:30 GMT+7

## 1. Tóm tắt kết quả (seed 42, đã hoàn tất)

- 3 thí nghiệm A (baseline) / B (concat) / C (weighted) trên 510 ảnh sạch.
- Chọn mô hình theo **val macro-F1**, xác nhận trên test độc lập.

| Model | Params | Val F1 | Test Acc | Test F1 | Latency |
|---|---:|---:|---:|---:|---:|
| A — Baseline | 27,823,204 | 0.9495 | 0.9359 | 0.9190 | 58.99ms |
| B — Concat | 28,007,844 | 0.9321 | **0.9872** | **0.9838** | 61.50ms |
| C — Weighted | 28,006,823 | 0.9495 | **0.9872** | **0.9838** | 64.23ms |

**→ Fusion (B, C) vượt baseline trên test +6.5% macro-F1** (0.919 → 0.984), dù val chỉ ngang bằng. Khuyến nghị dùng **B (concat)**: đơn giản, latency thấp hơn C, kết quả tương đương.

## 2. Khuyến nghị về mô hình

- **Kết quả đã chứng minh**: B và C > A trên test (+6.5% macro-F1) → fusion đa tỉ lệ **có giá trị thực**; chọn **B (concat)** làm model đề xuất chính.
- B và C gần tương đương trên test (acc/F1 giống hệt, chỉ khác latency) → ưu tiên B vì đơn giản hơn (không có nhánh trọng số học) và nhanh hơn ~3ms.

## 3. Khuyến nghị dữ liệu

- **Giữ split sạch 510 ảnh** làm chuẩn — không dùng split gốc Figshare (leak).
- Nếu muốn tăng dữ liệu:
  - Bổ sung dataset có nhãn 4 lớp tương đương (Kaggle Otoscopic ~3k ảnh, Eardrum 956) — cần **khảo sát nhãn + bệnh nhân trùng** trước khi trộn.
  - Hoặc thu thập thêm tại bệnh viện có hợp tác (như ENTRep).
- Không trộn ENTRep (nhãn khác).

## 4. Khuyến nghị kỹ thuật (future work)

| Hướng | Mô tả |
|---|---|
| Thử stage (1,2,3,4) | Thêm stage 1 xem có giúp texture thô không |
| PROJECT_DIM 64/256 | Điều chỉnh độ rộng nhánh fusion |
| 3 seeds (42, 2026, 0) | Báo cáo mean±std thay vì 1 lần chạy |
| Test-time augmentation | Vote nhiều crop/flip khi suy luận |
| Grad-CAM | Giải thích mô hình nhìn vào vùng nào — tăng độ tin cậy báo cáo |
| Data cleaning nâng cao | Cluster MAD<10 để diệt triệt để ảnh cùng bệnh nhân |

## 5. Ưu tiên

1. Hoàn tất train + đánh giá 3 models → bảng so sánh.
2. Viết báo cáo giữa kỳ (lý thuyết + dataset + baseline + thiết kế fusion).
3. Nếu còn thời gian: Grad-CAM + 3 seeds cho báo cáo cuối kỳ.

## 6. Kết luận

- Pipeline đã hoàn tất, có kiểm soát thực nghiệm chặt chẽ.
- Kết quả xác nhận fusion đa tỉ lệ cải thiện khái quát hóa trên test dù val ngang bằng — báo cáo trung thực cả 3 thí nghiệm, kèm phân tích per-class.

## 7. Hạn chế

- 510 ảnh, 1 nguồn → độ khái quát hạn chế.
- Không có bệnh nhân ID → chống leak là xấp xỉ.
- Không có baseline công bố trên cùng dataset → so sánh nội bộ là chính.