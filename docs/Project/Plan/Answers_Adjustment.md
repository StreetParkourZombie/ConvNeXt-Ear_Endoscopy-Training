# Plan Điều Chỉnh Câu Trả Lời Giảng Viên

**Ngày tạo:** 2026-12-22
**Trạng thái:** Draft
**Output:** `docs/Research/Instructors/OutlinePaper_MAD1_final.docx`

---

## 1. QUYẾT ĐỊNH QUAN TRỌNG

### MAD Threshold

- **Chọn MAD < 1.0 (strict threshold)**
- **Lý do:** Slide đã thuyết trình với giảng viên hướng dẫn ghi MAD=1, 486 cụm
- **Ảnh hưởng:** Câu 5 (dataset), Câu 6 (results)
- **Data source:** `logs/backup/mad_1/*/test_evaluation.json`

### Model Naming

- **5 models:** A, B, C, D, E
- **Mapping:** Slide ABCDE = Code ABCDG
- **Không mention:** Models B/C/F cũ trong code

---

## 2. YÊU CẦU CHI TIẾT TỪNG CÂU

### Câu 1: Phương pháp gốc

- ✅ **ĐÃ HOÀN THÀNH** trong OutlinePaper_final.docx
- Style: chi tiết, giải thích WHY, tự nhiên tiếng Việt
- Giữ nguyên nội dung

### Câu 2: Các đóng góp

#### Papers Verified (2026-12-22):

✅ **CTRL-F 2024:** Cross-attention small/large patch, Oxford-102 84.01%
✅ **H-ConvNeXt-Swin 2026:** ConvNeXt+Swin hybrid, MRI accuracy 95.37%, precision/F1 95.36%
✅ **UAGF 2026:** 3 backbones uncertainty gate, ISIC2018 accuracy 95.39%, F1 94.50%
✅ **Panicker ADAF 2026:** ResNet-50+ConvNeXt-Base, SIPaKMeD F1 99.66%, Herlev F1 99.45%
✅ **DBCANet 2026:** EfficientNet-B4+Swin-T otoscopy, accuracy 94.05±0.28%, macro-F1 92.99±0.27%

#### Nội dung cần có:

1. **Tổng quan đóng góp:**

   - 5 models: A (baseline), B (concat), C (weighted), D (SGA-fusion), E (uncertainty)
   - Model D là phương pháp đề xuất chính
2. **Related Work - Bảng tóm tắt (theo format slide 36-37):**

**Table 1: Các công trình liên quan - Fusion đa tỉ lệ**

| Bài báo                 | Năm | Phương pháp                                                                                              | Dataset                      | Hiệu năng                           | Khác biệt với project                                                                                                    |
| ------------------------- | ---- | ----------------------------------------------------------------------------------------------------------- | ---------------------------- | ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| **CTRL-F**          | 2024 | Deep-query shallow-key cross-attention, 2 branch transformer, MFCA module                                   | Oxford-102 Flowers           | 84.01% acc                            | 2 branch transformer với nhiều lớp attention hai chiều; **Model D**: 1 backbone CNN, 1 lớp attention một chiều |
| **H-ConvNeXt-Swin** | 2026 | ConvNeXt-Tiny + Swin-Tiny hybrid, MHCA 4 head tại 14×14, parallel fusion                                  | MRI brain tumor (4 lớp)     | 95.37% acc, 95.36% F1                 | 2 backbones pretrained ImageNet-22K, song song nhiều stage; **Model D**: 1 backbone from scratch, chỉ stage 3+4     |
| **UAGF**            | 2026 | Uncertainty-guided gating: 3 backbones (ConvNeXt-Base, Swin-Tiny, EfficientNet-B3), entropy/max-prob/margin | ISIC2018 skin lesion         | 95.39% acc, 94.50% F1                 | 3 pretrained + SE + z-score + XGBoost/Optuna; **Model E**: 2 from scratch, không SE/XGBoost, có JS disagreement     |
| **Panicker ADAF**   | 2026 | Dual backbone (ResNet-50 + ConvNeXt-Base), Dual Attention Fusion, Hierarchical Autoencoder                  | Pap smear cytology           | F1 99.66% (SIPaKMeD), 99.45% (Herlev) | Pretrained + autoencoder nén latent; **Model E**: không autoencoder, uncertainty gate thay attention                |
| **DBCANet**         | 2026 | Dual-branch (EfficientNet-B4 + Swin-T), bidirectional cross-attention, class-weighted focal loss            | Otoscopy 5 lớp (5,216 ảnh) | 94.05±0.28% acc, 92.99±0.27% F1     | Pretrained, cross-attention hai chiều; **Model E**: from scratch, uncertainty gate một chiều                       |

