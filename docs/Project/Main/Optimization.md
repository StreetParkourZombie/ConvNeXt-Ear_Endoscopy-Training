# 🔧 OPTIMIZATION — LOG TỐI ƯU & CẢI TIẾN

> **Trạng thái đã đối chiếu (2026-12-02, bổ sung G 2026-12-07):** run A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432; G dùng train `data/augmented_10k` và val/test MAD=1. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Cập nhật:** 2026-11-12 00:10 GMT+7

Ghi lại những gì đã tối ưu, đo được bao nhiêu, và những gì **không** tối ưu được.

---

## 1. Du lieu

### 1.1 Dataset hien hanh va audit lich su

- Dataset chinh: Kaggle Otoscopic Image Dataset, 5 lop; raw data giu nguyen, chuan hoa qua `scripts/prepare_data_kaggle.py`.
- **Quy mo that: 484 anh goc × 6 bien doi dihedral = 3000 file.** Sau dedupe MD5 (2922) va cluster near-dup qua ca 6 bien doi → **412 nhom = 412 anh sach**.
- Cac so lieu 880 → 510 anh ben duoi thuoc audit Figshare lich su, khong phai kich thuoc dataset Kaggle.

### 1.2 Audit Figshare lich su

- **Van de:** Figshare chia san train-val (720) / test (160) nhung **65 nhom trung MD5 xuyen split**.
- **Giai phap lich su:** MD5 dedupe (880 → 811) → cluster near-duplicate → giu 1 dai dien moi nhom → 510 anh sach.
- **Ket qua lich su:** loai anh trung; khong dung lam ket qua chinh Kaggle. **Chua audit lai bang phep so 6 bien doi.**

### 1.3 Split theo NHOM (group-aware) thay vi random

- **Vấn đề:** random split vẫn có thể để ảnh cùng bệnh nhân/video rơi vào cả train lẫn test.
- **Giải pháp:** gom ảnh near-dup thành group → split **theo group** tầng lớp.
- **Kết quả (split sạch `processed_kaggle_v2`):** train 288 / val 62 / test 62, không group nào nằm chéo 2 split.

### 1.4 Near-dup threshold chọn MAD < 6, **so qua 6 biến đổi dihedral**

