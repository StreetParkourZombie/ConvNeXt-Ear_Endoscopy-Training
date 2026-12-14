# Slide Adjustment — giữ A,B,C,D,G, rename thành A–E

## 1. Mục tiêu

Cập nhật `scripts/generate_presentation_slides.py` theo trạng thái hiện tại: slide đã quay về bản A–F. Bỏ ConvNeXt V2 khỏi thân slide. Giữ năm mô hình nội bộ A, B, C, D, G và rename thành A, B, C, D, E theo thứ tự slide.

`Requirements.md` xác nhận B và C cần thiết: đề tài cần “ConvNeXt gốc; hợp nhất đơn giản; hợp nhất có trọng số”. Vì vậy không được xoá B/C. ConvNeXtV2 chỉ là thí nghiệm phụ, không nằm trong cốt lõi đề tài.

Không dùng cụm “phụ lục”, “bỏ”, “không đưa vào slide”, “chưa kịp đối chiếu” trong nội dung render. Không nhắc ConvNeXtV2, V2 baseline, V2 MSF, hoặc model F trong thân slide. Không đổi checkpoint, không train lại.

Quy ước rename bắt buộc:

| Tên slide | Model nội bộ | Vai trò trình bày | Source code |
|---|---|---|---|
| A | A | ConvNeXt-Tiny baseline | `src/models/baseline.py` |
| B | B | concat fusion / hợp nhất đơn giản | `src/models/concat_fusion.py` |
| C | C | weighted fusion / hợp nhất có trọng số | `src/models/weighted_fusion.py` |
| D | D | SGA-Fusion, cross-attention đặc trưng nông/sâu | `src/models/attention_fusion.py` |
| E | G | uncertainty-aware dual-branch fusion | `src/models/model_g.py` |

Trong thân slide, chỉ render nhãn A–E. Mapping nội bộ `g → E` chỉ giữ trong code/comment. Tên slide E là uncertainty fusion, không phải ConvNeXtV2. Tên slide D là SGA-Fusion, không phải internal D bị gọi nhầm.

## 2. Nguyên tắc dữ liệu

- Ngưỡng chốt: MAD = 1. Giữ nguyên lý do leakage audit.
- Figshare/Chile: chỉ kiểm chứng sau khi chốt ngưỡng; không dùng để chọn ngưỡng.
- Internal test: 5 lớp, nội bộ.
- Figshare test: 4 lớp, 160 ảnh, 40 ảnh/lớp.
- Mọi số liệu slide lấy từ artifact có sẵn. Không chèn số liệu bài báo vào bảng kết quả project.
- So sánh bài báo chỉ là đối chiếu ý tưởng; không dùng kết quả bài báo làm kết quả project.

Nguồn dữ liệu:

- Figshare A–G MAD=1..6: `logs/test/figshare_all_mad_all_models_test.csv`.
- Internal A/B/C/D MAD=1: `logs/backup/mad_1/figures/clinical_metrics_evaluate_*.json`.
- Internal E slide / G thật MAD=1: `logs/backup/mad_1/g_42_local_jupyter_g/test_evaluation.json`.
- Val best-F1, epoch, params: `logs/backup/mad_1/*/best_meta.json`.
- Latency A/B/C/D: `logs/backup/mad_1/*/metrics.json`.
- Audit leakage: `logs/backup/figshare_mad_thresholds_1_to_6.csv`.

## 3. Số liệu MAD=1 dùng cho slide

Internal 5 lớp lấy từ clinical artifact để đồng nhất với bảng cũ. E lấy từ `test_evaluation.json`.

| Slide | Internal accuracy | Internal macro-F1 | Myringo F1 | Val macro-F1 | Params | Latency | Figshare accuracy | Figshare macro-F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 0,904444 | 0,905875 | 0,909091 | 0,935272 | 27,82M | 7,79 ms | 0,868750 | 0,869712 |
| B | 0,864444 | 0,868587 | 0,790419 | 0,923481 | 28,01M | 33,73 ms | 0,806250 | 0,808681 |
| C | 0,864444 | 0,868393 | 0,800000 | 0,928931 | 28,01M | 37,59 ms | 0,781250 | 0,785851 |
| D | 0,942222 | 0,942972 | 0,896552 | 0,966616 | 28,04M | 10,33 ms | 0,906250 | 0,907045 |
| E | 0,966667 | 0,966883 | 0,933333 | 0,984463 | 39,53M | có sẵn trong slide gốc | 0,887500 | 0,887303 |

