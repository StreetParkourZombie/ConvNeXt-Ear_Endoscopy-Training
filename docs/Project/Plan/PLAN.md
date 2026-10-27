# PLAN — Đề tài 6: Cải tiến ConvNeXt-Tiny bằng hợp nhất đặc trưng đa tỉ lệ cho phân loại ảnh nội soi tai

**Môn:** IT252DLNA — Học sâu và ứng dụng (Thạc sĩ CNTT HUFLIT)
**Học viên:** Trần Khôi Nguyên (MIT26004)
**Ngày lập:** 2026-10-25
**Trạng thái:** Data audit ✅ / Data prep ✅ / Chờ train

---

## 1. Tóm tắt đề tài

- **Backbone:** ConvNeXt-Tiny pretrained (ImageNet)
- **Câu hỏi nghiên cứu:** Hợp nhất đặc trưng nông + sâu có giúp phân loại ảnh nội soi tai tốt hơn so với chỉ dùng đặc trưng tầng cuối?
- **3 thí nghiệm:**
  - **A. Baseline** — ConvNeXt-Tiny gốc (GAP → classifier)
  - **B. Concatenation fusion** — nối đặc trưng 3 stage (2, 3, 4) sau khi pooling/chiếu
  - **C. Weighted fusion** — trọng số học được cho từng stage (so sánh với B để xem cơ chế trọng số có lợi không)
- **Chỉ số:** Accuracy, Macro-F1, precision/recall từng lớp, confusion matrix, số tham số, thời gian suy luận, đường cong loss.

---

## 2. Dữ liệu — đã kiểm tra & xử lý xong ✅

### 2.1 Kết quả audit (chi tiết: `docs/Project/Audit/dataset_audit.md`)

**Figshare Ear Imagery Database (880 ảnh, 4 lớp: Normal / Earwax plug / Myringosclerosis / Chronic otitis media)**

- Ảnh đồng nhất 420×380, trùng chính xác MD5: 66 nhóm — **65 nhóm xuyên split** (test của dataset gốc bị lẫn vào train-val, 68/160 ảnh test bị leak) ⚠️
- Near-duplicate nghiêm trọng: 122 nhóm (MAD < 6 trên thumbnail 64×64), 423 ảnh bị cuốn vào nhóm — cùng bệnh nhân/video quay nhiều frame
- **Không có xung đột nhãn** trong các nhóm near-dup ✅ (yên tâm về chất lượng nhãn)

**ENTRep / Challenge@VNUHCM-US (566 ảnh)**

- Chỉ có nhãn vị trí giải phẫu (ear-left/right, nose, vc, throat) + abnormal/normal — **không có nhãn 4 bệnh tai** → KHÔNG dùng cho đề tài này (giữ làm tài liệu tham khảo)

### 2.2 Dataset sạch đã tạo (`data/processed/` + `scripts/prepare_data.py`)

| Bước                         | Kết quả                                           |
| ------------------------------ | --------------------------------------------------- |
| Dedupe MD5                     | 880 → 811                                          |
| Cluster near-dup (MAD<6)       | 122 nhóm                                           |
| 1 đại diện/nhóm            | **510 ảnh sạch**                            |
| Split theo NHÓM (chống leak) | train 356 / val 76 / test 78 (70/15/15, tầng lớp) |

⚠️ **Việc này thay đổi luận văn so với hướng ChatGPT gợi ý:** file `splits.csv` ghi chú `src_split` (ảnh gốc thuộc train-val hay test của Figshare) → có thể làm **thí nghiệm phụ** "đánh giá trên test gốc của Figshare" nếu thầy muốn, nhưng **split chính thức phải là split sạch** để tránh bị chê rò rỉ dữ liệu.

---

## 3. Môi trường (đã kiểm tra)

