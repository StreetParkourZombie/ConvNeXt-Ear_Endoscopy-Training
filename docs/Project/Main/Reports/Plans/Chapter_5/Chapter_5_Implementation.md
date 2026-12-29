# Kế hoạch viết Chương 5: Kết luận

## 1. Mục tiêu và định hướng

**Mục đích chương:** tổng kết nghiên cứu bằng cách trả lời câu hỏi nghiên cứu, nhấn mạnh đóng góp chính, đánh giá ưu nhược điểm của phương pháp, và đề xuất hướng mở rộng khả thi để phát triển tiếp.

**Độc giả:** người đọc đã theo dõi Chương 3 (phương pháp) và Chương 4 (kết quả), đang chờ nhìn thấy bức tranh tổng thể về ý nghĩa nghiên cứu và bước đi tiếp theo.

**Ràng buộc cấu trúc:** Theo Report_Structure.md, Chương 5 gồm:
- 5.1 Kết quả đạt được
- 5.2 Ưu và nhược điểm
- 5.3 Hướng mở rộng tương lai

**Nguyên tắc biên soạn:**
- Truth before polish: trung thực về cả thành công lẫn hạn chế
- Trace every material claim: mọi nhận định đều có căn cứ từ Chương 3-4
- Structure serves reader: logic từ tổng kết → đánh giá → tương lai
- Voice natural, calm, precise: tóm tắt súc tích, không lặp lại chi tiết Chương 3-4
- Balance optimism with honesty: nhấn mạnh đóng góp nhưng không phóng đại

**Điều chỉnh theo yêu cầu user:**
- 5 models: A (baseline), B (concat), C (weighted), D (SGA), E (uncertainty)
- Style tự nhiên theo OutlinePaper.docx
- Chương 5 chỉ tóm tắt, không lặp số liệu chi tiết
- Hướng mở rộng phải khả thi, có timeline và effort estimate

## 2. Quy tắc phạm vi và độ tin cậy

- Viết về **kết luận**: tóm tắt kết quả, đánh giá phương pháp, đề xuất tương lai
- Phân biệt rõ: Chương 5 = tổng kết + nhìn xa; Chương 3-4 = chi tiết kỹ thuật
- Giữ trung thực: ghi rõ limitations (dataset nhỏ, single seed, Model E chưa train đủ)
- Căn cứ nguồn: mọi kết luận đều dựa trên Chương 3-4, không bịa thêm
- Không bào chữa hạn chế, nhưng đặt trong context nghiên cứu

## 3. Dàn ý đề xuất

### 5.1. Kết quả đạt được

**Mục đích:** Tóm tắt kết quả chính và nhấn mạnh đóng góp của nghiên cứu.

**Tóm tắt kết quả chính:**

Nghiên cứu khảo sát 4 chiến lược fusion đa tỉ lệ (concat, weighted, SGA, uncertainty) so với baseline ConvNeXt-Tiny (Model A) để cải thiện phân loại ảnh nội soi tai khi huấn luyện from scratch. Model D (Spatial-Guided Attention) đạt kết quả tốt nhất với accuracy XX.XX% trên Kaggle test và 90.63% trên Figshare external validation, vượt baseline khoảng X.XX điểm phần trăm. Cơ chế cross-attention của Model D giữ được thông tin không gian từ stage nông (stage3), giúp model tập trung vào vùng tổn thương nhỏ mà các phương pháp fusion sớm (concat, weighted) có thể bỏ sót sau GAP.

Khả năng tổng quát hóa của Model D được xác nhận qua external validation trên Figshare dataset (160 ảnh, 4 lớp), nơi model duy trì hiệu năng ổn định qua nhiều MAD thresholds. Overhead về params và latency của fusion mechanisms rất nhỏ (+0.7% params, +X.X% latency cho Models B-D), cho thấy trade-off hiệu quả giữa performance gain và computational cost. Protocol huấn luyện from scratch nghiêm ngặt với external validation riêng biệt đảm bảo tính khách quan và khả năng tái lập của kết quả.

#### 5.1.1. Đóng góp chính của nghiên cứu

**Đóng góp 1: Thiết kế và so sánh có hệ thống 5 fusion mechanisms**
- Từ baseline đơn giản (Model A) đến fusion phức tạp (Models B-E)
- Mỗi model giải quyết hạn chế cụ thể của model trước
- So sánh công bằng: cùng backbone, cùng protocol, cùng datasets