Ghi chú số:

- B/C internal accuracy/F1 ở bảng trên lấy từ `clinical_metrics_evaluate_b.json` và `clinical_metrics_evaluate_c.json`; `metrics.json` của B/C có giá trị hơi khác do nguồn artifact khác. Khi render phải chọn một nguồn cho cả bảng và ghi source note rõ. Ưu tiên clinical artifact để đồng nhất cột clinical.
- Myringo F1 của B/C phải đọc `per_class_f1[3]` từ cùng artifact đã chọn; không để `None`.
- E có ROC-AUC macro 0,990883; PR-AUC macro 0,981400; Cohen kappa 0,958333.
- Không dùng latency E nếu artifact run G không có field latency. Nếu slide gốc có số latency G từ artifact khác, giữ nguyên kèm source note; nếu không có, hiện `—`.

Clinical bổ sung đã đọc được:

| Slide | ROC-AUC macro | PR-AUC macro | Cohen kappa |
|---|---:|---:|---:|
| A | 0,985883 | 0,959883 | 0,880556 |
| B | 0,974287 | 0,913499 | 0,830556 |
| C | 0,977198 | 0,940241 | 0,830556 |
| D | 0,982438 | 0,939130 | 0,927778 |
| E | 0,990883 | 0,981400 | 0,958333 |

Figshare macro-F1 theo MAD sau rename:

| MAD | A | B | C | D | E |
|---:|---:|---:|---:|---:|---:|
| 1 | 0,869712 | 0,808681 | 0,785851 | 0,907045 | 0,887303 |
| 2 | 0,845042 | 0,814432 | 0,840485 | 0,899793 | 0,861634 |
| 3 | 0,839123 | 0,798017 | 0,789534 | 0,838208 | 0,855691 |
| 4 | 0,882269 | 0,770755 | 0,820800 | 0,876218 | 0,867993 |
| 5 | 0,837354 | 0,851948 | 0,868504 | 0,880885 | 0,857841 |
| 6 | 0,625408 | 0,833417 | 0,851844 | 0,809456 | 0,894212 |

Diễn giải: MAD=1 vẫn giữ; MAD=2 là sensitivity check. D có Figshare macro-F1 cao nhất ở MAD=1, E cao nhất ở MAD=6. Không đổi ngưỡng chỉ vì MAD=6.

## 4. Phạm vi chỉnh script

File: `scripts/generate_presentation_slides.py`.

Trạng thái hiện tại: generator đã quay về A–F, có hardcode A/B/C/D/E/F. Cần chuyển sang A–E bằng mapping nội bộ `a,b,c,d,g`.

### 4.0 Phát hiện từ generator hiện tại

- Header/docstring, comment kiến trúc, titles và KPI vẫn nói A–F hoặc E/F. Đổi thành A–E theo mapping mục 1.
- Constants `INTERNAL`, `TRAIN_VAL`, `CLINICAL`, `INTERNAL_F1_4`, `PROXY_LOC` hiện có key `a..f`, không có `g`. Rebuild còn `a,b,c,d,g`.
- Slide model blocks hiện có:
  - `Mô hình A — Baseline ConvNeXt-Tiny`: giữ, label A.
  - `Mô hình B — Concat-Fusion`: giữ, label B. Đây là model B nội bộ, không phải rename.
  - `Mô hình C — Weighted-Fusion`: giữ, label C. Đây là model C nội bộ, không phải rename.
  - `Mô hình D — SGA-Fusion`: giữ, label D. Đây là model D nội bộ.
  - `Mô hình E — ConvNeXt-V2 Baseline`: xoá block này.
  - `Mô hình F — ConvNeXt-V2 Multi-Scale Spatial Fusion`: xoá block này.
  - Thêm block `Mô hình E — Uncertainty Fusion` từ internal G.
