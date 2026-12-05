# MetErrors — Slide, Figure và App (2026-12-05)

Ghi các lỗi gặp khi cập nhật slide/figure/app sau khi có kết quả A–F và external validation Figshare. Mỗi mục ghi triệu chứng, nguyên nhân và cách sửa đã áp dụng.

## 1. PPTX bị khóa khi sinh slide

**Triệu chứng:** `python scripts/generate_presentation_slides.py` fail:

```text
PermissionError: [Errno 13] Permission denied:
'docs\\Project\\Main\\Presentation\\slides_thuyet_trinh_de_tai6.pptx'
```

**Nguyên nhân:** file đang mở trong `POWERPNT`. Kiểm tra bằng mở file với `FileShare.None` → `LOCKED`.

**Cách sửa:** đóng file trong PowerPoint rồi chạy lại script. Để verify khi file vẫn mở, monkeypatch `Presentation.save` trong một script tạm và ghi deck ra `scratch/`. Không kill tiến trình PowerPoint, không ghi đè file đang mở.

## 2. Figure D/F mất khối `Output`/thiếu `Classifier`

**Triệu chứng:** khối cuối sát mép phải canvas (`x≈16.3`, `xlim=0..16`), side face của block 3D bị cắt; DPI tăng đơn thuần không hết.

**Nguyên nhân:** bố trí tuyến tính ngang quá dài; tăng DPI chỉ tăng số pixel, không sửa geometry.

**Cách sửa:** trong `scripts/generate_presentation_architecture_figures.py`, dời tail sang cột dọc:

```text
Fusion/Fused → LayerNorm → Classifier → Output
```

D: tail bắt đầu `x=12.15`; F: `x=12.4`. Đổi nhãn `Output / 5 classes`, tăng DPI lưu PNG từ `250` lên `320`. Kiểm tra non-white bbox không chạm mép phải.

## 3. App trỏ checkpoint/model metrics sai

**Triệu chứng:** app báo thiếu checkpoint:

```text
runs\d_42_d_42_spatial_attention_test\best.pt MISSING
```

**Nguyên nhân:** run D hiện hành nằm ở `logs/backup/mad_1/d_42_d_42_spatial_attention_test/best.pt`; `runs/d_42_d_42_spatial_attention_test` là tên cũ.

**Cách sửa:** `app/inference_d.py` dùng `RUN_DIR = ROOT / "logs" / "backup" / "mad_1" / "d_42_d_42_spatial_attention_test"` cho cả `best.pt` và `metrics.json`. Cập nhật `app/README.md` và mục API tương ứng.

## 4. Transform inference không khớp evaluation

**Triệu chứng:** app dùng `T.Resize((224,224))`, trong khi notebook/script evaluation dùng Resize 256 + CenterCrop 224 (`src.common.transforms.eval_transforms(224)`).

**Nguyên nhân:** copy transform từ notebook demo cũ, khác pipeline đánh giá chính.

**Cách sửa:** dùng trực tiếp:

```python
from src.common.transforms import eval_transforms
TRANSFORM = eval_transforms(224)
```

Smoke test: model nạp CUDA, 432 ảnh mẫu, ảnh `aom (10).jpg` dự đoán `Acute Otitis Media`, probs `(5,)`, attention `(14,14)`, overlay `(500,500)`.

## 5. Streamlit cảnh báo `use_container_width`

**Triệu chứng:** log cảnh báo参数 deprecated:

```text
Please replace `use_container_width` with `width`.
```

**Cách sửa:** đổi trong `app/streamlit_demo.py` sang `width="stretch"` cho `st.image`, `st.bar_chart`, `st.dataframe`. `py_compile` + `AppTest` sau sửa: exit `0`, exceptions `[]`.

## 6. Chrome DevTools không dùng được để verify UI

**Triệu chứng:** browser subagent fail:

```text
Could not find DevToolsActivePort for chrome at
C:\Users\PC\AppData\Local\Google\Chrome\User Data\DevToolsActivePort
```

**Nguyên nhân:** môi trường máy không bật remote debugging cho Chrome. Đã mở URL bằng `Start-Process` nhưng MCP vẫn không kết nối.

**Cách sửa:** verify headless bằng `streamlit.testing.v1.AppTest` + gọi trực tiếp `app.inference_d`. Không cố bật/tắt cấu hình Chrome ngoài phạm vi dự án.

## 7. Figshare CSV cũ chỉ có A–D

**Triệu chứng:** `figshare_bestpt_metrics_mad_1_to_6.csv` có 24 dòng, chỉ model `a,b,c,d`. Slide không điền được E/F.

**Nguyên nhân:** script đánh giá gốc `scripts/eval_figshare.py` chỉ xây 4 model class.

**Cách sửa:** thêm:

- `scripts/eval_figshare_mad1_all.py` — A–F tại MAD=1.
- `scripts/eval_figshare_all_mad_all_models.py` — A–F cho MAD=1..6.

Không ghi đè CSV cũ. Output mới: `logs/backup/figshare_all_mad_all_models.csv` và `runs/local_reports/figshare_all_mad_all_models.json`. `generate_presentation_slides.py` đọc cả CSV mới.