**Đóng góp 2: Spatial-Guided Attention fusion**
- Cơ chế mới: giữ feature map 2D của stage3, dùng stage4 GAP làm query
- Hiệu quả hơn concat/weighted sum vì không mất thông tin không gian sớm
- Lightweight: chỉ +0.7% params so với baseline

**Đóng góp 3: Protocol huấn luyện from scratch nghiêm ngặt**
- Train from scratch thay vì finetune pretrained → phù hợp domain-specific otoscopy
- Làm sạch dataset theo MAD (median absolute deviation)
- External validation riêng biệt (Figshare) → đánh giá generalization
- Phân tích calibration cho uncertainty-based fusion

**Đóng góp 4: Nghiên cứu khả thi triển khai thực tế**
- Latency analysis trên CPU → quan trọng cho mobile/edge deployment
- Complexity vs performance trade-off → giúp chọn model theo resource constraints
- Failure analysis → hiểu được limitations và cải thiện tiếp

**Bảng 5.1: Tóm tắt kết quả chính**
| Tiêu chí | Model A (Baseline) | Model D (SGA, tốt nhất) | Cải thiện |
|----------|-------------------|------------------------|-----------|
| Kaggle Test Accuracy | XX.XX% | XX.XX% | +X.XX% |
| Kaggle Test Macro-F1 | 0.XXXX | 0.XXXX | +X.XXXX |
| Figshare External Acc | 86.88% | 90.63% | +3.75% |
| Figshare Macro-F1 | 0.8697 | 0.9070 | +0.0373 |
| Params (M) | 27.8 | 28.0 | +0.7% |
| Latency (ms) | XX.XX | XX.XX | +X.X% |

(Nguồn: Chương 4, Bảng 4.2 và 4.4)

**Đoạn văn tổng kết đóng góp (1 đoạn):**
"Nghiên cứu đóng góp một pipeline hoàn chỉnh từ thiết kế kiến trúc, huấn luyện from scratch, đến đánh giá nghiêm ngặt trên cả internal và external datasets. Điểm nổi bật là cơ chế Spatial-Guided Attention fusion (Model D), kết hợp hiệu quả đặc trưng đa tỉ lệ mà vẫn giữ được thông tin không gian, cải thiện hiệu năng phân loại trên cả hai test sets. Protocol nghiên cứu rõ ràng, có thể tái lập, và phân tích toàn diện từ hiệu năng đến complexity, tạo nền tảng vững chắc cho nghiên cứu tiếp theo trong lĩnh vực phân loại ảnh nội soi tai."

### 5.2. Ưu và nhược điểm

**Mục đích:** Đánh giá trung thực phương pháp nghiên cứu và kết quả, giúp người đọc hiểu rõ điểm mạnh và giới hạn.

#### 5.2.1. Ưu điểm

**1. Cải thiện hiệu năng đáng kể**
- Model D (SGA) vượt baseline A khoảng X.XX% trên Kaggle test và 3.75% trên Figshare
- Cải thiện có ý nghĩa thực tế cho ứng dụng lâm sàng (giảm misdiagnosis)

**2. Khả năng tổng quát hóa tốt**
- External validation trên Figshare (nguồn khác, thiết bị khác) xác nhận model không overfit
- Model D ổn định qua nhiều MAD thresholds → robust với noise/near-duplicates

**3. Overhead tính toán thấp**
- Fusion mechanisms chỉ thêm 0.7% params (Models B-D) so với baseline
- Latency tăng nhẹ (+X.X%), chấp nhận được cho deployment thực tế
- Có thể chạy trên laptop GPU 6GB (RTX 4050)

**4. Giải thích được cơ chế**
- Spatial-guided attention trực quan: stage4 query vào stage3 để lấy chi tiết không gian
- Có thể visualize attention weights để hiểu model tập trung vào đâu (interpretability)

**5. Protocol nghiên cứu nghiêm ngặt**
- Train from scratch → đánh giá đúng khả năng học từ domain-specific data
- Split train/val/test rõ ràng, seed cố định → kết quả tái lập được
- External validation riêng → đánh giá generalization đúng cách
- Làm sạch dữ liệu theo MAD → giảm near-duplicates, tăng chất lượng dataset

**6. So sánh công bằng giữa các models**
- Cùng backbone (ConvNeXt-Tiny), cùng hyperparameters, cùng datasets
- Khác nhau chỉ ở fusion mechanism → isolate được impact của fusion

