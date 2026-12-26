# Deep Learning — Đề tài 6: ConvNeXt-Tiny + Multi-Scale Feature Fusion

Phân loại ảnh nội soi tai với **ConvNeXt-Tiny** huấn luyện từ đầu (*train from scratch*), nghiên cứu và cải tiến bằng kỹ thuật hợp nhất đặc trưng đa tỉ lệ (Multi-Scale Feature Fusion). Tùy chọn ImageNet pretrained có thể kích hoạt bằng cờ `--pretrained`.
Thuộc học phần **IT252DLNA — Học sâu và ứng dụng** (Chương trình Thạc sĩ CNTT HUFLIT).

---

## 🎯 Mục tiêu & Câu hỏi nghiên cứu (RQ)

- **Câu hỏi:** Hợp nhất đặc trưng nông (shallow details) và sâu (deep semantics) có giúp mô hình phân biệt tốt hơn các tổn thương nhỏ trên màng nhĩ hay không?
- **Đóng góp kiến trúc:**
  - **Model A (Baseline):** ConvNeXt-Tiny tiêu chuẩn (GAP $\to$ Classifier).
  - **Model B (Concat Fusion):** Nối đặc trưng đa tầng sau khi chiếu (Stage 2, 3, 4).
  - **Model C (Weighted Fusion):** Kết hợp đa tầng bằng trọng số học được (Softmax Attention).
  - **Model D (SGA-Fusion — Cải tiến độc lập):** *Spatial-Guided Cross-Attention Fusion*. Khắc phục hạn chế của việc nén GAP sớm ở tầng nông, sử dụng ngữ nghĩa toàn cục của Stage 4 làm Query để định vị và trích chọn tổn thương cục bộ trên bản đồ không gian của Stage 3.
  - **Model E (ConvNeXt-V2 Baseline):** ConvNeXt-V2-Tiny có GRN, GAP → head 5 lớp. Thử nghiệm backbone V2, from scratch.
  - **Model F (ConvNeXt-V2 MSF):** V2 + stage-2 skip + cross-attention (Q stage 4, K/V stage 3) + `alpha·(f2+f4)`. From scratch.
  - **Model G (Uncertainty Fusion):** ConvNeXt-Tiny + ResNet-18 từ đầu; uncertainty gate 2 nhánh thích nghi từ UAGF, train/run mới mặc định `js_mode='js_as_feature'`, legacy checkpoint dùng `js_as_modulator`. JS là mở rộng riêng của project; UAGF dùng 3 backbone, SE/z-score/Optuna-XGBoost, không dùng JS.

> Đối chiếu prior art cho D và G (bài trùng cơ chế, khoảng trống được lấp, reserve papers): [docs/Project/Main/Synthesis_Matrix.md](docs/Project/Main/Synthesis_Matrix.md). Ma trận này chỉ định vị, không tuyên bố phát minh.

---

## 🏛️ Sơ đồ Kiến trúc Chi tiết

Dưới đây là sơ đồ chi tiết từ cấu trúc **ConvNeXt Block / ConvNeXt-V2 Block** đến 7 chiến lược phân loại và hợp nhất đặc trưng (**A, B, C, D, E, F, G**):

### 1. Kiến trúc Vi mô: ConvNeXt Block & Stem Cell

Mỗi block trong backbone ConvNeXt-Tiny được chuẩn hóa theo phong cách kiến trúc hiện đại (7×7 Depthwise Conv, inverted bottleneck tỉ lệ 4, GELU và LayerNorm):

```mermaid
flowchart TD
    In["Đầu vào Feature Map (H × W × C)"] --> DW["Depthwise Conv 7×7 (padding=3)"]
    DW --> LN["LayerNorm (Channels)"]
    LN --> PW1["Pointwise Conv 1×1 (Tăng kênh 4×C)"]
    PW1 --> ACT["GELU Activation"]
    PW2["Pointwise Conv 1×1 (Giảm kênh về C)"]
    ACT --> PW2
    PW2 --> LS["LayerScale (Khởi tạo gamma = 1e-6)"]
    In --> ADD((+))
    LS --> ADD
    ADD --> Out["Đầu ra Feature Map (H × W × C)"]
```