- Bảng 4.2(1) hiện 6 rows A..F. Đổi 5 rows A–E; KPI dùng D/E thay vì F; source note only `a,b,c,d,g`.
- Bảng clinical hiện 6 key. Đổi 5 key A–E; highlight nếu cần thì D hoặc E; clinical của E lấy `test_evaluation.json`.
- Ma trận nhầm hiện `_cm_models = a,b,c,d,e,f`. Đổi `a,b,c,d,g`; path ảnh `evaluate_a`, `evaluate_b`, `evaluate_c`, `evaluate_d`, và figure E sinh từ `test_evaluation.json` nếu chưa có.
- Bảng Figshare/internal theo MAD hiện 6 key. Đổi 5 key A–E; source Figshare ưu tiên `logs/test/figshare_all_mad_all_models_test.csv`; source internal 5 lớp lấy clinical artifact hoặc loader tương đương.
- Slide attention/IoU giữ internal D; label D không đổi. Không dùng proxy của E/F.
- Slide 5.1/5.2/5.3: “6 mô hình”, “A–F”, “F/E”, “thử nhiều lần cho cả A–F” → “5 mô hình”, “A–E”, “D/E”, “A–E”.
- Tài liệu tham khảo: giữ prior-art cho D và E. D: CTRL-F 2024, H-ConvNeXt–Swin 2026, FPT 2020. E: Panicker 2026, UAGF 2026, DBCANet 2026. Không viết “first”, “kiến trúc mới”, “vượt bài báo”.
- Số `486 cụm` là Kaggle, lấy từ lần chạy lại notebook 01. `799 clusters` là Figshare, từ `logs/backup/figshare_mad_thresholds_1_to_6.csv`. Không trộn hai nguồn này.

### 4.1 Mapping và constants

Dùng mapping duy nhất cho mọi bảng/title/vòng lặp:

```python
SLIDE_MODELS = (
    ("a", "A", "ConvNeXt-Tiny baseline"),
    ("b", "B", "Concat fusion"),
    ("c", "C", "Weighted fusion"),
    ("d", "D", "SGA-Fusion"),
    ("g", "E", "Uncertainty fusion"),
)
```

- Thay mọi vòng lặp model render bằng `SLIDE_MODELS`.
- Không dùng `("abcdef")`, `["a","b","c","d","e","f"]`, hoặc key `f` cho bảng slide.
- Giữ internal key `g` để đọc checkpoint/path artifact G; render label `E`.

### 4.2 Nguồn dữ liệu

- `FIGSHARE_TEST_CSV = ROOT / "logs" / "test" / "figshare_all_mad_all_models_test.csv"` là nguồn chính cho mọi bảng Figshare A–E.
- Không đọc `logs/backup/figshare_all_mad_all_models.csv` làm nguồn chính; file cũ không phản ánh artifact test hiện tại.
- `CLINICAL` cho A/B/C/D đọc `logs/backup/mad_1/figures/clinical_metrics_evaluate_{internal}.json`.
- `CLINICAL["E"]` đọc trực tiếp `logs/backup/mad_1/g_42_local_jupyter_g/test_evaluation.json`: `accuracy`, `macro_f1`, `roc_auc_macro`, `pr_auc_macro`, `cohen_kappa`, `per_class_f1`.
- `INTERNAL_F1_4["E"]` tính từ confusion matrix MAD=1 của G, không dùng số cũ `0,8947`.
- `metrics.json` của B/C khác clinical artifact. Chọn clinical artifact cho bảng accuracy/F1 và dùng `metrics.json` riêng cho latency nếu cần.

### 4.3 Tiêu đề và văn bản

Đổi nội dung render:

- “6 mô hình”, “A–F”, “A-F” → “5 mô hình”, “A–E”.
- “5 biến thể (B/C/D fusion + E/F backbone V2)” → mô tả:
  - A: baseline ConvNeXt-Tiny.
  - B: hợp nhất concatenate giữa đặc trưng nông/sâu.
  - C: hợp nhất có trọng số học được.
  - D: SGA-Fusion, cross-attention stage sâu hỏi bản đồ nông.
  - E: uncertainty fusion hai nhánh ConvNeXt + ResNet, gate theo entropy/margin/JS.