- Đo: ảnh trùng MD5 có MAD≈0; bản sao dihedral khác bản gốc MAD ~0.55 (do nhiễu JPEG không giao hoán với xoay/lật); ảnh cùng video khác frame MAD 2–5; ảnh khác bệnh nhân thường >8.
- Chọn **6.0** cân bằng giữa diệt leak vs giữ dữ liệu.
- **Quan trọng:** nếu chỉ so pixel thô, bản `rot180`/`hflip`/`vflip` có MAD rất lớn → không bị bắt → 99.1% ảnh test có bản sao trong train. Đây là lỗi lớn nhất của project, chi tiết [MetErrors/datasets.md mục 13](MetErrors/datasets.md#13-rò-rỉ-tầng-sâu-hơn-dataset-chỉ-có-484-ảnh-gốc-mỗi-ảnh-nhân-6-bản-dihedral).
- **Tối ưu tốc độ:** bản Python O(N²) treo >10 phút. Bản block-vectorized dùng `d2 = |a|² + |b|² − 2ab`, `MAD = sqrt(max(d2,0))/64`, `BLOCK=200` → ~1 phút, RAM vài chục MB thay vì ~137 GB nếu broadcast 3 chiều. Chi tiết [MetErrors/python.md mục 18](MetErrors/python.md).

### 1.5 Ablation ngưỡng (chưa chạy)

- Còn nợ: chạy lại ở `--threshold 4.0` và `8.0` để chứng minh kết luận không phụ thuộc ngưỡng. Nếu hội đồng hỏi "sao chọn 6.0", hiện chỉ trả lời được bằng lý do thực nghiệm, chưa có ablation.

## 2. Mô hình

### 2.1 Chọn stage nào để fusion

- ConvNeXt-Tiny 4 stage (96/192/384/768 channel).
- **Chọn stage 2,3,4** — bỏ stage1 (56×56, quá nông, tốn compute, ít lợi ích).
- Mỗi stage: GAP → LayerNorm → Linear chiếu về **128D** (giảm chiều, chuẩn hóa trước khi trộn).

### 2.2 Concatenation vs Weighted

- B: concat 128×3=384 → classifier — đơn giản, giữ đủ thông tin.
- C: trọng số học được (softmax trên 3 stage) → tổng có trọng số → 128D → classifier.
- Cá nhỏ hơn B ở head (28,006,823 vs 28,007,844 params), tham số α chỉ 3.

### 2.3 Kiểm soát thực nghiệm

- Cùng dataset/aug/seed/scheduler/epochs cho A/B/C/D → chỉ khác kiến trúc.
- Checkpoint val macro-F1, early stop patience 10.
- Số epoch 30–50, lr 1e-4 AdamW wd 5e-4, cosine + warmup 5, batch 8-16, img 224.

### 2.4 Cải tiến Độc lập Tự chủ: Spatial-Guided Cross-Attention Fusion (Model D - SGA-Fusion)

- **Vấn đề cốt lõi của Model B & C:** Global Average Pooling (GAP) sớm trên Stage 2/3 làm mất hoàn toàn tọa độ và chi tiết của các tổn thương nhỏ (như vôi hóa màng nhĩ *Myringosclerosis*).
- **Giải pháp:**
  - Stage 4 (Deep Context): GAP $\to$ Query vector bệnh học $Q \in \mathbb{R}^{B \times 1 \times 128}$.
  - Stage 3 (Shallow Map): Giữ nguyên phân giải không gian $14 \times 14$ thành 196 token Keys/Values ($K, V \in \mathbb{R}^{B \times 196 \times 128}$).
  - Cross-Attention: $Q$ truy vấn trực tiếp lên bản đồ $14 \times 14$ để gom đặc trưng tổn thương vi mô.
  - Gated Residual Fusion: $F_{\text{fused}} = Q + \sigma(\alpha) \cdot \text{Attended\_Shallow}$.
- **Hiệu quả đo lường:**
  - Macro-F1: tăng từ **0.9121 (Baseline A)** lên **0.9521 (+4.00%)**.
  - Tổn thương nhỏ (Myringosclerosis): F1 nhảy vọt từ **0.8000 lên 0.9412 (+14.12%)**, Recall đạt **100%**.
  - Latency: chỉ **8.35 ms** trên RTX 4050 (thậm chí nhẹ hơn 8.80 ms của Baseline A nhờ cấu trúc projector gọn).


## 3. Environment

### 3.1 Python 3.14 → 3.11 venv

- **Vấn đề:** torch không hỗ trợ Python 3.14 (ModuleNotFoundError).
- **Giải pháp:** `uv venv .venv --python 3.11` + torch cu128.
- **Kết quả:** `torch.cuda.is_available()=True` — RTX 4050.

### 3.2 timm 1.0.30 API khác

- **Vấn đề:** `model.norm` không tồn tại (`AttributeError`).
- **Giải pháp:** dùng `forward_features()` (đã gồm norm_pre).
- **Lưu ý:** `F.softmax(param, dim=0)` lỗi trên torch 2.11 → `torch.softmax(w.view(-1), 0)`.

### 3.3 Resume train khi đứt giữa chừng

- **Vấn đề:** train 1.5–2h/model, tắt máy giữa chừng mất toàn bộ epoch.
- **Giải pháp:** mỗi epoch lưu `last.pt` (weights + optimizer + scheduler + epoch) + `progress.json` (patience_left, best F1); `--resume` nạp lại và tiếp tục đúng lịch scheduler/early-stop.
- **Kết quả:** không cần chạy lại từ epoch 0.

## 4. Không tối ưu được (giới hạn)

- **Dataset rất nhỏ (412 ảnh sạch, 288 train):** đây là lý do overfit là rủi ro chính. **Quyết định của đề tài vẫn là train from scratch** (`pretrained=False` mặc định) — đây là lựa chọn có chủ ý để đo đúng năng lực kiến trúc, không phải bất khả kháng. Cái giá phải trả: F1 kỳ vọng thấp hơn pretrained, và gap train/val sẽ rộng. Phải báo cáo trung thực.
- **Không có bệnh nhân ID:** cluster theo ảnh, không chắc chắn 100% tách bệnh nhân — giới hạn phải nêu trong báo cáo.
- **Không có baseline chuẩn của Kaggle** trong literature → so sánh nội bộ A/B/C là chính.
- **Test 62 ảnh:** không thể giảm độ bất định bằng cách nào ngoài bootstrap CI; không đủ mẫu để khẳng định chênh lệch nhỏ giữa A/B/C.
- **Chưa kiểm Figshare có bản sao dihedral hay không.** Con số 510 của Figshare chưa được audit lại bằng phép so 6 biến đổi → nếu dùng Figshare làm phụ lục phải ghi rõ điều này.

## Cập nhật 2026-12-05

- Đã chạy ablation MAD=1..6 cho A–F; internal + Figshare nằm trong `Metrics.md` và `logs/backup/figshare_all_mad_all_models.csv`.
- Tối ưu ở mức pipeline đã chuyển từ "đề xuất/chưa chạy" sang "đo và lưu artifact": `scripts/eval_figshare_all_mad_all_models.py`, `scripts/generate_presentation_slides.py`, `scripts/generate_presentation_architecture_figures.py`.
- Figure D/F dùng cột dọc cho tail `LayerNorm → Classifier → Output`; PNG lưu DPI `320`, không cắt khối output.
- Slide generator đọc CSV Figshare mới; không dùng thủ công các ô `—` cho E/F MAD=6 nữa.

## Model G — tối ưu và lỗi bộ nhớ (2026-12-07)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G; chưa xác nhận ablation gate/no-JS.

- Dual backbone 39.5M param chạy batch 8 được trên train; ổn định bằng `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`.
- Calibration batch 8 CUDA OOM; batch 4 CPU cũng hết RAM; cấu hình chạy được: batch 1 CUDA + `empty_cache()` mỗi batch + freeze params.
- Notebook `03_g` stream subprocess log và có `--resume`; server restart giữa chừng vẫn giữ `best.pt`/`last.pt`.
- Chưa tối ưu thêm multi-seed/Figshare/ablation.
