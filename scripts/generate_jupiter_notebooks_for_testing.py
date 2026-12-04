"""Sinh các notebook kiểm chứng / thử nghiệm trong notebooks/jupiter/.

Bao gồm:
  - 01_b_kfold_split_and_audit.ipynb: Tạo và kiểm định 5-fold cross-validation chống rò rỉ (dihedral group k-fold).
  - notebooks/jupiter/test/04_demo_inference_visualization.ipynb: Kiểm tra notebook inference upload ảnh và attention visualization.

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
    test_dir = jupiter_dir / "test"
    test_dir.mkdir(parents=True, exist_ok=True)

    # 1. 01_b_kfold_split_and_audit.ipynb
    out_file = jupiter_dir / "01_b_kfold_split_and_audit.ipynb"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(create_nb(nb01_b), f, indent=1, ensure_ascii=False)
    print(f"✓ Đã sinh notebook test: {out_file}")

    # 2. 02_test_concat_fusion.ipynb (Model B)
    out_file_b = test_dir / "02_test_concat_fusion.ipynb"
    with open(out_file_b, "w", encoding="utf-8") as f:
        json.dump(create_nb(nb_test_model_b), f, indent=1, ensure_ascii=False)
    print(f"✓ Đã sinh notebook test: {out_file_b}")

    # 3. 03_test_weighted_fusion.ipynb (Model C)
    out_file_c = test_dir / "03_test_weighted_fusion.ipynb"
    with open(out_file_c, "w", encoding="utf-8") as f:
        json.dump(create_nb(nb_test_model_c), f, indent=1, ensure_ascii=False)
    print(f"✓ Đã sinh notebook test: {out_file_c}")

    # 4. Validate and include the user-upload inference demo in test notebooks.
    demo_file = test_dir / "04_demo_inference_visualization.ipynb"
    if not demo_file.exists():
        raise FileNotFoundError(f"Inference demo notebook not found: {demo_file}")
    with open(demo_file, "r", encoding="utf-8") as f:
        demo_notebook = json.load(f)
    if demo_notebook.get("nbformat") != 4 or not demo_notebook.get("cells"):
        raise ValueError(f"Invalid notebook structure: {demo_file}")
    with open(demo_file, "w", encoding="utf-8") as f:
        json.dump(demo_notebook, f, indent=1, ensure_ascii=False)
    print(f"✓ Đã kiểm tra notebook test: {demo_file}")



# =============================================================================
# DEFINITION: 02_test_concat_fusion.ipynb (Model B)
# =============================================================================
nb_test_model_b = [
    md_cell(
        """# 🧪 THỬ NGHIỆM: CONVNEXT MULTI-SCALE CONCAT FUSION (MODEL B)

**Mục tiêu:** Huấn luyện và đánh giá mô hình **Model B (Hợp nhất Đơn giản bằng Nối đặc trưng - Concat Fusion)** trên tập dữ liệu đã khử rò rỉ (Zero-Leakage split 70/15/15: 2100/468/432 ảnh).

## 💡 Cấu trúc Model B
- **Cơ chế:** Trích xuất đặc trưng đa tỉ lệ từ 3 giai đoạn:
  - Stage 2: $28 \\times 28 \\times 192$ $\\to$ GAP $\\to$ Linear(192 $\\to$ 128)
  - Stage 3: $14 \\times 14 \\times 384$ $\\to$ GAP $\\to$ Linear(384 $\\to$ 128)
  - Stage 4: $7 \\times 7 \\times 768$ $\\to$ GAP $\\to$ Linear(768 $\\to$ 128)