### 1.1. Kiến trúc Vi mô: ConvNeXt-V2 Block (dùng cho E và F)

ConvNeXt-V2 giữ cấu trúc stem/stage của V1 nhưng thay **LayerScale** bằng **GRN** (Global Response Normalization). GRN tăng cạnh tranh giữa các kênh, giúp backbone học các tín hiệu nhỏ rõ hơn trước khi đưa vào head.

```mermaid
flowchart TD
    In2["Đầu vào Feature Map (H × W × C)"] --> DW2["Depthwise Conv 7×7 (padding=3)"]
    DW2 --> LN2["LayerNorm (Channels)"]
    LN2 --> PW1_2["Pointwise Linear 1: C → 4C"]
    PW1_2 --> ACT2["GELU Activation"]
    ACT2 --> GRN["GRN — Global Response Normalization\nGx = L2 norm mỗi kênh\nNx = Gx / mean(Gx)\ny = gamma·(x·Nx) + beta + x"]
    GRN --> PW2_2["Pointwise Linear 2: 4C → C"]
    PW2_2 --> DP2["DropPath"]
    In2 --> ADD2((+))
    DP2 --> ADD2
    ADD2 --> Out2["Đầu ra Feature Map (H × W × C)"]
```

> **Khác biệt ngắn gọn:** V1 = `... GELU → PW2 → LayerScale → + residual`; V2 = `... GELU → GRN → PW2 → + residual`. Tiny dùng cùng `depths=[3,3,9,3]`, `dims=[96,192,384,768]`.

---

### 2. Sơ đồ Tổng quan A–D: Baseline vs Multi-Scale Fusion (ConvNeXt-T)

```mermaid
flowchart LR
    Img["Ảnh nội soi tai (224×224×3)"] --> Stem["Stem (Conv 4×4, stride 4)\n56×56 × 96"]
  
    subgraph Backbone["ConvNeXt-Tiny Backbone"]
        Stem --> S1["Stage 1 (3 blocks)\n56×56 × 96"]
        S1 --> S2["Stage 2 (3 blocks)\n28×28 × 192"]
        S2 --> S3["Stage 3 (9 blocks)\n14×14 × 384"]
        S3 --> S4["Stage 4 (3 blocks)\n7×7 × 768"]
    end

    %% Model A: Baseline
    subgraph ModelA["Model A: Baseline"]
        S4 --> GAPA["GAP (7×7 → 1×1)\nVector 768D"]
        GAPA --> HeadA["Dropout(0.2) + Linear(768 → 5)"]
    end

    %% Model B: Concat Fusion
    subgraph ModelB["Model B: Concat Multi-Stage Fusion"]
        S2 -.-> GAPB2["GAP + LN + Linear\n128D"]
        S3 -.-> GAPB3["GAP + LN + Linear\n128D"]
        S4 -.-> GAPB4["GAP + LN + Linear\n128D"]
        GAPB2 & GAPB3 & GAPB4 --> Concat["Nối vector (Concat)\n384D"]
        Concat --> HeadB["Dropout(0.2) + Linear(384 → 5)"]
    end

    %% Model C: Weighted Fusion
    subgraph ModelC["Model C: Weighted Attention Fusion"]
        S2 -.-> GAPC2["GAP + LN + Linear\n128D"]
        S3 -.-> GAPC3["GAP + LN + Linear\n128D"]
        S4 -.-> GAPC4["GAP + LN + Linear\n128D"]
        GAPC2 & GAPC3 & GAPC4 --> SoftmaxW["Trọng số học được\nw = Softmax(w2, w3, w4)"]
        SoftmaxW --> SumW["Tổng có trọng số: Σ w_i * h_i\n128D"]
        SumW --> HeadC["Dropout(0.2) + Linear(128 → 5)"]
    end

    %% Model D: SGA-Fusion (Cải tiến)
    subgraph ModelD["Model D: SGA-Fusion (Cải tiến Độc lập)"]
        S4 ==>|"GAP + LN + Linear"| Q["Query Ngữ nghĩa Toàn cục (Deep)\nQ: 1 × 128"]
        S3 ==>|"Conv 1×1 + BN (Giữ 14×14)"| KV["Bản đồ Không gian Nông (Shallow)\nKeys / Values: 196 × 128"]
      
        Q & KV --> CrossAttn["Spatial Cross-Attention\nSoftmax(Q · K^T / √d) · V\n(Tập trung vùng tổn thương màng nhĩ vi mô)"]
        CrossAttn --> AttnOut["Attended Vector (128D)"]
      
        Q --> GateAdd((+))
        AttnOut -->|"Nhân Gate σ(α)"| GateAdd
        GateAdd --> HeadD["LayerNorm + Dropout(0.2) + Linear(128 → 5)"]
    end

    HeadA --> OutA["5 Lớp Bệnh học"]
    HeadB --> OutB["5 Lớp Bệnh học"]
    HeadC --> OutC["5 Lớp Bệnh học"]
    HeadD --> OutD["5 Lớp Bệnh học (F1: 95.21%)"]
```

