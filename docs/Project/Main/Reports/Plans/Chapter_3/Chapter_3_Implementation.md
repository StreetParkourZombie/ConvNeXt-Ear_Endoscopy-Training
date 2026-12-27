# Kế hoạch viết Chương 3: Phương pháp nghiên cứu

## 1. Mục tiêu và định hướng

**Mục đích chương:** trình bày chi tiết phương pháp nghiên cứu để người đọc hiểu rõ cách thực hiện thí nghiệm, đánh giá kết quả và tái lập được nghiên cứu. Kết nối chặt chẽ với Chương 2 (cơ sở lý thuyết) và Chương 4 (kết quả thực nghiệm).

**Độc giả:** người đọc có nền tảng kỹ thuật bậc đại học, đã đọc Chương 2 về ConvNeXt, fusion mechanisms và otoscopy imaging.

**Rằng buộc cấu trúc:** Theo Report_Structure.md, Chương 3 gồm:
- 3.1 Yêu cầu bài toán
- 3.2 Giải thuật thực hiện  
- 3.3 Phương pháp đánh giá

Không có mục 3.1.2 "Câu hỏi nghiên cứu" trong cấu trúc chuẩn.

**Nguyên tắc biên soạn (theo report-writing skill):**
- Truth before polish: không bịa số, citations, measurements
- Trace every material claim: phân biệt rõ observation vs inference
- Structure serves reader: dùng cấu trúc ngắn nhất trả lời đủ câu hỏi
- Separate observation from inference: ghi rõ assumptions, limitations
- Voice natural, calm, precise: tránh jargon stacking, inflated phrasing

**Điều chỉnh theo yêu cầu user:**
- Chỉ dùng 5 models: A, B, C, D, E (theo slide, đã đổi tên theo alphabet)
  - Model A = baseline
  - Model B = concat fusion
  - Model C = weighted fusion
  - Model D = SGA cross-attention
  - Model E = uncertainty fusion (tương ứng Model G cũ)
- Bỏ Models E/F ConvNeXt-V2 (không theo slide chính thức)
- Thêm figures/tables để trực quan hơn

## 2. Quy tắc phạm vi và độ tin cậy

- Viết về **phương pháp nghiên cứu**: yêu cầu bài toán, thiết kế 5 models (A–E), dataset Kaggle + Figshare external validation, protocol huấn luyện from scratch, metrics đánh giá.
- Phân biệt rõ: Chương 3 = phương pháp; Chương 4 = kết quả số liệu.
- Giữ trung thực: ghi đúng split 2.100/468/432, single seed, giới hạn calibration JS.
- Căn cứ nguồn: mọi thiết kế/protocol đều trích từ Architecture.md, Dataset_Selection.md, configs.
- Không bịa số, không copy số từ slide cũ nếu mâu thuẫn artifact mới.

## 3. Dàn ý đề xuất

### 3.1. Yêu cầu bài toán

#### 3.1.1. Bài toán phân loại ảnh nội soi tai
- **Nhiệm vụ:** gán nhãn lớp từ ảnh otoscopy (5 lớp: Acute Otitis Media, Cerumen Impaction, Chronic Otitis Media, Myringosclerosis, Normal)
- **Thách thức chính:** 
  - Dataset nhỏ (2.100 train, 468 val, 432 test sau làm sạch)
  - Huấn luyện from scratch (không dùng pretrained weights)
  - Đặc điểm tổn thương nhỏ, dễ bị mất thông tin sau pooling
  - Cân bằng lớp tương đối tốt nhưng vẫn có biến thiên giữa các lớp
- **Động lực nghiên cứu:** ConvNeXt-Tiny baseline (Model A) chỉ sử dụng đặc trưng từ stage cuối (stage4). Nghiên cứu khảo sát liệu hợp nhất đặc trưng từ nhiều stages (đa tầng, đa tỉ lệ) có cải thiện hiệu năng phân loại không.
- Chi tiết dataset, kích thước ảnh, resolution được trình bày ở Mục 3.3.

**Hình 3.1: Ví dụ ảnh từ 5 lớp** (sẽ bổ sung: 1 ảnh mỗi lớp để minh họa thách thức phân loại, có caption mô tả)

### 3.2. Giải thuật thực hiện