**Mô tả dưới bảng:**

**Nhóm 1 - Cross-Scale Attention (liên quan Model D):**

- CTRL-F và H-ConvNeXt-Swin chứng minh cross-attention hiệu quả cho fusion đa tỉ lệ
- CTRL-F: 2 branch transformer với MFCA, query CLS token hỏi small/large patches
- H-ConvNeXt-Swin: hybrid CNN+Transformer, MHCA 4 head tại 14×14, cải thiện +1.53pp vs ConvNeXt đơn
- **Model D rút gọn:** 1 backbone ConvNeXt-Tiny, 1 query GAP stage4 → 196 tokens stage3, gate scalar init 0

**Nhóm 2 - Uncertainty/Dual-Branch Fusion (liên quan Model E):**

- UAGF, Panicker, DBCANet chứng minh dual/multi-backbone + adaptive fusion tốt cho medical imaging
- UAGF: uncertainty features (entropy, max prob, margin) từ temperature-scaled predictions → MLP gate
- Panicker: input-conditioned fusion + autoencoder nén latent
- DBCANet: bidirectional cross-attention cho otoscopy, cùng domain với project
- **Model E thích nghi:** 2 backbones (ConvNeXt-Tiny + ResNet-18) from scratch, uncertainty gate + JS disagreement (mở rộng của project)

**Nhóm 3 - Concat/Weighted Fusion (liên quan Models B/C - baseline ablation):**

- AMFF-Net, Electronics, SAMC đã chứng minh adaptive multi-scale fusion hiệu quả
- **Models B/C là baseline ablation**, không phải đóng góp

**Table 2: Prior Art cho Concat/Weighted Fusion (Models B/C Context)**

| Bài báo                  | Năm | Phương pháp                                                                                                                                   | Dataset                         | Hiệu năng                                 | Khác biệt với B/C                                                                                                                                                                         |
| -------------------------- | ---- | ------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------- | ------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **AMFF-Net**         | 2026 | ConvNeXtV2-B + Feature Alignment (FA) + Adaptive Multi-Layer Feature Fusion (AMFF) + ECA; **input-dependent scalar weight cho mỗi stage** | Kvasir-v2 (gastrointestinal)    | 96.72% acc, 96.47% F1 (+2.01pp acc vs V2-B) | AMFF tính **1 scalar weight phụ thuộc input** cho mỗi stage; **Model C**: 3 scalar **toàn cục cố định** `softmax(self.fusion_weights)` - KHÔNG input-dependent |
| **ConvNeXt-SAMC**    | 2026 | ConvNeXt-Tiny + Spatial Adaptive Multi-scale Convolution (SAMC) **bên trong backbone stages**; parallel dilated depthwise conv + fusion   | OCT-C8 retinal (8 lớp)         | 98.39% acc, 0.9839 F1; ECE calibration      | SAMC **sửa backbone bên trong** (dilated conv ở mỗi stage); **B/C**: chỉ fuse **sau GAP**, không đụng backbone                                                     |
| **Electronics 2021** | 2021 | Multi-scale feature fusion + adaptive weighting attention module; per-block weights từ GAP + attention                                          | APTOS 2019 diabetic retinopathy | 85.32% acc, 77.26% kappa, 0.97 AUC          | Attention module gán weight theo feature block; **B**: concat đơn thuần; **C**: global scalar không có attention                                                           |

**Mô tả:**

- **AMFF-Net**: Chứng minh input-dependent weighting vượt trội. FA chiếu 4 stages về 256D tại H/32×W/32, AMFF tính scalar α_i cho mỗi stage dựa vào nội dung ảnh, ECA refine channels
- **ConvNeXt-SAMC**: Multi-scale refinement ngay trong backbone (không phải post-GAP). Calibration comprehensive với ECE, Brier, MC Dropout
- **Electronics 2021**: Adaptive per-block weighting cho diabetic retinopathy

**Hạn chế Models B/C:**

- **Model B**: GAP stage 2/3/4 → LN → Linear 128D → **concat 384D** → classifier
  - Concat tĩnh, không weight, không adaptive
  - GAP sớm → **mất spatial info** → tổn thương nhỏ (Myringosclerosis 1-2mm) không định vị được