---

### 3. Sơ đồ chi tiết Model E — ConvNeXt-V2 Baseline

Model E đổi backbone từ ConvNeXt-T sang **ConvNeXt-V2-Tiny**. V2 giữ kiến trúc stem/stage của V1 nhưng thay LayerScale bằng **GRN**, tăng cạnh tranh giữa các kênh. Head vẫn GAP → Dropout → Linear. Toàn bộ hành trình từ ảnh đến nhãn được thể hiện như sau:

```mermaid
flowchart LR
    %% ================== INPUT ==================
    IMG["ẢNH ĐẦU VÀO<br/>224 × 224 × 3"]

    %% ================== STEM ==================
    subgraph STEM_E["STEM / PATCHIFY"]
        direction LR
        SE1["Conv 4×4<br/>stride 4, padding 0"]
        SE2["LayerNorm<br/>channels_first"]
        SE3["Feature map<br/>56 × 56 × 96"]
        SE1 --> SE2 --> SE3
    end

    IMG ==>|"patch 4×4, giảm 4 lần"| STEM_E

    %% ================== STAGE 1 ==================
    subgraph S1_E["STAGE 1 — 3 × ConvNeXt-V2 Block"]
        direction LR
        S1E0["Input<br/>56×56×96"] --> S1E1["DW 7×7 → LN<br/>PW1 96→384 → GELU<br/>GRN → PW2 384→96<br/>+ residual"]
        S1E1 --> S1E2["V2 Block ×2<br/>cùng cấu trúc"]
        S1E2 --> S1E3["Output<br/>56×56×96"]
    end

    %% ================== STAGE 2 ==================
    subgraph S2_E["STAGE 2 — 3 × ConvNeXt-V2 Block"]
        direction LR
        DS2E["Downsample<br/>LN + Conv 2×2 s2"] --> S2E1["DW 7×7 → LN<br/>PW1 192→768 → GELU<br/>GRN → PW2 768→192<br/>+ residual"]
        S2E1 --> S2E2["V2 Block ×2"]
        S2E2 --> S2E3["Output<br/>28×28×192"]
    end

    %% ================== STAGE 3 ==================
    subgraph S3_E["STAGE 3 — 9 × ConvNeXt-V2 Block"]
        direction LR
        DS3E["Downsample<br/>LN + Conv 2×2 s2"] --> S3E1["DW 7×7 → LN<br/>PW1 384→1536 → GELU<br/>GRN → PW2 1536→384<br/>+ residual"]
        S3E1 --> S3E2["V2 Block ×8<br/>giữ bản đồ 14×14"]
        S3E2 --> S3E3["Output<br/>14×14×384"]
    end

    %% ================== STAGE 4 ==================
    subgraph S4_E["STAGE 4 — 3 × ConvNeXt-V2 Block"]
        direction LR
        DS4E["Downsample<br/>LN + Conv 2×2 s2"] --> S4E1["DW 7×7 → LN<br/>PW1 768→3072 → GELU<br/>GRN → PW2 3072→768<br/>+ residual"]
        S4E1 --> S4E2["V2 Block ×2"]
        S4E2 --> S4E3["Output<br/>7×7×768"]
    end

    STEM_E -->|"56×56×96"| S1_E
    S1_E -->|"56×56×96"| S2_E
    S2_E -->|"28×28×192"| S3_E
    S3_E -->|"14×14×384"| S4_E

    %% ================== HEAD ==================
    subgraph HEAD_E["CLASSIFIER HEAD"]
        direction LR
        NORM_E["norm_pre<br/>LayerNorm 768"] --> GAP_E["GAP<br/>7×7 → 1×1<br/>vector 768D"]
        GAP_E --> DROP_E["Dropout p=0.2"]
        DROP_E --> FC_E["Linear<br/>768 → 5"]
    end

    S4_E ==>|"7×7×768"| HEAD_E
    FC_E ==> OUT_E(["5 lớp bệnh lý<br/>AOM · Cerumen · COM<br/>Myringo · Normal"])

    %% ================== NOTES ==================
    GRN_NOTE["GRN thay LayerScale<br/>Gx = L2 norm mỗi kênh<br/>Nx = Gx / mean(Gx)<br/>y = gamma·x·Nx + beta + x"] -.-> S1E1
    SCRATCH_E["FROM SCRATCH<br/>pretrained=False<br/>không tải ImageNet weight"] -.-> SE1
    DIFF_E["Khác A:<br/>chỉ đổi block V1 → V2<br/>KHÔNG fusion / attention mới"] -.-> HEAD_E
```

