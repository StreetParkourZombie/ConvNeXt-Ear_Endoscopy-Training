# Tài Liệu Trả Lời Câu Hỏi Giảng Viên

**Đề tài:** Cải tiến ConvNeXt Tiny bằng hợp nhất đặc trưng đa tỉ lệ cho phân loại ảnh nội soi tai  
**Học viên:** Trần Khôi Nguyên (MIT26004)  
**Ngày tạo:** 2026-12-21

---

## 📄 Tài liệu chính

### [research_answers.md](research_answers.md)
Tài liệu trả lời đầy đủ 7 câu hỏi của giảng viên:
1. Phương pháp gốc có pipeline thế nào?
2. Các đóng góp của phương pháp đề xuất
3. Chi tiết phương pháp đề xuất
4. Các độ đo áp dụng và công thức tính
5. Bộ dataset thực nghiệm
6. Kết quả có phân tách từng giai đoạn hay không?
7. Đánh giá sơ bộ kết quả hiện tại

**Nội dung bao gồm:**
- Pipeline ConvNeXt-Tiny baseline với sơ đồ block
- So sánh 7 models (A-G) với metrics chi tiết
- Công thức toán học đầy đủ (Accuracy, F1, MAD, ECE)
- Dataset Kaggle 412 ảnh sạch, preprocessing pipeline
- Kết quả phân tách 5 giai đoạn evolution
- Đánh giá Model D (best: 0.943 F1) và hạn chế

---

## 📊 Sơ đồ kiến trúc (Diagram-Design)

### 1. [diagram_architecture_comparison.html](diagram_architecture_comparison.html)
**So sánh 3 kiến trúc chính:**
- **Model A — Baseline:** GAP stage 4 → classifier (0.906 F1)
- **Model D — SGA-Fusion ★:** Spatial cross-attention 14×14, gated residual (0.943 F1, +3.78%)
- **Model G — Uncertainty:** Dual-branch ConvNeXt+ResNet, JS divergence gate (0.895 F1, epoch 9)

**Highlights:**
- Side-by-side comparison với flow diagram chi tiết
- Stage 3 spatial K/V vs Stage 4 semantic Query
- Metrics cards: params, latency, test performance
- Visual nhấn mạnh khối cải tiến (coral border)

**Xem trực tiếp:** Mở file HTML trong browser

---

### 2. [diagram_model_evolution.html](diagram_model_evolution.html)
**Timeline 7 models từ baseline đến uncertainty fusion:**

| Model | Test F1 | Insight |
|---|---:|---|
| A - Baseline | 0.906 | Mốc so sánh |
| B - Concat | 0.869 | GAP sớm → THẤT BẠI -3.7% |
| C - Weighted | 0.868 | Softmax weights → THẤT BẠI -3.8% |
| **D - SGA ★** | **0.943** | **Cross-attention → SUCCESS +3.7%** |
| E - V2 Base | 0.912 | ConvNeXt-V2 + GRN +0.6% |
| F - V2 MSF | 0.923 | V2 + skip + attn +1.7% |
| G - Uncertainty | 0.895 | Dual-branch, chưa hội tụ |

**Highlights:**
- Timeline visual với phase annotations
- Key insight callout: "Preserve 14×14 spatial map"
- Myringosclerosis F1 comparison bar (small lesion detection)
- Color-coded: success (green), fail (yellow), best (coral)

---

### 3. [diagram_pipeline_preprocessing.html](diagram_pipeline_preprocessing.html)
**4-stage data preprocessing pipeline:**

```
Raw 3,000 files
    ↓ STEP 1: MD5 Dedup
2,922 images
    ↓ STEP 2: Near-Dup Cluster ★ CRITICAL
412 groups (compare 6 dihedral transforms!)
    ↓ STEP 3: Label Assignment
412 labeled groups (0 conflicts)
    ↓ STEP 4: Stratified Group Split
Train 2,100 / Val 468 / Test 432
```

**Highlights:**
- Dihedral transforms illustration (identity, rot90, rot180, rot270, hflip, vflip)
- Warning box: Old pipeline leak 99.1% (484 original × 6 = 2,884, missed 5/6 copies)
- Validation check: 0 pairs MAD < 6.0 cross-split ✓
- Group-aware split prevents same-patient leakage

---

## 🔗 Tham chiếu trong research_answers.md

Tài liệu chính đã được cập nhật với các tham chiếu đến 3 sơ đồ HTML:

**Mục 1.1 — Phương pháp Baseline:**
> Xem sơ đồ chi tiết: [diagram_architecture_comparison.html](diagram_architecture_comparison.html) — Model A

**Mục 2.1 — Đóng góp Model D:**
> Xem so sánh kiến trúc: [diagram_architecture_comparison.html](diagram_architecture_comparison.html) — Model D vs A

**Mục 3.1 — Kiến trúc Model D:**
> Xem flow diagram: [diagram_architecture_comparison.html](diagram_architecture_comparison.html)

