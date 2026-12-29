# Kế hoạch viết Chương 4: Kết quả thực nghiệm

## 1. Mục tiêu và định hướng

**Mục đích chương:** trình bày chi tiết kết quả thực nghiệm của 5 models (A–E) trên Kaggle test set và Figshare external validation, phân tích so sánh hiệu năng, đánh giá khả năng tổng quát hóa, và phân tích calibration cho Model E. Chương này cung cấp bằng chứng thực nghiệm để trả lời câu hỏi nghiên cứu về hiệu quả của các cơ chế fusion đa tỉ lệ.

**Độc giả:** người đọc đã hiểu phương pháp từ Chương 3, đang chờ xem kết quả số liệu và phân tích so sánh giữa các models.

**Ràng buộc cấu trúc:** Theo Report_Structure.md, Chương 4 gồm:
- 4.1 Yêu cầu hệ thống và tập dữ liệu thực nghiệm (nếu có)
- 4.2 Kết quả thực nghiệm

**Nguyên tắc biên soạn:**
- Truth before polish: chỉ dùng số liệu thực từ logs/backup và runs/*/metrics
- Trace every material claim: mỗi con số phải có nguồn rõ ràng
- Structure serves reader: trình bày theo logic từ tổng quan → chi tiết → phân tích
- Separate observation from inference: phân biệt rõ kết quả đo được vs giải thích
- Voice natural, calm, precise: giải thích dễ hiểu theo style OutlinePaper

**Điều chỉnh theo yêu cầu user:**
- Trình bày theo style slide presentation (tự nhiên, trực quan)
- Sử dụng biểu đồ, bảng để minh họa kết quả
- Giải thích ý nghĩa kết quả, không chỉ liệt kê số

## 2. Quy tắc phạm vi và độ tin cậy

- Viết về **kết quả thực nghiệm**: số liệu cụ thể từ Kaggle test, Figshare validation, latency, params
- Phân biệt rõ: Chương 4 = kết quả số liệu; Chương 3 = phương pháp
- Giữ trung thực: ghi đúng số từ CSV/JSON, không làm tròn quá mức, ghi rõ giới hạn
- Căn cứ nguồn: 
  - Internal test: runs/*/metrics.json
  - External: logs/backup/figshare_all_mad_all_models.csv
  - Calibration: runs/g_42_local_jupyter_g/calibration.json
- Không bịa số, không cherry-pick kết quả tốt

## 3. Dàn ý đề xuất

### 4.1. Yêu cầu hệ thống và môi trường thực nghiệm

#### 4.1.1. Cấu hình phần cứng
- **GPU:** NVIDIA RTX 4050 Laptop (6GB VRAM)
- **CPU:** Intel Core i7 (hoặc tương đương)
- **RAM:** 32GB
- **Storage:** SSD
- **Giới hạn:** VRAM 6GB → batch size=8, không thể chạy models lớn hơn

#### 4.1.2. Môi trường phần mềm
- **OS:** Windows 11
- **Python:** 3.11
- **PyTorch:** 2.x (ghi version chính xác)
- **CUDA:** 12.x (ghi version chính xác)
- **Key libraries:** timm, torchvision, pandas, matplotlib
- **Code repository:** organized theo src/models/, src/common/, scripts/, notebooks/

#### 4.1.3. Tập dữ liệu thực nghiệm
- **Internal:** Kaggle Otoscopic (2.100 train / 450 val / 450 test)
  - 5 lớp: Acute Otitis Media, Cerumen Impaction, Chronic Otitis Media, Myringosclerosis, Normal
  - MAD threshold: 1.0 cho clustering
  - Augmentation: RandomRotation(±12°), ColorJitter, HorizontalFlip
- **External:** Figshare (160 test, 4 lớp)
  - Tested với 6 MAD thresholds (1–6) để kiểm tra robustness
  - 36 kết quả: 6 thresholds × 6 models (A–F, nhưng chỉ báo cáo A–E)

