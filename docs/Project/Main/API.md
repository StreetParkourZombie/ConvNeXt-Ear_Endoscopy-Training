# 📚 API REFERENCE — ĐỀ TÀI 6: CONVNEXT-TINY + FUSION

**Cập nhật:** 2026-10-27 01:35 GMT+7

Không có HTTP API. "API" ở đây là **giao diện dòng lệnh** + module public của pipeline.

---

## 1. `scripts/prepare_data.py`

### Signature

```
python scripts/prepare_data.py
```

### Chức năng

- Đọc raw Kaggle Otoscopic Image Dataset (5 lớp), sau đó tạo dataset chuẩn hóa trong `data/processed_kaggle/images/{train,val,test}/<class>/`.
- MD5 dedupe → cluster near-dup → group split 70/15/15 (seed 42).
- Ghi `data/processed_kaggle/splits.csv` + `prepare_report.md`.
- Raw dataset không commit; đường dẫn nhận qua `--data-root` hoặc biến `OTOSCOPE_DATA_ROOT`.

### Output

| File | Ý nghĩa |
|---|---|
| `data/processed_kaggle/images/*` | ảnh đã chuẩn hóa |
| `data/processed_kaggle/splits.csv` | `split,class,file,group` |
| `data/processed_kaggle/prepare_report.md` | báo cáo số liệu |

Audit dataset hiện hành: `scripts/prepare_data_kaggle.py` tạo `data/processed_kaggle/prepare_report.md`. Audit Figshare/ENTRep cũ chỉ giữ làm tài liệu tham khảo lịch sử.

## 3. `src/probe_backbone.py`

```
.venv\Scripts\python.exe -m src.probe_backbone
```

In shapes stem/stages/forward_features của `convnext_tiny` theo timm version đang cài.

## 4. `src/train.py` — training loop chung

```
.venv\Scripts\python.exe -m src.train --model {a|b|c} [options]
```

### Tham số

| Flag | Default | Ý nghĩa |
|---|---|---|
| `--model` | bắt buộc | a=baseline, b=concat, c=weighted |
| `--epochs` | 50 | số epoch tối đa |
| `--batch` | 16 | batch size |
| `--lr` | 1e-4 | learning rate |
| `--wd` | 5e-4 | weight decay |
| `--warmup` | 5 | epoch warmup |
| `--seed` | 42 | random seed |
| `--patience` | 10 | early stop |
| `--img` | 224 | image size |
| `--workers` | 2 | dataloader workers |
| `--tag` | "" | tag run |
| `--resume` | — | tiếp tục từ `last.pt` thay vì train mới |
| `--pretrained` | tắt | bật ImageNet weights; mặc định train from scratch |

### Output (runs/<model>_<seed>[/_<tag>]/)

- `best.pt` — checkpoint theo val macro-F1
- `last.pt` — state mới nhất: weights + optimizer + scheduler + epoch (để `--resume`)
- `history.json` — epoch logs
- `progress.json` — epoch, best F1, patience_left, lr (cập nhật mỗi epoch)
- `config.json` — hyperparams
- `best_meta.json` — thông tin best

## 5. `src/evaluate.py`

```
.venv\Scripts\python.exe -m src.evaluate --model {a|b|c} [--seed 42]
```

Đánh giá test: accuracy, macro-F1, per-class P/R, confusion matrix, params, latency (batch 1, 100 lần). Ghi `runs/<model>_<seed>/test_result.json`.

## 6. `scripts/run_all.py` / `scripts/autorun_bc.py`

- `run_all.py`: train a→b→c rồi evaluate cả 3.
- `autorun_bc.py`: chờ `runs/a_42/history.json` tồn tại → train b, c → evaluate cả 3. (Dùng khi train A đang chạy nền.)

## 7. Model API (Python)

```python
model = ConvNeXtConcatFusion(num_classes=5, dropout=0.2, pretrained=False)
logits = model(x)  # [B, 5]
```

### Gotcha

- Chạy từ thư mục gốc `D:\Master Exers\Deep Learning` (import `src.*`, `data/`).
- `F.softmax(param, dim=0)` lỗi torch 2.11 → `torch.softmax(w.view(-1), 0)`.
- Pretrained tải lần đầu từ HF Hub.

---

## 8. Danh mục Notebooks

### 8.1 Jupyter Notebook chạy Local (`notebooks/jupiter/`)
Tối ưu cho tài nguyên máy trạm (RTX 4050 6GB VRAM, `num_workers=0`, kernel `venv-dl`, gọi trực tiếp module `src/`):
- `notebooks/jupiter/00_setup_and_audit.ipynb`: Kiểm tra GPU/CPU/RAM, audit và cấu hình đường dẫn dataset.
- `notebooks/jupiter/01_data_preprocessing.ipynb`: Tiền xử lý, lọc near-duplicate, chia split 70/15/15 và augment offline an toàn.
- `notebooks/jupiter/02_backbone_probe.ipynb`: Phân tích kiến trúc ConvNeXt-Tiny, kích thước feature map các tầng.
- `notebooks/jupiter/03_train_models.ipynb`: Huấn luyện tuần tự hoặc độc lập Model A, B, C hỗ trợ resume.
- `notebooks/jupiter/04_evaluate.ipynb`: Nạp checkpoint `best.pt`, tính confusion matrix (`ConfusionMatrixDisplay`), Accuracy, Macro-F1.
- `notebooks/jupiter/05_compare_runs.ipynb`: Bảng tổng hợp so sánh hiệu năng các model A, B, C và xuất báo cáo.

### 8.2 Google Colab Notebooks (`notebooks/colab/`)
- `notebooks/colab/00_setup_and_audit.ipynb` đến `05_compare_runs.ipynb`: Đồng bộ style môn học, hỗ trợ Google Drive mount và GPU Colab (T4/V100).
- `notebooks/colab/train_colab.ipynb`: Pipeline train trọn gói trên cloud.

> Lưu ý: Khi nạp `state_dict` cho model trong evaluation hoặc inference, sử dụng helper trích xuất tự động `ckpt.get("state_dict", ckpt.get("model", ckpt))` và gọt tiền tố `module.` để tương thích mọi checkpoint.