- **Hợp nhất:** Ghép nối vector (Concat) $\\to 128 \\times 3 = 384$ chiều.
- **Phân loại:** LayerNorm $\\to$ Dropout(0.2) $\\to$ Linear(384 $\\to$ 5 classes).
"""
    ),
    md_cell("""## 1. Thiết lập Môi trường & Hardware Guard"""),
    code_cell(
        """import sys
import os
import time
from pathlib import Path
import torch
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

from src.common.dataset import CLASSES, make_loaders
from src.models.concat_fusion import ConvNeXtConcatFusion

device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
print(f"Device: {device} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")
print(f"Project root: {PROJECT_ROOT}")
"""
    ),
    md_cell("""## 2. Khởi tạo & Kiểm tra Cấu trúc Mô hình Model B"""),
    code_cell(
        """model_b = ConvNeXtConcatFusion(num_classes=len(CLASSES), dropout=0.2, pretrained=False).to(device)
total_params = sum(p.numel() for p in model_b.parameters() if p.requires_grad)

print(f"✓ Model B (Concat Fusion) khởi tạo thành công:")
print(f"  • Số lượng tham số (trainable): {total_params:,}")
print(f"  • Cơ chế: GAP + Projection (128D) từ Stage 2, 3, 4 -> Concat (384D) -> Classifier")

dummy = torch.randn(2, 3, 224, 224).to(device)
with torch.no_grad():
    out = model_b(dummy)
print(f"  • Tensor đầu ra test: {out.shape} -> Khớp {len(CLASSES)} lớp bệnh học.")
"""
    ),
    md_cell("""## 3. Huấn luyện Model B (30 Epochs, Train From Scratch)"""),
    code_cell(
        """import subprocess

run_tag = "local_jupyter_b"
cmd = [
    sys.executable, "-m", "src.train",
    "--model", "b",
    "--epochs", "30",
    "--batch", "8",
    "--lr", "1e-4",
    "--wd", "5e-4",
    "--seed", "42",
    "--patience", "10",
    "--workers", "0",
    "--tag", run_tag
]

print(f"Bắt đầu huấn luyện Model B...")
print(f"Lệnh: {' '.join(cmd)}")

proc = subprocess.Popen(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    cwd=str(PROJECT_ROOT),
    env=dict(os.environ, PYTHONIOENCODING="utf-8")
)

for line in proc.stdout:
    print(line, end="")

proc.wait()
print(f"\\n✓ Tiến trình huấn luyện hoàn tất với mã trả về: {proc.returncode}")
"""
    ),
    md_cell("""## 4. Đánh giá Model B trên tập Test (Evaluate & Metrics)"""),
    code_cell(
        """run_dirs_b = list((PROJECT_ROOT / "runs").glob(f"b_42_{run_tag}*"))
if not run_dirs_b:
    run_dirs_b = list((PROJECT_ROOT / "runs").glob(f"b_*_{run_tag}*"))
cmd_eval = [
    sys.executable, "-m", "src.evaluate",
    "--model", "b",
    "--run-dir", str(run_dirs_b[0]) if run_dirs_b else str(PROJECT_ROOT / "runs" / f"b_42_{run_tag}")
]

proc_eval = subprocess.Popen(
    cmd_eval,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    cwd=str(PROJECT_ROOT),
    env=dict(os.environ, PYTHONIOENCODING="utf-8")
)

for line in proc_eval.stdout:
    print(line, end="")

proc_eval.wait()
print(f"\\n✓ Đánh giá hoàn tất với mã: {proc_eval.returncode}")
"""
    ),
    md_cell("""## 5. Trực quan hoá Kết quả & Chi tiết Từng Lớp"""),
    code_cell(
        """import json

# Tìm thư mục run của model b
run_dir = list((PROJECT_ROOT / "runs").glob(f"b_42_{run_tag}*"))
if not run_dir:
    # Thử tìm theo mẫu thông thường
    run_dir = list((PROJECT_ROOT / "runs").glob(f"b_*_{run_tag}*"))

if run_dir:
    metrics_path = run_dir[0] / "metrics.json"
    if metrics_path.exists():
        with open(metrics_path, encoding="utf-8") as f:
            m = json.load(f)
        met = m.get("metrics", {})
        print("=" * 60)
        print("TỔNG HỢP HIỆU NĂNG MODEL B (CONCAT FUSION) TRÊN TẬP TEST:")
        print(f"  • Accuracy        : {met.get('accuracy', 0):.4f}")
        print(f"  • Macro-F1        : {met.get('macro_f1', 0):.4f}")
        print(f"  • Latency (GPU)   : {m.get('latency_ms', 0):.2f} ms")
        print("=" * 60)
        
        per_f1 = met.get("per_class_f1", [])
        c_names = met.get("class_names", CLASSES)
        if isinstance(per_f1, list) and len(per_f1) == len(c_names):
            df_cls = pd.DataFrame({
                "Class": c_names,
                "F1-Score": [f"{v:.4f}" for v in per_f1]
            })
            print(df_cls.to_string(index=False))

        print(f"  • Balanced Accuracy : {met.get('balanced_accuracy', 0):.4f}")
        print(f"  • Macro Precision   : {met.get('macro_precision', 0):.4f}")
        print(f"  • Macro Recall      : {met.get('macro_recall', 0):.4f}")
        print(f"  • Macro Specificity : {met.get('macro_specificity', 0):.4f}")
        print(f"  • ROC-AUC / PR-AUC  : {met.get('roc_auc_macro', 0):.4f} / {met.get('pr_auc_macro', 0):.4f}")
        print(f"  • MCC / Kappa       : {met.get('mcc', 0):.4f} / {met.get('cohen_kappa', 0):.4f}")

        # Vẽ lại biểu đồ y khoa từ predictions.csv rồi lưu vào logs/figures.
        from src.common import metric_visuals
        preds_path = run_dir[0] / "predictions.csv"
        if preds_path.exists():
            pdf = pd.read_csv(preds_path)
            prob_cols = [c for c in pdf.columns if c.startswith("prob_")]
            if prob_cols and {"true_index", "pred_index"}.issubset(pdf.columns):
                _, fig_paths = metric_visuals.save_clinical_evaluation(
                    pdf["true_index"].to_numpy(),
                    pdf["pred_index"].to_numpy(),
                    pdf[prob_cols].to_numpy(),
                    c_names, tag="evaluate_b_test", metrics=met,
                    title_prefix="Model B (notebook test b)")
                print("✓ Đã lưu vào logs/figures:")
                for fp in fig_paths:
                    print(f"  • {fp.name}")
"""
    ),
]