- **Model C**: GAP stages → projection 128D → **weighted sum** với `nn.Parameter(torch.zeros(3))`
  - 3 scalar **toàn cục** học trên toàn dataset, `softmax(self.fusion_weights)` **không nhận input**
  - KHÔNG input-dependent như AMFF-Net claim
  - Trọng số học được [0.318, 0.333, 0.350] ≈ cân bằng → không stage nào nổi trội → fusion vô nghĩa

**Vai trò B/C:**

- Baseline ablation kiểm soát chứng minh "GAP sớm + concat/weighted tĩnh chưa đủ"
- MAD=1 performance: B (0.9079), C (0.9122) tốt hơn A (0.9059) nhưng mất spatial
- Dẫn đến Model D giữ spatial 14×14 với cross-attention

3. **Khoảng trống (Critical Gap) - đã verify từ papers:**

   **Models B/C:**

   - Baseline ablation kiểm soát, KHÔNG phải đóng góp
   - Concat/weighted fusion đã có prior art (AMFF-Net adaptive weighting, Electronics 2021)
   - Model C: 3 scalar toàn cục không input-dependent → không được gọi "adaptive"
   - Performance MAD=1: B (0.9079) và C (0.9122) tốt hơn A (0.9059) nhưng không phải innovation

   **Model D (SGA-Fusion):**

   - Cross-attention đã có CTRL-F (2 branch transformer, MFCA nhiều lớp) và H-ConvNeXt-Swin (2 backbones pretrained)
   - **Gap lấp được:**
     - 1 backbone ConvNeXt-Tiny from scratch (không phải 2 branch/backbones)
     - 1 lớp attention một chiều stage4→stage3 (không phải nhiều lớp hai chiều)
     - 1 query GAP ảnh-level (không phải CLS token hoặc parallel fusion)
     - Gate scalar init 0 cho residual adaptive
     - Áp dụng otoscopy với group-aware split + Figshare validation
   - **Diễn đạt safety:** "SGA-Fusion rút gọn có kiểm soát cơ chế cross-attention từ CTRL-F 2024"

   **Model E (Uncertainty Fusion):**

   - Uncertainty gate đã có UAGF 2026 (3 backbones + XGBoost), Panicker (autoencoder), DBCANet (bidirectional CA otoscopy)
   - **Gap lấp được:**
     - 2 backbones ConvNeXt-Tiny + ResNet-18 from scratch (không phải 3 pretrained)
     - Uncertainty gate không có SE/z-score/XGBoost (đơn giản hơn UAGF)
     - JS divergence disagreement signal (mở rộng của project, không có trong UAGF paper)
     - Cùng otoscopy domain với DBCANet nhưng khác architecture và protocol
   - **Diễn đạt safety:** "Uncertainty gate thích nghi từ UAGF 2026, JS disagreement là mở rộng của project"
4. **Đóng góp thực sự (verified):**

   - **KHÔNG claim:** "first", "novel architecture", "new method", "vượt trội" (khác dataset)
   - **CLAIM được:**
     - **Domain application:** Otoscopy 5 lớp với protocol sạch (group-aware split chống dihedral leakage)
     - **Architecture adaptation:** Rút gọn CTRL-F thành 1 backbone 1 chiều; rút gọn UAGF thành 2 backbones + JS
     - **Validation protocol:** External validation Figshare MAD=1-6 (DBCANet không có external)
     - **Interpretability:** Attention map 14×14 visualization (disclaimer: không phải localization evidence)
     - **Efficiency:** Model D 28.0M params, 10.33ms latency (nhẹ hơn dual-backbone methods)

#### Yêu cầu viết:

- **KHÔNG** ghi số liệu MAD, số cụm, split numbers (để câu 5)
- **KHÔNG** ghi performance numbers cụ thể (để câu 6)
- Chỉ nêu ý tưởng, cách tiếp cận, related work
- Style tự nhiên như câu 1: "em dùng", "lý do là", "điểm đáng chú ý"
- Dùng thuật ngữ tiếng Việt: "nhánh không gian", "cổng bất định", "hợp nhất có hướng dẫn"

### Câu 3: Chi tiết phương pháp đề xuất

#### Diagrams cần vẽ (theo yêu cầu câu 3: "module cải tiến dùng màu khác hoặc khoanh chữ nhật"):

**Câu 1 có 10 hình:**

