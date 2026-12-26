# Plan Chi Tiết Câu 5: Bộ Dataset Thực Nghiệm

**Ngày:** 2026-12-22
**Trạng thái:** Ready to Execute
**MAD Threshold:** < 1.0 (486 clusters)

---

## I. YÊU CẦU TỪ QUESTIONS.MD

**Câu 5:** "Bộ dataset thực nghiệm (liệt kê chi tiết về mô tả, tỉ lệ train-test và cơ chế xử lý tiền xử lý dữ liệu riêng nếu có)."

## II. CẤU TRÚC NỘI DUNG

### 1. Dataset gốc
- Nguồn: Kaggle Otoscopic Image Dataset
- 5 lớp bệnh × 600 ảnh = 3,000 ảnh raw
- Sau MD5 deduplication: 2,922 ảnh unique

### 2. Near-Duplicate Detection & Clustering
- **Phương pháp:** Mean Absolute Difference (MAD) trên thumbnail 64×64 grayscale
- **Threshold:** MAD < 1.0 (strict)
- **Lý do chọn MAD=1:** Slide đã present với giảng viên, 486 cụm
- **Dihedral Group:** Mỗi ảnh có 6 biến thể (rotate 90°/180°/270° + flip horizontal)
- **Clustering:** Union-Find algorithm gom các ảnh tương đồng về cùng cụm
- **Kết quả:** **486 cụm ảnh**

**WHY MAD < 1.0:**
- Strict threshold tránh gom nhầm ảnh khác cảnh
- MAD < 6.0 cho F1 tốt hơn nhưng slide đã present MAD=1

### 3. Group-Aware Split Protocol
- **Nguyên tắc:** Toàn bộ cụm vào 1 split duy nhất (train/val/test)
- **Lý do:** Chống data leakage từ dihedral variants
- **Stratified:** Cân bằng 5 lớp trong mỗi split
- **Seed:** 42 (reproducibility)
- **Tỷ lệ:** 70% train / 15% val / 15% test

**CẦN VERIFY từ logs:**
- Train: ? ảnh (? cụm)
- Val: ? ảnh (? cụm)
- Test: ? ảnh (? cụm)

### 4. Train Data Balancing
- **Vấn đề:** Số ảnh mỗi lớp không cân bằng sau split
- **Giải pháp:** Oversample lớp thiểu số
- **Kết quả:** 420 ảnh/class trong training set
- **Tổng train:** 420 × 5 = 2,100 ảnh

### 5. Data Augmentation (Training only)
- **Spatial:**
  - RandomCrop 224×224
  - HorizontalFlip (p=0.5)
  - Rotation ±15°
  - **KHÔNG VerticalFlip** (giải phẫu tai có hướng)
- **Color:**
  - ColorJitter (brightness, contrast, saturation)
- **Regularization:**
  - Label smoothing 0.1

**WHY không VFlip:** Giải phẫu màng nhĩ có hướng trên-dưới rõ ràng

### 6. External Validation
- **Dataset:** Figshare Chile Otoscopic Images
- **Số lượng:** 160 ảnh
- **Lớp:** 4 lớp (subset của 5 lớp Kaggle)
- **Mục đích:** Kiểm tra khả năng tổng quát hóa
- **Protocol:** Cùng preprocessing (MAD clustering + các ngưỡng 1-6)

## III. DATA SOURCES CẦN VERIFY

### Source 1: Notebook
- File: `logs/backup/01_MAD_1.ipynb`
- Tìm: Output cells với split counts
- Lưu ý: Notebook có thể không có output saved

### Source 2: Test Evaluation Files
- Directory: `logs/backup/mad_1/*/test_evaluation.json`
- Models có: a_42, b_42, c_42, d_42, g_42
- Test set count: Đếm confusion matrix total

### Source 3: Code
- File: `src/data/split_dataset.py` hoặc tương tự
- Tìm: Split logic và counts

### Source 4: Slide đã present
- 486 cụm MAD < 1.0 (đã confirm)

## IV. NGÔN NGỮ VIẾT

**Style tự nhiên như câu 1-3:**
- "Em sử dụng...", "Lý do em chọn...", "Vấn đề là..."
- Giải thích WHY cho mỗi quyết định
- Tránh academic: không "protocol", "methodology", "implementation"
- Dùng: "cách làm", "quy trình", "em áp dụng"

**Ví dụ diễn đạt:**
- ❌ "We employed a strict MAD threshold to mitigate cluster contamination"
- ✅ "Em chọn ngưỡng MAD < 1.0 nghiêm ngặt để tránh gom nhầm các ảnh khác cảnh vào cùng cụm"

## V. KHÔNG GHI TRONG CÂU 5

- ❌ Performance numbers (accuracy, F1) → Câu 6
- ❌ Model architecture details → Câu 3
- ❌ Metrics formulas → Câu 4
- ✅ CHỈ dataset description, split, preprocessing

## VI. CHECKLIST TRƯỚC KHI VIẾT

- [ ] Verify 486 clusters từ slide
- [ ] Verify train/val/test split counts
- [ ] Verify train balancing = 420/class
- [ ] Check Figshare external validation details
- [ ] Confirm augmentation list from code
- [ ] Review style từ câu 1-3 đã được approve

## VII. OUTPUT

**File:** `docs/Research/Instructors/Cau5_draft.docx`
**Format:** Tiếng Việt tự nhiên, style giống câu 1-3
**Sections:**
1. Dataset gốc (Kaggle)
2. Near-duplicate detection (MAD < 1.0, 486 cụm)
3. Group-aware split (70/15/15)
4. Train balancing (420/class)
5. Augmentation
6. External validation (Figshare)

---

## VIII. NEXT STEPS

1. ✅ Read `01_MAD_1.ipynb` output hoặc count từ test_evaluation.json
2. ✅ Verify numbers match slide (486 clusters)
3. ✅ Write Cau5_draft.docx với numbers chính xác
4. Review với user
5. Insert vào OutlinePaper.docx