**Bảng 4.1: Tóm tắt datasets sử dụng**
| Dataset | Split | Số lượng | Lớp | Mục đích | Nguồn |
|---------|-------|----------|-----|----------|-------|
| Kaggle Train | Train | 2.100 | 5 | Huấn luyện models | processed_kaggle/images/train |
| Kaggle Val | Val | 450 | 5 | Early stopping, hyperparameter tuning | processed_kaggle/images/val |
| Kaggle Test | Test | 450 | 5 | Đánh giá hiệu năng chính | processed_kaggle/images/test |
| Figshare | External Test | 160 | 4 | External validation | figshare external test set |

### 4.2. Kết quả thực nghiệm

**Tổng quan:** Phần này trình bày kết quả của 5 models theo thứ tự: (1) so sánh tổng quan trên Kaggle test, (2) phân tích chi tiết từng model, (3) external validation trên Figshare, (4) phân tích calibration Model E, (5) phân tích complexity vs performance.

#### 4.2.1. So sánh hiệu năng tổng quan trên Kaggle test set

**Bảng 4.2: Kết quả tổng quan 5 models trên Kaggle test (450 ảnh, 5 lớp)**
| Model | Accuracy (%) | Macro-F1 | Macro-Precision | Macro-Recall | Params (M) | Latency (ms) |
|-------|--------------|----------|-----------------|--------------|------------|--------------|
| A (Baseline) | XX.XX | 0.XXXX | 0.XXXX | 0.XXXX | 27.8 | XX.XX |
| B (Concat) | XX.XX | 0.XXXX | 0.XXXX | 0.XXXX | 28.0 | XX.XX |
| C (Weighted) | XX.XX | 0.XXXX | 0.XXXX | 0.XXXX | 28.0 | XX.XX |
| D (SGA) | XX.XX | 0.XXXX | 0.XXXX | 0.XXXX | 28.0 | XX.XX |
| E (Uncertainty) | XX.XX | 0.XXXX | 0.XXXX | 0.XXXX | XX.X | XX.XX |

