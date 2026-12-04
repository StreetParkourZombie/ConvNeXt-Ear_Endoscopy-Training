# 01 — Đề tài và kế hoạch nghiên cứu

**Đề tài đề xuất:** Đánh giá fusion đặc trưng đa tầng trong ConvNeXt-Tiny cho phân loại ảnh nội soi tai

**Tên tiếng Anh:** Evaluating Multi-Level Feature Fusion in ConvNeXt-Tiny for Otoscopic Image Classification

**MRQ:** Trong cùng protocol huấn luyện, đặc trưng đa tầng của ConvNeXt-Tiny có mang lại lợi ích đo lường được so với chỉ dùng stage cuối, và lợi ích đó có đủ lớn để bù chi phí tính toán phát sinh hay không?

**Phạm vi:** Nghiên cứu thực nghiệm có đối chứng A/B/C trên project dữ liệu hiện có. Không tuyên bố chẩn đoán lâm sàng, phát hiện tổn thương cụ thể, tính tổng quát ngoài dataset, hoặc fusion ưu việt trước khi có kết quả. Recommendation System/Big Data là project riêng, không gộp phạm vi.

## 1. Bằng chứng và động lực

Dataset hiện có xấp xỉ 3.000 ảnh gốc và 5 lớp. Pipeline augmentation đã sinh 10.000 file train (2.000/lớp), nhưng đây là biến thể từ ảnh gốc, không phải 10.000 quan sát độc lập. Trước khi viện dẫn ngưỡng 10.000 rows của giảng viên, phải hỏi rõ file augment có được tính không; nếu không, đề tài vẫn khả thi nhưng không được tuyên bố đã đạt ngưỡng.

Tài liệu đã xuất bản cho thấy otoscopy DL là chủ đề có nền tảng (Cha 2019 Q1, Park 2023 Q1, Afify 2024 Q2, Guo 2025 Q2), đồng thời nêu giới hạn dữ liệu/khả năng tổng quát hóa. Phía kiến trúc, **fusion đặc trưng với ConvNeXt đã có tiền lệ dày** (Paranthaman 2026 FrontAI Q1; Zhu 2024 JVCIR Q2; Hao 2023 IEEE Access Q1; Wang 2026 Neurocomputing Q1; HiFuse 2024 BSPC Q1). Vì vậy tính mới **không nằm ở "dùng ConvNeXt" hay "dùng fusion"** — nó nằm ở câu hỏi hẹp: *so sánh có đối chứng, đa seed, có đo compute, giữa ba head của cùng một backbone*, trên một bộ dữ liệu 5 lớp cụ thể.

## 2. Known → Critical Gap → Proposed

**Known.** ConvNeXt (Liu 2022, CVPR, CORE A*) chuẩn hóa backbone 4 stage. Fusion đặc trưng đã được xuất bản rộng rãi trong ảnh y khoa và ảnh tổng quát, bao gồm cả nghiên cứu có đối chứng **đa seed** (Paranthaman et al. 2026: ConvNeXt-Tiny vs Swin-Tiny vs fusion, 3 seed, mean ± SD, ablation CLAHE/CSAM). Zhu et al. (2023) chứng minh feature giữa các stage có redundancy ảnh hưởng phân loại. Konrad et al. (2026) cho thấy trên dữ liệu y tế nhỏ, xếp hạng model **nhạy với split và seed**, và khuyến nghị "uncertainty-aware evaluation". Mamun et al. (2025) và Xia et al. (2025) minh họa rằng trade-off compute–accuracy phải đo thật.

**Critical Gap (hẹp, có điều kiện).** Trong nhóm nguồn đã đọc, chưa xác nhận nghiên cứu nào so sánh **đúng bộ ba head của cùng một ConvNeXt-Tiny** — (B0) stage cuối, (B1) concat đa tầng, (B2) weighted đa tầng — dưới cùng split, train-only augmentation, cùng tuning budget, có báo **Mean ± SD đa seed** **và** chi phí tính toán, trên bộ ảnh nội soi tai 5 lớp đang dùng. Điều kiện: phải hoàn tất forward citation search và đọc full text các bài trùng thiết kế trước khi chốt. **Không** được viết "chưa ai nghiên cứu fusion", "mô hình đầu tiên" hay "SOTA".

**Proposed.** Controlled comparison A/B/C trên cùng ConvNeXt-Tiny: (A) head stage cuối; (B) pooled stage features → projection → concat; (C) pooled+projected stage features → learned softmax weights → weighted sum. Giữ nguyên backbone, pretrained weights, split, augment, optimizer, scheduler, epoch/early-stopping budget và **ngân sách tuning bằng nhau**; báo cả kết quả âm. Nếu C không tốt hơn A/B, kết luận đó vẫn hợp lệ và là một finding.

