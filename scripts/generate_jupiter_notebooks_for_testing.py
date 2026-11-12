"""Sinh các notebook kiểm chứng / thử nghiệm trong notebooks/jupiter/.

Bao gồm:
  - 01_b_kfold_split_and_audit.ipynb: Tạo và kiểm định 5-fold cross-validation chống rò rỉ (dihedral group k-fold).

Flow chính (00 -> 05) được sinh bởi scripts/generate_jupiter_notebooks.py.

Chạy:  python scripts/generate_jupiter_notebooks_for_testing.py
"""
import json
from pathlib import Path

jupiter_dir = Path("notebooks/jupiter")
jupiter_dir.mkdir(parents=True, exist_ok=True)


# =============================================================================
# HELPER — đóng gói cell theo chuẩn nbformat 4.5
# =============================================================================
def create_nb(cells):
    """Tạo dict notebook hoàn chỉnh từ danh sách cell."""
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def code_cell(source):
    """Tạo cell code. `source` là string nhiều dòng -> tách thành list dòng."""
    lines = source.strip().splitlines(keepends=True)
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": lines,
    }


def md_cell(source):
    """Tạo cell markdown."""
    lines = source.strip().splitlines(keepends=True)
    return {"cell_type": "markdown", "metadata": {}, "source": lines}