(Nguồn: runs/*/metrics.json cho A–D; runs/g_42_local_jupyter_g/metrics.json cho E)

**Hình 4.1: Biểu đồ so sánh Macro-F1 của 5 models**
- Bar chart ngang hoặc dọc, trục Y là Macro-F1, trục X là models A–E
- Highlight model có F1 cao nhất
- Error bars nếu có multi-seed (hiện tại single seed nên không có)

**Nhận xét sơ bộ (sẽ ghi sau khi có số thực tế):**
- Model nào đạt hiệu năng tốt nhất?
- Fusion có cải thiện so với baseline A không?
- Trade-off giữa accuracy và complexity như thế nào?

#### 4.2.2. Phân tích chi tiết từng model

##### 4.2.2.1. Model A (Baseline)
- **Hiệu năng:** Accuracy XX.XX%, Macro-F1 0.XXXX
- **Confusion matrix:** Hình 4.2a (5×5 matrix)
- **Phân tích per-class:** lớp nào dễ nhầm lẫn nhất?
- **Vai trò:** mốc so sánh để đánh giá hiệu quả fusion

**Hình 4.2a: Confusion matrix Model A**
- 5×5 heatmap với số lượng dự đoán
- Annotate các ô có confusion cao
- Nguồn: runs/a_42_local_jupyter_a/confusion_matrix hoặc tính từ predictions

##### 4.2.2.2. Model B (Concatenation Fusion)
- **Hiệu năng:** Accuracy XX.XX%, Macro-F1 0.XXXX
- **So với A:** tăng/giảm X.XX% accuracy, Y.YY% F1
- **Confusion matrix:** Hình 4.2b
- **Phân tích:** concatenation có giúp không? Các lớp nào được cải thiện?

##### 4.2.2.3. Model C (Weighted Fusion)
- **Hiệu năng:** Accuracy XX.XX%, Macro-F1 0.XXXX
- **Learned weights:** w₂ = X.XX, w₃ = X.XX, w₄ = X.XX (nếu có lưu)
- **So với B:** weighted sum vs concat, có lợi thế gì?
- **Confusion matrix:** Hình 4.2c

##### 4.2.2.4. Model D (Spatial-Guided Attention)
- **Hiệu năng:** Accuracy XX.XX%, Macro-F1 0.XXXX
- **Từ Figshare preview:** MAD=1 cho D đạt 0.9062 accuracy, 0.9070 F1 (tốt nhất trong 4 models)
- **Phân tích:** cross-attention giữ được thông tin không gian, cải thiện đáng kể?
- **Confusion matrix:** Hình 4.2d
- **Latency vs A:** tăng X.XX ms (trade-off chấp nhận được)

**Hình 4.3: Attention weights visualization (nếu có)**
- Heatmap attention từ stage3 được query bởi stage4
- Cho thấy vùng nào được model chú ý
- Nguồn: nếu có lưu attention maps trong artifacts

##### 4.2.2.5. Model E (Uncertainty Fusion)
- **Hiệu năng:** Accuracy XX.XX%, Macro-F1 0.XXXX
- **Giới hạn:** chỉ train 9 epochs (CUDA crash), có thể chưa converge hoàn toàn
- **Dual-backbone:** ConvNeXt-Tiny + ResNet-18, kết hợp semantic + texture features
- **Gate weights distribution:** phân tích w_sem vs w_tex trung bình qua test set
- **Confusion matrix:** Hình 4.2e
- **Params:** cao hơn A–D do dual-backbone (XX.X M params)

**Hình 4.4: Gate weights distribution Model E**
- Histogram hoặc scatter plot: w_sem vs w_tex cho các test samples
- Phân tích: model có thiên về backbone nào? Per-sample adaptive có ý nghĩa?
- Nguồn: runs/g_42_local_jupyter_g/gate_weights.json (nếu có)

**Bảng 4.3: Per-class F1-score của 5 models**
| Lớp | Model A | Model B | Model C | Model D | Model E |
|-----|---------|---------|---------|---------|---------|
| Acute Otitis Media | 0.XXXX | 0.XXXX | 0.XXXX | 0.XXXX | 0.XXXX |
| Cerumen Impaction | 0.XXXX | 0.XXXX | 0.XXXX | 0.XXXX | 0.XXXX |
| Chronic Otitis Media | 0.XXXX | 0.XXXX | 0.XXXX | 0.XXXX | 0.XXXX |
| Myringosclerosis | 0.XXXX | 0.XXXX | 0.XXXX | 0.XXXX | 0.XXXX |
| Normal | 0.XXXX | 0.XXXX | 0.XXXX | 0.XXXX | 0.XXXX |

**Nhận xét:** lớp nào khó nhất (F1 thấp nhất trên tất cả models)? Fusion mechanisms có cải thiện lớp khó không?

#### 4.2.3. External validation trên Figshare

**Mục đích:** Kiểm tra khả năng tổng quát hóa của models trên dữ liệu từ nguồn khác (thiết bị, điều kiện khác Kaggle).

**Bảng 4.4: Kết quả Figshare với MAD threshold = 1 (160 ảnh, 4 lớp)**
| Model | Accuracy (%) | Macro-F1 | Nhận xét |
|-------|--------------|----------|----------|
| A | 86.88 | 0.8697 | Baseline tốt |
| B | 80.63 | 0.8087 | Giảm so với A |
| C | 78.13 | 0.7859 | Giảm hơn B |
| D | **90.63** | **0.9070** | Tốt nhất |
| E | XX.XX | 0.XXXX | (nếu có) |

(Nguồn: logs/backup/figshare_all_mad_all_models.csv, threshold=1)

**Hình 4.5: So sánh Kaggle test vs Figshare external**
- Grouped bar chart: 2 nhóm (Kaggle, Figshare) × 5 models
- Trục Y: Macro-F1
- Phân tích: model nào generalize tốt nhất? Có models overfit Kaggle không?

**Phân tích robustness với MAD thresholds:**
- Figshare được test với 6 MAD thresholds (1–6) để làm sạch dữ liệu ở mức độ khác nhau
- Threshold thấp (1–2): giữ nhiều ảnh, có thể có near-duplicates
- Threshold cao (5–6): loại bỏ aggressive hơn, ít ảnh hơn

**Bảng 4.5: Figshare accuracy theo MAD thresholds (Models A–D)**
| MAD | Model A | Model B | Model C | Model D | Trend |
|-----|---------|---------|---------|---------|-------|
| 1 | 86.88 | 80.63 | 78.13 | 90.63 | Baseline |
| 2 | X.XX | X.XX | X.XX | X.XX | ... |
| 3 | X.XX | X.XX | X.XX | X.XX | ... |
| 4 | X.XX | X.XX | X.XX | X.XX | ... |
| 5 | X.XX | X.XX | X.XX | X.XX | ... |
| 6 | X.XX | X.XX | X.XX | X.XX | ... |

(Nguồn: logs/backup/figshare_all_mad_all_models.csv, 36 rows total)

**Hình 4.6: Robustness plot - Figshare F1 vs MAD threshold**
- Line plot: trục X = MAD threshold (1–6), trục Y = Macro-F1
- 4 đường (A, B, C, D) để thấy trend
- Phân tích: model nào ổn định nhất khi MAD thay đổi?

**Nhận xét:**
- Model D (SGA) vượt trội cả Kaggle lẫn Figshare → cơ chế cross-attention giữ được generalization tốt
- Model B, C giảm hiệu năng trên Figshare → có thể concat/weighted sum mất thông tin quan trọng hoặc overfit Kaggle
- Robustness: nếu F1 ổn định qua MAD thresholds → model không nhạy cảm với noise/near-duplicates

#### 4.2.4. Phân tích calibration cho Model E

**Calibration là gì:** Đánh giá độ tin cậy của xác suất dự đoán. Model well-calibrated có confidence score phù hợp với accuracy thực tế (ví dụ: 80% confidence → 80% chính xác).

**Expected Calibration Error (ECE):**
$$
\text{ECE} = \sum_{m=1}^{M} \frac{|B_m|}{N} \left| \text{acc}(B_m) - \text{conf}(B_m) \right|
$$

**Bảng 4.6: Calibration results Model E (Kaggle val set)**
| Configuration | ECE (before calibration) | ECE (after T-scaling) | Optimal T |
|---------------|--------------------------|----------------------|-----------|
| JS as feature (default) | 0.XXXX | 0.XXXX | X.XX |
| JS as modulator (legacy) | 0.XXXX | 0.XXXX | X.XX |
| Non-JS baseline | 0.XXXX | 0.XXXX | X.XX |

(Nguồn: runs/g_42_local_jupyter_g/calibration.json)

**Hình 4.7: Reliability diagrams Model E**
- 3 subplots: (a) JS as feature, (b) JS as modulator, (c) Non-JS
- Mỗi subplot: scatter plot confidence bins vs accuracy bins, diagonal line là perfect calibration
- Nguồn: runs/g_42_local_jupyter_g/calibration_reliability_diagram.png (nếu có)

**Phân tích JS divergence impact:**
- **JS as feature:** JS divergence per-sample nối vào gate input (519D)
  - ECE variance cao hơn → ít ổn định cho production
  - Classifier uncertainty metrics tốt hơn trước calibration
- **Non-JS baseline:** ổn định hơn, ECE variance thấp
  - Trade-off: mất tín hiệu disagreement giữa hai nhánh

**Nhận xét:**
- Model E cần temperature scaling để cải thiện calibration
- JS divergence có vai trò gì? Có đáng bỏ thêm 1 feature không?
- Recommendation: non-JS cho production nếu ưu tiên stability

**Hình 4.8: Classifier uncertainty distributions**
- Histogram entropy, max_prob từ hai nhánh (semantic vs texture)
- So sánh easy vs hard samples
- Nguồn: uncertainty features lưu trong calibration artifacts

#### 4.2.5. Phân tích complexity vs performance

**Bảng 4.7: Complexity vs Performance trade-off**
| Model | Params (M) | Latency CPU (ms) | Macro-F1 | F1 gain vs A | Params overhead | Latency overhead |
|-------|------------|------------------|----------|--------------|-----------------|------------------|
| A | 27.8 | XX.XX | 0.XXXX | 0.0000 | 0% | 0% |
| B | 28.0 | XX.XX | 0.XXXX | ±X.XXXX | +0.7% | +X.X% |
| C | 28.0 | XX.XX | 0.XXXX | ±X.XXXX | +0.7% | +X.X% |
| D | 28.0 | XX.XX | 0.XXXX | ±X.XXXX | +0.7% | +X.X% |
| E | XX.X | XX.XX | 0.XXXX | ±X.XXXX | +XX% | +XX% |

(Latency nguồn: runs/*/inference_time.json hoặc đo riêng với `scripts/benchmark_inference.py`)