1. Cấu trúc khối ConvNeXt
2. Lớp Downsampling
3. Global Average Pooling
4. Cấu trúc khối ConvNeXt (duplicate)
5. Convolution tiêu chuẩn
6. Depthwise Convolution
7. Pointwise Convolution
8. Inverted Bottleneck
9. Đồ thị GELU vs RELU
10. Confusion Matrix

**Câu 3 cần các hình tương tự:**

1. **Hình 1: Kiến trúc tổng quan Model D (SGA-Fusion) - NHẤN MẠNH CẢI TIẾN**

   - **Phần giữ nguyên (màu xám/trắng):** Input 224×224 → Stem → Stage 1-2 (giống baseline A)
   - **Phần cải tiến (màu xanh + khoanh chữ nhật):**
     - **Stage 3 Spatial:** 14×14×384 → Conv 1×1 → 196 tokens (Keys/Values)
     - **Stage 4 Context:** 7×7×768 → GAP → Linear → 1 Query
     - **Cross-Attention:** 4 heads attention module (khoanh chữ nhật đỏ)
     - **Gated Fusion:** Query + sigmoid(gate)×Attended (khoanh chữ nhật đỏ)
   - **Phần giống baseline (màu xám):** Classifier LN → Dropout → Linear 128→5
   - **Annotations:** Ghi rõ "CẢI TIẾN" cho các module màu, "GIỐNG BASELINE" cho phần xám
   - **Style:** Block diagram với màu phân biệt rõ ràng baseline vs innovation
2. **Hình 2: Stage 3 Spatial Branch - Projection 1×1**

   - Input: 14×14×384 feature map
   - Conv2d 1×1 kernel, 384 filters → 128 filters
   - Output: 14×14×128 → flatten → 196 tokens × 128-D
   - **Style:** Giống Hình 7 Pointwise Convolution trong câu 1
   - **Annotation:** "Giữ nguyên spatial 14×14, chỉ giảm channels"
3. **Hình 3: Stage 4 Context Branch - GAP + Linear**

   - Input: 7×7×768 feature map
   - Global Average Pooling → 1×1×768 vector
   - LayerNorm → Linear projection 768→128
   - Output: 1 token × 128-D
   - **Style:** Giống Hình 3 GAP trong câu 1
   - **Annotation:** "Nén spatial thành semantic context"
4. **Hình 4: Cross-Attention Mechanism (4 heads)**

   - Query (1×128) từ stage 4
   - Keys (196×128) từ stage 3
   - Values (196×128) từ stage 3
   - Attention scores: QK^T / sqrt(32) → softmax
   - Weighted sum: Σ(attention × Values)
   - Output projection: Linear 128→128
   - **Style:** Diagram với matrices, arrows cho matmul/softmax
   - **Annotation:** "Query hỏi 196 vị trí spatial"
5. **Hình 5: Attention Map Visualization 14×14**

   - Input: attention weights [B, 196]
   - Reshape → [B, 14, 14]
   - Heatmap overlay lên ảnh tai
   - **Style:** Ảnh tai gốc + heatmap attention (đỏ = chú ý cao)
   - **Disclaimer:** "Công cụ trực quan hóa, không phải ground truth localization"
6. **Hình 6: Gated Residual Fusion**

   - Query vector (128-D)
   - Attended vector (128-D)
   - Gate scalar g (init=0) → sigmoid(g)
   - Fusion: fused = Query + sigmoid(g) × Attended
   - **Style:** Diagram với + và × operations
   - **Annotation:** "Gate tự học tỷ lệ context vs spatial"
7. **Hình 7: So sánh Model A (baseline) vs Model D**

   - **Model A:** Stage 3→GAP, Stage 4→GAP → classifier
   - **Model D:** Stage 3 giữ 14×14, Stage 4→GAP → Cross-attention → classifier
   - **Style:** Side-by-side comparison
   - **Highlight:** Điểm khác biệt (GAP sớm vs giữ spatial)

#### Nội dung câu 3 (component-by-component như câu 1):

**Cấu trúc:**

**1. Tổng quan kiến trúc** (1 đoạn)

- Phương pháp D giữ nguyên backbone ConvNeXt-Tiny từ câu 1
- Khác biệt: thay vì GAP sớm ở tất cả stages, giữ spatial 14×14 ở stage 3
- Sử dụng cơ chế "hỏi-đáp" giữa stage 4 (ngữ cảnh) và stage 3 (vị trí)

