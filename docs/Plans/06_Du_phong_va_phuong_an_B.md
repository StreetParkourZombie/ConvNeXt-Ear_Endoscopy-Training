# 06 — Dự phòng và phương án B

> Dự phòng hạ tầng được; không cắt thiết kế đối chứng.

| Vấn đề | Được giảm | Không được cắt |
|---|---|---|
| GPU yếu/thời gian dài | Giảm số trial, dùng mixed precision, giảm workers; giữ B0/B1/B2 | B0, B1, B2 và cùng protocol |
| Không đủ thời gian 5 seed | Chạy 3 seed, ghi limitation | Không chọn seed đẹp/cherry-pick |
| Không đủ RAM/VRAM | Batch nhỏ + gradient accumulation | Input/model definition bị đổi mà không ghi |
| Augmented set gây leakage | Tạo lại train-only theo source | Leakage audit |
| Không đạt 10.000 independent rows | Hỏi giảng viên, báo đúng số source | Không gọi variants là independent samples |
| License không rõ | Giữ local, không public data/checkpoint nhạy cảm | Không bỏ citation/license audit |
| Fusion không cải thiện | Báo negative result, phân tích trade-off | Không đổi metric sau khi xem test |
| Không có patient ID | Group theo source image; ghi limitation | Không claim patient-independent validation |
| Bài báo không có repo chính thức | Cài lại theo ý tưởng bài báo, ghi rõ re-implementation + khác biệt | Không tự ý đổi kiến trúc mà không ghi |
| Code tái hiện có thể sai | Sanity check (overfit 1 batch, class order, random baseline); nếu fail → phản chứng bằng ví dụ output → sửa → chạy lại sanity | Không sửa tuỳ tiện, không dựa vào metric tốt để khẳng định code đúng |

## Phương án tối thiểu hợp lệ

Một full experiment có B0/B1/B2, cùng split, cùng seed list, Macro-F1 + per-class metrics, logs/configs/predictions và limitation rõ. Giảm dashboard, R hoặc visualization trước; không bỏ control comparison.