**Hình 4.9: Scatter plot - Latency vs Macro-F1**
- Trục X: Latency (ms), Trục Y: Macro-F1
- 5 điểm (A–E), annotate tên model
- Vùng "sweet spot" (high F1, low latency) được highlight
- Phân tích: Model D có balance tốt nhất giữa accuracy và speed không?

**Nhận xét:**
- Models B, C, D có params tương đương nhau (~28M) nhưng hiệu năng khác nhau
- Model E nặng hơn (dual-backbone) → cần đánh giá có xứng đáng không
- Latency trên CPU: quan trọng cho deployment thực tế (mobile, edge device)
- Recommendation: nếu deploy resource-constrained → chọn D (tốt nhất) hoặc A (baseline nhanh)

#### 4.2.6. Phân tích lỗi và failure cases

**Mục đích:** Hiểu tại sao models sai, lớp nào khó nhất, đặc điểm gì của ảnh gây confusion.

**Bảng 4.8: Confusion pairs phổ biến (từ confusion matrices)**
| True label | Predicted label | Model A | Model B | Model C | Model D | Model E |
|------------|-----------------|---------|---------|---------|---------|---------|
| Myringosclerosis | Normal | XX | XX | XX | XX | XX |
| Chronic OM | Myringosclerosis | XX | XX | XX | XX | XX |
| ... | ... | ... | ... | ... | ... | ... |