> Đọc sơ đồ: mỗi stage là chuỗi block V2. `DW = depthwise`, `PW1/PW2 = pointwise滤网 dạng Linear`, `GRN` nằm giữa GELU và PW2. Ở E không có nhánh skip sang head; chỉ có residual bên trong từng block.

---

### 4. Sơ đồ chi tiết Model F — ConvNeXt-V2 Multi-Scale Spatial Fusion

Model F giữ ý tưởng **SGA của D** nhưng dùng backbone V2 và bổ sung đường **multi-scale từ stage 2**. Mục tiêu: giữ chi tiết màng nhĩ (`f2`), giữ ngữ nghĩa sâu (`f4`), dùng attention để chọn vùng cần nhìn.

```mermaid
flowchart LR
    %% ================== INPUT + BACKBONE ==================
    IMG_F["ẢNH ĐẦU VÀO<br/>224 × 224 × 3"] ==> STEM_F["Stem V2<br/>Conv 4×4 s4 → LN<br/>56×56×96"]

    subgraph BACKBONE_F["ConvNeXt-V2-Tiny Backbone — mỗi block có GRN"]
        direction LR
        S1_F["Stage 1<br/>3 V2 blocks<br/>56×56×96"]
        S2_F["Stage 2<br/>3 V2 blocks<br/>28×28×192"]
        S3_F["Stage 3<br/>9 V2 blocks<br/>14×14×384"]
        S4_F["Stage 4<br/>3 V2 blocks<br/>7×7×768"]
        S1_F --> S2_F --> S3_F --> S4_F
    end

    STEM_F ==> S1_F

    %% ================== BRANCH 1: STAGE 2 ==================
    S2_F ==>|"GAP → LN → Linear(192→128)"| P2_F["Proj f2<br/>LayerNorm 192<br/>Linear 192→128"]
    P2_F --> F2_F["f2<br/>vector 128D<br/>chi tiết nông"]

    %% ================== BRANCH 2: STAGE 3 ==================
    S3_F ==>|"Conv 1×1 + BN<br/>giữ 14×14"| PROJ_KV["Proj K,V<br/>Conv2d 384→128<br/>BatchNorm2d"]
    PROJ_KV --> FLAT_KV["Flatten<br/>196 vị trí × 128D"]
    FLAT_KV --> KV_F["K, V<br/>196 × 128<br/>bản đồ không gian nông"]

    %% ================== BRANCH 3: STAGE 4 ==================
    S4_F ==>|"GAP → LN → Linear(768→128)"| PROJ_Q["Proj Q<br/>LayerNorm 768<br/>Linear 768→128"]
    PROJ_Q --> Q_F["Q<br/>1 × 128<br/>query ngữ nghĩa"]
    S4_F ==>|"GAP → LN → Linear(768→128)"| PROJ_F4["Proj f4<br/>LayerNorm 768<br/>Linear 768→128"]
    PROJ_F4 --> F4_F["f4<br/>vector 128D<br/>ngữ nghĩa sâu"]

    %% ================== CROSS ATTENTION ==================
    subgraph ATTN_F["SPATIAL CROSS-ATTENTION"]
        direction TB
        QK["Scores<br/>Q · Kᵀ / √d<br/>shape 1 × 196"]
        SM["Softmax trên 196 vị trí<br/>attention map 1 × 196"]
        AV["Attended<br/>Softmax · V<br/>vector 128D"]
        QK --> SM --> AV
    end

    Q_F --> QK
    KV_F --> QK
    AV --> ATT_OUT["Attended_Shallow<br/>vector 128D"]

    %% ================== GATED RESIDUAL ==================
    Q_F --> GATE_ADD(["+"])
    ATT_OUT -->|"σ(gate)"| GATE_ADD
    GATE_ADD --> U_F["u = Q + σ(gate)·Attended<br/>vector 128D"]

    %% ================== MULTI-SCALE FUSION ==================
    F2_F --> SUM_F(["+"])
    F4_F --> SUM_F
    SUM_F --> M_F["m = LayerNorm(f2 + f4)<br/>vector 128D"]

    U_F --> Z_ADD(["+"])
    M_F -->|"α học được, init = 1"| Z_ADD
    Z_ADD --> Z_NORM["z = LayerNorm(u + α·m)<br/>vector 128D"]

    %% ================== CLASSIFIER ==================
    Z_NORM --> HEAD_F["Head<br/>LayerNorm → Dropout(0.2)<br/>Linear(128 → 5)"]
    HEAD_F ==> OUT_F(["5 lớp bệnh lý<br/>AOM · Cerumen · COM<br/>Myringo · Normal"])

    %% ================== NOTES ==================
    SCRATCH_F["FROM SCRATCH<br/>pretrained=False"] -.-> STEM_F
    GRN_F["GRN trong mọi block V2"] -.-> S3_F
    WHY_F["f2: vết nhỏ / lỗ thủng<br/>f4: ngữ nghĩa toàn cục<br/>K/V stage 3: chọn vùng chú ý"] -.-> M_F
    NO_DECODER["Classification, KHÔNG phải UNet segmentation<br/>không có decoder / up-sampling"] -.-> HEAD_F
```