## 3. Mục tiêu và câu hỏi nghiên cứu

**GO:** Đánh giá ảnh hưởng của hai cách fusion đặc trưng đa tầng lên hiệu năng, độ ổn định và chi phí tính toán của ConvNeXt-Tiny trong phân loại 5 lớp ảnh nội soi tai.

**SO1 — Dữ liệu & tổng quan:** Manifest provenance, split theo source trước augmentation, duplicate audit; tổng hợp nguồn peer-reviewed về otoscopy DL, multi-level feature fusion, ConvNeXt và đánh giá bất định trên dữ liệu nhỏ.

**SO2 — Thiết kế:** Định nghĩa B0/B1/B2, protocol không rò rỉ, metric chính/phụ, điều kiện so sánh công bằng, H0/H1.

**SO3 — Thực nghiệm:** Chạy 3 cấu hình × 3–5 seed trên cùng split đã khóa; đo params/FLOPs/latency/peak memory trên cùng máy; lưu config, log, checkpoint, prediction từng ảnh.

**SO4 — Phân tích:** Trả lời RQ1–RQ3; báo Mean ± SD, CI, per-class recall/F1, confusion matrix, bảng trade-off; báo kết quả âm.

### Ba câu hỏi (mỗi RQ có 1 bài neo trực diện)

| RQ            | Câu hỏi                                                                                                                                                                            | Bài neo                                                                                                                                                                                                        | Cổng kết luận                                                                  |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| **RQ1** | Fusion đặc trưng đa tầng cải thiện Macro-F1 và Balanced Accuracy bao nhiêu so với phương pháp chỉ sử dụng đặc trưng ở stage cuối trong phân loại ảnh y khoa? | Paranthaman et al. 2026, *Frontiers in AI*, **Q1** (`10.3389/frai.2026.1812599`) — đã làm so sánh fusion vs backbone đơn, 3 seed, mean ± SD, ablation; nhưng fusion **cross-backbone** | CI không chồng → khẳng định có cải thiện; chồng → "không chứng minh" |
| **RQ2** | Hiệu quả có ổn định qua seed và qua từng lớp không?                                                                                                                        | Konrad et al. 2026, *BSPC*, **Q1** (`10.1016/j.bspc.2026.111226`) — ablation random-seed stability, "model rankings are sensitive to data splits", "uncertainty-aware evaluation"                    | SD > Δ → không kết luận xếp hạng                                           |
| **RQ3** | Lợi ích (nếu có) có tương xứng với tham số/FLOPs/độ trễ tăng thêm không?                                                                                             | Mamun et al. 2025, IEEE NCIM (`10.1109/NCIM65934.2025.11159853`) — params −96.7% nhưng FLOPs +13.216,76%, đo latency/energy thật                                                                         | Δmetric ≪ Δcost → trade-off không đáng                                     |

**H0 / H1 (kiểm định cho RQ1):**

- H0: Macro-F1 của B1 (hoặc B2) ≤ Macro-F1 của B0 (kể cả sau khi tính độc lập giữa các seed)
- H1: Macro-F1 của B1 (hoặc B2) > Macro-F1 của B0, với p < 0.05 theo Wilcoxon signed-rank trên cặp seed (n ≥ 3, mục tiêu 5)

**Ba RQ dùng chung một tập thí nghiệm.** Không RQ nào cần thu thập dữ liệu mới hay mô hình mới. Nếu thiếu thời gian: giữ 3 model, giảm seed xuống 3, bỏ split thứ hai. Chi tiết: `docs/Plans/Implementation/04_Research_Questions_Gaps_and_Action_Map.md`.

## 4. W5H2

| Thành phần | Định nghĩa                                                                                                                        |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| What         | Mức độ, ổn định và chi phí của fusion đặc trưng đa tầng trong ConvNeXt-Tiny                                            |
| Who          | Năm nhãn dataset hiện có; không suy rộng thành người bệnh/quần thể                                                       |
| Where        | Project Deep Learning local; ghi rõ môi trường thật (GPU/CPU, phiên bản)                                                      |
| When         | Protocol khóa trước khi chạy; ghi ngày và commit/config                                                                        |
| Why          | Kiểm tra thực nghiệm xem tín hiệu stage nông–sâu có hữu ích cho bộ ảnh nhỏ này không, và có đáng chi phí không |
| How          | A/B/C controlled comparison; tách split theo ảnh gốc/source; train-only augmentation; đo compute                                 |
| How much     | Khoảng 3.000 ảnh gốc; 10.000 file augmented train không độc lập; số cuối lấy từ manifest                                  |

## 5. FINER