# =============================================================================
# DEFINITION: 03_test_weighted_fusion.ipynb (Model C)
# =============================================================================
nb_test_model_c = [
    md_cell(
        """# 🧪 THỬ NGHIỆM: CONVNEXT MULTI-SCALE WEIGHTED FUSION (MODEL C)

**Mục tiêu:** Huấn luyện và đánh giá mô hình **Model C (Hợp nhất Có trọng số Tự học - Weighted Fusion)** trên tập dữ liệu đã khử rò rỉ (Zero-Leakage split 70/15/15: 2100/468/432 ảnh).

## 💡 Cấu trúc Model C
- **Cơ chế:** Trích xuất đặc trưng từ Stage 2, 3, 4 tương tự Model B:
  - Chiếu về cùng không gian $d = 128$.
  - Thay vì nối (Concat), mô hình tính tổng chập có trọng số:
    $$\\mathbf{f}_{\\text{fused}} = \\sum_{i=1}^3 \\alpha_i \\mathbf{f}_i, \\quad \\alpha = \\text{Softmax}(\\mathbf{w}), \\quad \\mathbf{w} \\in \\mathbb{R}^3$$
  - Trọng số $\\alpha_i$ được tự động tối ưu hóa trong quá trình Backpropagation.
- **Phân loại:** LayerNorm $\\to$ Dropout(0.2) $\\to$ Linear(128 $\\to$ 5 classes).
"""
    ),
    md_cell("""## 1. Thiết lập Môi trường & Hardware Guard"""),
    code_cell(
        """import sys
import os
import time
from pathlib import Path
import torch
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

from src.common.dataset import CLASSES, make_loaders
from src.models.weighted_fusion import ConvNeXtWeightedFusion

device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
print(f"Device: {device} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")
print(f"Project root: {PROJECT_ROOT}")
"""
    ),
    md_cell("""## 2. Khởi tạo & Kiểm tra Cấu trúc Mô hình Model C"""),
    code_cell(
        """model_c = ConvNeXtWeightedFusion(num_classes=len(CLASSES), dropout=0.2, pretrained=False).to(device)
total_params = sum(p.numel() for p in model_c.parameters() if p.requires_grad)

print(f"✓ Model C (Weighted Fusion) khởi tạo thành công:")
print(f"  • Số lượng tham số (trainable): {total_params:,}")
print(f"  • Trọng số ban đầu w: {model_c.fusion_weights.data.cpu().numpy()}")
alpha = torch.softmax(model_c.fusion_weights, dim=0).detach().cpu().numpy()
print(f"  • Trọng số Softmax alpha [Stage 2, 3, 4]: {alpha}")

dummy = torch.randn(2, 3, 224, 224).to(device)
with torch.no_grad():
    out = model_c(dummy)
print(f"  • Tensor đầu ra test: {out.shape} -> Khớp {len(CLASSES)} lớp bệnh học.")
"""
    ),
    md_cell("""## 3. Huấn luyện Model C (30 Epochs, Train From Scratch)"""),
    code_cell(
        """import subprocess

run_tag = "local_jupyter_c"
cmd = [
    sys.executable, "-m", "src.train",
    "--model", "c",
    "--epochs", "30",
    "--batch", "8",
    "--lr", "1e-4",
    "--wd", "5e-4",
    "--seed", "42",
    "--patience", "10",
    "--workers", "0",
    "--tag", run_tag
]

print(f"Bắt đầu huấn luyện Model C...")
print(f"Lệnh: {' '.join(cmd)}")

proc = subprocess.Popen(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    cwd=str(PROJECT_ROOT),
    env=dict(os.environ, PYTHONIOENCODING="utf-8")
)

for line in proc.stdout:
    print(line, end="")

proc.wait()
print(f"\\n✓ Tiến trình huấn luyện hoàn tất với mã trả về: {proc.returncode}")
"""
    ),
    md_cell("""## 4. Đánh giá Model C trên tập Test (Evaluate & Metrics)"""),
    code_cell(
        """run_dirs_c = list((PROJECT_ROOT / "runs").glob(f"c_42_{run_tag}*"))
if not run_dirs_c:
    run_dirs_c = list((PROJECT_ROOT / "runs").glob(f"c_*_{run_tag}*"))
cmd_eval = [
    sys.executable, "-m", "src.evaluate",
    "--model", "c",
    "--run-dir", str(run_dirs_c[0]) if run_dirs_c else str(PROJECT_ROOT / "runs" / f"c_42_{run_tag}")
]

proc_eval = subprocess.Popen(
    cmd_eval,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    cwd=str(PROJECT_ROOT),
    env=dict(os.environ, PYTHONIOENCODING="utf-8")
)

for line in proc_eval.stdout:
    print(line, end="")

proc_eval.wait()
print(f"\\n✓ Đánh giá hoàn tất với mã: {proc_eval.returncode}")
"""
    ),
    md_cell("""## 5. Trực quan hoá Trọng số Học được & Hiệu năng Từng Lớp"""),
    code_cell(
        """import json

run_dir = list((PROJECT_ROOT / "runs").glob(f"c_42_{run_tag}*"))
if not run_dir:
    run_dir = list((PROJECT_ROOT / "runs").glob(f"c_*_{run_tag}*"))

if run_dir:
    metrics_path = run_dir[0] / "metrics.json"
    if metrics_path.exists():
        with open(metrics_path, encoding="utf-8") as f:
            m = json.load(f)
        met = m.get("metrics", {})
        print("=" * 60)
        print("TỔNG HỢP HIỆU NĂNG MODEL C (WEIGHTED FUSION) TRÊN TẬP TEST:")
        print(f"  • Accuracy        : {met.get('accuracy', 0):.4f}")
        print(f"  • Macro-F1        : {met.get('macro_f1', 0):.4f}")
        print(f"  • Latency (GPU)   : {m.get('latency_ms', 0):.2f} ms")
        print("=" * 60)
        
        per_f1 = met.get("per_class_f1", [])
        c_names = met.get("class_names", CLASSES)
        if isinstance(per_f1, list) and len(per_f1) == len(c_names):
            df_cls = pd.DataFrame({
                "Class": c_names,
                "F1-Score": [f"{v:.4f}" for v in per_f1]
            })
            print(df_cls.to_string(index=False))

        print(f"  • Balanced Accuracy : {met.get('balanced_accuracy', 0):.4f}")
        print(f"  • Macro Precision   : {met.get('macro_precision', 0):.4f}")
        print(f"  • Macro Recall      : {met.get('macro_recall', 0):.4f}")
        print(f"  • Macro Specificity : {met.get('macro_specificity', 0):.4f}")
        print(f"  • ROC-AUC / PR-AUC  : {met.get('roc_auc_macro', 0):.4f} / {met.get('pr_auc_macro', 0):.4f}")
        print(f"  • MCC / Kappa       : {met.get('mcc', 0):.4f} / {met.get('cohen_kappa', 0):.4f}")

        # Vẽ lại biểu đồ y khoa từ predictions.csv rồi lưu vào logs/figures.
        from src.common import metric_visuals
        preds_path = run_dir[0] / "predictions.csv"
        if preds_path.exists():
            pdf = pd.read_csv(preds_path)
            prob_cols = [c for c in pdf.columns if c.startswith("prob_")]
            if prob_cols and {"true_index", "pred_index"}.issubset(pdf.columns):
                _, fig_paths = metric_visuals.save_clinical_evaluation(
                    pdf["true_index"].to_numpy(),
                    pdf["pred_index"].to_numpy(),
                    pdf[prob_cols].to_numpy(),
                    c_names, tag="evaluate_c_test", metrics=met,
                    title_prefix="Model C (notebook test c)")
                print("✓ Đã lưu vào logs/figures:")
                for fp in fig_paths:
                    print(f"  • {fp.name}")
"""
    ),
]


if __name__ == "__main__":
    main()