> F khác D ở 3 điểm: backbone có GRN, có thêm `f2` từ stage 2, và có `α·m` cộng vào `u` trước classifier. Test F: accuracy `0,9222`, macro-F1 `0,9228`; vẫn thấp D macro-F1 `0,9430` nhưng ROC-AUC `0,9889`, PR-AUC `0,9839` rất cao.

---

## 📊 Kết quả Thực nghiệm Nổi bật (Clean Split 70/15/15)

Dữ liệu được lọc chống rò rỉ triệt để bằng kiểm tra tương đồng thị giác 6 biến đổi dihedral (Zero-Leakage: 2,100 Train / 468 Val / 432 Test):

| Mô hình | Cơ chế đặc trưng | Tham số | Test Acc | Test Macro-F1 | Myringosclerosis F1 (Tổn thương nhỏ) | Latency (GPU) |
|---|---|:---:|:---:|:---:|:---:|:---:|
| **ConvNeXt Baseline (A)** | GAP Stage 4 $\to$ Head (Mốc so sánh) | 27.8M | 0.9167 | 0.9121 | 0.8000 | 8.80 ms |
| **5-Fold Baseline (CV)** | Đánh giá gộp 5 folds theo cụm | 27.8M | 0.9100 | 0.9096 | - | - |
| **Concat Fusion (B)** | GAP Stage 2,3,4 $\to$ Chiếu 128 $\to$ Nối (384D) | 28.0M | 0.9120 | 0.9079 | 0.8163 | 9.45 ms |
| **Weighted Fusion (C)** | GAP Stage 2,3,4 $\to$ Trọng số Softmax $\alpha$ tự học | 28.0M | 0.9167 | 0.9122 | 0.8000 | 8.95 ms |
| **SGA-Fusion Cải tiến (D)** | Spatial Cross-Attention (Stage 4 Query $\times$ 196 vị trí Stage 3) | **28.0M** | **0.9537** | **0.9521** | **0.9412 (+14.1%)** | **8.35 ms** |
| **ConvNeXt-V2 Baseline (E)** | V2-Tiny + GRN, GAP Stage 4 → Head | 27.87M | 0.9111 | 0.9120 | 0.9080 | 17.01 ms |
| **ConvNeXt-V2 MSF (F)** | V2 + stage-2 skip + cross-attention + `alpha·(f2+f4)` | 28.21M | 0.9222 | 0.9228 | 0.8902 | chưa đo lại |
| **Uncertainty Fusion (G)** | ConvNeXt-Tiny + ResNet-18, uncertainty gate + JS | 39.53M | 0.9005 | 0.8947 | 0.9969 ROC-AUC | 25.00 ms |

