# 04 — Bản đồ Câu hỏi Nghiên cứu, Khoảng trống và Hành động

## 0. Vì sao 3 RQ này KHÔNG tốn thêm thời gian (trả lời nỗi lo của anh)

Cả 3 RQ **dùng chung một tập thí nghiệm**: 3 mô hình (A/B/C) × 3–5 seed × 1 split đã khóa.
Chạy xong 1 lần, ta có đồng thời dữ liệu cho cả 3 RQ. Khác biệt chỉ nằm ở **góc phân tích**:

| RQ | Dữ liệu cần | Có sẵn từ tập thí nghiệm? | Việc phải làm thêm |
|---|---|---|---|
| RQ1 | Macro-F1, balanced acc của A/B/C | ✅ Có | Tính Δ, CI |
| RQ2 | Cùng metric, tách theo seed + lớp | ✅ Có | Tính Mean ± SD, per-class |
| RQ3 | Params / FLOPs / latency của A/B/C | ✅ Có (đo 1 lần/model) | Đo và lập bảng trade-off |

**Chi phí thực tế:** 9–15 lần train (3 model × 3–5 seed) + 1 lần đo hiệu năng. Không có RQ nào cần thu thập dữ liệu mới, không cần mô hình mới, không cần dataset thứ hai. Nếu thời gian khan hiếm → giữ 3 model, giảm seed xuống 3, bỏ split thứ hai.

**Cách cắt nếu cần:** RQ2 và RQ3 là **phụ** (supporting), RQ1 là **chính**. Trả lời RQ1 không được thì luận văn chưa đủ; thiếu RQ3 chỉ làm yếu phần thảo luận.

---

## 1. Ba câu hỏi (dạng mở, đo lường được, mỗi RQ gắn 1 bài neo trực diện)

### MRQ (câu hỏi trung tâm)
> **Trong cùng protocol huấn luyện, đặc trưng đa tầng của ConvNeXt-Tiny có mang lại lợi ích đo lường được so với chỉ dùng stage cuối, và lợi ích đó có đủ lớn để bù chi phí tính toán phát sinh hay không?**

### RQ1 — Mức độ (Extent)
> **Đặc trưng đa tầng (B1 concat, B2 weighted) thay đổi Macro-F1 và balanced accuracy của ConvNeXt-Tiny bao nhiêu so với baseline stage-cuối (B0)?**

- **Bài neo:** Paranthaman et al. (2026), *Frontiers in Artificial Intelligence*, **Q1** — DOI `10.3389/frai.2026.1812599`.
  - Đã làm **đúng** dạng so sánh có đối chứng: ConvNeXt-Tiny vs Swin-Tiny vs **fusion** (GAP mỗi nhánh → concat), cùng split, cùng pretrained ImageNet-1K, **3 seed, báo mean ± SD**, có **ablation** CLAHE/CSAM.
  - Số liệu thật của họ: fusion (domain adaptation, không CLAHE/CSAM) đạt acc `88.34% ± 1.09`, macro-F1 `0.7376 ± 0.0183`; ConvNeXt-Tiny đơn `87.52% ± 0.82`, macro-F1 `0.7267 ± 0.0177`; Swin-Tiny đơn chỉ `54.37% ± 0.00` macro-F1 `0.1409` (sưng đột).
  - **Kết quả âm của họ (quan trọng cho ta):** thêm CLAHE + CSAM **không** cải thiện nhất quán — cấu hình tốt nhất là **không** có chúng. → Bài học: module bổ sung có thể gây hại; phải ablation.
  - **Khoảng trống:** họ so sánh **fusion giữa hai backbone khác nhau** (ConvNeXt × Swin), không so sánh **fusion giữa các stage của cùng một ConvNeXt**. Và task là bệnh võng mạc, không phải nội soi tai.
- **Bài bổ trợ:** Zhu et al. (2024), JVCIR, **Q2** (`10.1016/j.jvcir.2023.103981`) — fusion multi-scale ConvNeXt ở decoder, task localization; Hao et al. (2023), IEEE Access, **Q1** (`10.1109/ACCESS.2023.3324042`) — ConvNeXt × Swin fusion, có ablation + báo FLOPs/params.
- **Cách trả lời:** A/B/C cùng seed set → ΔMacro-F1 (B1−B0, B2−B0), Δbalanced accuracy, paired bootstrap CI theo ảnh.
- **Cổng kết luận:** CI có chồng lấp → kết luận "không chứng minh cải thiện".

### RQ2 — Cơ chế và Ổn định (Mechanism & Stability)
> **Hiệu quả của ba cấu hình có ổn định qua seed và qua từng lớp bệnh lý không; phần nào của tín hiệu đo là nhạy với biến ngẫu nhiên?**