| Tiêu chí              | Đánh giá và điều kiện                                                                                                                                                               |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **F** Feasible    | Có dataset + code ConvNeXt đã chạy seed 42 cho cả 3 model; 3 model × 3 seed khả thi; cần xác nhận split nguồn và thời gian GPU                                                |
| **I** Interesting | Fusion cross-stage của một backbone CNN hiện đại trên ảnh nội soi tai chưa được đánh giá có kiểm soát; trả lời được "nên dùng hay không" cho người triển khai |
| **N** Novel       | Novelty **cục bộ, có điều kiện** (protocol + dataset), **không** phải kiến trúc mới; phải giữ điều kiện forward-citation-search                                |
| **E** Ethical     | Kiểm tra license/consent dataset; ẩn danh; không gọi output là chẩn đoán; báo cả kết quả âm (COPE)                                                                            |
| **R** Relevant    | Đúng chuyên ngành Thị giác máy tính trong CNTT; có thể viết bài IEEE; trả lời được bằng thực nghiệm                                                                    |

## 6. Thiết kế và biến số

- **Biến độc lập:** loại head (B0, B1, B2). *(Có thể thêm: tập stage dùng trong B1/B2 — ablation)*
- **Biến phụ thuộc chính:** Macro-F1 trên test; chỉ mở test sau khi khóa model/config.
- **Biến phụ thuộp phụ:** balanced accuracy, accuracy, per-class precision/recall/F1, confusion matrix, params, FLOPs, latency, peak memory.
- **Biến kiểm soát:** source split cố định, pretrained weights, image resolution, augmentation, optimizer, batch size, epoch budget, scheduler, early stopping, seed set, tuning budget, phần cứng.
- **Đơn vị suy luận:** ảnh gốc/nhóm source; augmented siblings không phải quan sát độc lập.
- **Mọi model chọn checkpoint bằng validation; không tinh chỉnh theo test.**

## 7. Điều kiện trước khi chốt

1. Xác nhận với giảng viên cách tính ngưỡng 10.000 rows.
2. Đọc `Requirements.md`, dataset license/source và code model; xác nhận 5 lớp và cách tách hiện tại.
3. Tạo `source_id` cho mỗi ảnh gốc; lập manifest `source_id, path, class, split, parent_id, augmentation_config, seed`.
4. Chia train/validation/test theo source, rồi augment train-only. Không để ảnh gốc và biến thể của nó sang hai split khác nhau. **19 near-duplicate candidate hiện cắt ngang split → phải review trước.**
5. Chốt 3–5 seed khả thi sau smoke test; cùng seed cho A/B/C; không chọn seed theo kết quả. Báo mean ± SD và kiểm địt paired.
6. Khóa protocol trước khi mở test. Lưu logs, hardware, versions, weights/source hashes, configs, predictions.
7. **Forward citation search** từ Liu 2022, Zhu 2024, Hao 2023, Paranthaman 2026 → ghi kết quả vào search log. Nếu phát hiện bài trùng thiết kế → hủy claim novelty kiến trúc, chuyển sang replication có kiểm soát.

## 8. Rủi ro

| Rủi ro                                     | Xử lý                                                                                      |
| ------------------------------------------- | -------------------------------------------------------------------------------------------- |
| Augment tạo leakage giữa split            | Chia theo ảnh gốc trước; chỉ augment train                                              |
| 19 near-duplicate cắt ngang split          | Review thủ công + perceptual-hash audit; regenerate split                                  |
| Dataset nhỏ/ảnh tương quan              | Báo CI, per-class, hạn chế generalization; không coi 10k variants là n=10k              |
| Fusion tăng overfit                        | Projection gọn, equal tuning budget, theo dõi validation; ablation tập stage              |
| Tài liệu novelty chưa đủ               | Forward citation search + full-text; ghi inclusion/exclusion                                 |
| GPU/time hạn chế                          | Giảm seed xuống 3, giữ A/B/C; báo số seed thật, không hạ chuẩn bằng cherry-picking |
| Metric thắng nhỏ nhưng tốn tài nguyên | Bảng trade-off metric-vs-cost (RQ3)                                                         |
| Kết quả âm                               | Báo trọn vẹn; kết luận "không chứng minh cải thiện" là hợp lệ                    |

## 9. Deliverables

- Search log + tiêu chí chọn bài; references có DOI/publisher metadata và venue audit (SCImago 2025 đọc trực tiếp).
- Dataset manifest + leakage/duplicate audit.
- Frozen protocol + configs/seeds/hardware log.
- A/B/C predictions, metrics, statistical summary (Mean ± SD, CI), trade-off table, figures.
- Báo cáo IMRAD/IEEE với limitations và negative results.
