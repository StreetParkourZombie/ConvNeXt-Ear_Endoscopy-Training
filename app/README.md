# Demo Streamlit — năm mô hình A/B/C/D/E theo slide

App web chạy local. A/B/C/D/E là tên hiển thị theo slide; checkpoint internal tương ứng a/b/c/d/g.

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

- Sidebar **Chọn mô hình**: A ConvNeXt baseline, B concat fusion, C weighted fusion, D SGA-Fusion, E uncertainty fusion.
- Sidebar **Chọn ảnh**: mẫu từ `data/processed_kaggle/images/test/<lớp>` hoặc upload JPG/JPEG/PNG.
- **Cách xem thông tin mô hình chú ý** đổi theo model:
  - A/B/C/E: Grad-CAM, saliency sau huấn luyện. Baseline/fusion dùng GAP hoặc tổng đặc trưng, không có cross-attention native.
  - D: cross-attention native 14x14 từ `model.cross_attn` hoặc Grad-CAM.
  - E: Grad-CAM hoặc bảng gate weights/uncertainty/JS disagreement. Không có cross-attention native.
- Kết quả: nhãn dự đoán, xác suất top-1, xác suất 5 lớp, bản đồ/trọng số tương ứng.
- KPI lấy từ artifact MAD=1 trong `logs/backup/mad_1`; internal g fallback sang `test_evaluation.json`.

> **Cảnh báo:** Grad-CAM/cross-attention/độ bất định chỉ để quan sát hành vi mô hình. Chưa xác nhận vị trí tổn thương. Không dùng làm bằng chứng định vị bệnh.

## Cấu trúc

| File | Vai trò |
|---|---|
| `app/streamlit_demo.py` | UI, chọn model, chọn ảnh, chọn chế độ giải thích |
| `app/inference.py` | Nạp checkpoint, dự đoán, hook attention/Grad-CAM, overlay |
| `app/inference_d.py` | Wrapper tương thích cho script cũ của model D |
| `app/run_demo.bat` | Chạy app bằng đúng `.venv` |
| `.streamlit/config.toml` | Cổng 8501 |

## Ghi chú kỹ thuật

- 5 lớp lấy từ `CLASSES` trong `src/common/dataset.py`.
- Checkpoint MAD=1:
  - A: `logs/backup/mad_1/a_42_local_jupyter_a/best.pt`.
  - B: `logs/backup/mad_1/b_42_local_jupyter_b/best.pt`.
  - C: `logs/backup/mad_1/c_42_local_jupyter_c/best.pt`.
  - D: `logs/backup/mad_1/d_42_d_42_spatial_attention_test/best.pt`.
  - E: `logs/backup/mad_1/g_42_local_jupyter_g/best.pt`.
- Transform inference dùng `src.common.transforms.eval_transforms(224)`.
- Attention native của D: flatten `196` → `14×14`, mean qua 4 heads, resize, cmap `jet`, alpha `0.5`.
- Grad-CAM: feature map cuối của backbone chính, trọng số là global-average gradient, ReLU, resize về ảnh, cmap `jet`, alpha `0.5`.
- E dùng `_gated_features(..., return_aux=True)` để lấy gate weights và uncertainty; JS disagreement lấy từ `aux`.
- Model nạp theo internal key nhờ `@st.cache_resource`; danh sách ảnh và KPI nhờ `@st.cache_data`.