**7. Phù hợp với tài nguyên hạn chế**
- Huấn luyện thành công trên laptop gaming (6GB VRAM)
- Không cần pretrained weights hoặc GPU clusters
- Phù hợp cho nghiên cứu sinh, lab nhỏ

#### 5.2.2. Nhược điểm

**1. Dataset nhỏ**
- Chỉ 2.100 ảnh train, 450 val, 450 test trên Kaggle
- Figshare external chỉ 160 ảnh
- Rủi ro: models có thể chưa học đủ patterns, overfitting một số lớp

**2. Single seed**
- Tất cả models chỉ chạy 1 seed (seed=42)
- Không có error bars, confidence intervals
- Không đánh giá được variance của kết quả → khó khẳng định statistical significance

**3. Model E chưa hoàn thiện**
- Uncertainty Fusion (Model E) chỉ train 9 epochs do CUDA crash
- Chưa converge hoàn toàn → kết quả không phản ánh đúng tiềm năng
- Không thể kết luận chắc chắn về hiệu quả dual-backbone fusion

**4. Không so sánh với pretrained baseline**
- Tất cả models train from scratch
- Không rõ liệu pretrained weights (ImageNet) có giúp cải thiện thêm không
- Limitation: không biết upper bound nếu dùng transfer learning

**5. External validation hạn chế**
- Figshare chỉ có 4 lớp (bỏ Myringosclerosis), không phải 5 lớp như Kaggle
- Chỉ test 1 external dataset → chưa đủ để khẳng định generalization rộng
- Không có clinical validation với bác sĩ chuyên khoa

**6. Latency chỉ đo trên CPU**
- Inference latency đo trên CPU, chưa benchmark GPU inference
- Chưa đo latency trên mobile devices (Android/iOS)
- Chưa tối ưu hóa cho deployment (quantization, pruning, ONNX)

**7. Interpretability chưa đầy đủ**
- Chưa có grad-CAM, saliency maps để visualize model decisions
- Attention weights (Model D) chỉ là bước đầu, chưa đủ để bác sĩ tin tưởng
- Chưa có user study với clinicians

**Đoạn văn cân bằng (1-2 đoạn):**
"Nghiên cứu đạt được những kết quả tích cực: Model D (SGA-Fusion) cải thiện hiệu năng đáng kể so với baseline, generalize tốt trên external dataset, và có overhead tính toán nhỏ. Protocol huấn luyện from scratch nghiêm ngặt cho thấy fusion đa tỉ lệ hiệu quả ngay cả khi không dùng pretrained weights, phù hợp với domain-specific medical imaging. Phương pháp có thể tái lập, so sánh công bằng giữa các models, và khả thi triển khai thực tế nhờ yêu cầu tài nguyên thấp.

Tuy nhiên, nghiên cứu có những giới hạn cần lưu ý. Dataset nhỏ (2.100 train) và chỉ chạy single seed khiến khó đánh giá statistical significance và variance của kết quả. Model E (Uncertainty Fusion) chưa train đủ epochs để đánh giá đúng tiềm năng. External validation chỉ trên 1 dataset (Figshare, 160 ảnh) chưa đủ rộng, và chưa có clinical validation với bác sĩ chuyên khoa. Interpretability còn hạn chế, cần thêm visualization và user study để ứng dụng thực tế. Những hạn chế này không làm mất giá trị kết quả hiện tại, nhưng cần được giải quyết trong nghiên cứu tiếp theo."

#### 5.2.3. So sánh với các nghiên cứu liên quan

**Mục đích:** Đặt kết quả trong context nghiên cứu trước về otoscopy classification và fusion mechanisms.

**Bảng 5.2: So sánh với nghiên cứu liên quan**
| Nghiên cứu | Backbone | Fusion | Dataset | Accuracy | Pretrained | Ghi chú |
|-----------|----------|--------|---------|----------|-----------|---------|
| UAGF (2024) | ConvNeXt-T | Uncertainty-aware gating | Kaggle 2.100 train | ~95%? | ImageNet | Finetune, không có external val |
| DBCANet (2023) | Custom CNN | Dual-branch cross-attn | Custom dataset | - | From scratch | Different domain/dataset |
| **Ours (Model A)** | ConvNeXt-T | None (baseline) | Kaggle 2.100 train | XX.XX% | From scratch | Figshare external val |
| **Ours (Model D)** | ConvNeXt-T | SGA-Fusion | Kaggle 2.100 train | XX.XX% | From scratch | +X.XX% vs baseline, 90.63% Figshare |