**Tổng quan thiết kế:** Nghiên cứu thiết kế và so sánh 5 mô hình (A–E) dựa trên ConvNeXt-Tiny backbone, từ baseline đơn giản đến các chiến lược fusion đa tầng ngày càng phức tạp. Mục tiêu: xác định cơ chế fusion nào cải thiện hiệu năng phân loại ảnh nội soi tai khi huấn luyện from scratch trên dataset nhỏ.

**Hình 3.2: Sơ đồ so sánh kiến trúc 5 models**
- Model A (Baseline): `d:\Master Exers\Deep Learning\docs\Project\Main\Presentation\Slides\figures\dd_arch_a_baseline.png`
- Model B (Concat): `d:\Master Exers\Deep Learning\docs\Project\Main\Presentation\Slides\figures\dd_arch_b_concat.png`
- Model C (Weighted): `d:\Master Exers\Deep Learning\docs\Project\Main\Presentation\Slides\figures\dd_arch_c_weighted.png`
- Model D (SGA): `d:\Master Exers\Deep Learning\docs\Project\Main\Presentation\Slides\figures\dd_arch_d_sga.png`
- Model E (Uncertainty): `d:\Master Exers\Deep Learning\docs\Project\Main\Presentation\Slides\figures\dd_arch_g_uncertainty_fusion.png`

(Nguồn: `scripts/generate_diagram_design_architecture_figures.py` - editorial diagrams với diagram-design conventions. 5 sơ đồ ngang để so sánh flow từ input → stages → fusion → classifier, highlight khác biệt fusion mechanisms)

#### 3.2.1. Kiến trúc baseline (Model A)
- ConvNeXt-Tiny gốc: stem → 4 stages → GAP(768) → Dropout(0.2) → Linear(768→5)
- Shapes @224px: stage2 (192, 28×28), stage3 (384, 14×14), stage4 (768, 7×7)
- Vai trò: mốc so sánh để đánh giá hiệu quả fusion
- Tham số: ~27.8M params (số chính xác trong Chương 4)

#### 3.2.2. Concatenation fusion (Model B)
- **Cơ chế:** Hợp nhất ba stages
  - Stage2 (192, 28×28) → GAP → LayerNorm → Linear(192→128)
  - Stage3 (384, 14×14) → GAP → LayerNorm → Linear(384→128)
  - Stage4 (768, 7×7) → GAP → LayerNorm → Linear(768→128)
  - Concat [128+128+128 = 384D] → Dropout(0.2) → Linear(384→5)
- **Lý do thiết kế:** giữ thông tin từ cả ba tầng, kiểm tra xem thông tin nông (stage2) có hữu ích không
- **Hạn chế tiềm năng:** GAP sớm có thể mất chi tiết không gian từ stages nông
- Tham số: ~28.0M params

#### 3.2.3. Weighted fusion (Model C)
- **Cơ chế:** Tương tự B nhưng thay concat bằng weighted sum
  - GAP từng stage (2,3,4) → LayerNorm → Linear(→128D)
  - Stack [B, 3, 128] → learnable weights [w₂, w₃, w₄] qua softmax
  - Weighted sum: Σ wᵢ·hᵢ → Dropout(0.2) → Linear(128→5)
- **Lý do:** cho phép model tự học tầm quan trọng của từng stage thay vì cộng đều hoặc concat cứng
- **So với Model B:** giảm dimension từ 384 xuống 128 trước classifier, có thể giảm overfitting
- Tham số: ~28.0M params

#### 3.2.4. Spatial-guided cross-attention fusion (Model D - SGA-Fusion)
- **Giải quyết hạn chế Model B/C:** giữ feature map 2D của stage3, dùng stage4 GAP làm query để truy vấn thông tin chi tiết không gian
- **Cơ chế:**
  - Stage3 (384, 14×14) → Conv2d 1×1 + BatchNorm → Keys K, Values V ∈ ℝ^[B, 196, 128]
  - Stage4 (768, 7×7) → GAP + LayerNorm + Linear → Query Q ∈ ℝ^[B, 1, 128]
  - Cross-Attention: Attended_Shallow = Softmax(Q·Kᵀ / √d)·V ∈ ℝ^[B, 128]
  - Gated residual: Fused = Q + σ(Gate)·Attended_Shallow
  - Classifier: LayerNorm(128) → Dropout(0.2) → Linear(128→5)
