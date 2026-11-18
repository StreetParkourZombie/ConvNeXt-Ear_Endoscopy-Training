# Plan Slide Thuyết Trình — Đề tài 6: ConvNeXt-Tiny + Multi-Scale Feature Fusion
**Phân loại ảnh nội soi tai (5 lớp)** | SV: Trần Khôi Nguyên — MIT26004 | HUFLIT — IT252DLNA
**Yêu cầu:** ≥ 20 slides, chi tiết tối đa. Style: theo slide HUFLIT Data Mining (Arial, navy `1A365D`, teal `17A2B8`, đỏ `DC2626`, 16:9).

> **Cập nhật 2026-11-18:** Cấu trúc slide được tái lập **theo khung báo cáo cuối kỳ** (`docs/Project/About/Report_Structure.md`) thay cho bố cục tự do hiện tại. Số liệu các bảng để sau (đang chạy ablation MAD threshold nhiều giá trị — chọn số sau khi chốt ngưỡng). Ưu tiên cao nhất: **ảnh kiến trúc trực quan cho mô hình A/B/C/D** kèm lời giải thích để trình bày.

---

## Nguyên tắc tái cấu trúc

1. Ánh xạ 1-1 phần slide ↔ chương báo cáo cuối kỳ:
   - Phần I Giới thiệu = Chương 1 (1.1, 1.2, 1.3, 1.4)
   - Phần II Cơ sở lý thuyết + Phương pháp = Chương 2 + Chương 3 (3.1, 3.2, 3.3)
   - Phần III Hiện thực kết quả = Chương 4 (4.1, 4.2)
   - Phần IV Kết luận = Chương 5 (5.1, 5.2, 5.3) + Tài liệu tham khảo
2. Mỗi slide có tiêu đề đánh số trùng chương (vd "3.2 Giải thuật thực hiện — Mô hình D") để thầy/cô thấy slide đi theo khung báo cáo.
3. **Số liệu: để placeholder** `[SỐ SAU KHI CHỐT MAD]` — chỉ điền sau khi chạy xong ablation và chốt threshold.
4. **Kiến trúc A/B/C/D: mỗi model 1 slide riêng với diagram** — priority cao nhất, làm trước.

---

## Phần I — Giới thiệu đề tài (Chương 1) — Slides 1–5

### Slide 1 — Bìa (nền navy `1F3A7E`, chữ trắng ~44pt bold)
- Đề tài 6: Xây dựng và cải tiến mô hình học sâu ConvNeXt-Tiny kết hợp Multi-Scale Feature Fusion cho phân loại ảnh nội soi tai
- Trần Khôi Nguyên — MIT26004 | GVHD | HUFLIT | IT252DLNA

### Slide 2 — 1.1 Giới thiệu đề tài
- Bệnh tai (AOM, COM, Cerumen, Myringosclerosis) chẩn đoán chủ yếu bằng nội soi thủ công
- Thiếu chuyên khoa tai ở vùng xa → chẩn đoán muộn, sai
- DL trên ảnh nội soi = công cụ sàng lọc hỗ trợ, không thay bác sĩ

### Slide 3 — 1.2 Mục tiêu và nội dung đề tài
- Nội dung nghiên cứu: **tiền xử lý** → **thiết kế & cải tiến mô hình** (Fusion variants) → **hậu xử lý / đánh giá** (attention, IoU/Dice, demo inference)
- Mục tiêu: độ chính xác cao (macro-F1), cân bằng các lớp (per-class F1), chống leakage train/test, giải thích bằng attention map

### Slide 4 — 1.3 Giới hạn đề tài
- 1 dataset nội bộ (Kaggle Otoscopic 5 lớp) + 1 dataset external (Figshare 4 lớp) cho external validation
- Không dữ liệu lâm sàng ngoài; không chẩn đoán thời gian thực trên thiết bị

### Slide 5 — 1.4 Cấu trúc báo cáo (bố cục trình bày)
- Chương 1 Giới thiệu | Chương 2 Cơ sở lý thuyết | Chương 3 Phương pháp | Chương 4 Hiện thực kết quả | Chương 5 Kết luận | Tài liệu tham khảo

---

## Phần II — Cơ sở lý thuyết (Chương 2) — Slides 6–9

### Slide 6 — 2. Cơ sở lý thuyết (1): ConvNeXt
- ConvNeXt-Tiny (CVPR 2022): kiến trúc CNN hiện đại "modernized ResNet"
- Stage shapes @224px: stage2 (192,28,28), stage3 (384,14,14), stage4 (768,7,7) — nguồn: Architecture.md mục 3

### Slide 7 — 2. Cơ sở lý thuyết (2): Multi-scale feature fusion
- Ý tưởng: đặc trưng nông giữ chi tiết cục bộ (vi cấu trúc tổn thương), đặc trưng sâu giữ ngữ cảnh toàn cục
- Cách hợp nhất: concat / weighted / attention chéo (SGA)

