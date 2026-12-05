# Demo Streamlit — Model D (SGA-Fusion)

App web chạy local, thay notebook `notebooks/jupiter/test/04_demo_inference_visualization.ipynb`.

## Chạy

Cách dễ nhất: chạy `app\run_demo.bat`.

Hoặc chạy tay từ project root:

```powershell
Set-Location 'D:\Master Exers\Deep Learning'
$env:PYTHONIOENCODING='utf-8'
.venv\Scripts\python.exe -m streamlit run app\streamlit_demo.py --server.port 8501
```

Mở `http://localhost:8501`.

> Dùng `.venv\Scripts\python.exe`. Lệnh `python -m streamlit ...` dùng Python hệ thống, thiếu `torch`.
> Không bật `--pretrained`; checkpoint đã train từ đầu. App không tải weights từ mạng.

## Dùng

- **Ảnh mẫu từ tập test:** chọn lớp rồi chọn ảnh. Ảnh lấy từ `data/processed_kaggle/images/test/<lớp>`, hiện nhãn thật.
- **Upload ảnh:** chọn file JPG/JPEG/PNG. Không cần sửa path.
- Kết quả: nhãn dự đoán, độ tin cậy top-1, xác suất 5 lớp, bản đồ chú ý.
- KPI (Accuracy, Macro-F1, Params, Latency) đọc từ `runs/d_42_d_42_spatial_attention_test/metrics.json`.

> **Cảnh báo:** bản đồ chú ý chỉ cho thấy vùng mô hình chú ý; chưa xác nhận vị trí tổn thương. Không dùng làm bằng chứng định vị bệnh.

## Cấu trúc

| File | Vai trò |
|---|---|
| `app/streamlit_demo.py` | UI đơn giản, sidebar, kết quả dự đoán |
| `app/inference_d.py` | Nạp checkpoint, transform, dự đoán, hook attention, overlay |
| `app/run_demo.bat` | Chạy app bằng đúng `.venv` |
| `.streamlit/config.toml` | Cổng 8501 |

## Ghi chú kỹ thuật

- 5 lớp lấy từ `CLASSES` trong `src/common/dataset.py`.
- Checkpoint: `logs/backup/mad_1/d_42_d_42_spatial_attention_test/best.pt` (MAD=1, khớp slide/README).
- KPI đọc từ `logs/backup/mad_1/d_42_d_42_spatial_attention_test/metrics.json`.
- Transform inference dùng `src.common.transforms.eval_transforms(224)` (Resize 256 + CenterCrop 224) — khớp notebook đánh giá.
- Attention: hook `model.cross_attn`, flatten `196` → `14×14`, resize `224×224`, cmap `jet`, alpha `0.5`.
- Model nạp 1 lần nhờ `@st.cache_resource`; danh sách ảnh và metrics nhờ `@st.cache_data`.