**Mục 5.3 — Pipeline preprocessing:**
> Xem sơ đồ 4 bước: [diagram_pipeline_preprocessing.html](diagram_pipeline_preprocessing.html)

**Mục 6.1 — Evolution qua các models:**
> Xem timeline: [diagram_model_evolution.html](diagram_model_evolution.html)

---

## 📂 Cấu trúc thư mục

```
docs/Research/Instructors/
├── README.md                              ← Tài liệu này
├── research_answers.md                    ← Trả lời 7 câu hỏi chính
├── diagram_architecture_comparison.html   ← So sánh 3 models (A/D/G)
├── diagram_model_evolution.html           ← Timeline 7 models
└── diagram_pipeline_preprocessing.html    ← Data pipeline 4 stages
```

---

## 🎯 Checklist trả lời câu hỏi

- [x] **Câu 1:** Pipeline gốc (Baseline) — research_answers.md § 1 + diagram_architecture_comparison.html
- [x] **Câu 2:** Đóng góp đề xuất (Model D SGA-Fusion) — research_answers.md § 2 + diagram_model_evolution.html
- [x] **Câu 3:** Chi tiết Model D — research_answers.md § 3 + code snippet + diagram_architecture_comparison.html
- [x] **Câu 4:** Các độ đo (Accuracy, F1, MAD, ECE) — research_answers.md § 4 với công thức LaTeX
- [x] **Câu 5:** Dataset (Kaggle 412 ảnh, preprocessing) — research_answers.md § 5 + diagram_pipeline_preprocessing.html
- [x] **Câu 6:** Kết quả phân tách giai đoạn — research_answers.md § 6 + diagram_model_evolution.html
- [x] **Câu 7:** Đánh giá Model D (0.943 F1) — research_answers.md § 7 + hạn chế + khuyến nghị

---

## 📖 Hướng dẫn sử dụng

### Cho giảng viên hướng dẫn:
1. Đọc **research_answers.md** để hiểu toàn bộ câu trả lời
2. Mở 3 file HTML trong browser để xem sơ đồ tương tác
3. Các sơ đồ export PNG/SVG: Click phải → "Save as..."

### Cho trình bày/báo cáo:
1. **Slide overview:** Dùng diagram_model_evolution.html (timeline)
2. **Chi tiết kỹ thuật:** Dùng diagram_architecture_comparison.html
3. **Data quality:** Dùng diagram_pipeline_preprocessing.html

### Tham chiếu code:
- Baseline: `src/models/baseline.py`
- Model D: `src/models/attention_fusion.py`
- Model G: `src/models/model_g.py`
- Preprocessing: `scripts/prepare_data_kaggle.py`

---

## 🔍 Các câu hỏi thường gặp

**Q: Tại sao Model B/C thất bại?**  
A: GAP sớm ở Stage 2/3 làm mất hoàn toàn tọa độ không gian → tổn thương nhỏ (Myringosclerosis 1-2mm) không được định vị → F1 giảm từ 0.909 xuống 0.790-0.800. Xem diagram_model_evolution.html Phase 1.

**Q: Model D cải tiến như thế nào?**  
A: Giữ nguyên Stage 3 shape 14×14 = 196 spatial tokens → Stage 4 GAP làm Query → cross-attention truy vấn trực tiếp lên bản đồ không gian → Myringosclerosis F1 nhảy lên 0.897 (+11.2%). Xem diagram_architecture_comparison.html Model D.

**Q: Dihedral transform là gì?**  
A: 6 phép biến đổi: identity, rot90, rot180, rot270, horizontal flip, vertical flip. Dataset Kaggle có 484 ảnh gốc × 6 = 2,884 file. Pipeline cũ chỉ so pixel thô → bỏ sót 5/6 bản sao → leak 99.1% test set. Xem diagram_pipeline_preprocessing.html warning box.

**Q: Làm sao chắc chắn không leak?**  
A: Independent verification: So từng ảnh val/test với **CẢ 6 transforms của toàn bộ train**, lấy MAD nhỏ nhất. Kết quả: 0 cặp MAD < 6.0 cross-split. Xem diagram_pipeline_preprocessing.html validation check.

**Q: Model G tại sao thấp hơn?**  
A: Chỉ train 9 epoch (server crash), chưa đủ 30 epoch. Dual-branch 39.5M params cần nhiều data/epoch hơn. Có potential nếu train đủ. Xem research_answers.md § 6.1 Giai đoạn 5.

---

## 📧 Liên hệ

**Học viên:** Trần Khôi Nguyên (MIT26004)  
**Giảng viên hướng dẫn:** [Tên giảng viên]  
**Môn học:** IT252DLNA — Học sâu và ứng dụng (Thạc sĩ CNTT HUFLIT)

---

**Lưu ý:** Tất cả sơ đồ được tạo bằng diagram-design skill (editorial architecture diagrams). Code và artifacts nằm trong `src/models/` và `logs/backup/`. Dataset gốc không được commit vào Git.

