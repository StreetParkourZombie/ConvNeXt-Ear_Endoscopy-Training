# Plan Câu 6: Kết Quả Thực Nghiệm

**Ngày:** 2026-12-22
**Trạng thái:** Ready to Execute
**Nguồn số liệu:** `logs/backup/mad_1/*/test_evaluation.json`, slides presentation

---

## I. YÊU CẦU TỪ QUESTIONS.MD

**Câu 6:** "Kết quả thực nghiệm (trình bày rõ ràng các chỉ số đánh giá với bộ dataset thực nghiệm, so sánh với các phương pháp khác)"

## II. CẤU TRÚC NỘI DUNG - PHÂN TÁCH TỪNG GIAI ĐOẠN

**Giải thích "từng giai đoạn":** Câu 6 yêu cầu báo cáo kết quả TỪNG BƯỚC cải tiến (A→B→C→D→E), không phải từng stage trong backbone. Mỗi giai đoạn = một model.

### 1. Mở đầu - Thang đo chính
- **Metric chính:** macro-F1 (trung bình F1 từng lớp, không thiên lớp đông)
- **Lý do chọn F1:** Các lớp không đều nhau (90 ảnh/lớp test nhưng khác độ khó)
- Accuracy chỉ tham khảo
- Per-class F1 để thấy lớp nào còn yếu (Myringosclerosis)

### 2. KẾT QUẢ TỪNG GIAI ĐOẠN (test nội bộ MAD=1, 450 ảnh)

**Giai đoạn 1: Baseline A**
- Mục tiêu: Thiết lập baseline với ConvNeXt-Tiny nguyên bản
- Kết quả: Accuracy 90.44%, macro-F1 0.9059, Myringo F1 0.9091
- Nhận xét: Điểm xuất phát tốt, nhưng vẫn còn nhiều nhầm lẫn ở Myringo và Normal

**Giai đoạn 2: Thử nghiệm fusion đơn giản (B, C)**
- B (Concat): F1 0.8686 (-2.73 điểm so với A)
- C (Weighted): F1 0.8684 (-2.75 điểm so với A)
- Kết luận: Concat/weighted đơn thuần KHÔNG hiệu quả, thậm chí làm giảm
- Lý do: Mất thông tin spatial khi GAP sớm, latency tăng cao (33-37ms)

**Giai đoạn 3: SGA-Fusion (D - đề xuất chính)**
- Mục tiêu: Cross-attention có hướng dẫn không gian
- Kết quả: Accuracy 94.22%, macro-F1 0.9430 (+3.71 điểm so với A)
- Cải thiện: Giảm nhầm COM/Normal, Myringo cải thiện
- Latency: 10.33ms (chỉ tăng 2.54ms so với baseline 7.79ms)

**Giai đoạn 4: Uncertainty Fusion (E)**
- Mục tiêu: Thêm nhánh ResNet-18 + uncertainty gate
- Kết quả: Accuracy 96.67%, macro-F1 0.9669 (+6.10 điểm so với A)
- Myringo F1 0.9333 (cao nhất)
- Trade-off: Params tăng lên 39.53M (vs 28M của D)

### 3. Bảng tổng hợp từng giai đoạn

**Bảng 6.1: So sánh 5 models trên test set nội bộ**

| Model | Params | Val F1 (best) | Accuracy | Macro-F1 | Myringo F1 | Latency |
|-------|--------|---------------|----------|----------|------------|---------|
| A (Baseline) | 27.82M | 0.9353 | 90.44% | 0.9059 | 0.9091 | 7.79 ms |
| B (Concat) | 28.01M | 0.9235 | 86.44% | 0.8686 | 0.7904 | 33.73 ms |
| C (Weighted) | 28.01M | 0.9289 | 86.44% | 0.8684 | 0.8000 | 37.59 ms |
| D (SGA-Fusion) | 28.04M | 0.9666 | 94.22% | 0.9430 | 0.8966 | 10.33 ms |
| E (Uncertainty) | 39.53M | 0.9845 | 96.67% | 0.9669 | 0.9333 | — |