- **Bài neo:** Konrad et al. (2026), *Biomedical Signal Processing and Control*, **Q1** — DOI `10.1016/j.bspc.2026.111226`.
  - Benchmark trên dữ liệu y tế nhỏ, **ablation riêng về random-seed stability, augmentation, input resolution**.
  - Phát hiện: *"model rankings are sensitive to chosen cross-validation protocol and data splits"*; *"statistical analysis reveals no significant difference between top models"*; *"model rankings are dataset-specific and do not generalize"*; kết luận *"we advocate for uncertainty-aware evaluation in low-data clinical research scenarios"*.
  - **Khoảng trống:** họ không so sánh head đa stage của ConvNeXt; họ chỉ ra **bắt buộc** báo cáo có bất định.
- **Bài bổ trợ:** Shkolnikov (2026), arXiv preprint — cùng code khác seed → per-class AUC swing **> 20 điểm %** ở lớp hiếm trong khi macro AUC chỉ dao động ~4.1 pp → per-class metric nhạy với seed hơn aggregate.
- **Cách trả lời:** 3–5 seed × 3 model → Mean ± SD; per-class F1/recall ± SD; bảng rank-stability; paired test (Wilcoxon signed-rank) trên cặp seed.
- **Cổng kết luận:** SD lớn hơn Δ giữa model → không kết luận xếp hạng.

### RQ3 — Ranh giới & Chi phí (Boundary & Cost)
> **Nếu fusion có lợi ích, lợi ích đó có tương xứng với tham số, FLOPs và độ trễ tăng thêm, và có còn giữ được khi đo trên phần cứng hạn chế không?**

- **Bài neo:** Mamun et al. (2025), IEEE NCIM 2025 (`10.1109/NCIM65934.2025.11159853`) — ResNet50 → custom CNN: params **23.9M → 692K (−96.7%)** nhưng FLOPs transfer learning **+13.216,76%** → tăng latency/energy; đo cả energy, memory, inference time. Cho thấy **metric tăng nhỏ không đồng nghĩa compute tăng nhỏ**.
- **Bài bổ trợ:** Xia et al. (2025), arXiv preprint (`10.48550/arXiv.2508.11532`) — IConvNeXt-Tiny: dual global pooling (GAP+GMP concat) + SEVector; đo trên **CPU-only 8 thread**, acc `89.10%` trong 10 epoch → mẫu đo latency trên thiết bị hạn chế.
- **Bài bổ trợ:** Wang et al. (2026), *Neurocomputing*, **Q1** (`10.1016/j.neucom.2026.133533`) — MeCSAFNet: **bảng params/FLOPs của ConvNeXt-tiny**: `[96,192,384,768]`, depths `[3,3,9,3]`, **28M params, 4.x GFLOPs** → số liệu tham chiếu để kiểm tra phép đo của ta.
- **Cách trả lời:** đo thống nhất trên 1 máy: params, FLOPs/MACs, latency (mean ± std, N lần lặp, warmup), peak memory. Lập bảng Δmetric vs Δcost cho A/B/C.
- **Cổng kết luận:** Δmetric không đáng kể mà Δcost lớn → kết luận trade-off không đáng.

---

## 2. Bảng RQ ↔ bài báo ↔ output

| RQ | Bài neo (1 bài) | Bài bổ trợ | Metric chính | Artifact kỳ vọng |
|---|---|---|---|---|
| **RQ1** | Paranthaman 2026, FrontAI **Q1** | Zhu 2024 JVCIR **Q2**; Hao 2023 IEEE Access **Q1** | Macro-F1, balanced acc, Δ + CI | Bảng so sánh A/B/C; confusion matrix |
| **RQ2** | Konrad 2026, BSPC **Q1** | Shkolnikov 2026 (arXiv); Park 2023 CEO **Q1**; Afify 2024 **Q2** | Mean ± SD, per-class F1, rank stability | Bảng Mean±SD; per-class table; split manifest |
| **RQ3** | Mamun 2025 (IEEE NCIM) | Xia 2025 (arXiv); Wang 2026 Neurocomputing **Q1**; Zhu 2024 **Q2** | params, FLOPs, latency, peak mem | Bảng trade-off metric-vs-cost |

---

## 3. Known → Critical Gap → Proposed (bản đã thu hẹp sau literature search)

**Known.**
- ConvNeXt chuẩn hóa backbone 4 stage (Liu et al. 2022, CVPR, **CORE A***).
- Fusion đặc trưng đã có tiền lệ trong ảnh y khoa và ảnh tổng quát: HiFuse (BSPC **Q1**), Conv-SdMLPMixer (Information Fusion **Q1**), ConvNeXt-ST-AFF (IEEE Access **Q1**), SAFF-ConvNeXt (IEEE Access **Q1**), CBAM-ConvNeXt (IET Image Processing **Q2**), MeCSAFNet (Neurocomputing **Q1**), Multi-encoder ConvNeXt (Neurocomputing **Q1**).
- Fusion **đã có** nghiên cứu có đối chứng + đa seed + ablation: Paranthaman et al. 2026 (FrontAI **Q1**) — nhưng fusion **cross-backbone**, không phải cross-stage của cùng ConvNeXt.
- Feature giữa các stage có redundancy ảnh hưởng phân loại (Zhu et al. 2023, IEEE CAC).
- Trên dữ liệu y tế nhỏ: ranking model không ổn định, nhạy split/seed; cần uncertainty-aware evaluation (Konrad et al. 2026, BSPC **Q1**; Shkolnikov 2026).
- Trade-off compute phải đo thật, không suy từ FLOPs (Mamun et al. 2025; Xia et al. 2025).
- Bài toán nội soi tai có nền tảng: Cha 2019 (EBioMedicine **Q1**), Park 2023 (CEO **Q1**), Afify 2024 (**Q2**), Guo 2025 (Medicine **Q2**).