> *Nguồn G:* số liệu trên từ legacy checkpoint `g_42_local_jupyter_g` (`js_as_modulator`, gate 518). New run `js_as_feature` dùng gate 519; chưa có số liệu mới được xác nhận.

> *Ghi chú 5-Fold:* Đánh giá gộp trên 404 cụm độc lập cho Macro-F1 trung bình `0.9081 ± 0.0438` với 95% Cluster Bootstrap CI là `[0.8753, 0.9396]`. Kết quả split 70/15/15 nằm trọn vẹn trong khoảng tin cậy này, chứng minh tính vững chắc của thực nghiệm.
> *Ý nghĩa học thuật:* Mô hình B (0.9079) và C (0.9122) không vượt được baseline do GAP sớm cào bằng vị trí tổn thương vi mô. Mô hình D giữ lại bản đồ không gian $14 \times 14$ giúp tăng vọt khả năng nhận diện các tổn thương nhỏ (Myringosclerosis đạt 0.9412).
> *Nguồn E/F:* `logs/04_evaluate_e.log`, `logs/04_evaluate_f.log`, `runs/{e,f}_42_local_jupyter_{e,f}/test_evaluation.json`. E/F đều from scratch. F có ROC-AUC `0,9889`, PR-AUC `0,9839` nhưng macro-F1 `0,9228` — thấp hơn A/D/E; giữ D làm mô hình chính.


---

## ⚙️ Cài đặt môi trường

```powershell
uv venv .venv --python 3.11
.venv\Scripts\activate
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
uv pip install timm pandas pillow scikit-learn matplotlib tqdm
```

---

## 🚀 Huấn luyện & Đánh giá (CLI)

```powershell
# 1. Huấn luyện từng mô hình (from scratch, batch 8, early stopping patience 10)
.venv\Scripts\python.exe -m src.train --model a --seed 42
.venv\Scripts\python.exe -m src.train --model b --seed 42
.venv\Scripts\python.exe -m src.train --model c --seed 42
.venv\Scripts\python.exe -m src.train --model d --seed 42
.venv\Scripts\python.exe -m src.train --model e --seed 42
.venv\Scripts\python.exe -m src.train --model f --seed 42

# 2. Đánh giá trên Test Set độc lập
.venv\Scripts\python.exe -m src.evaluate --model a --seed 42
.venv\Scripts\python.exe -m src.evaluate --model d --seed 42
.venv\Scripts\python.exe -m src.evaluate --model e --seed 42
.venv\Scripts\python.exe -m src.evaluate --model f --seed 42

# 3. Chạy kiểm chứng 5-Fold Cross-Validation
.venv\Scripts\python.exe scripts\run_kfold.py --epochs 30 --folds 5
```