**Diễn giải (đoạn văn tự nhiên):**
- Model A (baseline): F1 0.9059, lúc này chưa có fusion gì
- Models B/C (baseline ablation): F1 giảm xuống ~0.87, chứng tỏ concat/weighted đơn thuần không hiệu quả, thậm chí còn làm giảm so với baseline
- **Model D (đề xuất chính):** F1 nhảy lên 0.9430 (+3.71 điểm so với A), accuracy 94.22%, latency chỉ 10.33ms (gần với baseline 7.79ms)
- **Model E:** F1 cao nhất 0.9669 (+6.10 điểm so với A), accuracy 96.67%, nhưng params nhiều hơn (39.53M vs 28M)

### 3. Phân tích chi tiết Model D và E

**Myringo F1 cải thiện:**
- A: 0.9091 → D: 0.8966 (giảm nhẹ) → E: 0.9333 (cải thiện rõ)
- Lý do D giảm: attention tập trung vào spatial có thể bỏ sót một số đặc trưng Myringo
- E bù lại bằng uncertainty gate

**Val F1 (chọn model):**
- A: 0.9353 (epoch 26)
- D: 0.9666 (epoch 27) - cao hơn A 3.13 điểm
- E: 0.9845 (epoch 26) - cao nhất

### 4. Clinical metrics (Bảng 6.2)

| Model | Accuracy | Macro-F1 | Precision | Recall | MCC | Kappa | ROC-AUC | PR-AUC |
|-------|----------|----------|-----------|--------|-----|-------|---------|--------|
| A | 90.44% | 0.9059 | 0.9132 | 0.9044 | 0.8822 | 0.8806 | 0.9859 | 0.9599 |
| D | 94.22% | 0.9430 | 0.9458 | 0.9422 | 0.9284 | 0.9278 | 0.9824 | 0.9391 |
| E | 96.67% | 0.9669 | 0.9673 | 0.9667 | 0.9584 | 0.9583 | 0.9909 | 0.9814 |

**Giải thích:**
- MCC (Matthews Correlation Coefficient): đo độ tương quan giữa dự đoán và thực tế
- Kappa: đo độ nhất quán, loại bỏ yếu tố ngẫu nhiên
- ROC-AUC/PR-AUC: đo khả năng phân biệt lớp ở mọi ngưỡng
- E đạt ROC-AUC 0.9909 (gần hoàn hảo)

### 5. Confusion Matrix (chọn D hoặc E để chi tiết)

**Ma trận nhầm lẫn Model D:**
- AOM: 90/90 (100% đúng)
- Cerumen: 88/90 (nhầm 2 vào COM)
- COM: 84/90 (nhầm 6 vào Normal)
- Myringo: 78/90 (nhầm 12 vào Normal)
- Normal: 84/90 (nhầm 6 vào Myringo)

**Nhận xét:**
- Nhầm lẫn chủ yếu giữa COM/Myringo với Normal
- Lý do: cả 3 đều có màng nhĩ tương đối "sáng", khó phân biệt
- Model E cải thiện: Myringo 84/90, Normal 84/90 (ít nhầm hơn)

### 6. External Validation (Figshare Chile)

**Bảng 6.3: Kết quả trên Figshare (4 lớp, 160 ảnh)**

| Model | Nội bộ F1 (4 lớp) | Figshare F1 | Giảm |
|-------|-------------------|-------------|------|
| A | 0.8823 | 0.8375 | 4.48 điểm |
| B | 0.8357 | 0.7813 | 5.44 điểm |
| C | 0.8355 | 0.7875 | 4.80 điểm |
| D | 0.9287 | 0.9070 | 2.17 điểm |
| E | 0.9586 | 0.8870 | 7.16 điểm |