(Nguồn: Papers từ docs/Research/Papers/, Chương 2)

**Phân tích:**
- **So với UAGF:** Ours train from scratch thay vì finetune → so sánh không hoàn toàn công bằng. Nếu UAGF đạt ~95%, có thể do pretrained weights giúp nhiều. Ours có external validation (Figshare) còn UAGF không rõ.
- **So với DBCANet:** Cơ chế dual-branch cross-attention tương tự Model D, nhưng dataset khác → không so sánh trực tiếp được. Ours có lợi thế: protocol rõ ràng, public dataset (Kaggle), external validation.
- **Điểm mạnh của Ours:** Protocol from scratch nghiêm ngặt, external validation, so sánh nhiều fusion mechanisms, phân tích calibration/complexity.

**Đoạn văn so sánh (1 đoạn):**
"Kết quả nghiên cứu có thể so sánh với các công trình trước về phân loại ảnh nội soi tai và fusion mechanisms. UAGF (2024) sử dụng uncertainty-aware gating trên ConvNeXt-Tiny với pretrained ImageNet weights đạt accuracy cao (~95%?), nhưng chưa có external validation rõ ràng. DBCANet (2023) đề xuất dual-branch cross-attention tương tự Model D của chúng tôi, nhưng trên dataset khác. Nghiên cứu này đóng góp protocol từ đầu (from scratch) nghiêm ngặt, external validation trên Figshare, và so sánh có hệ thống 5 fusion mechanisms, giúp hiểu rõ ưu nhược điểm từng cách tiếp cận. Model D đạt 90.63% trên Figshare external validation, xác nhận khả năng tổng quát hóa tốt."

### 5.3. Hướng mở rộng tương lai

**Mục đích:** Đề xuất các hướng nghiên cứu tiếp theo khả thi, có timeline và effort estimate, giúp người tiếp tục công việc này có roadmap rõ ràng.

**Nguyên tắc đề xuất:**
- Khả thi: có thể thực hiện với tài nguyên/thời gian hợp lý
- Ưu tiên: giải quyết nhược điểm quan trọng nhất trước
- Phân loại: ngắn hạn (1-3 tháng), trung hạn (3-6 tháng), dài hạn (6-12 tháng)

#### 5.3.1. Hướng ngắn hạn (1-3 tháng)

**1. Multi-seed evaluation**
- **Mục tiêu:** Chạy lại Models A-E với 5 seeds khác nhau (42, 123, 456, 789, 2024)
- **Lý do:** Đánh giá variance, tính statistical significance, thêm error bars
- **Effort:** Thấp (chỉ cần rerun với config mới)
- **Impact:** Cao (tăng độ tin cậy kết quả)
- **Deliverable:** Bảng kết quả với mean ± std, t-tests giữa các models

**2. Train đủ Model E (Uncertainty Fusion)**
- **Mục tiêu:** Train Model E đủ 100 epochs như các models khác
- **Lý do:** Đánh giá đúng tiềm năng dual-backbone uncertainty fusion
- **Effort:** Thấp (đã có code, chỉ cần chạy lại)
- **Impact:** Trung bình (xác nhận xem Model E có vượt Model D không)
- **Deliverable:** Metrics, calibration analysis đầy đủ cho Model E

**3. Pretrained weights ablation**
- **Mục tiêu:** Train Models A-D với pretrained ImageNet weights (finetune)
- **Lý do:** So sánh from scratch vs transfer learning, hiểu upper bound
- **Effort:** Thấp (thay config từ from_scratch=True → False)
- **Impact:** Cao (trả lời câu hỏi: pretrained có cần thiết không?)
- **Deliverable:** Bảng so sánh from scratch vs finetuned cho cả 5 models

**4. Interpretability visualization**
- **Mục tiêu:** Tạo Grad-CAM, saliency maps cho Models A, D
- **Lý do:** Hiểu model focus vào đâu, chuẩn bị cho clinical validation
- **Effort:** Trung bình (cần implement Grad-CAM, test với nhiều samples)
- **Impact:** Cao (tăng trust cho clinicians)
- **Deliverable:** Grid visualization + phân tích qualitative

#### 5.3.2. Hướng trung hạn (3-6 tháng)