**2. Luồng xử lý từ đầu đến cuối** (theo Hình 1)

- Input 224×224 → Stem Block → Stage 1, 2 (giống baseline A)
- Tách nhánh tại stage 2:
  - Nhánh không gian (stage 3): 14×14×384
  - Nhánh ngữ cảnh (stage 4): 7×7×768
- Cross-attention hỏi-đáp
- Gated fusion
- Classifier

**3. Chi tiết từng thành phần:**

**A. Nhánh không gian - Stage 3 (theo Hình 2)**

- Input: 14×14×384 từ 3 khối ConvNeXt ở stage 3
- Lý do giữ 14×14: Đủ nhỏ để xử lý nhanh (196 vị trí), đủ lớn để định vị tổn thương 1-2mm
- Projection 1×1 convolution:
  - Kernel 1×1, không thay đổi spatial
  - Input channels 384 → Output channels 128
  - Có BatchNorm sau conv
  - **WHY 1×1:** Channel mixing (giảm chiều) giống Pointwise Convolution trong câu 1
  - **WHY 128:** Cùng chiều với query để attention hoạt động
- Flatten: 14×14×128 → 196 tokens, mỗi token 128-D
- Vai trò: Keys và Values cho attention - mỗi token đại diện 1 vùng 16×16 pixel trên ảnh gốc

**B. Nhánh ngữ cảnh - Stage 4 (theo Hình 3)**

- Input: 7×7×768 từ 3 khối ConvNeXt ở stage 4
- Global Average Pooling: 7×7×768 → 1×1×768
  - Tính trung bình toàn cục theo spatial (giống Hình 3 trong câu 1)
  - **WHY GAP:** Nén thông tin không gian thành semantic vector (bệnh học toàn cục)
- LayerNorm: Chuẩn hóa vector 768-D
- Linear projection: 768→128
  - **WHY 128:** Cùng chiều với Keys/Values để attention hoạt động
- Output: 1 vector 128-D (query)
- Vai trò: Query cho attention - đại diện ngữ cảnh toàn bộ ảnh, đi "hỏi" 196 vị trí spatial

**C. Cross-Attention Module (theo Hình 4)**

- Multi-Head Attention với 4 heads:
  - Query: 1×128 từ stage 4
  - Keys: 196×128 từ stage 3
  - Values: 196×128 từ stage 3
  - Head dimension: 128/4 = 32 (chia đều cho 4 heads)
- Cơ chế hoạt động:
  1. Chia Q, K, V thành 4 heads (mỗi head 32-D)
  2. Tính attention scores cho mỗi head: scores = QK^T / sqrt(32)
     - **WHY chia sqrt(32):** Scaling để gradient ổn định (giống Transformer gốc)
  3. Softmax(scores) → attention weights [1, 196] cho mỗi head
     - Tổng 196 weights = 1 (normalized distribution)
  4. Weighted sum: attended = Σ(weights × Values) cho mỗi head
  5. Concat 4 heads → 128-D
  6. Output projection: Linear 128→128
- Attention map trung bình 4 heads: [B, 196] để visualization
  - **WHY 4 heads:** Balance capacity (học nhiều pattern) vs efficiency (không quá nặng)
  - **WHY cross không self:** Query toàn cục "hỏi" spatial, không phải spatial hỏi nhau

**D. Attention Map Visualization (theo Hình 5)**

- Attention weights [B, 196] reshape → [B, 14, 14]
- Overlay heatmap lên ảnh tai gốc (đỏ = chú ý cao, xanh = thấp)
- Ví dụ: Myringosclerosis (vôi hóa) thường có attention cao ở 1-2 ô tại vùng tổn thương
- **Lưu ý quan trọng:** Đây chỉ là công cụ trực quan hóa, KHÔNG phải bằng chứng định vị chính xác vì:
  - Dataset không có ground truth bbox/mask của tổn thương
  - Attention map chỉ cho biết "mô hình chú ý vào đâu", không phải "tổn thương nằm ở đâu"
  - Không được claim "model định vị chính xác tổn thương"

**E. Gated Residual Fusion (theo Hình 6)**

- Gate: 1 scalar parameter g, khởi tạo = 0
- Activation: sigmoid(g) → giá trị trong khoảng [0, 1]
  - g = 0 → sigmoid(0) ≈ 0.5 (ban đầu cân bằng)
  - g < 0 → sigmoid < 0.5 (ưu tiên Query - context)
  - g > 0 → sigmoid > 0.5 (ưu tiên Attended - spatial)