| Hạng mục | Hiện trạng                                                        | Kế hoạch                                                                               |
| ---------- | ------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| GPU        | RTX 4050 Laptop **6GB VRAM**                                  | Đủ cho ConvNeXt-Tiny + batch 16–32 @ 224px                                            |
| Python     | 3.14 (mặc định) + **3.11.15** (`C:\Users\PC\.local\bin`) | Dùng **3.11** (torch chưa hỗ trợ 3.14)                                         |
| Disk       | D: còn 57GB                                                        | Đủ (dataset nhỏ)                                                                      |
| Package    | chưa có torch/timm                                                | `uv venv --python 3.11` tại `D:\Master Exers\Deep Learning\.venv` hoặc `src\dl\` |

**Cài đặt:**

```powershell
uv venv "D:\Master Exers\Deep Learning\.venv" --python 3.11
"D:\Master Exers\Deep Learning\.venv\Scripts\activate.ps1"
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
uv pip install timm pandas pillow scikit-learn matplotlib tqdm
```

---

## 4. Kiến trúc 3 mô hình

### A. Baseline (convnext_tiny, num_classes=4)

```
img 224x224 → ConvNeXt-Tiny backbone → GAP (768) → Dropout → Linear(768→4)
```

### B. Concatenation (hợp nhất 3 stage cuối: stage2=384, stage3=768? kiểm tra theo timm)

```
img → backbone
  stage2: [B, C2, H2, W2] → GAP → L2 (C2->128)
  stage3: [B, C3, H3, W3] → GAP → L3 (C3->128)
  stage4: [B, 768, H4, W4] → GAP → L4 (768->128)
  concat [384] → Dropout → Linear(384→4)
```

> Lưu ý: ConvNeXt-Tiny tiêu chuẩn: C1=96, C2=192, C3=384, C4=768. Sẽ dùng stage 2–4 (bỏ stage 1 vì quá nông) — **kiểm tra tên module + shape thật bằng script probe trước khi build** (đã ghi trong rủi ro R2).

### C. Weighted fusion

```
mỗi stage → GAP → Linear chiếu về D=128 → weight α_i (học được, softmax)
fuse = Σ α_i · h_i   → Dropout → Linear(128→4)
```

Cấu trúc giống mô hình "multi-scale feature fusion" đơn giản, đủ để viết trong báo cáo, không quá phức tạp để train trên 356 ảnh.

---

## 5. Pipeline code (cấu trúc `src/`)

```
src/
  common/
    dataset.py      # ImageFolder + splits.csv → train/val/test Dataset
    transforms.py   # train aug (Resize 256→CenterCrop 224, Flip, Rotate nhẹ, ColorJitter) / val-test (Resize 256→CenterCrop 224)
    metrics.py      # accuracy, macro-F1, precision/recall per class, confusion matrix
  models/
    baseline.py     # thí nghiệm A
    concat_fusion.py# thí nghiệm B
    weighted_fusion.py # thí nghiệm C
  train.py          # training loop chung (argparse: --model a|b|c --seed ...)
  evaluate.py       # đánh giá trên test: metrics + CM + latency + params
  probe_backbone.py # kiểm tra tên module, shape từng stage của convnext_tiny trong timm