### Slide 8 — 2. Cơ sở lý thuyết (3): Attention & giải thích
- Grad-CAM / attention map; Cross-Attention (Q·K^T/√d → softmax → V)
- Metric phân vùng: IoU (Jaccard), Dice — so attention mask với GT mask (upper bound area-matched)

### Slide 9 — 2. Cơ sở lý thuyết (4): Anti-leakage & metric
- Data leakage: bản sao dihedral cùng ảnh gốc lọt train/test → metric ảo
- MAD + Union-Find clustering
- Metric phân loại: accuracy, macro-F1, per-class P/R/F1, confusion matrix, bootstrap CI
- Metric theo bài giảng: Top-1/Top-5 Acc (phân loại), IoU, mAP@0.5:0.95 (COCO — KHÔNG áp dụng: đề tài image-level), Dice (phân vùng), FID (sinh — KHÔNG áp dụng)

---

## Phần III — Phương pháp (Chương 3) — Slides 10–17 (trọng tâm: kiến trúc A/B/C/D)

### Slide 10 — 3.1 Yêu cầu bài toán
- Input: ảnh nội soi tai 5 lớp; Output: nhãn lớp + attention map + độ tin cậy
- Ràng buộc: từ scratch (28M params, 3000 file), seed 42 tái lập được

### Slide 11 — 3.2 Giải thuật — Pipeline tổng thể (diagram)
- Flowchart: 484 ảnh gốc × 6 dihedral = 3000 file → MD5 dedupe → MAD clustering (đang ablation threshold) → stratified group split → augment train-only → models A/B/C/D → metrics + CI bootstrap + external Figshare validation
- **Ảnh cần có:** flowchart ngang với icon từng bước, nhấn màu chỗ anti-leak

### Slide 12 — 3.2 Giải thuật — Mô hình A: Baseline ConvNeXt-Tiny (diagram kiến trúc)
- **Ảnh kiến trúc (priority cao):** img 224 → backbone (stem + 4 stage) → GAP(768) → Dropout(0.2) → Linear(768→5)
- Vẽ khối lớn backbone, chỉ rõ GAP ở cuối, số kênh từng stage
- Diễn giải: "Model A chỉ dùng đặc trưng tầng cuối GAP — mốc so sánh (baseline)"

### Slide 13 — 3.2 Giải thuật — Mô hình B: Concat-Fusion (diagram kiến trúc)
- **Ảnh kiến trúc (priority cao):** img → stem → stage1 → stage2 [GAP→LN(192)→L(128)] / stage3 [GAP→LN(384)→L(128)] / stage4 [GAP→LN(768)→L(128)] → concat 384 → Dropout → Linear(384→5)
- 3 nhánh màu khác nhau hợp lại 1 khối concat
- Diễn giải: "3 tầng đặc trưng GAP sớm rồi ghép thông tin — giữ cả chi tiết nông lẫn ngữ cảnh sâu, nhưng GAP sớm làm mất không gian"
- Params ~28.0M

### Slide 14 — 3.2 Giải thuật — Mô hình C: Weighted-Fusion (diagram kiến trúc)
- **Ảnh kiến trúc (priority cao):** giống B nhưng thay concat bằng trọng số học được w=[w2,w3,w4] (softmax) → Σ wᵢ·hᵢ → Dropout → Linear(128→5)
- Vẽ 3 nhánh rồi qua khối "softmax weights" có thanh hiển thị trọng số [≈0.32, 0.33, 0.35]
- Diễn giải: "Học mức quan trọng từng scale — kết quả: trọng số gần đều, tức 3 scale đóng góp tương đương"
- Params ~28.0M

### Slide 15 — 3.2 Giải thuật — Mô hình D: SGA-Fusion (diagram kiến trúc, slide quan trọng nhất)
- **Ảnh kiến trúc (priority cao):**
  - stage3 (384,14,14) → Conv1x1+BN → Keys K, V ∈ R^(196×128) [nhánh nông, giữ không gian]
  - stage4 (768,7,7) → GAP+LN+Linear → Query Q ∈ R^(1×128) [nhánh sâu, ngữ cảnh]
  - Cross-Attention: Attended = Softmax(Q·K^T/√d)·V
  - Gated Residual: Fused = Q + σ(Gate)·Attended → LN → Dropout → Linear(128→5)
- 2 nhánh màu (nông = teal, sâu = navy), khối attention ở giữa
- Diễn giải: "Query ở tầng sâu 'hỏi' bản đồ không gian nông: 'vùng nào có tổn thương nhỏ?' — gate học mức độ kết hợp; khắc phục nhược điểm GAP-sớm của B/C"
- Params 28.0M (+0.7% so baseline)

### Slide 16 — 3.3 Phương pháp đánh giá (1): Anti-leakage & MAD clustering
- Vấn đề phát hiện: split cũ 99.1% ảnh test có twin trong train
- Giải pháp: MAD block-vectorized trên 6 dihedral → Union-Find gộp cụm → split theo cụm
- Đang ablation threshold (1→100) — số cụm mỗi threshold để sau khi chốt

