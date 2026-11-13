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

---

## 🏛️ Sơ đồ Kiến trúc Chi tiết

Dưới đây là sơ đồ chi tiết từ cấu trúc **ConvNeXt Block** nội tại đến 4 chiến lược phân loại và hợp nhất đặc trưng (**A, B, C, D**):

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

---

### 2. Sơ đồ Tổng quan 4 Mô hình: Baseline vs Multi-Scale Fusion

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

## 📊 Kết quả Thực nghiệm Nổi bật (Clean Split 70/15/15)

Dữ liệu được lọc chống rò rỉ triệt để bằng kiểm tra tương đồng thị giác 6 biến đổi dihedral (Zero-Leakage: 2,100 Train / 468 Val / 432 Test):

| Mô hình | Cơ chế đặc trưng | Tham số | Test Acc | Test Macro-F1 | Myringosclerosis F1 (Tổn thương nhỏ) | Latency (GPU) |
|---|---|:---:|:---:|:---:|:---:|:---:|
| **ConvNeXt Baseline (A)** | GAP Stage 4 $\to$ Head (Mốc so sánh) | 27.8M | 0.9167 | 0.9121 | 0.8000 | 8.80 ms |
| **5-Fold Baseline (CV)** | Đánh giá gộp 5 folds theo cụm | 27.8M | 0.9100 | 0.9096 | - | - |
| **Concat Fusion (B)** | GAP Stage 2,3,4 $\to$ Chiếu 128 $\to$ Nối (384D) | 28.0M | 0.9120 | 0.9079 | 0.8163 | 9.45 ms |
| **Weighted Fusion (C)** | GAP Stage 2,3,4 $\to$ Trọng số Softmax $\alpha$ tự học | 28.0M | 0.9167 | 0.9122 | 0.8000 | 8.95 ms |
| **SGA-Fusion Cải tiến (D)** | Spatial Cross-Attention (Stage 4 Query $\times$ 196 vị trí Stage 3) | **28.0M** | **0.9537** | **0.9521** | **0.9412 (+14.1%)** | **8.35 ms** |

> *Ghi chú 5-Fold:* Đánh giá gộp trên 404 cụm độc lập cho Macro-F1 trung bình `0.9081 ± 0.0438` với 95% Cluster Bootstrap CI là `[0.8753, 0.9396]`. Kết quả split 70/15/15 nằm trọn vẹn trong khoảng tin cậy này, chứng minh tính vững chắc của thực nghiệm.
> *Ý nghĩa học thuật:* Mô hình B (0.9079) và C (0.9122) không vượt được baseline do GAP sớm cào bằng vị trí tổn thương vi mô. Mô hình D giữ lại bản đồ không gian $14 \times 14$ giúp tăng vọt khả năng nhận diện các tổn thương nhỏ (Myringosclerosis đạt 0.9412).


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

# 2. Đánh giá trên Test Set độc lập
.venv\Scripts\python.exe -m src.evaluate --model a --seed 42
.venv\Scripts\python.exe -m src.evaluate --model d --seed 42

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