```

**Quy trình chạy (đã chốt trong kiểm soát thực nghiệm):**

1. `probe_backbone.py` → ghi shape thật của từng stage vào `docs/Project/Main/Explaination/` (ghi chú phiên bản timm)
2. Train A → B → C với **cùng seed, cùng aug, cùng scheduler, cùng số epoch**
3. Chọn checkpoint theo **val** (không đụng test)
4. `evaluate.py` trên test → bảng so sánh + confusion matrix + latency
5. Ghi log mọi thứ vào `docs/Project/Main/MetErrors/` + `logs/`

**Siêu tham số khởi điểm:** epochs 50 (early stop patience 10), lr 1e-4 AdamW, weight decay 5e-4, batch 16, cosine schedule + warmup 5, img 224, mixup off (dataset nhỏ — kiểm soát thí nghiệm, chỉ bật nếu cần chống overfit), cross-entropy thường.

---

## 6. Lộ trình (dự kiến tới báo cáo giữa kỳ)

| #  | Việc                                                                                      | Kết quả             | Deadline đề xuất    |
| -- | ------------------------------------------------------------------------------------------ | --------------------- | ---------------------- |
| T1 | Setup env 3.11 + cài torch/timm                                                           | venv chạy được    | 26/10 (hôm nay mai)   |
| T2 | Probe backbone + verify shape                                                              | note kỹ thuật       | 27/10                  |
| T3 | Viết dataset/transforms/metrics                                                           | data pipeline test OK | 27/10                  |
| T4 | Train baseline A                                                                           | log + checkpoint      | 28–29/10              |
| T5 | Build B (concat) + train                                                                   | log + checkpoint      | 30/10–1/11            |
| T6 | Build C (weighted) + train                                                                 | log + checkpoint      | 2–4/11                |
| T7 | Evaluate tổng hợp: bảng F1/CM/latency/params                                            | `Report/` kết quả | 5/11                   |
| T8 | Viết báo cáo giữa kỳ (khảo sát + dataset + pipeline + baseline + thiết kế fusion) | nộp                  | trước deadline thầy |

> 💡 Tổng 3 lần train ~ mỗi lần 15–45 phút trên RTX 4050 (356 ảnh, 50 epochs) → **tự chạy được trên máy anh**, không cần Colab. Nếu anh muốn có thêm budget lặp lại, đề xuất chạy 3 seeds (42/2026/0) để có mean±std.

---

## 7. Rủi ro & phương án

| Rủi ro                                                         | Mức        | Phương án                                                                                                                                                                                                                           |
| --------------------------------------------------------------- | ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| R1. Dataset chỉ 510 ảnh sạch → dễ overfit                  | Cao         | Augmentation mạnh vừa phải, early stop, theo dõi gap train/val; nếu vẫn overfit nặng → thêm kỹ thuật (label smoothing, dropout cao hơn) và **báo cáo trung thực** (đây là giới hạn dữ liệu, không giấu) |
| R2. Tên module/shape ConvNeXt theo phiên bản timm khác nhau | Trung bình | Probe script chạy trước, không hardcode                                                                                                                                                                                            |
| R3. Near-dup vẫn còn sót (cùng bệnh nhân, MAD 6–12)      | Thấp → TB | Đã chặn nhóm MAD<6; nếu thầy nghi ngờ, có thể tăng ngưỡng lên 10 (mất thêm ảnh) — quyết định sau khi xem kết quả                                                                                                 |
| R4. Fusion không cải thiện baseline                          | —          | **Chấp nhận được**: đây là câu hỏi nghiên cứu, báo cáo phân tích vì sao (dữ liệu nhỏ, đặc trưng nông ít giá trị…) — ChatGPT cũng đã cảnh báo không khẳng định trước                      |
| R5. Torch không hỗ trợ Python 3.14                           | Chắc chắn | Đã chốt dùng Python 3.11 qua uv                                                                                                                                                                                                    |

---

## 8. Việc cần anh xác nhận / cung cấp

1. **Deadline báo cáo giữa kỳ + format** (thầy yêu cầu gì: docx? pdf? bao nhiêu trang?) — để em chốt T8.
2. **Có cần chạy nhiều seed** (3 seeds cho mean±std) hay 1 seed là đủ với khối lượng môn này?
3. **Split sạch 510 ảnh** — anh duyệt dùng làm split chính thức chứ? (Em nghĩ nên dùng; kèm cảnh báo về test gốc Figshare trong báo cáo.)
4. Nếu thầy muốn "so sánh với công bố gốc" — Figshare không có bảng kết quả chuẩn, nên em đề xuất tự so sánh nội bộ A/B/C + trích dẫn các bài báo multi-scale fusion tương tự. Anh confirm giúp.

---

## 9. Deliverables cuối khóa (nhắc để không sót)

- Code pipeline + 3 mô hình (repo sạch, có README)
- Bảng kết quả thực nghiệm (A/B/C) + hình (loss curves, confusion matrix, per-class PR)
- Phân tích trường hợp đúng/sai, giới hạn dữ liệu
- Báo cáo giữa kỳ + cuối kỳ + slides

---

*Ghi chú: Plan này là bản làm việc — em sẽ cập nhật sau từng tuần theo kết quả thực tế.*
