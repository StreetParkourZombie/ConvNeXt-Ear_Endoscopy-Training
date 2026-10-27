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

- Đọc `datasets/FigShare/data/Datos/**` (880 ảnh).
- MD5 dedupe → cluster near-dup (MAD<6, thumbnail 64×64) → 1 đại diện/nhóm.
- Split theo nhóm 70/15/15 (seed 42), copy vào `data/processed/images/{train,val,test}/<class>/`.
- Ghi `data/processed/splits.csv` + `prepare_report.md`.

### Output

| File | Ý nghĩa |
|---|---|
| `data/processed/images/*` | ảnh sạch |
| `data/processed/splits.csv` | `split,class,file,src_split,group` |
| `data/processed/prepare_report.md` | báo cáo số liệu |

## 2. `scripts/audit_dataset.py`

```
python scripts/audit_dataset.py
```

Audit Figshare + ENTRep → `docs/Project/Audit/dataset_audit.md` (trùng lặp, leak, phân bố lớp).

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
from models.baseline import ConvNeXtBaseline
from models.concat_fusion import ConvNeXtConcatFusion
from models.weighted_fusion import ConvNeXtWeightedFusion

model = ConvNeXtConcatFusion(num_classes=4, dropout=0.2, pretrained=True)
logits = model(x)  # [B, 4]
```

### Gotcha

- Chạy từ thư mục gốc `D:\Master Exers\Deep Learning` (import `src.*`, `data/`).
- `F.softmax(param, dim=0)` lỗi torch 2.11 → `torch.softmax(w.view(-1), 0)`.
- Pretrained tải lần đầu từ HF Hub.

---

## 8. Notebooks (`notebooks/`)

| File | Nội dung | Kernel |
|---|---|---|
| `01_dataset_audit.ipynb` | Audit Figshare + ENTRep | `venv-dl` |
| `02_prepare_data.ipynb` | Dedupe + cluster + split 70/15/15 | `venv-dl` |
| `03_backbone_probe.ipynb` | Probe shapes ConvNeXt-Tiny | `venv-dl` |
| `04_train_model.ipynb` | Train A/B/C + resume (`RESUME=1`) | `venv-dl` |
| `05_evaluate.ipynb` | Evaluate test + metrics | `venv-dl` |
| `results_analysis.ipynb` | Loss curves + confusion matrix | `venv-dl` |

> Toàn bộ notebook pin kernel `venv-dl` (Python 3.11 venv). Mọi notebook tự tìm root qua hardcoded fallback `Path(r"D:\Master Exers\Deep Learning")` — không phụ thuộc cwd kernel.