- **Lý do:** truy vấn thông tin chi tiết không gian từ stage nông bằng ngữ cảnh semantic từ stage sâu; gate kiểm soát mức độ hợp nhất
- **Trade-off:** tăng ~0.7% tham số so với A, latency ~8.35ms
- Tham số: ~28.0M params

**Hình 3.3: Chi tiết Model D (SGA-Fusion)**
- Đường dẫn: `d:\Master Exers\Deep Learning\docs\Project\Main\Presentation\Slides\figures\dd_arch_d_sga.png`
- HTML interactive: `d:\Master Exers\Deep Learning\docs\Project\Main\Presentation\Slides\figures\dd_arch_d_sga.html`
- Nội dung: Stage 4 GAP là query; Stage 3 14×14 map là K/V; residual gate mix attended và deep features
- Chi tiết: Q (Deep Query: GAP→LN→Linear 768→128), K/V (Spatial K/V: Conv2d 384→128 + BN), Attention + gate (QK^T/√d; h+σ(α)·a)
- Nguồn code: `src/models/attention_fusion.py:19-107`

#### 3.2.5. Uncertainty fusion với dual-backbone (Model E)
- **Kiến trúc:** ConvNeXt-Tiny (nhánh semantic) + ResNet-18 (nhánh texture), cả hai huấn luyện from scratch
- **Projector:** mỗi nhánh GAP → LayerNorm → Linear → LayerNorm → Linear(256D) để đưa về không gian embedding chung
- **Uncertainty gate:** 
  - Input: [2×256 embeddings + 6 uncertainty features + 1 JS divergence] = 519 chiều
  - Uncertainty features (6D): entropy, max_prob, top2_margin từ mỗi nhánh
  - JS divergence (1D): Jensen-Shannon divergence đo disagreement giữa hai phân phối xác suất từ hai nhánh
  - MLP gate: 519→128→2 → softmax → trọng số fusion [w_sem, w_tex]
- **Fusion:** w_sem·f_sem + w_tex·f_tex → LayerNorm → Linear classifier (5 lớp)
- **Lý do thiết kế:** 
  - Hai backbone khác nhau (ConvNeXt-Tiny conv-based vs ResNet-18 residual) bắt đặc trưng bổ sung
  - Uncertainty gate thích nghi từ UAGF 2026 (đơn giản hóa: 2 backbone from scratch thay vì 3 pretrained, không SE/z-score/XGBoost)
  - JS divergence là phần mở rộng của project (không có trong UAGF gốc) để cung cấp tín hiệu disagreement
  - Gate cho phép fusion theo từng mẫu (sample-specific) thay vì trọng số cố định
- **Hai chế độ JS:**
  - `js_as_feature` (mặc định): JS divergence per-sample nối vào gate input (519D)
  - `js_as_modulator` (legacy): JS modulate logit trước softmax với λ=0.25
- **Giới hạn:** checkpoint hiện tại chỉ huấn luyện 9 epochs (do CUDA crash), calibration analysis cho thấy JS divergence tăng ECE variance nhưng classifier uncertainty tốt hơn trước calibration
- Tham số: ghi chính xác trong Chương 4

**Hình 3.4: Kiến trúc Model E (Uncertainty Fusion)**
- Đường dẫn: `d:\Master Exers\Deep Learning\docs\Project\Main\Presentation\Slides\figures\dd_arch_g_uncertainty_fusion.png`
- HTML interactive: `d:\Master Exers\Deep Learning\docs\Project\Main\Presentation\Slides\figures\dd_arch_g_uncertainty_fusion.html`
- Nội dung:
  - Dual backbones: ConvNeXt-Tiny (7²×768, scratch) + ResNet-18 (7²×512, scratch)
  - BranchProjector: GAP→LN→Linear→LN→Linear → 256D
  - Uncertainty (mỗi nhánh): Head + T_branch + U (entropy, max_prob, margin) = 3 features × 2 = 6D
  - JS divergence: D(p_sem ‖ p_tex) = 1D
  - Gate MLP: concat[f_sem(256) + f_tex(256) + u_sem(3) + u_tex(3) + js(1)] = 519 → 128 → 2 softmax weights
  - Fusion + classifier: Σw_i·f_i → LN → T_cls → 5 classes
