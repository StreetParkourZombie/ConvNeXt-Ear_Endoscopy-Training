# Implementation — Deep Learning Plan

**Đề tài:** Đánh giá fusion đặc trưng đa tầng trong ConvNeXt-Tiny cho phân loại ảnh nội soi tai.

## Mục tiêu triển khai

1. Kiểm soát chặt pipeline: **chỉ augment trên tập train**; split theo ảnh gốc/source **làm trước** augmentation; không rò rỉ giữa train/val/test.
2. So sánh có đối chứng 3 kiến trúc trên **cùng backbone**:
   - **B0 (Model A):** ConvNeXt-Tiny baseline — chỉ feature stage cuối.
   - **B1 (Model B):** ConvNeXt-Tiny + Concat Multi-Level Feature Fusion.
   - **B2 (Model C):** ConvNeXt-Tiny + Learned Weighted Multi-Level Feature Fusion.
3. Đa seed (42, 2024, 7; mục tiêu 5) → **Mean ± SD**, CI, per-class metrics.
4. Đo chi phí thống nhất: params, FLOPs, latency, peak memory → bảng trade-off.
5. Tổng hợp báo cáo IMRAD, thảo luận hạn chế, **báo đầy đủ kết quả âm**.

## Ba câu hỏi nghiên cứu — mỗi RQ gắn 1 bài neo trực diện

| RQ | Câu hỏi | Bài neo (đã đọc full text) | Cổng kết luận |
|---|---|---|---|
| **RQ1** | Fusion đa tầng thay đổi Macro-F1 / balanced accuracy bao nhiêu so với stage cuối? | **Paranthaman et al. 2026**, *Front. Artif. Intell.*, **Q1** (`10.3389/frai.2026.1812599`) — so sánh fusion vs backbone đơn, 3 seed, mean±SD, ablation; nhưng fusion **cross-backbone** | CI không chồng → có cải thiện; chồng → "không chứng minh" |
| **RQ2** | Hiệu quả có ổn định qua seed và qua từng lớp không? | **Konrad et al. 2026**, *BSPC*, **Q1** (`10.1016/j.bspc.2026.111226`) — "model rankings are sensitive to data splits", "uncertainty-aware evaluation" | SD > Δ → không kết luận xếp hạng |
| **RQ3** | Lợi ích có tương xứng với tham số/FLOPs/độ trễ tăng thêm không? | **Mamun et al. 2025**, IEEE NCIM (`10.1109/NCIM65934.2025.11159853`) — params −96.7% nhưng FLOPs +13.216,76%, đo latency thật | Δmetric ≪ Δcost → trade-off không đáng |

**Ba RQ dùng chung một tập thí nghiệm** (3 model × 3–5 seed × 1 split đã khóa) → không RQ nào cần dữ liệu mới hay mô hình mới. Nếu thiếu thời gian: giữ 3 model, seed = 3, bỏ split thứ hai.

Chi tiết gap + bằng chứng từng bài: `04_Research_Questions_Gaps_and_Action_Map.md`, `03_Paper_Experiment_Matrix.md`.

## Cấu trúc tài liệu Implementation

- `00_README.md` — nguyên tắc triển khai + mục tiêu (file này)
- `01_Phase_Plan.md` — kế hoạch theo phase (Phase 0 data audit → Phase 1 pilot seed 42 → Phase 2 multi-seed → Phase 3 đo compute → Phase 4 phân tích & báo cáo)
- `02_Reproduction_Report_Template.md` — mẫu báo cáo đánh giá mô hình
- `03_Paper_Experiment_Matrix.md` — ma trận bài báo ↔ RQ ↔ kiểm định cụ thể
- `04_Research_Questions_Gaps_and_Action_Map.md` — RQ → khoảng trống → bài neo → hành động

## Nguyên tắc không được vi phạm

- Không kết luận fusion vượt trội trước khi có số liệu đa seed + kiểm định.
- Không coi 10.000 ảnh augment là 10.000 quan sát độc lập.
- Không dùng "SOTA", "mô hình đầu tiên", "chưa ai làm" nếu chưa có bằng chứng.
- Gap chỉ ghi ở dạng "hẹp, có điều kiện" cho tới khi hoàn tất forward citation search.
- Mọi claim về quartile phải truy được tới trang SCImago source record đã mở.
- Báo cả kết quả âm.