**Giải thích:**
- Nội bộ F1 (4 lớp): bỏ AOM để so với Figshare (chỉ có 4 lớp)
- D giảm ít nhất (2.17 điểm) → tổng quát hóa tốt nhất
- E giảm nhiều (7.16 điểm) → có thể overfit nội bộ
- Lý do: Figshare từ Chile, thiết bị/dân số khác → test khả năng tổng quát

### 7. So sánh với baseline ConvNeXt-T gốc

**KHÔNG SO SÁNH TRỰC TIẾP** vì:
- Paper gốc (Liu et al. 2022): ImageNet-1K, 82.1% top-1 accuracy
- Project này: otoscopy 5 lớp, macro-F1 0.9669
- Hai task hoàn toàn khác nhau (1000 lớp general vs 5 lớp medical)
- Paper gốc không có bộ ảnh tai này

**Chỉ so về architecture:**
- Params: 29M (gốc) vs 28M (A) → gần bằng
- Project giữ nguyên backbone, chỉ thay classifier head

### 8. Tóm tắt theo giai đoạn

**Timeline cải tiến:**
- Giai đoạn 1 (A): Baseline 0.9059 F1
- Giai đoạn 2 (B/C): Thử fusion đơn giản → THẤT BẠI (giảm xuống ~0.87)
- Giai đoạn 3 (D): SGA-Fusion → THÀNH CÔNG (+3.71 điểm, 0.9430 F1)
- Giai đoạn 4 (E): Uncertainty → CAO NHẤT (0.9669 F1) nhưng trade-off params

**Kết luận:**
- ✓ Đã thử 4 giai đoạn cải tiến rõ ràng
- ✓ D là đóng góp chính: cân bằng hiệu năng (0.9430) và tốc độ (10.33ms)
- ✓ E cao nhất nội bộ nhưng giảm nhiều external (7.16 điểm)
- ✓ B/C chứng minh fusion đơn giản không đủ

## III. NGUỒN SỐ LIỆU

### Test nội bộ:
- `logs/backup/mad_1/a_42_local_jupyter_a/test_evaluation.json`
- `logs/backup/mad_1/b_42_local_jupyter_b/test_evaluation.json`
- `logs/backup/mad_1/c_42_local_jupyter_c/test_evaluation.json`
- `logs/backup/mad_1/d_42_d_42_spatial_attention_test/metrics.json`
- `logs/backup/mad_1/g_42_local_jupyter_g/test_evaluation.json`

### Val F1:
- `logs/backup/mad_1/*/best_meta.json`

### External validation:
- `logs/test/figshare_all_mad_all_models_test.csv`
- Hoặc slides: `scripts/generate_presentation_slides.py` (INTERNAL_F1_4, FIGSHARE_METRICS)

## IV. NGÔN NGỮ VIẾT

**Style tự nhiên (giống câu 1-3):**
- "Em chạy thử 5 models..."
- "Kết quả cho thấy..."
- "Điểm mấu chốt là..."
- "Model D đạt F1 0.9430, cao hơn baseline 3.71 điểm"
- "Lý do D tốt hơn B/C là..."

**Tránh academic:**
- ❌ "We achieved", "implemented", "evaluated"
- ✅ "Em đạt được", "em chạy", "kết quả cho thấy"

**Giải thích WHY:**
- Tại sao chọn macro-F1 thay vì accuracy
- Tại sao B/C giảm so với A
- Tại sao D giảm ít trên Figshare
- Tại sao E giảm nhiều external

## V. FORMAT BẢNG (theo câu 2-3)

**Bảng có:**
- Caption bold phía trên
- Header row với nền xanh đậm
- Số liệu căn giữa
- Giải thích ngắn dưới bảng (1-2 câu)

**Đoạn văn có:**
- "Vấn đề:", "Kết quả:", "Lý do:" để dẫn dắt
- Bold cho điểm quan trọng
- Bullet points cho liệt kê

## VI. KHÔNG GHI

