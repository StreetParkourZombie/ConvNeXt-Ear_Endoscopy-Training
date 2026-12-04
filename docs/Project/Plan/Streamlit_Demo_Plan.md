# Plan — App Streamlit demo inference Model D

**Mục tiêu:** thay notebook `notebooks/jupiter/test/04_demo_inference_visualization.ipynb` bằng app web chạy local. Khi thuyết trình: mở 1 tab, upload ảnh hoặc chọn ảnh mẫu, thấy dự đoán + xác suất + bản đồ chú ý ngay. Không phải chạy cell từng bước.

**Phạm vi:** demo inference Model D (SGA-Fusion). Không train lại. Không đổi checkpoint, log, notebook, source model.

---

## 1. Dữ liệu kiểm chứng trước khi code

| Mục | Giá trị đã kiểm | Nguồn |
|---|---|---|
| Checkpoint D | `runs/d_42_d_42_spatial_attention_test/best.pt` (112,206,907 bytes) | [run dir](file:///D:/Master%20Exers/Deep%20Learning/runs/d_42_d_42_spatial_attention_test/best.pt) |
| Kết quả D | Accuracy `0.942222`, macro-F1 `0.942972` | `logs/05_compare_runs.log`, slide 4.2 (1) |
| 5 lớp | Lấy từ `src/common/dataset.py` → `CLASSES`. Không hardcode lại trong app. | [dataset.py](file:///D:/Master%20Exers/Deep%20Learning/src/common/dataset.py) |
| Split dùng cho ảnh mẫu | `data/processed_kaggle/images/test/<class>` | `logs/01_preprocessing_and_split.log`: train 2100 / val 450 / test 450 |
| Transform | `Resize((224,224))` → `ToTensor()` → `Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])` | notebook demo cell 5 |
| Attention | hook `model.cross_attn`, output `[1] = [B,196]`, reshape `14×14`, resize `224×224`, overlay `jet`, alpha `0.5` | notebook demo cell 5, 9, 11 |
| Device | `cuda` nếu có, else `cpu` | `Environment.md` RTX 4050 6GB |
| Dependency | `torch`, `timm`, `Pillow`, `numpy`, `matplotlib` đã có. **Streamlit chưa cài.** | kiểm tra bằng `.venv\Scripts\python.exe` |

> Attention map = trọng số cross-attention. Không phải bằng chứng định vị tổn thương. App phải hiện cảnh báo này ngay cạnh heatmap.

---

## 2. Cấu trúc file đề xuất

```text
D:\Master Exers\Deep Learning\
├── app\
│   ├── streamlit_demo.py      # UI + page config + layout
│   ├── inference_d.py         # load model, predict_with_attention, transform
│   └── README.md              # cách chạy, ảnh mẫu, cảnh báo
├── .streamlit\
│   └── config.toml            # theme HUFLIT, server.headless=false
└── docs\Project\Plan\
    └── Streamlit_Demo_Plan.md # file này
```

Không sửa `src/models/*.py`, `src/train.py`, `src/evaluate.py`, logs, notebooks.

---

## 3. Thiết kế app

### 3.1 Layout trình chiếu

```text
┌──────────────────────────────────────────────────────────────┐
│ Header: Demo phân loại ảnh nội soi tai — Model D SGA-Fusion   │
│ Badge: Device: cuda | Checkpoint OK | 5 lớp                   │
├──────────────┬───────────────────────────────────────────────┤
│ Sidebar      │ Main                                          │
│ - Chọn ảnh   │ KPI: Accuracy 94,22% | Macro-F1 0,943          │
│   mẫu /      │      Params 28,04M | Latency tham khảo         │
│   Upload     │ [Ảnh gốc] [Xác suất 5 lớp] [Attention overlay] │
│ - Chọn lớp   │ Cảnh báo: attention ≠ vị trí tổn thương        │
│ - Nút reset  │ Bảng xác suất đầy đủ 5 lớp                     │
└──────────────┴───────────────────────────────────────────────┘
```

### 3.2 Chế độ ảnh

1. **Ảnh mẫu từ test:** quét `data/processed_kaggle/images/test/<class>/*.jpg|jpeg|png`, lấy 1 ảnh đầu mỗi lớp. Hiện nhãn thật.
2. **Upload ảnh:** `st.file_uploader(..., type=["jpg","jpeg","png"])`. Đọc bytes → `Image.open(BytesIO(...)).convert("RGB")`.
3. Không cần nhập path tay. Tránh lỗi path khi thuyết trình.

### 3.3 Kết quả hiển thị

- `st.image` ảnh gốc.
- `st.bar_chart` hoặc `st.dataframe` xác suất 5 lớp. Highlight top-1.
- Overlay attention: resize `14×14` → `224×224`, cmap `jet`, alpha `0.5`.
- Dòng chữ cố định: `Attention map chỉ cho thấy vùng mô hình chú ý; chưa xác nhận vị trí tổn thương.`

---

## 4. Logic inference — copy từ notebook, gom vào module

`app/inference_d.py`:

```python
from pathlib import Path
import torch
from PIL import Image
import torchvision.transforms as T

from src.common.dataset import CLASSES
from src.models.attention_fusion import ConvNeXtSpatialAttentionFusion

ROOT = Path(__file__).resolve().parents[1]
CKPT = ROOT / "runs" / "d_42_d_42_spatial_attention_test" / "best.pt"

TRANSFORM = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]),
])

def load_model():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = ConvNeXtSpatialAttentionFusion(
        num_classes=len(CLASSES), dropout=0.2, pretrained=False
    ).to(device)
    ckpt = torch.load(CKPT, map_location=device)
    state = ckpt.get("state_dict", ckpt.get("model", ckpt))
    stripped = {k.replace("module.", "", 1): v for k, v in state.items()}
    model.load_state_dict(stripped)
    model.eval()
    return model, device

def predict_with_attention(model, device, image: Image.Image):
    img = image.convert("RGB")
    x = TRANSFORM(img).unsqueeze(0).to(device)
    captured = []

    def hook(module, inputs, output):
        captured.append(output[1].detach())

    handle = model.cross_attn.register_forward_hook(hook)
    try:
        with torch.no_grad():
            logits = model(x)
            probs = torch.softmax(logits, dim=1)[0].cpu().numpy()
    finally:
        handle.remove()

    if not captured:
        raise RuntimeError("Không lấy được attention map từ model.cross_attn")

    pred_idx = int(probs.argmax())
    attn = captured[0][0].float().cpu().numpy().reshape(14, 14)
    return CLASSES[pred_idx], probs, attn, img
```

`app/streamlit_demo.py`:

- Thêm `ROOT` vào `sys.path` trước khi import `src.*`.
- `@st.cache_resource` cho `load_model()` — load 112MB 1 lần.
- `@st.cache_data` cho danh sách ảnh mẫu.
- Mỗi lần đổi ảnh: gọi `predict_with_attention`; không cache kết quả ảnh upload.
- Nút `Rerun` của Streamlit đủ để reset; không cần state phức tạp.

---

## 5. Dependency & lệnh chạy

Cài:

```powershell
Set-Location 'D:\Master Exers\Deep Learning'
.venv\Scripts\python.exe -m pip install streamlit
```

Chạy:

```powershell
Set-Location 'D:\Master Exers\Deep Learning'
$env:PYTHONIOENCODING='utf-8'
.venv\Scripts\python.exe -m streamlit run app\streamlit_demo.py --server.port 8501
```

Mở: `http://localhost:8501`

> Không dùng Python 3.14 hệ thống — thiếu torch. Không bật `--pretrained`; checkpoint đã train từ đầu.

---

## 6. Thứ tự triển khai

| Gate | Việc | Điều kiện đạt |
|---|---|---|
| P0 | Tạo `app/`, `.streamlit/`, copy logic từ notebook | `inference_d.py` import được `src.common.dataset` và `src.models.attention_fusion` |
| P1 | Cài streamlit vào `.venv` | `.venv\Scripts\python.exe -c "import streamlit; print(streamlit.__version__)"` chạy OK |
| P2 | Load checkpoint | App hiện `Device`, `Checkpoint OK`, `5 lớp`, không lỗi `state_dict` |
| P3 | Ảnh mẫu | 5 lớp đều có ảnh; mỗi ảnh trả logits `[5]`, softmax tổng ≈ 1 |
| P4 | Upload + attention | Upload 1 ảnh bất kỳ → ảnh gốc, biểu đồ xác suất, overlay `14×14 → 224×224` hiện đủ |
| P5 | Presentation polish | Sidebar gọn, KPI đúng slide, cảnh báo attention luôn visible, font/theme dễ đọc trên máy chiếu |
| P6 | Smoke test trước thuyết trình | Chạy lệnh ở mục 5, mở `localhost:8501`, thử 1 ảnh mẫu + 1 upload, không lỗi console |

---

## 7. Kiểm tra nghiệm thu

- [x] `streamlit run app\streamlit_demo.py` khởi động không lỗi (đã chạy thử cổng 8502; cổng 8501 bận).
- [x] Không dùng file network/HF/pretrained khi chạy demo.
- [x] Không sửa checkpoint, log, notebook, model source.
- [x] 5 lớp lấy từ `CLASSES`, không hardcode tên lớp trong UI.
- [x] Checkpoint load qua `state_dict` / `model` fallback, có strip prefix `module.`.
- [x] Dự đoán top-1 + xác suất hiển thị đúng thứ tự `CLASSES`.
- [x] Attention reshape đúng `14×14`, resize `224×224`, overlay không lệch ảnh.
- [x] Hiện câu cảnh báo: attention map không phải localization đã xác thực.
- [x] Ảnh lỗi/ảnh không phải ảnh → hiện error trong app, không crash.
- [ ] Sau lần load đầu, mỗi lần đổi ảnh phản hồi nhanh trên RTX 4050; đo thực tế khi smoke test, không ghi con số ảo.

---

## 8. Rủi ro & xử lý

| Rủi ro | Xử lý |
|---|---|
| Streamlit chưa cài | Cài bằng `.venv` theo mục 5; không cài vào Python 3.14 |
| Checkpoint bị move | App kiểm tra `CKPT.is_file()`, hiện đường dẫn mong đợi |
| Class order lệch | Import `CLASSES` từ `src/common/dataset.py` |
| `state_dict` có prefix `module.` | Strip prefix trước `load_state_dict` |
| VRAM 6GB | Chỉ load 1 model D, dùng `@st.cache_resource`; không load A/B/C cùng lúc |
| Attention bị hiểu nhầm là vị trí bệnh | Đặt warning cạnh overlay + trong `README.md` |
| Máy chiếu/font nhỏ | Dùng `layout="wide"`, KPI lớn, sidebar gọn |
| Streamlit rerun load lại model | Dùng cache resource; không tạo model trong callback |

---

## 9. Không làm trong plan này

- Không thêm chấm IoU/Dice — dataset không có mask/bbox.
- Không thêm so sánh A/B/C trên web — notebook demo chỉ có Model D.
- Không train thêm seed, không đổi MAD threshold, không rebuild dataset.
- Không gọi attention map là “defect localization” hay “xác nhận vị trí tổn thương”.
- Không đẩy checkpoint `.pt` lên Git.

---

## 10. Sau khi xong

Cập nhật [Document_Indexing.md](file:///D:/Master%20Exers/Deep%20Learning/docs/Project/Main/Document_Indexing.md) và [API.md](file:///D:/Master%20Exers/Deep%20Learning/docs/Project/Main/API.md): thêm mục “Streamlit demo” với lệnh chạy và link `app/README.md`.