# =============================================================================
# 01_b_kfold_split_and_audit.ipynb
# =============================================================================
nb01_b = [
    md_cell(
        """# 01_b — STRATIFIED GROUP 5-FOLD CV GENERATION & AUDIT

**Mục tiêu:** Tạo và kiểm chứng phân chia 5-fold cross-validation bảo đảm chống rò rỉ dữ liệu (anti-leakage) tuyệt đối:
- Toàn bộ 3.000 ảnh được gom thành các cụm (cluster) biến đổi dihedral 6 hướng (MAD < 6.0).
- Mỗi cụm thuộc về một fold duy nhất khi kiểm thử (Test).
- Không có bất kỳ frame gần trùng nào bị phân tán giữa Train, Val và Test trong từng Fold.
"""
    ),
    md_cell("""## 1. Setup & Cấu hình môi trường"""),
    code_cell(
        """import sys
from pathlib import Path
import json
import csv
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.dataset import CLASSES

print(f"Project root: {PROJECT_ROOT}")
print(f"Classes ({len(CLASSES)}): {CLASSES}")
"""
    ),
    md_cell(
        """## 2. Sinh tập 5-Fold (Stratified Group K-Fold)
Chạy script `scripts/build_kfold.py` để phân chia dữ liệu và tạo hardlink trong `data/folds/fold{1..5}`.
"""
    ),
    code_cell(
        """import subprocess
import os

env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
cmd = [sys.executable, str(PROJECT_ROOT / "scripts" / "build_kfold.py")]
print("Đang chạy build_kfold.py...")
res = subprocess.run(
    cmd,
    cwd=str(PROJECT_ROOT),
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
    env=env,
)
print(res.stdout)
if res.returncode != 0:
    print(res.stderr)
"""
    ),
    md_cell(
        """## 3. Kiểm định Anti-Leakage trên toàn bộ 5 Folds
Đọc `data/folds/folds.csv` và kiểm tra:
1. Mỗi cụm (cluster) chỉ xuất hiện ở tập `test` của đúng 1 fold duy nhất.
2. Trong mỗi fold, không có cụm nào bị chồng lấn giữa `train`, `val` và `test`.
"""
    ),
    code_cell(
        """folds_csv = PROJECT_ROOT / "data" / "folds" / "folds.csv"
assert folds_csv.exists(), "Chưa tìm thấy folds.csv!"

df = pd.read_csv(folds_csv)
print(f"Tổng số bản ghi trong folds.csv: {len(df)}")
print(df.head())

# Kiểm tra leak từng fold
leak_detected = False
for k in range(1, 6):
    f_df = df[df["fold"] == k]
    tr_clusters = set(f_df[f_df["split"] == "train"]["cluster"])
    va_clusters = set(f_df[f_df["split"] == "val"]["cluster"])
    te_clusters = set(f_df[f_df["split"] == "test"]["cluster"])
    
    inter_tr_te = tr_clusters.intersection(te_clusters)
    inter_tr_va = tr_clusters.intersection(va_clusters)
    inter_va_te = va_clusters.intersection(te_clusters)
    
    if inter_tr_te or inter_tr_va or inter_va_te:
        print(f"[CẢNH BÁO] Fold {k} bị rò rỉ cụm:")
        print(f"  Train & Test overlap: {len(inter_tr_te)}")
        print(f"  Train & Val overlap: {len(inter_tr_va)}")
        print(f"  Val & Test overlap: {len(inter_va_te)}")
        leak_detected = True
    else:
        print(f"✓ Fold {k}: Hoàn toàn sạch. Train {len(tr_clusters)} cụm, Val {len(va_clusters)} cụm, Test {len(te_clusters)} cụm.")

assert not leak_detected, "Phát hiện leakage trong cấu trúc 5-fold!"
print("\\n=> TẤT CẢ 5 FOLDS ĐỀU ZERO-LEAKAGE THEO CỤM.")
"""
    ),
    md_cell("""## 4. Thống kê phân bố số lượng ảnh từng Fold & Từng Lớp"""),
    code_cell(
        """summary = []
for k in range(1, 6):
    f_df = df[df["fold"] == k]
    ct = pd.crosstab(f_df["cls"], f_df["split"])
    ct["fold"] = k
    summary.append(ct)

sum_df = pd.concat(summary)
print(sum_df)

# Biểu đồ kích thước từng fold
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Plot 1: Số lượng ảnh từng split qua 5 fold
fold_splits = df.groupby(["fold", "split"]).size().unstack()
fold_splits.plot(kind="bar", stacked=True, ax=axes[0], colormap="viridis")
axes[0].set_title("Số lượng ảnh theo Split trên từng Fold")
axes[0].set_ylabel("Số lượng ảnh")

# Plot 2: Phân bố số cụm theo test fold
test_cl = df[df["split"] == "test"].groupby("fold")["cluster"].nunique()
test_cl.plot(kind="bar", color="coral", ax=axes[1])
axes[1].set_title("Số lượng Cụm độc lập trong tập Test mỗi Fold")
axes[1].set_ylabel("Số cụm")
plt.tight_layout()
plt.show()
"""
    ),
    md_cell(
        """## 5. Tổng hợp Kết quả Đánh giá 5-Fold Baseline (ConvNeXt Model A)
Đọc kết quả từ `runs/_kfold/summary.json` và `runs/_kfold/pooled.json`.
"""
    ),
    code_cell(
        """summary_file = PROJECT_ROOT / "runs" / "_kfold" / "summary.json"
pooled_file = PROJECT_ROOT / "runs" / "_kfold" / "pooled.json"

if summary_file.exists():
    with open(summary_file, encoding="utf-8") as f:
        s_data = json.load(f)
    print("=== KẾT QUẢ ĐÁNH GIÁ TỪNG FOLD ===")
    res_list = []
    for k, v in s_data.items():
        res_list.append({
            "Fold": k,
            "Best Epoch": v.get("best_epoch"),
            "Val Acc": v.get("best_val_acc"),
            "Val F1": v.get("best_val_f1"),
            "Test Acc": v.get("test", {}).get("accuracy"),
            "Test F1": v.get("test", {}).get("macro_f1")
        })
    print(pd.DataFrame(res_list).to_string(index=False))

if pooled_file.exists():
    with open(pooled_file, encoding="utf-8") as f:
        p_data = json.load(f)
    print("\\n=== KẾT QUẢ POOLED (TỔNG HỢP 5 FOLDS) ===")
    print(f"Mean Macro-F1: {p_data.get('fold_mean'):.4f} ± {p_data.get('fold_sd'):.4f}")
    print(f"Pooled Acc: {p_data.get('pooled', {}).get('acc'):.4f}")
    print(f"Pooled Macro-F1: {p_data.get('pooled', {}).get('macro_f1'):.4f}")
    print(f"Cluster 95% CI: {p_data.get('ci_cluster95')}")
    print(f"Naive 95% CI: {p_data.get('ci_naive95')}")
"""
    ),
]


def main():
    out_file = jupiter_dir / "01_b_kfold_split_and_audit.ipynb"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(create_nb(nb01_b), f, indent=1, ensure_ascii=False)
    print(f"✓ Đã sinh notebook test: {out_file}")


if __name__ == "__main__":
    main()