- Nguồn code: `src/models/model_g.py:83-166; src/calibrate_g.py:93-137`

**Bảng 3.1: So sánh đặc điểm 5 models**
| Model | Backbone | Fusion mechanism | Stages sử dụng | Key innovation | Params (sơ bộ) |
|-------|----------|------------------|----------------|----------------|----------------|
| A | ConvNeXt-Tiny | Không fusion | Stage4 only | Baseline | ~27.8M |
| B | ConvNeXt-Tiny | Concatenation | Stage2,3,4 | Multi-stage concat | ~28.0M |
| C | ConvNeXt-Tiny | Weighted sum | Stage2,3,4 | Learnable weights | ~28.0M |
| D | ConvNeXt-Tiny | Cross-attention | Stage3→4 | Spatial-guided attention | ~28.0M |
| E | ConvNeXt-Tiny + ResNet-18 | Uncertainty gate | Dual-backbone | Sample-specific fusion + JS | TBD |

(Ghi chú: Tham số chính xác và latency được báo cáo trong Chương 4)

### 3.3. Phương pháp đánh giá

**Tổng quan:** Phương pháp đánh giá gồm ba phần chính: (1) dữ liệu và cách làm sạch, (2) protocol huấn luyện, (3) metrics và cách đo. Mục tiêu: đảm bảo so sánh công bằng giữa các models và kiểm tra khả năng tổng quát hóa.

**Hình 3.5: Quy trình thực nghiệm tổng thể**
- [Cần tạo flowchart tổng thể hoặc dùng diagram từ notebook 01_preprocessing_and_split.ipynb]
- Nội dung: Raw Kaggle 3.000 → MD5 dedupe → Near-dup MAD clustering (6 dihedral transforms) → Group-aware split 70/15/15 → Augmentation 10k (optional, model E only) → Train protocols (30 epochs, batch=8, early stop) → Val monitoring → Test evaluation → Figshare external validation (MAD=1..6)
- Highlight: Anti-leakage protocol tại split step, from-scratch training, single seed=42

#### 3.3.1. Nguồn dữ liệu và dataset selection
- **Kaggle Otoscopic Image Dataset:** dataset chính, 5 lớp (thêm Acute Otitis Media so với Figshare 4 lớp)
- **Pipeline làm sạch:**
  - Raw: 3.000 files, nhưng chỉ 484 ảnh gốc (mỗi ảnh có 6 bản dihedral: identity/rot90/rot180/rot270/hflip/vflip)
  - MD5 dedupe: 3000→2922 ảnh unique
  - Near-duplicate clustering: MAD < threshold trên thumbnail 64×64 grayscale, so qua CẢ 6 phép biến đổi dihedral
  - Kết quả: 412 clusters sau MAD=6.0
  - Split group-aware 70/15/15: 288 train / 62 val / 62 test clusters, stratified theo lớp
- **Runs hiện tại:** A/B/C/D dùng split 2.100/468/432 từ `data/processed_kaggle/images`; Model E dùng train `data/augmented_10k` và val/test MAD=1
- **Lý do chọn Kaggle:** 5 lớp, resolution đồng nhất 500×500, không EXIF artifact, cân bằng lớp tốt hơn (69–95 ảnh/lớp sau làm sạch)
- **Figshare Ear Imagery:** external validation, 160 ảnh test, 4 lớp; có paper PLOS ONE 2020 (Viscaino et al.) với ENT specialist validation
- **Giới hạn:** dataset nhỏ, không có metadata bệnh nhân → không cluster theo bệnh nhân, chỉ cluster theo near-dup dihedral

**Bảng 3.2: Tổng hợp dataset**
| Dataset | Lớp | Ảnh raw | Ảnh gốc | Ảnh sau làm sạch | Split | Vai trò |
|---------|-----|---------|---------|------------------|-------|---------|
| Kaggle Otoscopic | 5 | 3.000 | 484 | 412 clusters | 2.100/468/432 | Internal train/val/test |
| Figshare Ear | 4 | 880 | 811 | 510 (chưa audit dihedral) | 160 test | External validation |

