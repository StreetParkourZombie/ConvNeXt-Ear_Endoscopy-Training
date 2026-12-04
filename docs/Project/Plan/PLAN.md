## Đề tài 6: Cải tiến ConvNeXt-Tiny bằng hợp nhất đặc trưng đa tỉ lệ cho phân loại ảnh nội soi tai

**Môn:** IT252DLNA — Học sâu và ứng dụng (Thạc sĩ CNTT HUFLIT)
**Học viên:** Trần Khôi Nguyên (MIT26004)
**Ngày lập:** 2026-10-25 · **Cập nhật:** 2026-11-09
**Trạng thái:** Dataset Kaggle xác nhận 5 lớp × 600 ảnh gốc; ưu tiên chạy được baseline và tạo artifacts trước khi bật cải tiến.

> Requirements: [Requirements.md](file:///d:/Master%20Exers/Deep%20Learning/docs/Project/About/Requirements.md).
> Bản Figshare cũ: [PLAN_Figshare_v1.md](file:///d:/Master%20Exers/Deep%20Learning/docs/Project/Plan/PLAN_Figshare_v1.md).
> Quyết định dataset: [Dataset_Selection.md](file:///d:/Master%20Exers/Deep%20Learning/docs/Project/Main/Dataset_Selection.md).
> Tài liệu tham khảo: `docs/References/Github/FacebookResearch`, `docs/References/Lectures`, `docs/References/AI_VietNam`.

---

## 0. Nguyên tắc thực hiện

1. **Chạy baseline trước.** Không sửa/đánh giá cải tiến khi chưa có một run baseline hoàn chỉnh, checkpoint và test metrics.
2. **Mỗi run có artifact riêng.** Log console + cấu hình + git/code snapshot metadata + history + checkpoint + metrics phải nằm trong thư mục run; không ghi đè run cũ.
3. **Local và Colab dùng cùng entry point.** Dataset local dùng `data/processed_kaggle/images`; Colab dùng `/content/drive/MyDrive/Colab Notebooks/Otoscopic Image Dataset` hoặc biến `OTOSCOPE_DATA_ROOT`.
4. **Notebook để học flow.** Markdown giải thích từng bước, code cell in output kiểm tra; logic chuẩn vẫn nằm trong `src/`.
5. **Tài liệu tham khảo là căn cứ kiểm tra.** FacebookResearch dùng để đối chiếu ConvNeXt/backbone/training conventions; lecture dùng cho lý thuyết/metrics; AI Vietnam dùng cho cách giải thích. Không copy nguyên pipeline khác framework rồi gọi là cải tiến.
6. **Khởi tạo từ đầu là protocol chính.** Requirements không bắt buộc ImageNet weights; A/B/C mặc định train với random initialization trên dataset otoscopic. `--pretrained` chỉ dùng cho thí nghiệm đối chứng và phải ghi rõ trong artifact.

---

## 1. Tóm tắt đề tài

- **Backbone:** ConvNeXt-Tiny, train from scratch (random initialization) là protocol chính; ImageNet pretrained là tùy chọn đối chứng
- **Câu hỏi nghiên cứu:** Hợp nhất đặc trưng nông + sâu có giúp phân loại ảnh nội soi tai tốt hơn so với chỉ dùng đặc trưng tầng cuối?
- **3 thí nghiệm chính:**
  - **A. Baseline** — ConvNeXt-Tiny gốc (GAP → classifier, 5 lớp)
  - **B. Concatenation fusion** — nối đặc trưng stage (2, 3, 4) sau GAP + chiếu về 128
  - **C. Weighted fusion** — trọng số học được (softmax) cho từng stage
- **Thực hiện theo thứ tự:** A chạy ổn → B/C mới được gọi là cải tiến → so sánh cùng split và protocol.
- **Chỉ số:** macro-F1 (chính), accuracy, precision/recall từng lớp, confusion matrix, số tham số, latency, loss curves.

## 2. Dữ liệu — dataset MỚI

### 2.1 Dataset chính: Kaggle Otoscopic Image Dataset

Chi tiết quyết định: [Dataset_Selection.md](file:///d:/Master%20Exers/Deep%20Learning/docs/Project/Main/Dataset_Selection.md)

| Bước | Kết quả |
|---|---|
| Ảnh gốc | 3.000 (5 lớp × 600, 500×500 RGB) |
| Dedupe MD5 | 3.000 → 2.922 (bỏ 78 bản trùng byte) |
| Cluster near-dup (MAD < 6 trên 64×64) | 366 nhóm, 1.044 ảnh |
| 1 đại diện/nhóm | **2.244 ảnh sạch** |
| Xung đột nhãn trong nhóm | 0 |
| Split theo NHÓM | train 1.570 / val 336 / test 338 |

Lệnh tái lập: `python scripts/prepare_data_kaggle.py` (thêm `--threshold 4.0` nếu muốn chặt hơn).

Script: [prepare_data_kaggle.py](file:///d:/Master%20Exers/Deep%20Learning/scripts/prepare_data_kaggle.py) · Report: [prepare_report.md](file:///d:/Master%20Exers/Deep%20Learning/data/processed_kaggle/prepare_report.md)

1. Near-dup nhiều do ảnh có thể là frame từ video. Số mẫu sau lọc theo lớp phải lấy từ report thực tế; không coi mỗi file là một bệnh nhân độc lập.
2. Trang dataset không cung cấp provenance/qui trình gán nhãn đủ mạnh; ghi đây là giới hạn và không tuyên bố hiệu năng lâm sàng.
3. Không có patient ID để group split theo bệnh nhân. Group split near-duplicate giảm leakage ảnh gần giống, nhưng không loại trừ cùng bệnh nhân giữa các tập.
4. **AOM được giữ**: dataset gốc có thư mục Acute Otitis Media 600 ảnh, cùng 4 lớp khác. Cập nhật phạm vi thành phân loại 5 lớp bệnh/tình trạng tai theo taxonomy của dataset; xác nhận lại với giảng viên nếu tên đề tài đã đăng ký cố định.

### 2.2 Không thuộc phạm vi

- Không cần benchmark bài báo khác theo yêu cầu hiện tại.
- Figshare không dùng làm dataset chính; runs cũ chỉ lưu tham khảo.
- ENTRep / VNUHCM không phù hợp vì nhãn vị trí giải phẫu, không phải nhãn bệnh.

---

## 3. Giao thức đánh giá phù hợp deadline

- Giữ một split cố định 70/15/15, stratified và group theo near-duplicate; seed 42. Ghi rõ test chỉ dùng sau khi chốt model/hyperparameters.
- So sánh chính A/B/C bằng cùng data split, preprocessing, augmentation, optimizer, epoch budget và model-selection rule (best validation macro-F1).
- Để đủ thời gian, chạy **3 mô hình × 3 seed (42, 2026, 0)** nếu mỗi run hoàn thành trong thời lượng đo được ở pilot. Nếu thời gian hạn chế: hoàn thành seed 42 cho A/B/C trước, sau đó thêm seed 2026 cho cả ba; không mở rộng ablation trước khi có bảng chính.
- Báo cáo macro-F1 (primary), accuracy, macro precision/recall, per-class precision/recall/F1/support, confusion matrix, parameter count và inference latency. Với nhiều seed, báo mean ± std; thêm bootstrap 95% CI cho macro-F1 test nếu code ổn định.
- Không dùng cụm từ “có ý nghĩa thống kê” chỉ dựa trên mean±std; nếu không làm kiểm định phù hợp, trình bày chênh lệch mô tả và CI.

**Ước lượng thời gian:** đo 1 epoch và 1 run ngắn trên máy trước khi chốt lịch. Chạy tuần tự, `workers=0` để tránh lỗi Windows shared-memory/pagefile 1455. Luôn lưu log/checkpoint sau mỗi epoch.

---

| # | File/nhóm việc | Trạng thái và tiêu chí |
|---|---|---|
| M1 | `scripts/prepare_data_kaggle.py`, `src/common/dataset.py` | Đã có pipeline; kiểm tra lại report/split và dataset root trước khi train |
| M2 | `src/models/*.py` | Các model phải nhận `num_classes=len(classes)`; xác minh output logits có shape `[batch, 5]` |
| M3 | `src/train.py` | In cấu hình, class mapping, device, batch/input shape, model summary/parameter count; log train/val loss + macro-F1 mỗi epoch; lưu best checkpoint |
| M4 | `src/evaluate.py` | Xuất metrics JSON, per-class report, confusion matrix và predictions; chỉ chạy sau khi chốt cấu hình |
| M5 | Notebook hướng dẫn | Tạo notebook chạy từ trên xuống, giải thích và in output ở mỗi checkpoint; notebook gọi lại module trong `src/`, không nhân đôi logic training |
| M6 | Tổng hợp kết quả | CSV/Markdown A/B/C × seeds hoàn tất; biểu đồ loss, confusion matrix, per-class F1, latency |

Không chặn tiến độ vì ablation D, demo top-k hay bootstrap CI nếu các bước chính chưa ổn định.

---

## 5. Kiến trúc 3 mô hình (ConvNeXt-Tiny, C1=96, C2=192, C3=384, C4=768)

### A. Baseline
```
img 224x224 → ConvNeXt-Tiny → GAP (768) → Dropout(0.2) → Linear(768→5)
```

### B. Concatenation fusion (stages 2, 3, 4)
```
stem → stage1 → stage2 [B,192,H,W] → GAP → LayerNorm → Linear(192→128) ┐
              → stage3 [B,384,H,W] → GAP → LayerNorm → Linear(384→128) ├→ concat(384)
              → stage4 [B,768,H,W] → GAP → LayerNorm → Linear(768→128) ┘
   → Dropout(0.2) → Linear(384→5)
```

### C. Weighted fusion
```
ba nhánh như B → h1,h2,h3 (mỗi nhánh 128 chiều)
w = softmax(α)   với α ∈ R^3 học được
fused = Σ w_i·h_i → Dropout(0.2) → Linear(128→5)
```
Kiểm tra được diễn giải: giá trị `w` sau train cho biết stage nào quan trọng → **hình đẹp cho báo cáo**.

---

## 6. Ablation D — chứng minh đặc trưng nông có ích

Dùng kiến trúc B (concat), chỉ đổi tập stage:

| Cấu hình | Ý nghĩa |
|---|---|
| B-(4) | chỉ stage cuối → gần với baseline, khác ở chỗ giữ LayerNorm + chiếu về 128 |
| B-(3,4) | thêm stage 3 (ngữ nghĩa trung bình) |
| B-(2,3,4) | chính là mô hình B của đề tài |

Nếu B-(2,3,4) > B-(3,4) > B-(4) → bằng chứng trực tiếp cho giả thuyết "đặc trưng nông đóng góp". Nếu ngược lại → vẫn là một phát hiện có giá trị, báo cáo trung thực.

---

## 7. Cấu trúc code

```
src/
  common/
    dataset.py       # ImageFolder + env OTOSCOPE_DATA_ROOT
    transforms.py    # train aug / eval
    metrics.py       # accuracy, macro-F1, per-class, CM, bootstrap CI
  models/
    baseline.py      # A
    concat_fusion.py # B + ablation D
    weighted_fusion.py # C
  train.py           # loop chung: --model a|b|c --stages --seed --epochs --tag
  evaluate.py        # test: metrics + CM + latency + params + predictions.csv
  predict.py         # demo suy luận 1 ảnh
scripts/
  prepare_data_kaggle.py  # ✅ đã có
  summarize_runs.py       # bảng tổng hợp mean±std
```

**Siêu tham số (giữ nguyên từ bản 1 để so sánh được):** epochs 30 (early stop patience 10), lr 1e-4 AdamW, weight decay 5e-4, batch 16, cosine + warmup 5, img 224, label smoothing 0.05 (bật vì giờ có 2244 ảnh — nếu val F1 sụt so với không smoothing thì tắt và ghi lại).

---

## 8. Lộ trình từng bước (deadline: trước thứ Ba 17-11-2026)

Phong cách notebook bám ví dụ `cnn_keras_tensorflow.ipynb`: markdown ngắn nêu mục tiêu/khái niệm, code cell thực hiện một việc, output hiện ngay để kiểm tra; chạy từ trên xuống. Notebook là lớp giải thích, còn code chuẩn nằm trong `src/` và `scripts/` để tránh hai pipeline lệch nhau.

| Bước | Nội dung | Output phải thấy trước khi đi tiếp |
|---|---|---|
| 0. Khảo sát | Xác nhận 5 folder × 600 JPG, số ảnh sau dedup/grouping, class mapping | Bảng count theo lớp, vài ảnh mẫu, report split |
| 1. Môi trường | Python/PyTorch/CUDA/device, versions, seed, paths | GPU/CPU và package versions; lỗi môi trường được xử lý trước train |
| 2. Data flow | Đọc `splits.csv`, ImageFolder, transforms; hiển thị batch | Tensor `[B,3,224,224]`, label mapping, min/max/mean/std và montage ảnh |
| 3. Model flow | Tạo A, in model/parameters; forward một batch | Input/output shape, logits `[B,5]`, softmax tổng ≈ 1, loss scalar |
| 4. Train pilot | Chạy vài batch/1 epoch; quan sát loss/gradient | Loss hữu hạn, gradient hữu hạn, checkpoint được ghi; ước lượng thời gian |
| 5. Baseline A | Train hoàn chỉnh với early stopping | Epoch log, best val macro-F1, history/ckpt |
| 6. Fusion B/C | Cùng giao thức; train tuần tự | Best validation result + checkpoint từng model |
| 7. Repeats | Seed bổ sung cho A/B/C theo thời gian còn lại | Mean ± std, không nhầm seed với split mới |
| 8. Test/evaluate | Chốt mô hình rồi evaluate test đúng một lần mỗi run | JSON/CSV metrics, per-class report, confusion matrix, latency |
| 9. Lập luận | Phân tích macro-F1, lỗi theo lớp, chênh lệch và CI | Bảng/biểu đồ và kết luận đúng mức chứng cứ |
| 10. Đóng gói | README, lệnh tái lập, giới hạn dữ liệu, slides | Sản phẩm chạy được và trình bày được trước deadline |

**Ưu tiên khi thời gian co lại:** dataset audit → smoke test → A/B/C seed 42 → metrics + lỗi → thêm seed cho cả 3 → bootstrap/ablation → demo phụ. Không hy sinh test protocol hoặc báo cáo giới hạn để chạy thêm thí nghiệm.

**Mốc đề xuất:** 9–10 Nov audit + notebook/data flow; 11 Nov model smoke test + pilot; 12–13 Nov A/B/C seed 42; 14 Nov repeats; 15 Nov evaluation/plots; 16 Nov kết luận và hoàn thiện sản phẩm. Chừa phần còn lại trước thứ Ba làm buffer.

---

## 9. Rủi ro & phương án

| Rủi ro | Mức | Phương án |
|---|---|---|
| Provenance/gán nhãn không rõ | Cao | Mô tả nguồn và giới hạn minh bạch; không tuyên bố dùng lâm sàng |
| Near-duplicate hoặc cùng bệnh nhân qua split | Trung bình | Split theo near-duplicate groups; nói rõ không có patient ID nên chưa bảo đảm patient-level independence |
| Chênh lệch A/B/C nhỏ | Trung bình | Repeats cùng split, báo mean±std/CI; kết luận không phóng đại |
| 6GB VRAM / shared-memory 1455 | Trung bình | Train tuần tự, `workers=0`, giảm batch nếu cần; log cấu hình |
| Deadline | Cao | Hoãn ablation, demo, threshold sensitivity đến sau A/B/C + evaluation |
| Số epoch khác nhau làm so sánh lệch | Trung bình | Cùng epoch budget/early stopping rule và cùng validation metric |

---

## 10. Deliverables trước deadline

- Pipeline tái lập: data audit/preparation, train, evaluate.
- Notebook hướng dẫn từng bước, có giải thích và output kiểm tra shape/metrics; module source là implementation chuẩn.
- A/B/C so sánh trên split cố định; ưu tiên 3 seeds nếu runtime cho phép.
- `test_summary.csv`, metrics per-class, confusion matrices, loss curves, latency/parameter counts.
- Kết luận trả lời câu hỏi nghiên cứu, phân tích lỗi và hạn chế dataset (provenance, patient ID).
- README/lệnh chạy và bản trình bày sản phẩm.

---

## 9. Rủi ro & phương án

| Rủi ro | Mức | Phương án |
|---|---|---|
| Provenance/gán nhãn không rõ | Cao | Mô tả nguồn và giới hạn minh bạch; không tuyên bố dùng lâm sàng |
| Near-duplicate hoặc cùng bệnh nhân qua split | Trung bình | Split theo near-duplicate groups; nói rõ không có patient ID nên chưa bảo đảm patient-level independence |
| Chênh lệch A/B/C nhỏ | Trung bình | Repeats cùng split, báo mean±std/CI; kết luận không phóng đại |
| 6GB VRAM / shared-memory 1455 | Trung bình | Train tuần tự, `workers=0`, giảm batch nếu cần; log cấu hình |
| Deadline | Cao | Hoãn ablation, demo, threshold sensitivity đến sau A/B/C + evaluation |
| Số epoch khác nhau làm so sánh lệch | Trung bình | Cùng epoch budget/early stopping rule và cùng validation metric |

---

## 10. Deliverables trước deadline

- Pipeline tái lập: data audit/preparation, train, evaluate.
- Notebook hướng dẫn từng bước, có giải thích và output kiểm tra shape/metrics; module source là implementation chuẩn.
- A/B/C so sánh trên split cố định; ưu tiên 3 seeds nếu runtime cho phép.
- `test_summary.csv`, metrics per-class, confusion matrices, loss curves, latency/parameter counts.
- Kết luận trả lời câu hỏi nghiên cứu, phân tích lỗi và hạn chế dataset (provenance, patient ID).
- README/lệnh chạy và bản trình bày sản phẩm.

---

## 11. Quyết định đã chốt và việc cần xác minh

- Deadline: trước thứ Ba 17-11-2026.
- Dataset: giữ đủ 5 lớp, bao gồm AOM; kiểm tra hồ sơ đề tài để bảo đảm phạm vi/tên gọi thống nhất.
- Không cần đối chiếu bài báo; sức thuyết phục đến từ protocol công bằng, metrics đa chiều, repeats/CI và phân tích lỗi.
- Bắt đầu lại flow theo checkpoint để người học hiểu; không xem code Figshare như black box.
- Bước kế tiếp: hoàn tất audit dữ liệu và notebook checkpoint 0–2, xác minh split hiện tại trước khi chạy model.

---

*Plan là bản làm việc, cập nhật sau mỗi bước P.*

---

## 12. Phụ lục triển khai theo yêu cầu mới

### 12.1 Vai trò của nguồn tham khảo

| Nguồn | Dùng cho | Không dùng để |
|---|---|---|
| `docs/References/Github/FacebookResearch/ConvNeXt` | Đối chiếu cấu trúc ConvNeXt, stage, training convention và cách gọi pretrained backbone | Sao chép nguyên pipeline rồi gọi là cải tiến |
| `docs/References/Github/FacebookResearch/ConvNeXt-V2` | Tham khảo hướng phát triển backbone và ý tưởng cải tiến; chỉ dùng nếu còn thời gian | Đổi backbone chính giữa chừng hoặc làm mất tính so sánh với ConvNeXt-Tiny |
| `docs/References/Lectures` | Ôn CNN, transfer learning, loss, overfitting, metrics, confusion matrix và cách diễn giải kết quả | Trích dẫn thêm bài báo ngoài phạm vi yêu cầu |
| `docs/References/AI_VietNam` | Củng cố phần giải thích ConvNeXt bằng tài liệu tiếng Việt | Thay thế kiểm tra bằng thực nghiệm |

**Nguyên tắc:** source code và kết quả thực nghiệm quyết định kết luận. Tài liệu chỉ giải thích vì sao thiết kế hợp lý.

### 12.2 Hai đường dẫn dữ liệu phải phân biệt rõ

- **Raw dataset:** `/content/drive/MyDrive/Colab Notebooks/Otoscopic Image Dataset` trên Colab, gồm 5 thư mục lớp.
- **Prepared dataset:** thư mục có dạng `images/train/<class>`, `images/val/<class>`, `images/test/<class>`. Đây mới là giá trị truyền cho `--data-root` của `src.train` và `src.evaluate`.
- Local mặc định: raw ở `datasets/Kaggle/Otoscopic Image Dataset`, prepared ở `data/processed_kaggle/images`.
- Colab phải chạy chuẩn bị dữ liệu trước:

```bash
python scripts/prepare_data_kaggle.py \
  --data-root "/content/drive/MyDrive/Colab Notebooks/Otoscopic Image Dataset" \
  --out data/processed_kaggle
```

Sau đó train/evaluate bằng `--data-root data/processed_kaggle/images`. Không truyền raw root trực tiếp vào loader.

### 12.3 Cổng nghiệm thu bắt buộc

| Gate | Việc kiểm tra | Điều kiện đạt |
|---|---|---|
| G0 | Environment | Import được PyTorch/timm; in device, versions, seed và paths |
| G1 | Data preparation | Report ghi raw count, MD5 dedupe, near-dup groups, class counts và split; không có nhóm near-dup cắt qua split |
| G2 | Loader | Batch có shape `[B,3,224,224]`; class mapping đủ 5 lớp; train/val/test đọc được |
| G3 | Forward | Model A trả logits `[B,5]`; softmax mỗi mẫu tổng gần 1; loss hữu hạn |
| G4 | Pilot | Chạy được ít nhất 1 epoch; loss/gradient hữu hạn; tạo `last.pt` và `history.json` |
| G5 | Baseline | Model A có `best.pt`, validation macro-F1, test metrics và predictions; chỉ khi đạt mới chạy B/C |
| G6 | Improvement | B và C dùng cùng split, seed, preprocessing, optimizer, epoch budget và model-selection rule với A |
| G7 | Conclusion | Có bảng A/B/C, per-class metrics, confusion matrix, latency, parameter count và phân tích lỗi; kết luận không vượt quá bằng chứng |

Nếu gate thất bại, sửa gate đó trước. Không dùng kết quả test để điều chỉnh hyperparameter.

### 12.4 Artifact bắt buộc cho mỗi run

Mỗi lệnh train phải tạo thư mục riêng `runs/<model>_<seed>_<tag-or-timestamp>/`, không ghi đè run cũ. Tối thiểu phải có:

- `config.json`: model, seed, classes, data root, hyperparameters, device, parameter count.
- `history.json`: train/validation loss, accuracy và macro-F1 theo epoch.
- `progress.json`: epoch cuối, learning rate, best validation score, early-stop state.
- `best.pt`: checkpoint theo validation macro-F1.
- `last.pt`: checkpoint mới nhất, gồm optimizer/scheduler để resume.
- `best_meta.json`: epoch tốt nhất và thông tin lớp.
- `metrics.json`: test metrics, parameter count, latency, device và run directory.
- `predictions.csv`: path ảnh, true/pred label, true/pred index và xác suất từng lớp.
- `run.log`: toàn bộ stdout/stderr hoặc log tương đương của lần chạy.

`run.log` là bắt buộc để chứng minh code đã chạy và tái kiểm tra output. Nếu chạy notebook, vẫn phải lưu command/output vào thư mục run hoặc export notebook output kèm run ID.

### 12.5 Thứ tự chạy thực tế

1. Chạy G0-G2 bằng dataset prepared hiện có; không rebuild nếu report và split chưa thay đổi.
2. Chạy model A pilot 1 epoch hoặc vài epoch để đo thời gian, VRAM và kiểm tra artifact.
3. Chạy model A hoàn chỉnh, evaluate test, kiểm tra thủ công `metrics.json` và `predictions.csv`.
4. Chạy model B với cùng protocol. B là cải tiến nối đặc trưng nhiều stage.
5. Chạy model C với cùng protocol. C là cải tiến weighted fusion; lưu trọng số stage để giải thích.
6. Nếu còn thời gian, lặp seed 2026 và 0 cho A/B/C. Nếu không, ưu tiên đủ A/B/C seed 42 và phân tích lỗi.
7. Chỉ sau bảng A/B/C mới chạy ablation D: B-(4), B-(3,4), B-(2,3,4).
8. Chốt model theo validation; test mỗi cấu hình đã chốt đúng một lần.

### 12.6 Lệnh Colab tối thiểu

Colab cell Python:

```python
from google.colab import drive
drive.mount('/content/drive')
```

Colab cell shell:

```bash
cd "/content/drive/MyDrive/Colab Notebooks/Otoscopic Image Dataset"
python scripts/prepare_data_kaggle.py \
  --data-root "/content/drive/MyDrive/Colab Notebooks/Otoscopic Image Dataset" \
  --out data/processed_kaggle
python -m src.train --model a --epochs 30 --workers 0 \
  --data-root data/processed_kaggle/images --tag baseline_seed42
```

Lấy đường dẫn `run dir` từ dòng `[done]` của train, rồi chạy:

```bash
python -m src.evaluate --model a \
  --run-dir "<run dir vừa in>" \
  --data-root data/processed_kaggle/images
```

Không đoán tên thư mục run nếu tag hoặc timestamp đã đổi.

### 12.7 Tiêu chí kết luận

- **Cải tiến được ủng hộ:** B hoặc C tăng macro-F1 test và không làm trade-off nghiêm trọng ở recall lớp quan trọng; kết quả phải ổn định qua seed bổ sung nếu có.
- **Chưa đủ bằng chứng:** chênh lệch nhỏ hơn dao động giữa seed, chỉ tăng accuracy nhưng giảm macro-F1/per-class recall, hoặc chỉ có một run.
- **Cải tiến không hiệu quả:** A tốt hơn B/C trên protocol giống nhau. Vẫn báo cáo kết quả này; không chọn model cải tiến chỉ vì đúng giả thuyết.
- Không tuyên bố hiệu năng lâm sàng, phát hiện tổn thương nhỏ, hay ý nghĩa thống kê nếu dataset không có patient ID và chưa có thiết kế đánh giá tương ứng.

### 12.8 Ưu tiên khi thiếu thời gian

**Bắt buộc:** G0-G5, artifact đầy đủ, A/B/C seed 42, test metrics, bảng so sánh, giới hạn dataset.

**Ưu tiên sau:** run.log tự động, seed bổ sung, biểu đồ, ablation D, bootstrap CI, demo top-k.

**Có thể bỏ:** ConvNeXt-V2, benchmark bài báo, threshold sensitivity mở rộng và tính năng trình diễn không ảnh hưởng câu hỏi nghiên cứu.

Cập nhật trạng thái sau mỗi gate trong `docs/Project/Plan/PLAN.md`; không đánh dấu hoàn thành chỉ vì command khởi chạy thành công.