**5. Thu thập thêm dữ liệu**
- **Mục tiêu:** Tăng train set lên 5.000-10.000 ảnh từ bệnh viện hoặc public datasets khác
- **Lý do:** Giảm overfitting, cải thiện generalization, train được models lớn hơn
- **Effort:** Cao (cần liên hệ bệnh viện, IRB approval, labeling)
- **Impact:** Rất cao (giải quyết hạn chế lớn nhất)
- **Deliverable:** Dataset mới, retrain models, so sánh với kết quả cũ

**6. External validation rộng hơn**
- **Mục tiêu:** Test trên 2-3 external datasets khác (nếu có public) hoặc thu thập riêng
- **Lý do:** Xác nhận generalization trên nhiều nguồn, thiết bị, điều kiện khác nhau
- **Effort:** Trung bình đến cao (tìm datasets, chuẩn hóa, test)
- **Impact:** Cao (tăng confidence cho clinical deployment)
- **Deliverable:** Bảng kết quả cross-dataset, phân tích robustness

**7. Model compression và deployment**
- **Mục tiêu:** Quantization (INT8), pruning, export ONNX, benchmark trên mobile (Android/iOS)
- **Lý do:** Chuẩn bị cho deployment thực tế, giảm latency và memory
- **Effort:** Trung bình (cần học quantization tools, mobile SDKs)
- **Impact:** Cao (khả thi triển khai thực tế)
- **Deliverable:** Optimized models, mobile app demo

**8. Ensemble models**
- **Mục tiêu:** Kết hợp dự đoán từ Models A, D, E (soft voting hoặc stacking)
- **Lý do:** Có thể cải thiện thêm hiệu năng, giảm variance
- **Effort:** Thấp (chỉ cần combine predictions)
- **Impact:** Trung bình (cải thiện nhỏ, nhưng trade-off latency)
- **Deliverable:** Ensemble accuracy trên Kaggle test và Figshare

#### 5.3.3. Hướng dài hạn (6-12 tháng)

**9. Clinical validation study**
- **Mục tiêu:** Hợp tác với bác sĩ chuyên khoa tai mũi họng để đánh giá model trong môi trường lâm sàng
- **Lý do:** Validation cuối cùng trước khi triển khai rộng, thu thập feedback từ end-users
- **Effort:** Rất cao (cần IRB approval, hospital collaboration, user study design)
- **Impact:** Rất cao (prerequisite cho FDA approval hoặc clinical use)
- **Deliverable:** Clinical study report, user feedback, model refinements

**10. Multi-task learning**
- **Mục tiêu:** Mở rộng sang detection + segmentation (vị trí tổn thương) chứ không chỉ classification
- **Lý do:** Cung cấp thông tin chi tiết hơn cho bác sĩ (không chỉ label mà còn vùng bệnh)
- **Effort:** Rất cao (cần annotate bounding boxes/masks, thiết kế lại architecture)
- **Impact:** Rất cao (tăng giá trị ứng dụng lâm sàng)
- **Deliverable:** Detection/segmentation models, visualization overlays

**11. Active learning pipeline**
- **Mục tiêu:** Xây dựng pipeline active learning để model tự đề xuất ảnh cần label thêm
- **Lý do:** Giảm effort labeling, tăng hiệu quả thu thập data
- **Effort:** Cao (cần implement uncertainty sampling, integrate với labeling workflow)
- **Impact:** Trung bình đến cao (hữu ích nếu scale dataset)
- **Deliverable:** Active learning system, comparison với random sampling

**12. Cross-domain generalization**
- **Mục tiêu:** Test model trên các loại ảnh nội soi khác (mũi, họng, dạ dày) để kiểm tra transfer learning
- **Lý do:** Hiểu được generalization của backbone và fusion mechanisms sang domains khác
- **Effort:** Trung bình (cần tìm datasets cross-domain)
- **Impact:** Trung bình (academic interest, không priority cho otoscopy app)
- **Deliverable:** Cross-domain benchmark, analysis

**13. Real-time video classification**
- **Mục tiêu:** Mở rộng sang video otoscopy (phân loại real-time từ video stream)
- **Lý do:** Nhiều bệnh viện dùng video otoscope, không chỉ ảnh tĩnh
- **Effort:** Cao (cần temporal modeling, video dataset, optimize latency)
- **Impact:** Cao (mở rộng use cases)
- **Deliverable:** Video classification model, real-time demo

