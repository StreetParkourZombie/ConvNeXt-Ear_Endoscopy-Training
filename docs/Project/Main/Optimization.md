# 🔧 OPTIMIZATION — LOG TỐI ƯU & CẢI TIẾN

**Cập nhật:** 2026-10-27 01:35 GMT+7

Ghi lại những gì đã tối ưu, đo được bao nhiêu, và những gì **không** tối ưu được.

---

## 1. Dữ liệu

### 1.1 Dedupe trước, split sau

- **Vấn đề:** Figshare chia sẵn train-val (720) / test (160) nhưng **65 nhóm trùng MD5 xuyên split** — 68/160 ảnh test lặp trong train-val → dùng nguyên là leak.
- **Giải pháp:** MD5 dedupe (880 → 811) → cluster near-duplicate (MAD<6 trên thumbnail 64×64: 122 nhóm) → mỗi nhóm giữ 1 đại diện → **510 ảnh sạch**.
- **Kết quả:** loại toàn bộ ảnh trùng; phân bố lớp vẫn cân bằng (~195–212/lớp trước cluster).

### 1.2 Split theo NHÓM (group-aware) thay vì random

- **Vấn đề:** random split vẫn có thể để ảnh cùng bệnh nhân/video rơi vào cả train lẫn test.
- **Giải pháp:** gom ảnh near-dup thành group → split **theo group** 70/15/15, tầng lớp.
- **Kết quả:** train 356 / val 76 / test 78, không group nào nằm chéo 2 split.

### 1.3 Near-dup threshold chọn MAD < 6

- Đo: ảnh trùng MD5 có MAD≈0; ảnh cùng video khác frame MAD 2–5; ảnh khác bệnh nhân thường >8.
- Chọn **6.0** cân bằng giữa diệt leak vs giữ dữ liệu. (Có thể thử 8/10 để chặt hơn, mất thêm ảnh.)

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

- Cùng dataset/aug/seed/scheduler/epochs cho A/B/C → chỉ khác kiến trúc.
- Checkpoint val macro-F1, early stop patience 10.
- Số epoch 50, lr 1e-4 AdamW wd 5e-4, cosine + warmup 5, batch 16, img 224.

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

- **Dataset nhỏ (510 ảnh sạch):** không thể train từ đầu; phải dùng pretrained.
- **Không có bệnh nhân ID:** cluster theo ảnh, không chắc chắn 100% tách bệnh nhân — giới hạn phải nêu trong báo cáo.
- **Không có baseline chuẩn của Figshare** trong literature → so sánh nội bộ A/B/C là chính.