**Critical Gap (hẹp, có điều kiện — sau literature + forward-citation audit).**
> Trong nhóm nguồn đã đọc và citation graph OpenAlex đã kiểm tra ngày 2026-11-12, **chưa xác nhận** nghiên cứu nào so sánh **đúng bộ ba head của cùng một ConvNeXt-Tiny** — (B0) stage cuối, (B1) concat đa tầng, (B2) weighted đa tầng — dưới cùng split, train-only augmentation, cùng tuning budget, có báo **Mean ± SD đa seed** **và** chi phí tính toán, trên bộ ảnh nội soi tai 5 lớp đang dùng.
>
> Forward audit vẫn tìm thấy nhiều bài gần: ConvNeXt V2; image-forensics multi-scale fusion; hybrid ConvNeXt medical classification; cross-backbone ConvNeXt-Swin; medical CNN/ViT fusion. Các bài này khác ít nhất một điều kiện về task, backbone/head, dataset, split, seed hoặc compute protocol.
>
> **Giới hạn audit:** truy vấn OpenAlex `filter=cites:<work ID>` cho 5 bài nguồn, ngày 2026-11-12. Đây không phải exhaustive search trên Google Scholar/Scopus/Web of Science. Không được chuyển kết quả thành claim "chưa ai làm".
>
> **Nếu đọc full text bài forward gần nhất và tìm thấy bài trùng:** hủy claim "chốt thiết kế mới" → chuyển thành **replication + ablation có kiểm soát** trên dataset khác, hoặc đổi scope.

**Proposed.**
1. SO1 — Dữ liệu & provenance (manifest, split theo source trước augmentation, duplicate audit).
2. SO2 — Thiết kế & protocol A/B/C đóng băng.
3. SO3 — Thực nghiệm đa seed + đo compute.
4. SO4 — Phân tích theo 3 RQ + báo cáo IMRAD/IEEE.
5. **Đóng góp (dạng tạo tác theo DSRM):** *Method* — giao thức so sánh 3-head multi-level fusion có kiểm soát (đóng bằng "Method"); *Instantiation* — pipeline PyTorch tái lập được (đóng bằng "Instantiation"). Không claim "Concepts"/"Models" mới.

---

## 4. Action Map

| Hạng mục | Trạng thái | Việc tiếp | RQ |
|---|---|---|---|
| Tài liệu | ✅ 17 PDF + 3 XML full-text; manifest có SHA-256 | Tải tay 3 PDF PMC (Cha/Afify/Guo) + PDF Conv-SdMLPMixer + PDF SAFF-ConvNeXt | SO1 |
| Venue audit | 14 venue đã verify trực tiếp trên SCImago (SJR 2025, Q, H) | Bổ sung MDPI/Sensors/PeerJ/IoT/JAIC khi dùng | SO1 |
| Forward citation audit | ✅ OpenAlex audit 5 bài nguồn, 2026-11-12; chưa thấy exact protocol match | Đọc full text bài forward gần nhất: ESWA 2025 `10.1016/j.eswa.2025.127721`; ghi inclusion–exclusion | SO1 / gap |
| Dữ liệu & split | 3.000 ảnh gốc, 2.922 unique SHA; split 2.112/479/409; **19 near-duplicate candidate** cắt ngang split | Tạo `source_id`; review 19 candidate; **regenerate split theo source** trước augmentation | RQ2 |
| Model A (B0) | seed 42: acc 0.9970, macro-F1 0.9962, lat 9.41 ms | seed 2024, 7 | RQ1, RQ2 |
| Model B (B1) | seed 42: acc 0.9941, macro-F1 0.9930 | seed 2024, 7 | RQ1, RQ2 |
| Model C (B2) | seed 42: acc 0.9852, macro-F1 0.9818 | seed 2024, 7 | RQ1, RQ2 |
| Đo chi phí | Chỉ latency của A | params/FLOPs/latency/peak mem cho A/B/C, 1 máy, cùng protocol | RQ3 |
| Báo cáo | `runs/local_reports/model_comparison.csv` (seed 42) | Mean±SD + CI + per-class + trade-off + IMRAD | RQ1–RQ3 |