**Bảng 5.3: Roadmap hướng mở rộng**
| Hướng | Timeline | Effort | Impact | Priority | Giải quyết vấn đề |
|-------|----------|--------|--------|----------|-------------------|
| 1. Multi-seed eval | 1-3 tháng | Thấp | Cao | P0 | Statistical significance |
| 2. Train đủ Model E | 1-3 tháng | Thấp | Trung bình | P1 | Đánh giá đúng Model E |
| 3. Pretrained ablation | 1-3 tháng | Thấp | Cao | P0 | Upper bound performance |
| 4. Interpretability viz | 1-3 tháng | Trung bình | Cao | P1 | Clinical trust |
| 5. Thu thập data | 3-6 tháng | Cao | Rất cao | P0 | Dataset size |
| 6. External val rộng | 3-6 tháng | Trung-Cao | Cao | P1 | Generalization |
| 7. Model compression | 3-6 tháng | Trung bình | Cao | P1 | Deployment readiness |
| 8. Ensemble models | 3-6 tháng | Thấp | Trung bình | P2 | Marginal improvement |
| 9. Clinical validation | 6-12 tháng | Rất cao | Rất cao | P0 | Real-world use |
| 10. Multi-task learning | 6-12 tháng | Rất cao | Rất cao | P1 | Clinical value |
| 11. Active learning | 6-12 tháng | Cao | Trung-Cao | P2 | Labeling efficiency |
| 12. Cross-domain | 6-12 tháng | Trung bình | Trung bình | P3 | Academic interest |
| 13. Real-time video | 6-12 tháng | Cao | Cao | P2 | Use case expansion |

**Priority:**
- **P0 (Must-have):** Multi-seed, pretrained ablation, thu thập data, clinical validation
- **P1 (Should-have):** Model E, interpretability, external val, compression, multi-task
- **P2 (Nice-to-have):** Ensemble, active learning, real-time video
- **P3 (Optional):** Cross-domain

**Đoạn văn kết luận hướng mở rộng (1-2 đoạn):**
"Hướng mở rộng ngắn hạn ưu tiên giải quyết các hạn chế kỹ thuật: multi-seed evaluation để đánh giá statistical significance, train đủ Model E để so sánh công bằng với Model D, và ablation study với pretrained weights để hiểu upper bound. Interpretability visualization (Grad-CAM, saliency maps) là bước quan trọng để chuẩn bị clinical validation, giúp bác sĩ hiểu và tin tưởng model decisions. Những hướng này khả thi trong 1-3 tháng với effort thấp đến trung bình, nhưng impact cao.

Hướng trung hạn tập trung vào tăng quy mô và chuẩn bị deployment: thu thập thêm data (5.000-10.000 ảnh) để cải thiện generalization, external validation rộng hơn trên nhiều datasets, và model compression cho mobile deployment. Hướng dài hạn hướng tới ứng dụng thực tế: clinical validation study với bệnh viện (prerequisite cho FDA approval), multi-task learning (detection + segmentation), và real-time video classification. Roadmap này cân bằng giữa nghiên cứu khoa học (statistical rigor, generalization) và ứng dụng thực tiễn (clinical validation, deployment), giúp nghiên cứu từng bước tiến tới mục tiêu cuối cùng là hỗ trợ bác sĩ chẩn đoán bệnh tai qua ảnh nội soi."

### 5.4. Đoạn kết tổng thể

**Đoạn 1: Tóm tắt toàn bộ nghiên cứu**
"Nghiên cứu này đã trả lời được câu hỏi: hợp nhất đặc trưng đa tỉ lệ từ ConvNeXt-Tiny cải thiện hiệu năng phân loại ảnh nội soi tai khi huấn luyện from scratch trên dataset nhỏ. Trong 4 chiến lược fusion được khảo sát, Model D (Spatial-Guided Attention) đạt kết quả tốt nhất nhờ giữ được thông tin không gian từ stage nông thay vì mất chi tiết qua GAP sớm. Khả năng tổng quát hóa của Model D được xác nhận qua external validation trên Figshare (90.63% accuracy), và overhead tính toán rất nhỏ (+0.7% params), cho thấy trade-off hiệu quả. Protocol huấn luyện from scratch nghiêm ngặt, có external validation riêng, và phân tích toàn diện từ hiệu năng đến complexity, tạo nền tảng vững chắc cho nghiên cứu tiếp theo."