- “A làm mốc; B/C/D thử fusion, E/F thử backbone V2” → “A baseline; B concat; C weighted; D attention; E uncertainty fusion”.
- Mọi nhắc “ConvNeXtV2”, “V2 baseline”, “V2 MSF”, “model F” phải bị xoá khỏi render.
- “F1 cao nhất A–F” → dùng số thật của A–E. Internal macro-F1 cao nhất là E (0,966883); Figshare MAD=1 cao nhất là D (0,907045).
- “MAD=6: E/F …” → “MAD=6: E đạt 0,894212; A tụt xuống 0,625408; không đổi ngưỡng”.

### 4.4 Slide kiến trúc

Comment đầu script đổi thành:

```text
Kien truc slide A-E: A/B/C/D ve bang pptx shapes; E (uncertainty fusion) chen figure tu script.
```

Kiến trúc render:

- A: ConvNeXt-Tiny baseline.
- B: concat fusion đúng code `src/models/concat_fusion.py`.
- C: weighted fusion đúng code `src/models/weighted_fusion.py`.
- D: SGA-Fusion đúng code `src/models/attention_fusion.py`.
- E: uncertainty fusion đúng code `src/models/model_g.py`; nếu dùng figure có sẵn, chỉ đổi label hiển thị.

Không render block ConvNeXtV2 baseline và V2 MSF.

### 4.5 Bảng kết quả

Các slide cần đúng 5 cột A/B/C/D/E:

- Slide giới thiệu tập model.
- Slide kiến trúc/S22–S28 theo mapping mục 1.
- Slide so sánh bài báo gốc: row D SGA, row E uncertainty fusion; A/B/C là baseline/concat/weighted.
- Slide 4.2(1) internal 5 lớp.
- Slide 4.2(1b) clinical metrics A–E.
- Slide 4.2(2) Figshare MAD=1..6 A–E.
- Slide 4.2(2b)/(2c) internal MAD=1..6 A–E.
- Slide attention/IoU: internal D, label D.
- Slide đóng góp/kết luận: A–E.

### 4.6 Cảm ơn & Q&A

Không đổi, trừ khi còn text A–F cũ.

## 5. Checklist nghiệm thu

- [ ] Không còn `A–F`, `A-F`, `6 mô hình`, `ConvNeXtV2`, `V2 baseline`, `V2 MSF`, `model F` trong nội dung render.
- [ ] Không còn key `e/f` dùng cho ConvNeXtV2 trong constants; key `e` chỉ có thể là artifact thật model E cũ nếu không render, key `f` không được render.
- [ ] Mọi bảng model có đúng 5 cột A/B/C/D/E.
- [ ] Mapping render đúng: slide E = internal G, không phải ConvNeXtV2.
- [ ] Internal MAD=1 khớp bảng mục 3. Nếu chọn nguồn `metrics.json` cho B/C thay vì clinical, cập nhật cả bảng và source note.
- [ ] Figshare MAD=1..6 khớp `logs/test/...csv`.
- [ ] `INTERNAL_F1_4["E"]` được tính từ confusion matrix G, không copy số cũ.
- [ ] MAD=1 vẫn là ngưỡng được highlight.
- [ ] Source note chỉ artifact thật: `logs/backup`, `logs/test`, `src/models`.
- [ ] Slide D có citation an toàn: CTRL-F 2024, H-ConvNeXt–Swin 2026, FPT 2020.
- [ ] Slide E có citation an toàn: Panicker 2026, UAGF 2026, DBCANet 2026.
- [ ] Chạy generator thành công, không lỗi asset, title nhất quán A–E.

## 6. Lệnh đề xuất sau khi chỉnh

```powershell
Set-Location 'd:\Master Exers\Deep Learning'
& '.\.venv\Scripts\python.exe' 'scripts\generate_presentation_slides.py'
```

Sau khi chạy: mở PPTX, đối chiếu tiêu đề A–E, bảng MAD=1, bảng Figshare MAD=1..6, slide kiến trúc B/C/D/E. Nếu script in titles, kiểm tra không còn title E ConvNeXtV2 hoặc F V2 MSF.
