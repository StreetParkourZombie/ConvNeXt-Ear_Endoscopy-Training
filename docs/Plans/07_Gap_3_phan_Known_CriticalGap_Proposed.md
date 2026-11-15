# 07 — Gap ba phần: Known → Critical Gap → Proposed

> Điều kiện bắt buộc: **gap chỉ được ghi là "hẹp, có điều kiện"** cho tới khi forward citation search và full-text check hoàn tất. Tuyệt đối không viết "chưa ai làm", "mô hình đầu tiên", "SOTA".

## Known

**Về bài toán nội soi tai.** Nghiên cứu đã xuất bản dùng CNN, transfer learning, ensemble, segmentation và attention cho ảnh nội soi tai: Cha et al. (2019, EBioMedicine, **Q1**) — 10.544 ảnh, 6 lớp, ensemble Inception-V3 + ResNet-101, 5-fold CV, acc `93.67%`; Khan et al. (2020, Neural Networks, **Q1**) — 2.484 ảnh, 3 lớp, DenseNet + CAM, acc `95%`; Park et al. (2023, CEO, **Q1**) — 2.597 ảnh, segmentation TM, AUC `0.911`; Afify et al. (2024, Ann. Biomed. Eng., **Q2**) — 880 ảnh, 4 lớp, Bayesian optimization, acc `98.10%`; Guo et al. (2025, Medicine, **Q2**) — 819 ảnh, 4 lớp, so sánh 5 CNN, VGGNet-19 acc `94.51%`.

**Về kiến trúc và fusion.**
- ConvNeXt (Liu et al. 2022, CVPR, **CORE A***) chuẩn hóa backbone 4 stage.
- Fusion đặc trưng **đã rất dày** trong ảnh y khoa và ảnh tổng quát: HiFuse (BSPC **Q1**), Conv-SdMLPMixer (Information Fusion **Q1**), ConvNeXt-ST-AFF (IEEE Access **Q1**), SAFF-ConvNeXt (IEEE Access **Q1**), CBAM-ConvNeXt (IET Image Processing **Q2**), MeCSAFNet multi-encoder ConvNeXt (Neurocomputing **Q1**), multi-scale ConvNeXt fusion (JVCIR **Q2**).
- Feature giữa các stage có **redundancy** ảnh hưởng phân loại (Zhu et al. 2023, IEEE CAC).
- Nghiên cứu có đối chứng **đa seed + ablation** đã có: Paranthaman et al. (2026, Front. Artif. Intell., **Q1**) — ConvNeXt-Tiny vs Swin-Tiny vs fusion (GAP → concat), 3 seed, mean ± SD, ablation CLAHE/CSAM; kết quả tốt nhất macro-F1 `0.7376 ± 0.0183` (fusion) vs `0.7267 ± 0.0177` (ConvNeXt-Tiny đơn), Swin-Tiny collapse `0.1409`. **Kết quả âm của họ:** thêm CLAHE+CSAM không cải thiện nhất quán.

**Về phương pháp đánh giá.**
- Trên dữ liệu y tế nhỏ: xếp hạng model **nhạy với split và seed**, "statistical analysis reveals no significant difference between top models", và cần "uncertainty-aware evaluation" (Konrad et al. 2026, BSPC **Q1**).
- Per-class metric nhạy seed hơn aggregate (per-class AUC swing > 20 pp vs macro ~4.1 pp) (Shkolnikov 2026, preprint).
- Trade-off compute phải đo thật: params −96.7% nhưng FLOPs +13.216,76% → latency/energy tăng (Mamun et al. 2025, IEEE NCIM); đo hiệu năng trên CPU-only 8 thread (Xia et al. 2025, preprint); số liệu tham chiếu params/FLOPs ConvNeXt-tiny 28M / ~4.x GFLOPs (Wang et al. 2026, Neurocomputing **Q1**).

## Critical Gap (hẹp, có điều kiện)

Trong nhóm nguồn đã đọc, **chưa xác nhận** nghiên cứu nào đánh giá **đúng bộ ba head của cùng một ConvNeXt-Tiny**:
- **B0** — classification head chỉ trên stage cuối
- **B1** — concat fusion các stage (pool → projection → concat)
- **B2** — learned weighted fusion các stage (softmax trọng số học được)