- Fusion formula: fused = Query + sigmoid(g) × Attended
  - Residual connection: Query luôn được giữ
  - Gated term: sigmoid(g) × Attended tự động điều chỉnh
- **WHY gate init 0:** Training ổn định ban đầu, model tự học tỷ lệ phù hợp
- **WHY gated residual:** Cho phép model cân bằng linh hoạt giữa:
  - Context toàn cục (Query từ stage 4)
  - Spatial attention (Attended từ stage 3)

**F. Classification Head**

- Input: fused vector 128-D
- LayerNorm(128): Chuẩn hóa embedding
  - **WHY trước classifier:** Ổn định distribution trước layer cuối
- Dropout(0.2): Regularization chống overfitting
- Linear(128→5): 5 lớp bệnh
- Softmax (implicit trong CrossEntropyLoss)

**4. Thông số kiến trúc:**

- Total parameters: 28.035M
- Baseline A: 27.823M
- Tăng: +0.212M (+0.7%)
- **KHÔNG** ghi latency/F1 (để câu 6)

**5. So sánh với baseline A (theo Hình 7):**

- **Model A:** Stage 3→GAP (mất spatial), Stage 4→GAP → concat/classifier
- **Model D:** Stage 3 giữ 14×14 (196 tokens), Stage 4→GAP (1 query) → Cross-attention → Gated fusion
- Điểm mấu chốt: Giữ spatial 14×14 cho phép Query "hỏi" trực tiếp 196 vị trí → tìm chính xác vùng tổn thương nhỏ

**6. So sánh với Related Work:**

- CTRL-F: 2 branch transformer, CLS token, nhiều lớp attention hai chiều
  - Em rút gọn: 1 backbone CNN, GAP query, 1 lớp attention một chiều
- H-ConvNeXt-Swin: 2 backbones (ConvNeXt+Swin) pretrained, MHCA 14×14, fusion nhiều stage
  - Em rút gọn: 1 backbone from scratch, chỉ fusion stage 3+4

#### Yêu cầu viết:

- Style tự nhiên như câu 1 và 2: "em dùng", "lý do là", "điểm mấu chốt"
- Component-by-component với WHY cho mỗi design choice
- **KHÔNG** ghi dataset numbers (486 cụm, split)
- **KHÔNG** ghi performance (accuracy, F1, latency) → để câu 6
- 7 hình minh họa (vẽ sau khi viết text)
- Disclaimer rõ ràng cho attention map visualization

### Câu 4: Các độ đo

- ✅ **KHÔNG THAY ĐỔI** (công thức đã có)
- Giữ nguyên Precision, Recall, F1-score, Accuracy

### Câu 5: Bộ dataset

#### Data cần verify từ MAD=1:

- **Nguồn:** `logs/backup/01_MAD_1.ipynb` output hoặc `logs/backup/mad_1/*/test_evaluation.json`
- Cần check:
  - 486 cụm (theo slide)
  - Split numbers (train/val/test images)
  - Augmentation để balance train

#### Nội dung:

1. **Dataset gốc:**

   - Kaggle Otoscopic Image Dataset
   - 5 lớp bệnh × 600 ảnh = 3,000 ảnh raw
   - Sau MD5 dedup: 2,922 ảnh
2. **Preprocessing:**

   - Near-duplicate detection: MAD < 1.0 trên thumbnail 64×64 grayscale
   - Dihedral group: mỗi ảnh có 6 biến thể (rotate 90/180/270 + flip)
   - Clustering: Union-Find algorithm
   - Kết quả: **486 cụm ảnh**
   - **WHY MAD < 1.0:** Strict threshold để tránh gom nhầm ảnh khác cảnh
3. **Split protocol:**

   - Group-aware split: toàn bộ cụm vào 1 split (chống data leakage)
   - Stratified by class
   - Seed 42
   - Tỷ lệ: 70% train / 15% val / 15% test
   - Số ảnh: [CẦN VERIFY từ mad_1 logs]
   - Train balancing: oversample thiểu số → 420 ảnh/class
4. **Augmentation:**

   - RandomCrop 224
   - HorizontalFlip (KHÔNG VerticalFlip - giải phẫu có hướng)
   - Rotation ±15°
   - ColorJitter
   - Label smoothing 0.1
5. **External validation:**

   - Figshare Chile dataset
   - 160 ảnh, 4 lớp
   - Test model generalization