**Hình 4.10: Ví dụ failure cases**
- Grid 2×3: 6 ảnh bị misclassified phổ biến nhất
- Mỗi ảnh có caption: True label, Predicted label, Confidence
- Phân tích: đặc điểm nào gây nhầm lẫn? (màu sắc giống nhau, tổn thương nhỏ, góc chụp khó)

**Nhận xét:**
- Lớp nào khó nhất qua tất cả models? (ví dụ: Myringosclerosis vs Normal)
- Fusion có giảm confusion giữa cặp lớp khó không?
- Limitation: dataset nhỏ, một số lớp có ít samples → model khó học pattern

#### 4.2.7. So sánh với baselines khác (nếu có)

**Nếu có thời gian train thêm baselines:** ResNet-50, EfficientNet-B0 from scratch với cùng protocol.

**Bảng 4.9: So sánh với baselines khác**
| Model | Backbone | Fusion | Macro-F1 | Params (M) |
|-------|----------|--------|----------|------------|
| ResNet-50 | ResNet-50 | None | 0.XXXX | XX.X |
| EfficientNet-B0 | EfficientNet-B0 | None | 0.XXXX | XX.X |
| **Ours A** | ConvNeXt-Tiny | None | 0.XXXX | 27.8 |
| **Ours D** | ConvNeXt-Tiny | SGA-Fusion | 0.XXXX | 28.0 |

**Nhận xét:** ConvNeXt-Tiny baseline đã tốt hơn các backbone khác chưa? Fusion của chúng ta có competitive không?