...dưới **cùng một split** (tách theo ảnh gốc, trước augmentation), **chỉ augment train**, **cùng tuning budget**, có báo **Mean ± SD đa seed** **và** chi phí tính toán (params/FLOPs/latency), trên bộ **ảnh nội soi tai 5 lớp** đang dùng.

**Tại sao gap này còn tồn tại sau khi đã có nhiều bài fusion:** các bài fusion hiện có hoặc (i) fusion **cross-architecture** (ConvNeXt × Swin, ConvNeXt × Transformer), hoặc (ii) fusion **cross-scale** ở decoder cho task localization/segmentation, hoặc (iii) fusion **hierarchical** hợp nhất scale, hoặc (iv) fusion trong **bài toán khác** (DR, skin, Alzheimer, SAR). Không bài nào so sánh **các stage của cùng một ConvNeXt** trong một head classification với protocol đa seed + đo compute.

**Điều kiện để giữ gap (bắt buộc làm trước khi nộp):**
1. Forward citation search từ Liu 2022, Zhu 2024, Hao 2023, Paranthaman 2026, Konrad 2026.
2. Đọc full text các bài có thiết kế trùng.
3. Ghi inclusion/exclusion trong search log (`docs/Plans/03_Tai_lieu_tham_khao.md`).

**Nếu tìm thấy bài trùng:** hủy claim novelty kiến trúc → chuyển đề tài thành **replication + ablation có kiểm soát** trên dataset khác, hoặc đổi scope. Ghi rõ bài trùng và lý do điều chỉnh.

## Proposed

**Đóng góp thực nghiệm (không phải kiến trúc mới):**
1. **Protocol A/B/C công bằng** trên cùng ConvNeXt-Tiny, cùng split theo source, train-only augmentation, cùng tuning budget.
2. **Manifest provenance + duplicate/leakage audit** (19 near-duplicate candidate hiện cắt ngang split phải được xử lý trước).
3. **Đánh giá có bất định**: Mean ± SD đa seed, per-class F1/recall ± SD, paired test, rank-stability matrix (theo Konrad 2026).
4. **Đo chi phí thật**: params, FLOPs, latency (nhiều lần lặp), peak memory trên cùng máy → bảng trade-off (theo Mamun 2025, Xia 2025).
5. **Negative-result policy**: nếu fusion không vượt baseline hoặc CI chồng lấp → kết luận "không chứng minh cải thiện" và báo trọn vẹn (COPE).
6. **Diễn giải cơ chế**: correlation matrix giữa feature các stage để giải thích tại sao fusion có/không giúp (theo Zhu 2023).

**Dạng tạo tác DSRM:** *Method* — giao thức so sánh 3-head multi-level fusion có kiểm soát; *Instantiation* — pipeline PyTorch tái lập được. Không claim dạng "Concepts"/"Models" mới.

**Các vấn đề phương pháp phải xử lý:** dataset nhỏ; augmented variants không độc lập; potential source/patient leakage; mất cân bằng lớp; seed variance; external validity.

## Phát hiện và cách xử lý nếu gap bị phủ nhận

| Tình huống | Hành động |
|---|---|
| Tìm thấy bài làm đúng B0/B1/B2 của cùng ConvNeXt | Hủy claim novelty thiết kế; chuyển RQ1 thành "xác nhận lại trên dataset 5 lớp otoscopy với protocol chặt rò rỉ" + so sánh với paper |
| Tìm thấy bài dùng ConvNeXt cho ảnh nội soi tai | RQ1 thu hẹp thành so sánh **head** (không phải backbone); bỏ claim "chưa dùng ConvNeXt" |
| Tìm thấy bài đa seed trên dữ liệu nhỏ y tế | Giữ RQ2 như **đóng góp tái lập** trên dataset của ta, không claim mới về phát hiện |
| Không tìm thấy gì sau forward search | Giữ gap ở dạng "hẹp, có điều kiện"; tuyệt đối không nâng thành khẳng định tuyệt đối |