#### Việc cần làm:

1. ✅ Đọc output 01_MAD_1.ipynb hoặc count files trong data/processed_kaggle
2. ✅ Verify: 486 cụm MAD=1
3. ✅ Verify: split train/val/test image counts
4. Viết câu 5 với numbers chính xác

### Câu 6: Kết quả

#### Data source:

- **Tất cả models:** `logs/backup/mad_1/*/test_evaluation.json`

#### Performance đã verify (MAD=1):

- Model A: macro-F1 **0.9059**, accuracy 0.9044
- Model B: macro-F1 **0.9079**, accuracy 0.9120
- Model C: macro-F1 **0.9122**, accuracy 0.9167
- Model D: macro-F1 **0.9430**, accuracy 0.9444
- Model E (code G): macro-F1 **0.9669**, accuracy 0.9667
- Model F (code F): macro-F1 **0.9228**, accuracy 0.9259

#### Chọn 5 models theo slide (A,B,C,D,E = code A,B,C,D,G):

- A: 0.9059 (baseline)
- B: 0.9079 (concat)
- C: 0.9122 (weighted)
- D: 0.9430 (SGA-fusion) ← **main contribution**
- E: 0.9669 (uncertainty) ← **best performance** (code G)

#### Nội dung câu 6:

1. **Phân chia giai đoạn:**

   - Giai đoạn 1: Baseline (A)
   - Giai đoạn 2: Fusion đơn giản (B, C) - **THẤT BẠI so với A khi dùng MAD=6, nhưng MAD=1 tốt hơn**
   - Giai đoạn 3: Spatial-aware fusion (D) - **THÀNH CÔNG**
   - Giai đoạn 4: Uncertainty fusion (E) - **TỐT NHẤT**
2. **Kết quả chi tiết từng model:**

   - Accuracy, macro-F1
   - Per-class F1 (đặc biệt Myringosclerosis)
   - Latency (nếu có trong logs)
   - External validation (Figshare MAD=1)
3. **So sánh:**

   - D vs A: +X% F1
   - E vs D: +Y% F1
   - Myringosclerosis improvement
4. **Bảng tổng hợp** như đã có trong OutlinePaper_final.docx

### Câu 7: Đánh giá

- ✅ **KHÔNG THAY ĐỔI GẦN NHƯ**
- Chỉ cần check lại numbers nếu có quote từ câu 6

---

## 3. DATA SOURCES VERIFIED

### MAD=1 Results Location:

```
logs/backup/mad_1/
├── a_42_local_jupyter_a/test_evaluation.json
├── b_42_local_jupyter_b/test_evaluation.json
├── c_42_local_jupyter_c/test_evaluation.json
├── d_42_local_jupyter_d/test_evaluation.json
├── e_42_local_jupyter_e/test_evaluation.json
├── f_42_local_jupyter_f/test_evaluation.json
└── g_42_local_jupyter_g/test_evaluation.json
```

### Dataset Info:

- Notebooks: `logs/backup/01_MAD_1.ipynb`
- Slide reference: 486 cụm (MAD < 1.0)

### Related Work:

- `docs/Project/Main/Synthesis_Matrix.md` (sections 1-3)

---

## 4. WRITING GUIDELINES

### Style (theo câu 1):

- Tự nhiên tiếng Việt: "em dùng", "lý do là", "điểm đáng chú ý"
- Giải thích WHY không chỉ WHAT
- Thuật ngữ Việt: "nhánh không gian", "gộp có hướng dẫn", "cổng bất định"
- Tên metric giữ nguyên: Precision, Recall, F1-score
- Tên model: A, B, C, D, E (không nhắc F hoặc tên code cũ)

### Safety (theo Synthesis_Matrix):

- **KHÔNG dùng:** "first", "novel", "new architecture"
- **DÙNG:** "rút gọn có kiểm soát", "thích nghi từ", "áp dụng vào domain"
- Model B/C: "baseline ablation", KHÔNG phải "đóng góp"
- Model D: "SGA-Fusion rút gọn từ CTRL-F 2024"
- Model E: "uncertainty gate thích nghi từ UAGF 2026"
- Attention map: "visualization", KHÔNG "localization evidence"

### Technical:

- Component breakdown với WHY explanations
- Reference related work khi nói về methods
- Số liệu: chính xác từ verified sources
- Không so sánh performance cross-dataset

---

## 5. EXECUTION STEPS

### Step 1: Verify Data (High Priority)