## 4. Danh sách figures/tables dự kiến

**Figures:**
1. **Hình 4.1:** Biểu đồ so sánh Macro-F1 của 5 models (bar chart)
2. **Hình 4.2a-e:** Confusion matrices của 5 models (5 heatmaps)
3. **Hình 4.3:** Attention weights visualization (Model D, nếu có)
4. **Hình 4.4:** Gate weights distribution (Model E)
5. **Hình 4.5:** So sánh Kaggle test vs Figshare external (grouped bar chart)
6. **Hình 4.6:** Robustness plot - Figshare F1 vs MAD threshold (line plot)
7. **Hình 4.7:** Reliability diagrams Model E (3 subplots)
8. **Hình 4.8:** Classifier uncertainty distributions (histogram)
9. **Hình 4.9:** Scatter plot - Latency vs Macro-F1
10. **Hình 4.10:** Ví dụ failure cases (grid 2×3)

**Tables:**
1. **Bảng 4.1:** Tóm tắt datasets sử dụng
2. **Bảng 4.2:** Kết quả tổng quan 5 models trên Kaggle test
3. **Bảng 4.3:** Per-class F1-score của 5 models
4. **Bảng 4.4:** Kết quả Figshare với MAD=1
5. **Bảng 4.5:** Figshare accuracy theo MAD thresholds
6. **Bảng 4.6:** Calibration results Model E
7. **Bảng 4.7:** Complexity vs Performance trade-off
8. **Bảng 4.8:** Confusion pairs phổ biến
9. **Bảng 4.9:** So sánh với baselines khác (optional)

## 5. Căn cứ nguồn và thứ tự ưu tiên

1. **Kaggle test results:** runs/*/metrics.json (accuracy, F1, confusion matrix)
2. **Figshare external:** logs/backup/figshare_all_mad_all_models.csv (36 rows)
3. **Calibration:** runs/g_42_local_jupyter_g/calibration.json
4. **Latency/params:** runs/*/config.json, inference benchmark scripts
5. **OutlinePaper.docx:** style diễn giải tự nhiên (Vấn đề → Giải pháp → Lý do)
6. **Slide presentation:** cách trình bày trực quan, nhưng KHÔNG copy số cũ nếu mâu thuẫn

## 6. Quy trình thực hiện