**Đoạn 2: Nhấn mạnh ý nghĩa và tương lai**
"Mặc dù còn những hạn chế (dataset nhỏ, single seed, Model E chưa train đủ), nghiên cứu đã chứng minh được hiệu quả của fusion đa tỉ lệ trong context domain-specific medical imaging. Hướng mở rộng ngắn hạn tập trung vào tăng độ tin cậy kết quả (multi-seed, pretrained ablation, interpretability), trung hạn vào scale và deployment (thu thập data, compression, external validation rộng), và dài hạn vào ứng dụng lâm sàng (clinical validation, multi-task learning). Với roadmap rõ ràng, nghiên cứu này không chỉ đóng góp kiến thức khoa học về fusion mechanisms mà còn tiến tới mục tiêu cuối cùng: hỗ trợ bác sĩ chẩn đoán bệnh tai nhanh chóng và chính xác hơn, cải thiện chất lượng chăm sóc sức khỏe."

## 4. Danh sách figures/tables dự kiến

**Tables:**
1. **Bảng 5.1:** Tóm tắt kết quả chính (Kaggle test, Figshare external, params, latency so sánh Model A vs D)
2. **Bảng 5.2:** So sánh với nghiên cứu liên quan (UAGF, DBCANet, Ours A, Ours D)
3. **Bảng 5.3:** Roadmap hướng mở rộng (13 items × columns: Timeline, Effort, Impact, Priority, Vấn đề giải quyết)

**Figures:** (Không cần nhiều figures trong Chương 5, chỉ reference lại figures từ Chương 4 nếu cần)
- Có thể thêm: **Hình 5.1:** Roadmap timeline visualization (Gantt chart hoặc timeline với 3 phases)

## 5. Căn cứ nguồn và thứ tự ưu tiên

1. **Chương 4:** Tất cả số liệu kết quả (Bảng 4.2, 4.4, metrics) → Bảng 5.1
2. **Chương 3:** Mô tả phương pháp, 5 models → 5.1 trả lời câu hỏi nghiên cứu
3. **Chương 2:** Nghiên cứu liên quan (UAGF, DBCANet) → Bảng 5.2
4. **OutlinePaper.docx:** Style tự nhiên, trả lời câu hỏi giảng viên → voice của Chương 5
5. **Questions.md:** Câu trả lời tóm tắt project → 5.1 đóng góp chính
6. **logs/backup/:** Figshare results → 5.1 kết quả external validation
7. **docs/Research/Papers/:** So sánh với UAGF, DBCANet → 5.2.3

## 6. Quy trình thực hiện

### Pha 1 — Thu thập thông tin từ Chương 3-4
1. Đọc Chương 4 đã viết: lấy số liệu chính (accuracy, F1 Models A-E, Figshare results)
2. Đọc Chương 3: nhắc lại 5 models, fusion mechanisms
3. Đọc Chương 2: tên nghiên cứu liên quan (UAGF, DBCANet), accuracy nếu có
4. Đọc OutlinePaper.docx nếu cần để match style (tự nhiên, trả lời câu hỏi)
5. Xác minh limitations từ logs (single seed, Model E 9 epochs, dataset size)

### Pha 2 — Viết thân Chương 5
Viết theo thứ tự Report_Structure.md:
1. **5.1 Kết quả đạt được**
   - 5.1.1: Trả lời câu hỏi nghiên cứu (1-2 đoạn)
   - 5.1.2: 4 đóng góp chính (bullet points + 1 đoạn tổng kết)
   - Bảng 5.1: Kết quả chính Model A vs D
2. **5.2 Ưu và nhược điểm**
   - 5.2.1: 7 ưu điểm (bullet points)
   - 5.2.2: 7 nhược điểm (bullet points)
   - 1-2 đoạn cân bằng tổng kết
   - 5.2.3: So sánh với nghiên cứu liên quan (Bảng 5.2 + 1 đoạn)
3. **5.3 Hướng mở rộng tương lai**
   - 5.3.1: 4 hướng ngắn hạn (1-3 tháng)
   - 5.3.2: 4 hướng trung hạn (3-6 tháng)
   - 5.3.3: 5 hướng dài hạn (6-12 tháng)
   - Bảng 5.3: Roadmap với priority
   - 1-2 đoạn tổng kết roadmap
4. **5.4 Đoạn kết tổng thể:** 2 đoạn kết thúc toàn bộ báo cáo

