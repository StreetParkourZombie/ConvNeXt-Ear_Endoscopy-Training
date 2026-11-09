# METRICS - KET QUA THUC NGHIEM A/B/C

**Cap nhat:** 2026-11-09
**Trang thai:** Chua co ket qua train/evaluate Kaggle chinh thuc.

> Moi ket qua chinh phai duoc sinh tu `data/processed_kaggle/` va luu trong `runs/`. So lieu Figshare cu khong dung lam ket qua chinh.

## 1. Giao thuc danh gia

- Dataset: Kaggle Otoscopic Image Dataset, 5 lop.
- Split: group-aware train/val/test = 70/15/15, seed 42.
- Checkpoint: chon theo validation macro-F1; test chi chay sau khi chot checkpoint.
- Metrics bat buoc: accuracy, macro-F1, weighted-F1, per-class precision/recall/F1, confusion matrix, parameter count, latency.

## 2. Mo hinh

| Model | Mo ta | Muc dich |
|---|---|---|
| A - Baseline | ConvNeXt-Tiny, classifier tren stage cuoi | Baseline |
| B - Concat | Fusion stage 2/3/4 bang phep noi | Kiem tra loi ich multi-scale |
| C - Weighted | Fusion stage 2/3/4 voi trong so hoc duoc | Kiem tra co che cai tien |

## 3. Bang ket qua chinh

Dien tu `runs/<model>_<seed>/test_result.json` sau khi chay:

| Model | Params | Val macro-F1 | Test accuracy | Test macro-F1 | Test weighted-F1 | Latency |
|---|---:|---:|---:|---:|---:|---:|
| A - Baseline | pending | pending | pending | pending | pending | pending |
| B - Concat | pending | pending | pending | pending | pending | pending |
| C - Weighted | pending | pending | pending | pending | pending | pending |

## 4. Phan tich

- So sanh chinh: `macro-F1(B) - macro-F1(A)` va `macro-F1(C) - macro-F1(A)`.
- Neu fusion khong vuot baseline, ghi nhan ket qua am va phan tich nguyen nhan.
- Neu ket qua chenh lech nho, dung them 3 seed de bao cao mean +/- std.
- Phan tich rieng AOM va cac lop kho bang per-class recall, confusion matrix.
- Khong ket luan tu test neu test da duoc dung de chon hyperparameter.

## 5. Artifact bat buoc moi run

`runs/<model>_<seed>/` can co `run.log`, `config.json`, `best.pt`, `last.pt`, `history.json`, `test_result.json`, confusion matrix va classification report.

## 6. Lenh tham chieu

```powershell
python scripts/prepare_data_kaggle.py --raw-root <KAGGLE_RAW_ROOT> --output-root data/processed_kaggle
python -m src.train --data-root data/processed_kaggle/images --model baseline --seed 42
python -m src.evaluate --data-root data/processed_kaggle/images --model baseline --run-dir runs/baseline_42
```
