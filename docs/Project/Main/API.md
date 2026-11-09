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
model = ConvNeXtConcatFusion(num_classes=5, dropout=0.2, pretrained=True)
logits = model(x)  # [B, 5]
```

### Gotcha

- Chạy từ thư mục gốc `D:\Master Exers\Deep Learning` (import `src.*`, `data/`).
- `F.softmax(param, dim=0)` lỗi torch 2.11 → `torch.softmax(w.view(-1), 0)`.
- Pretrained tải lần đầu từ HF Hub.

---

| `notebooks/colab/train_colab.ipynb` | Clone branch reproducible, mount/discover dataset, prepare, smoke test, train/evaluate | Official Colab; extension dùng path đã mount |
| `notebooks/01_dataset_audit.ipynb` | Audit dữ liệu hiện hành và kiểm tra class mapping | `venv-dl` |
| `notebooks/04_train_model.ipynb` | Train A/B/C + resume (`RESUME=1`) | `venv-dl` |
| `notebooks/05_evaluate.ipynb` | Evaluate test + metrics | `venv-dl` |
| `notebooks/results_analysis.ipynb` | Loss curves + confusion matrix | `venv-dl` |

> `drive.mount()` chỉ hỗ trợ official Google Colab. VS Code/Jupyter extension không có Colab credential propagation; dùng raw dataset đã mount/copy sẵn và đặt `RAW_DATA` trực tiếp. Mỗi run phải giữ `run.log`, `config.json`, checkpoints và metrics.