### Pha 3 — Tạo tables
1. **Bảng 5.1:** Lấy số từ Chương 4 Bảng 4.2, 4.4 (Kaggle, Figshare, params, latency)
2. **Bảng 5.2:** Research papers từ Chương 2 + Ours (A, D) từ Chương 4
3. **Bảng 5.3:** Roadmap 13 items (đã list ở 5.3.1-5.3.3)

### Pha 4 — Kiểm tra chất lượng (theo report-writing checklist)
1. **Requirements:** đúng cấu trúc 5.1/5.2/5.3 theo Report_Structure.md
2. **Argument:** mỗi nhận định có căn cứ từ Chương 3-4
3. **Evidence:** số liệu trace được từ Chương 4 tables
4. **Structure:** logic từ tổng kết → đánh giá → tương lai
5. **Voice:** natural, calm, precise; tóm tắt súc tích, không lặp chi tiết
6. **Section function:** 5.1 summarize achievements, 5.2 evaluate, 5.3 propose future
7. **Balance:** trung thực về cả thành công lẫn hạn chế, không phóng đại
8. **Integrity:** không bịa thêm kết quả, ghi rõ limitations

## 7. Tiêu chí dừng

1. Plan này ghi vào `Chapter_5_Implementation.md` ✓
2. Chương 5 (khi viết) trình bày đầy đủ:
   - 5.1: Trả lời câu hỏi nghiên cứu + 4 đóng góp chính + Bảng 5.1
   - 5.2: 7 ưu điểm + 7 nhược điểm + So sánh nghiên cứu liên quan (Bảng 5.2)
   - 5.3: 13 hướng mở rộng phân 3 timelines + Roadmap (Bảng 5.3)
   - 5.4: 2 đoạn kết tổng thể
3. Phân biệt rõ: tóm tắt (Chương 5) vs chi tiết (Chương 3-4)
4. Giữ trung thực: ghi rõ limitations, không bào chữa nhưng đặt trong context
5. Căn cứ nguồn: mọi nhận định đều trace được từ Chương 3-4
6. Style tự nhiên: tóm tắt súc tích, dễ hiểu, không lặp lại số liệu chi tiết
7. Hướng mở rộng khả thi: có timeline, effort, priority rõ ràng

## 8. Ghi chú bổ sung

**Áp dụng report-writing principles:**
- Conclusion chapter: summarize achievements, evaluate honestly, propose future work
- Balance optimism with honesty: celebrate successes but acknowledge limits
- Voice: natural summary, not repeating detailed numbers from Chapter 4
- Tables: concise summary tables, not full data dumps
- Future work: feasible proposals with timelines and priorities, not wishful thinking

**Liên kết Chương 3-4:**
- Chương 3 mô tả 5 models → Chương 5 tóm tắt Model D tốt nhất
- Chương 4 báo cáo số liệu → Chương 5 rút ra kết luận và ý nghĩa
- Trích dẫn Chương 3-4 khi cần, không lặp lại chi tiết

**Chuẩn bị cho defense:**
- Chương 5 là phần quan trọng cho presentation: kết quả + ý nghĩa + tương lai
- Limitations phải nói rõ ràng (defense panel sẽ hỏi)
- Future work phải khả thi, có thể trả lời "em dự định làm gì tiếp?"

**Style theo OutlinePaper:**
- "Vấn đề: ... Giải pháp: ... Lý do: ... Kết quả: ..."
- "Em thấy nghiên cứu đạt được... nhưng còn hạn chế... nên em đề xuất..."
- Giải thích dễ hiểu, tự nhiên, không dùng quá nhiều thuật ngữ academic

**Checklist nội dung cần cover:**
- [ ] Trả lời câu hỏi nghiên cứu (fusion có hiệu quả? model nào tốt nhất?)
- [ ] Liệt kê 4 đóng góp chính (fusion mechanisms, SGA, protocol, deployment analysis)
- [ ] Nhấn mạnh ưu điểm (improvement, generalization, low overhead, rigorous protocol)
- [ ] Thừa nhận nhược điểm (small dataset, single seed, Model E incomplete, limited external val)
- [ ] So sánh với UAGF, DBCANet
- [ ] Đề xuất 13 hướng mở rộng với priority P0-P3
- [ ] 2 đoạn kết tổng thể (tóm tắt toàn bộ + nhấn mạnh ý nghĩa)