### Slide 17 — 3.3 Phương pháp đánh giá (2): Metric & giao thức huấn luyện
- Metrics: accuracy, macro-F1, per-class P/R/F1, confusion matrix, Top-1/Top-5, IoU/Dice trên attention (upper bound area-matched)
- Huấn luyện: AdamW + cosine schedule + warmup 5, early stop patience 10, batch 8, seed 42
- External validation: Figshare dataset (160 ảnh test, 4 lớp — không có AOM, mask lớp đó khi chọn dự đoán)

---

## Phần IV — Hiện thực kết quả (Chương 4) — Slides 18–22 (số để sau)

### Slide 18 — 4.1 Yêu cầu hệ thống & tập dữ liệu
- Kaggle Otoscopic: 484 ảnh gốc × 6 dihedral = 3000 file, 5 lớp
- Figshare external: 160 test + 720 train-val, 4 lớp
- Phần cứng: RTX 4050 6GB, PyTorch cu128, timm 1.0.30

### Slide 19 — 4.2 Kết quả (1): So sánh A/B/C/D trên test set nội bộ
- Bảng `[SỐ SAU KHI CHỐT MAD]` — hiện placeholder A/B/C/D cột Acc, Macro-F1, per-class F1
- Kèm biểu đồ cột so sánh

### Slide 20 — 4.2 Kết quả (2): K-Fold CV + bootstrap CI
- `[SỐ SAU]` — 5-Fold CV macro-F1 ± std, CI

### Slide 21 — 4.2 Kết quả (3): External validation trên Figshare
- `[SỐ SAU]` — bảng internal vs external cho A/B/C/D (so sánh các MAD threshold nếu chạy đủ)
- Điểm nhấn trung thực: drop giữa internal/external = domain shift, đo được bao nhiêu

### Slide 22 — 4.2 Kết quả (4): Attention map & IoU/Dice localization
- Ảnh attention overlay (xanh lá = GT, đỏ = model, vàng = trùng) trên ảnh test
- Bảng `[SỐ SAU]`: IoU/Dice mean ± std trên 72 ảnh Myringosclerosis (cột _AM upper bound)
- Caveat: attention ≠ bằng chứng localization tuyệt đối

---

## Phần V — Kết luận (Chương 5) — Slides 23–26

### Slide 23 — 5.1 Kết quả đạt được
1. Pipeline anti-leak MAD + Union-Find; phát hiện & sửa leak 99.1% twin
2. 3 kiến trúc fusion (B concat, C weighted, D SGA cross-attention) so với baseline A
3. Đánh giá nhiều lớp: internal test + K-Fold + external Figshare + attention localization
4. External validation là điểm cộng lớn (nhiều đề tài không làm)

### Slide 24 — 5.2 Ưu và nhược điểm
- Ưu: pipeline chống leak minh bạch; external validation; số params chỉ +0.7% cho D
- Nhược: D external drop lớn hơn baseline (đang phân tích domain shift); dataset nhỏ; 1 lớp (AOM) không có ở Figshare

### Slide 25 — 5.3 Hướng mở rộng tương lai
- Chốt MAD threshold bằng ablation đầy đủ (đang chạy)
- Fine-tune domain adaptation (color jitter mạnh / RandAugment) cho D
- Multi-seed + bootstrap CI đầy đủ
- Dataset bbox/mask GT đầy đủ; INT8/TensorRT triển khai

### Slide 26 — Tài liệu tham khảo + Q&A
- ConvNeXt CVPR 2022, timm, MAD clustering, bài giảng metric (Top-1/Top-5, IoU, mAP COCO, Dice, FID)
- Cảm ơn thầy/cô | Sẵn sàng nhận câu hỏi

---

## Action Plan (thực thi) — cập nhật

| Bước | Việc | Trạng thái |
|---|---|---|
| 1 | Duyệt plan tái cấu trúc (user) | ⏳ chờ |
| 2 | Chạy ablation MAD thresholds còn lại, chốt threshold | user đang chạy |
| 3 | **Vẽ diagram kiến trúc A/B/C/D** (python-pptx shapes hoặc PNG matplotlib) → assets | ⏳ chờ duyệt plan |
| 4 | Viết lại `scripts/generate_presentation_slides.py` theo cấu trúc trên, số để placeholder | chờ |
| 5 | Sinh `slides_thuyet_trinh_de_tai6.pptx`, validate ≥ 20 slides + đúng khung báo cáo | chờ |
| 6 | Điền số liệu sau khi chốt threshold, regenerate | chờ |

### Ràng buộc nội dung
- Cấu trúc phải khớp 1-1 khung báo cáo cuối kỳ (`Report_Structure.md`), tiêu đề slide mang số chương
- Số liệu KHÔNG điền vội — placeholder `[SỐ SAU KHI CHỐT MAD]` cho tới khi ablation xong
- Ưu tiên làm trước: diagram kiến trúc A/B/C/D (slides 12–15)
- Giữ caveat attention ≠ localization; giữ external validation minh bạch
- KHÔNG dùng số internal "đẹp" làm kết quả chính mà không nói external