- [ ] Extract 486 cụm confirmation từ 01_MAD_1.ipynb hoặc slide
- [ ] Count split images từ mad_1 results hoặc data directory
- [ ] Confirm train balancing: 420 ảnh/class
- [ ] Extract all model performance từ mad_1/*/test_evaluation.json
- [ ] Verify Figshare MAD=1 results cho models D và E

### Step 2: Write Câu 2 (Related Work + Contributions)

- [ ] Read full Synthesis_Matrix.md sections
- [ ] Structure: Overview → Related Work (3 groups) → Gap → Contributions
- [ ] Write naturally in Vietnamese
- [ ] NO numbers (dataset/performance)
- [ ] Safety language: "rút gọn", "thích nghi", not "first"

### Step 3: Write Câu 3 (Model D Architecture)

- [ ] Component A: Stage 3 spatial branch (1×1 conv, WHY)
- [ ] Component B: Stage 4 context branch (GAP+Linear, WHY)
- [ ] Component C: Cross-attention (4 heads, scoring, WHY)
- [ ] Component D: Gated fusion (init 0, WHY)
- [ ] Component E: Classifier head
- [ ] Parameters: 28.035M
- [ ] Disclaimer: attention map = visualization, not localization
- [ ] NO dataset/performance numbers

### Step 4: Update Câu 5 (Dataset)

- [ ] Write with verified MAD=1 numbers: 486 cụm
- [ ] Verified split: train/val/test counts
- [ ] Explain MAD < 1.0 protocol
- [ ] Group-aware split rationale
- [ ] Augmentation details

### Step 5: Update Câu 6 (Results)

- [ ] Extract all 5 models (A,B,C,D,E = code A,B,C,D,G) from mad_1
- [ ] Giai đoạn 1-4 breakdown
- [ ] Chi tiết performance với bảng
- [ ] Myringosclerosis improvement highlight
- [ ] Figshare MAD=1 validation
- [ ] Latency comparison nếu có

### Step 6: Review Câu 7

- [ ] Check consistency với câu 6 numbers
- [ ] Minor adjustments nếu cần

### Step 7: Generate Final Docx

- [ ] Run script tổng hợp (modify fill_cau2_cau3_detailed.py nếu cần)
- [ ] Input: OutlinePaper_final.docx câu 1
- [ ] Output: OutlinePaper_MAD1_final.docx
- [ ] Verify formatting, tables, consistency

### Step 8: Quality Check

- [ ] 5 models only (A,B,C,D,E)
- [ ] MAD=1, 486 cụm throughout
- [ ] No "first"/"novel"/"new architecture"
- [ ] Safety language từ Synthesis_Matrix
- [ ] Natural Vietnamese style
- [ ] All numbers verified from mad_1 sources

---

## 6. QUESTIONS TO RESOLVE

1. ✅ **Resolved:** MAD threshold → Chọn MAD=1 theo slide
2. ✅ **Resolved:** Which models → 5 models A,B,C,D,E (code A,B,C,D,G)
3. **Pending:** Exact split numbers từ MAD=1 → Need to verify
4. **Pending:** Latency numbers cho models từ mad_1 logs → Extract nếu có

---

## 7. RISKS & MITIGATIONS

### Risk 1: MAD=1 split numbers khác với claim

- **Mitigation:** Verify trước khi viết câu 5
- **Fallback:** Nếu không tìm thấy processed data, re-run 01_MAD_1.ipynb

### Risk 2: Related work diễn đạt không safety

- **Mitigation:** Follow Synthesis_Matrix section 5 verbatim
- **Review:** Check mỗi câu có "first"/"novel" hay không

### Risk 3: Performance numbers inconsistent giữa câu 6 và 7

- **Mitigation:** Cross-reference sau khi viết câu 6
- **Tool:** Script để extract từ json và compare

---

## 8. TIMELINE ESTIMATE

- Step 1 (Verify): 30 phút
- Step 2 (Câu 2): 1-2 giờ (nhiều related work)
- Step 3 (Câu 3): 1-2 giờ (chi tiết components)
- Step 4 (Câu 5): 30 phút
- Step 5 (Câu 6): 1 giờ
- Step 6 (Câu 7): 15 phút
- Step 7 (Generate): 30 phút
- Step 8 (QC): 30 phút

**Total:** 5-7 giờ

---

## STATUS LOG

- 2026-12-22 00:30: Plan created
- Next: Execute Step 1 (verify data)
