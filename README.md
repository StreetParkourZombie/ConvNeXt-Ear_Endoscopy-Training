# Deep Learning — Đề tài 6: ConvNeXt-Tiny + Multi-Scale Feature Fusion

Phân loại ảnh nội soi tai (4 lớp) với ConvNeXt-Tiny pretrained, cải tiến bằng hợp nhất đặc trưng đa tỉ lệ.
Môn IT252DLNA — Học sâu và ứng dụng (Thạc sĩ CNTT HUFLIT).

## Cài đặt

```powershell
uv venv .venv --python 3.11
.venv\Scripts\activate
uv pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
uv pip install timm pandas pillow scikit-learn matplotlib tqdm
```

## Chạy

```powershell
# 1. Kiểm tra shape backbone
.venv\Scripts\python.exe -m src.probe_backbone

# 2. Train cả 3 thí nghiệm + evaluate
.venv\Scripts\python.exe scripts\run_all.py

# hoặc từng cái:
.venv\Scripts\python.exe -m src.train --model a --seed 42
.venv\Scripts\python.exe -m src.train --model b --seed 42
.venv\Scripts\python.exe -m src.train --model c --seed 42
.venv\Scripts\python.exe -m src.evaluate --model a --seed 42
```

## Cấu trúc

```
data/processed/images/{train,val,test}/<class>/   # dataset sạch (510 ảnh, split theo nhóm near-dup)
src/common/      # dataset, transforms, metrics
src/models/      # baseline (a), concat_fusion (b), weighted_fusion (c)
src/train.py     # training loop chung, chọn checkpoint theo val macro-F1
src/evaluate.py  # đánh giá test + latency + params
runs/<model>_<seed>/  # best.pt + history.json + test_result.json
docs/Project/Plan/PLAN.md          # plan chi tiết
docs/Project/Audit/dataset_audit.md# audit dataset
docs/Project/About/                # đề tài, danh sách lớp
```