### Pha 1 — Thu thập số liệu thực tế
1. Đọc tất cả runs/*/metrics.json để lấy accuracy, F1, confusion matrix
2. Parse logs/backup/figshare_all_mad_all_models.csv (36 rows)
3. Đọc runs/g_42_local_jupyter_g/calibration.json
4. Benchmark latency nếu chưa có (scripts/benchmark_inference.py)
5. Xác minh params từ model summaries

### Pha 2 — Viết thân Chương 4
Viết theo thứ tự Report_Structure.md:
1. **4.1.1–4.1.3** Môi trường thực nghiệm: hardware, software, datasets
2. **4.2.1** So sánh tổng quan: Bảng 4.2 + Hình 4.1
3. **4.2.2** Chi tiết từng model: confusion matrices, per-class F1
4. **4.2.3** External validation: Figshare MAD=1 và robustness MAD=1–6
5. **4.2.4** Calibration Model E: ECE, reliability diagrams, JS analysis
6. **4.2.5** Complexity vs performance: params, latency, trade-off
7. **4.2.6** Failure analysis: confusion pairs, ví dụ hard cases

### Pha 3 — Tạo figures/tables
1. **Bảng:** convert từ CSV/JSON sang LaTeX tables
2. **Bar charts:** Matplotlib/Seaborn với style nhất quán
3. **Confusion matrices:** Seaborn heatmap
4. **Line plots:** robustness, calibration curves
5. **Scatter plots:** latency vs F1
6. **Failure examples:** grid với ảnh + annotations

### Pha 4 — Phân tích và nhận xét
1. Mỗi bảng/hình phải có nhận xét đi kèm (1–2 đoạn)
2. Giải thích ý nghĩa kết quả, không chỉ liệt kê số
3. So sánh giữa các models: ai tốt hơn? Tại sao?
4. Trả lời câu hỏi nghiên cứu: fusion có hiệu quả không?
5. Limitations: dataset nhỏ, single seed, Model E chỉ 9 epochs

### Pha 5 — Kiểm tra chất lượng (theo report-writing checklist)
1. **Requirements:** đúng cấu trúc 4.1/4.2 theo Report_Structure.md
2. **Argument:** mỗi nhận xét có căn cứ từ số liệu
3. **Evidence:** mọi số đều trace được nguồn (CSV/JSON file)
4. **Structure:** logic order từ tổng quan → chi tiết → phân tích
5. **Voice:** natural, calm, precise; giải thích dễ hiểu theo OutlinePaper style
6. **Section function:** 4.1 describe setup, 4.2 present results + analysis
7. **Presentation:** tables cho số chính xác, figures cho trends/patterns
8. **Integrity:** không bịa số, không cherry-pick, ghi rõ limitations

## 7. Tiêu chí dừng

1. Plan này ghi vào `Chapter_4_Implementation.md` ✓
2. Chương 4 (khi viết) trình bày đầy đủ:
   - Môi trường thực nghiệm (hardware, software, datasets)
   - Kết quả tổng quan 5 models trên Kaggle test
   - Phân tích chi tiết từng model với confusion matrices
   - External validation trên Figshare (6 MAD thresholds)
   - Calibration analysis cho Model E
   - Complexity vs performance trade-off
   - Failure analysis và nhận xét
   - 10 figures + 9 tables để minh họa
3. Phân biệt rõ: observation (số đo) vs inference (giải thích)
4. Giữ trung thực: ghi đúng số từ logs, không làm tròn quá mức
5. Căn cứ nguồn: mọi số đều có nguồn rõ ràng
6. Style tự nhiên: giải thích dễ hiểu, không chỉ liệt kê số

## 8. Ghi chú bổ sung

**Áp dụng report-writing principles:**
- Use tables for precise numbers, figures for trends and distributions
- Each visual must answer a reader question (not decoration)
- Provide enough detail to make results reproducible
- Distinguish observation (measured) from inference (interpreted)
- Voice: natural explanation, not just listing numbers

**Liên kết Chương 3:**
- Chương 3 mô tả phương pháp → Chương 4 báo cáo kết quả của phương pháp đó
- Trích dẫn Chương 3 khi giải thích metrics, protocol

**Chuẩn bị Chương 5 (Kết luận):**
- Tóm tắt kết quả chính: Model D tốt nhất (nếu đúng)
- Trả lời câu hỏi nghiên cứu: fusion đa tỉ lệ có hiệu quả
- Ưu điểm: SGA-Fusion giữ được spatial info, generalize tốt
- Nhược điểm: dataset nhỏ, single seed, Model E chưa train đủ
- Hướng mở rộng: multi-seed, larger dataset, pretrained weights

**Style theo OutlinePaper:**
- "Vấn đề: ... Giải pháp: ... Lý do: ..."
- "Em thấy Model D đạt kết quả tốt nhất vì..."
- Giải thích dễ hiểu, tự nhiên, không dùng quá nhiều thuật ngữ academic

**Checklist số liệu cần thu thập:**
- [ ] Kaggle test: accuracy, F1, precision, recall cho 5 models
- [ ] Confusion matrices 5×5 cho 5 models
- [ ] Per-class F1 cho 5 models × 5 lớp = 25 numbers
- [ ] Figshare: 36 rows (6 thresholds × 6 models) accuracy + F1
- [ ] Calibration Model E: ECE before/after, optimal T
- [ ] Params: 5 models
- [ ] Latency: 5 models (CPU inference, batch=1)
- [ ] Gate weights distribution (Model E, nếu có lưu)
- [ ] Attention maps (Model D, nếu có lưu)