#### 3.3.2. Tiền xử lý và augmentation
- **Tiền xử lý:** resize 224×224, normalize theo ImageNet stats (mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
- **Augmentation (train only):** 
  - RandomResizedCrop(224, scale=(0.8, 1.0))
  - RandomHorizontalFlip(p=0.5) — KHÔNG vertical flip vì otoscopy có hướng tự nhiên
  - ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2)
  - RandomRotation(degrees=15)
- **Val/Test:** chỉ Resize(256) + CenterCrop(224) + Normalize, không augment
- **Lý do augmentation mạnh:** dataset nhỏ, train from scratch, cần tăng cường dữ liệu để tránh overfit

#### 3.3.3. Protocol huấn luyện
- **Initialization:** from scratch (pretrained=False), random weight initialization
- **Optimizer:** AdamW, lr=1e-4, weight_decay=5e-4
- **Scheduler:** CosineAnnealingLR (T_max=30) + linear warmup 5 epochs
- **Loss:** CrossEntropyLoss
- **Batch size:** 8 (tất cả models A–E)
- **Epochs:** 30 max, early stopping patience 10 theo validation macro-F1
- **Seed:** 42 (single seed cho tất cả runs hiện tại)
- **Workers:** 0 (Windows spawn memory leak prevention)
- **Device:** CUDA (RTX 4050 6GB), fallback CPU
- **Checkpoint selection:** best validation macro-F1, save best.pt
- **Lý do protocol:** 
  - From scratch phù hợp khi pretrained weights không có cho otoscopy domain
  - Batch=8 cân bằng VRAM 6GB và gradient stability
  - Early stop patience=10 tránh overfit trên dataset nhỏ (2.100 train)
  - T_max=30 khớp epochs để cosine annealing chạm 0 cuối cùng