- ❌ Code implementation details → đã có câu 3
- ❌ Dataset details → đã có câu 5
- ❌ Training hyperparams → không yêu cầu
- ✅ CHỈ kết quả test và so sánh

## VII. CHECKLIST

- [ ] Verify tất cả số liệu từ test_evaluation.json
- [ ] 3-4 bảng: metrics chính, clinical, confusion, external
- [ ] Giải thích WHY cho mỗi kết quả
- [ ] So sánh D với A (baseline) và E
- [ ] External validation (Figshare)
- [ ] Style tự nhiên, ít từ academic
- [ ] Confusion matrix cho 1-2 models (D hoặc E)

## VIII. BỔ SUNG: BẢNG KẾT QUẢ THEO NGƯỠNG MAD

**Mục đích:** Chứng minh việc chọn MAD=1 (486 clusters) là có cơ sở, dù MAD=2,4 cho kết quả cao hơn.

### Bảng so sánh theo MAD thresholds

| MAD Threshold | Số Clusters | Model D Accuracy | Model D F1 | Model E Accuracy | Model E F1 |
|---------------|-------------|------------------|------------|------------------|------------|
| 1 (chọn)      | 486         | 94,22%           | 0,9430     | 96,67%           | 0,9669     |
| 2             | 352         | 98,44%           | 0,9844     | 99,33%           | 0,9933     |
| 3             | 273         | 95,72%           | 0,9572     | 95,27%           | 0,9530     |
| 4             | 220         | 100,00%          | 1,0000     | 97,78%           | 0,9778     |
| 5             | 183         | 89,80%           | 0,8903     | 94,28%           | 0,9378     |
| 6             | 155         | 95,37%           | 0,9521     | 97,22%           | 0,9712     |

**Nhận xét:**
- MAD=4 cho Model D 100% accuracy (perfect), MAD=2 cho E 99,33%
- MAD=1 có kết quả thấp hơn (D 94,22%, E 96,67%) nhưng vẫn được chọn vì:
  - 486 clusters giữ đa dạng dataset tốt hơn 220 hay 155 clusters
  - Tránh overfit: MAD=4 với 220 clusters quá ít, test set có thể overlap với train
  - **Slide đã present advisor với MAD=1**, không thể đổi ngưỡng sau khi báo cáo

**Lý do ghi vào báo cáo:**
- Minh bạch: advisor thấy em đã thử nhiều ngưỡng
- Giải thích tại sao chọn MAD=1 dù không cao nhất
- Chứng minh phương pháp chọn ngưỡng có cơ sở (cân bằng độ đa dạng và hiệu năng)

**Nguồn số liệu:**
- `logs/backup/mad_1` đến `mad_6`
- `logs/backup/mad_*/05_compare_runs.log`
- Script: `scripts/generate_presentation_slides.py` (hàm `load_mad_internal_metrics`)

**LƯU Ý QUAN TRỌNG VỀ MODEL E (G):**
- Model E hiện tại ĐANG DÙNG JS divergence (uncertainty regularization)
- `logs/backup/mad_*/g_42_local_jupyter_g/` = model E sau khi thêm JS divergence
- `logs/backup/Others/model_g_before_regularization/` = model E trước JS (không dùng)
- So sánh MAD=1: G (JS) 96.67% vs G_old (no JS) 95.78% → JS cải thiện +0.89 điểm
- Trong báo cáo ghi: "JS divergence là mở rộng của em" (đúng như plan)

## IX. OUTPUT

**File:** `docs/Research/Instructors/Cau6_draft.docx`
**Format:** Tiếng Việt tự nhiên, style giống câu 1-3
**Sections:**
1. Thang đo chính (macro-F1)
2. Bảng tổng hợp 5 models
3. Phân tích chi tiết D và E
4. Clinical metrics (bảng)
5. Confusion matrix (1-2 models)
6. External validation Figshare
7. Lưu ý về so sánh với paper gốc
8. Tóm tắt

---

**Next:** Viết Cau6_draft.docx theo plan này