---

## 📂 Cấu trúc Dự án

```
data/processed_kaggle/images/            # Dataset sạch 5 lớp sau kiểm định chống leak (70/15/15)
datasets/Kaggle/Otoscopic Image Dataset/ # Dataset gốc 5 lớp (Acute Otitis Media, Cerumen, COM, Myringo, Normal)
notebooks/jupiter/                       # Bộ Notebooks chính huấn luyện trên máy cá nhân
  ├── 00_setup_and_audit.ipynb           # Cấu hình môi trường & Hardware Guard (RTX 4050, 8 threads, RAM Guard)
  ├── 01_preprocessing_and_split.ipynb   # Tiền xử lý, lọc trùng lặp dihedral & Stratified Group Split
  ├── 01_b_kfold_split_and_audit.ipynb   # Tạo và kiểm chứng 5-Fold Cross-Validation
  ├── 02_data_augmentation.ipynb         # Offline Data Augmentation (an toàn cấu trúc màng nhĩ)
  ├── 03_train.ipynb                     # Huấn luyện mô hình ConvNeXt (A, B, C)
  ├── 04_evaluate.ipynb                  # Đánh giá checkpoint, xuất ma trận nhầm lẫn & classification report
  ├── 05_compare_runs.ipynb              # Tổng hợp bảng so sánh benchmark giữa các run
  └── test/
      ├── 01_test_spatial_attention_fusion.ipynb # Thử nghiệm & so sánh mô hình cải tiến Model D (SGA-Fusion)
      ├── 02_test_concat_fusion.ipynb            # Huấn luyện và đánh giá Model B (Concat Fusion)
      └── 03_test_weighted_fusion.ipynb          # Huấn luyện và đánh giá Model C (Weighted Fusion)
src/
  ├── common/                            # dataset.py, transforms.py, metrics.py
  ├── models/                            # baseline.py (A), concat_fusion.py (B), weighted_fusion.py (C), attention_fusion.py (D)
  ├── train.py                           # Training pipeline chung
  └── evaluate.py                        # Pipeline đánh giá độc lập
runs/                                    # Lưu trữ checkpoint (best.pt, last.pt), progress.json, metrics.json
docs/Project/Main/                       # Toàn bộ tài liệu kỹ thuật, kiến trúc, metrics, nhật ký lỗi (MetErrors)
```

## Model G — trạng thái triển khai (2026-12-14)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G trong `logs/test/figshare_all_mad_all_models_test.csv`; chưa xác nhận ablation gate/no-JS.

- Notebook: `notebooks/jupiter/03_g_train.ipynb`, `04_g_evaluate.ipynb`; `05_compare_runs.ipynb` gồm A–G.
- Figure: `logs/figures/architecture_g_uncertainty_fusion.png/.svg`.
- Metrics MAD=1: accuracy 0.9005, macro-F1 0.8947, ROC-AUC macro 0.9969.
- Calibration sau sửa `src/calibrate_g.py` trên legacy `g_42_local_jupyter_g`: branch T đọc từ checkpoint = 1.0, không fit gate temperature và không báo gate ECE; classifier ECE before/after `0.012996198601192856 → 0.0186747333738539`, `classifier_temperature=1.7343268840470452`. ECE tăng, không khẳng định calibration cải thiện. `calibration.json` có `js_mode='js_as_modulator'`, `js_mode_source='from_config'`; run `js_as_feature` mới phải có artifact riêng.
- Chưa có ablation và ma trận prior art riêng cho G; artifact Figshare MAD=1..6 nằm ở `logs/test/figshare_all_mad_all_models_test.csv`.