**Bảng 3.3: Hyperparameters chuẩn (xác minh từ config.json thực tế)**
| Tham số | Giá trị | Nguồn xác minh | Lý do |
|---------|---------|----------------|-------|
| Learning rate | 1e-4 | runs/*/config.json | Phù hợp cho ConvNeXt from scratch |
| Weight decay | 5e-4 | runs/*/config.json | Regularization vừa phải cho dataset nhỏ |
| Batch size | 8 | runs/*/config.json | Cân bằng VRAM 6GB RTX 4050 và stability |
| Warmup epochs | 5 | runs/*/config.json | Ổn định huấn luyện giai đoạn đầu |
| Max epochs | 30 | runs/*/config.json | Đủ cho convergence với early stop |
| Patience | 10 | runs/*/config.json | Tránh overfit, cho phép plateau ngắn |
| Image size | 224×224 | runs/*/config.json | Chuẩn cho ConvNeXt-Tiny input |
| Seed | 42 | runs/*/config.json | Tái lập kết quả (single seed) |
| Workers | 0 | runs/*/config.json | Windows spawn memory leak prevention |

#### 3.3.4. Metrics và protocol đánh giá

**Internal evaluation (Kaggle test 432 ảnh):**
- **Metrics chính:** accuracy, macro-F1, macro-precision, macro-recall
- **Metrics bổ sung:** per-class precision/recall/F1, confusion matrix 5×5
- **Latency:** đo trên CPU inference, batch=1, trung bình 100 lần
- **Params:** đếm tổng trainable parameters

**External validation (Figshare 160 ảnh, 4 lớp):**
- Chạy models A–D với 6 ngưỡng MAD (1..6) để kiểm tra robustness với mức độ làm sạch khác nhau
- Model E có artifact Figshare MAD=1..6
- Metrics: accuracy, macro-F1 trên 4 lớp chung (không có AOM ở Figshare)
- File kết quả: `logs/backup/figshare_all_mad_all_models.csv`

**Calibration (Model E only):**
- Expected Calibration Error (ECE) đo độ phù hợp giữa confidence và accuracy
- Temperature scaling: calibrate classifier temperature trên validation set
- So sánh JS vs non-JS: JS models có ECE variance cao hơn nhưng classifier uncertainty tốt hơn trước calibration; non-JS models ổn định hơn cho production

**Protocol kiểm soát leak:**
- Near-duplicate clustering qua 6 phép biến đổi dihedral với MAD threshold
- Group-aware split: đảm bảo các ảnh trong cùng cluster không xuất hiện đồng thời trong train và test
- Verification: 0 cặp leak xuyên split với MAD < threshold

**Công thức metrics chính:**

**Macro-F1** (metric chính cho báo cáo):
$$
\text{Macro-F1} = \frac{1}{C} \sum_{c=1}^{C} \text{F1}_c = \frac{1}{C} \sum_{c=1}^{C} \frac{2 \cdot \text{Precision}_c \cdot \text{Recall}_c}{\text{Precision}_c + \text{Recall}_c}
$$

Với $C=5$ lớp, Precision$_c$ và Recall$_c$ tính từ confusion matrix của lớp $c$.

**Accuracy:**
$$
\text{Accuracy} = \frac{\text{Số dự đoán đúng}}{\text{Tổng số mẫu}} = \frac{\sum_{c=1}^{C} \text{TP}_c}{N}
$$

Với TP$_c$ là true positives của lớp $c$, $N$ là tổng số mẫu.

**Expected Calibration Error (ECE)** (chỉ áp dụng cho Model E):
$$
\text{ECE} = \sum_{m=1}^{M} \frac{|B_m|}{N} \left| \text{acc}(B_m) - \text{conf}(B_m) \right|
$$

Với $M$ bins (thường 10–15), $B_m$ là bin thứ $m$, acc$(B_m)$ là accuracy trong bin, conf$(B_m)$ là confidence trung bình. ECE đo độ phù hợp giữa độ tin cậy dự đoán và accuracy thực tế.

**Bảng 3.4: Tổng hợp metrics sử dụng**
| Metric | Công thức | Mục đích | Áp dụng cho |
|--------|-----------|----------|-------------|
| Macro-F1 | Trung bình F1 của 5 lớp | Metric chính, cân bằng lớp | Tất cả models |
| Accuracy | Tỷ lệ dự đoán đúng | Đánh giá tổng thể | Tất cả models |
| Precision/Recall | Per-class | Phân tích chi tiết từng lớp | Tất cả models |
| Confusion Matrix | Ma trận $5 \times 5$ | Phân tích lỗi giữa các lớp | Tất cả models |
| ECE | Độ lệch confidence-accuracy | Đánh giá calibration | Model E only |
| Latency | Thời gian inference (ms) | Đánh giá hiệu năng thực tế | Tất cả models |
| Params | Số tham số (M) | Đánh giá độ phức tạp model | Tất cả models |

## 4. Danh sách figures/tables dự kiến

**Figures:**
1. **Hình 3.1:** Ví dụ ảnh từ 5 lớp (1 ảnh/lớp, caption mô tả đặc điểm)
2. **Hình 3.2:** Sơ đồ so sánh kiến trúc 5 models (ngang, highlight fusion mechanisms)
3. **Hình 3.3:** Chi tiết Model D SGA-Fusion (cross-attention mechanism)
4. **Hình 3.4:** Chi tiết Model E Uncertainty Fusion (dual-backbone, gate, JS)
5. **Hình 3.5:** Quy trình thực nghiệm tổng thể (flowchart data→train→eval)

**Tables:**
1. **Bảng 3.1:** So sánh đặc điểm 5 models (backbone, fusion, stages, params)
2. **Bảng 3.2:** Tổng hợp dataset (Kaggle vs Figshare)
3. **Bảng 3.3:** Hyperparameters chuẩn (lr, batch, epochs, etc.)
4. **Bảng 3.4:** Tổng hợp metrics sử dụng (công thức, mục đích, áp dụng)

## 5. Căn cứ nguồn và thứ tự ưu tiên

1. `Architecture.md`: kiến trúc 5 models A–E (đã đổi tên G→E), shapes, params, forward mechanism
2. `Dataset_Selection.md`: Kaggle vs Figshare, pipeline làm sạch, split, lý do chọn
3. `Questions.md` và `OutlinePaper.docx`: tóm tắt project, protocol
4. `Report_Structure.md`: cấu trúc chương 3 (3.1 bài toán, 3.2 giải thuật, 3.3 đánh giá)
5. Run configs: `runs/*/config.json` cho hyperparameters
6. External validation: `logs/backup/figshare_all_mad_all_models.csv`
7. Calibration: `runs/g_42_local_jupyter_g/calibration.json` (Model E)
8. Slide presentation: style trình bày, nhưng KHÔNG copy số cũ nếu mâu thuẫn artifact

## 6. Quy trình thực hiện

### Pha 1 — Đọc và xác minh nguồn
1. Đọc đầy đủ `Architecture.md`, `Dataset_Selection.md`, `Report_Structure.md`
2. Kiểm tra configs của 5 runs: batch, epochs, lr, seed, pretrained
3. Xác minh split hiện tại: 2.100/468/432 từ logs
4. Xác minh Model E (G cũ): `js_mode`, checkpoint status, calibration results

### Pha 2 — Viết thân Chương 3
Viết theo thứ tự Report_Structure.md:
1. **3.1.1** Bài toán: 5 lớp, nhiệm vụ phân loại, thách thức dataset nhỏ
2. **3.2.1–3.2.5** Thiết kế 5 models: A baseline, B concat, C weighted, D SGA-Fusion, E uncertainty fusion. Mỗi model: kiến trúc, cơ chế, lý do, params
3. **3.3.1** Dataset: Kaggle 2.100/468/432, Figshare 160, pipeline làm sạch
4. **3.3.2** Tiền xử lý và augmentation
5. **3.3.3** Protocol huấn luyện: from scratch, AdamW, Cosine, early stop
6. **3.3.4** Metrics và protocol đánh giá: internal, external, calibration, công thức

### Pha 3 — Tạo figures/tables
1. Hình 3.1: chọn 5 ảnh đại diện từ dataset (nếu có sẵn) hoặc mô tả để tạo
2. Hình 3.2: sơ đồ so sánh 5 models (có thể dùng diagram-design skill)
3. Hình 3.3, 3.4: chi tiết Model D, E (có thể tham khảo figures từ slide hoặc tạo mới)
4. Hình 3.5: flowchart thực nghiệm
5. Bảng 3.1-3.4: tạo từ markdown, chuyển sang LaTeX

### Pha 4 — Kiểm tra nội dung (theo report-writing checklist)
1. **Requirements:** đúng cấu trúc 3.1/3.2/3.3 theo Report_Structure.md
2. **Argument:** mỗi model có lý do thiết kế rõ ràng, protocol có căn cứ
3. **Evidence:** mọi số liệu trích từ Architecture.md, Dataset_Selection.md, configs
4. **Structure:** logic order, không duplicate, transitions rõ ràng
5. **Voice:** natural, calm, precise; tránh jargon stacking
6. **Section function:** 3.1 define problem, 3.2 explain algorithms, 3.3 describe evaluation
7. **Presentation:** concise, prose/table/figure choice fits content
8. **Integrity:** không bịa số, không hidden assumptions

## 7. Tiêu chí dừng

1. Plan này ghi vào `Chapter_3_Implementation.md`
2. Chương 3 (khi viết) mô tả đầy đủ:
   - Bài toán phân loại 5 lớp
   - Thiết kế 5 models (A–E) với cơ chế chi tiết
   - Dataset và pipeline làm sạch
   - Protocol huấn luyện và đánh giá
   - Công thức metrics chính
   - 5 figures + 4 tables để trực quan
3. Phân biệt rõ: Chương 3 = phương pháp; Chương 4 = kết quả số liệu
4. Giữ trung thực: ghi đúng split, single seed, giới hạn calibration
5. Căn cứ nguồn: mọi thiết kế/protocol đều có nguồn rõ ràng
6. Không bịa số, không copy số từ slide cũ nếu mâu thuẫn artifact mới

## 8. Ghi chú bổ sung

**Áp dụng report-writing principles:**
- Concision means removing waste, not reasoning reader needs
- Use prose for explanation, tables for structured comparison, figures for spatial/temporal patterns
- Each visual must answer a reader question
- Keep enough concrete detail to make methods inspectable
- Distinguish observation from inference

**Liên kết Chương 2:**
- Chương 2 đã giới thiệu ConvNeXt, attention, fusion mechanisms
- Chương 3 trích dẫn Chương 2 khi giải thích cơ chế

**Chuẩn bị Chương 4:**
- Bảng kết quả 5 models: accuracy, macro-F1, params, latency
- Figshare external validation: MAD=1..6
- Calibration Model E: ECE before/after, JS vs non-JS
- Confusion matrices
- Biểu đồ so sánh macro-F1
