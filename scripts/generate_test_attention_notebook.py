"""Sinh notebook kiểm nghiệm mô hình cải tiến Model D (SGA-Fusion) trong notebooks/jupiter/test/.

Chạy: python scripts/generate_test_attention_notebook.py
"""
import json
from pathlib import Path

out_dir = Path("notebooks/jupiter/test")
out_dir.mkdir(parents=True, exist_ok=True)


def create_nb(cells):
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3 (ipykernel)", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def code_cell(source):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.strip().splitlines(keepends=True),
    }


def md_cell(source):
    return {"cell_type": "markdown", "metadata": {}, "source": source.strip().splitlines(keepends=True)}


nb_d_cells = [
    md_cell(
        """# 🧪 THỬ NGHIỆM CẢI TIẾN: CONVNEXT SPATIAL CROSS-ATTENTION FUSION (MODEL D)

**Tác giả:** Đề xuất cải tiến tự chủ (không sao chép FacebookResearch hay ConvNeXt-V2).

## 💡 Động lực & Lý thuyết Cải tiến
- **Điểm yếu của Model B (Concat) và C (Weighted):** Áp dụng `Global Average Pooling (GAP)` ngay trên feature map của các stage nông (Stage 2, Stage 3). Tổn thương màng nhĩ nhỏ (như vôi hóa *Myringosclerosis* hay màng nhĩ đục sung huyết) chỉ chiếm một diện tích rất nhỏ. GAP sớm cào bằng các pixel bệnh lý với vùng lành $\\to$ mất sạch tín hiệu tổn thương nhỏ.
- **Ý tưởng cải tiến (SGA-Fusion):**
  1. **Stage 4 (Deep Context):** Nén ngữ nghĩa toàn cục thành Query vector: $Q \\in \\mathbb{R}^{B \\times 1 \\times D}$.
  2. **Stage 3 (Shallow Spatial Details):** Giữ nguyên bản đồ không gian $14 \\times 14 = 196$ vị trí, chiếu thành Keys/Values ($K, V$).
  3. **Spatial Cross-Attention:** Vector ngữ nghĩa $Q$ truy vấn trực tiếp lên $196$ vị trí nông để tìm xem *vùng nào trên màng nhĩ có tổn thương cục bộ*.
  4. **Gated Residual:** Cổng tự học $\\alpha \\in [0, 1]$ hòa trộn thông tin cục bộ vào đặc trưng toàn cục.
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
from src.common import metric_visuals
from src.models.attention_fusion import ConvNeXtSpatialAttentionFusion

device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
print(f"Device: {device} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")
print(f"Project root: {PROJECT_ROOT}")
"""
    ),
    md_cell("""## 2. Khởi tạo & Kiểm tra Cấu trúc Mô hình Model D (SGA-Fusion)"""),
    code_cell(
        """model_d = ConvNeXtSpatialAttentionFusion(num_classes=len(CLASSES), dropout=0.2, pretrained=False).to(device)
total_params = sum(p.numel() for p in model_d.parameters() if p.requires_grad)

print(f"✓ Model D khởi tạo thành công:")
print(f"  • Số lượng tham số (trainable): {total_params:,}")
print(f"  • Cơ chế: Spatial Cross-Attention (Stage 4 Query attends Stage 3 Spatial Map)")

dummy = torch.randn(2, 3, 224, 224).to(device)
with torch.no_grad():
    out = model_d(dummy)
print(f"  • Tensor đầu ra test: {out.shape} -> Khớp {len(CLASSES)} lớp bệnh học.")
"""
    ),
    md_cell("""## 3. Huấn luyện Model D (30 Epochs, Train From Scratch)"""),
    code_cell(
        """import subprocess

# Gọi huấn luyện trực tiếp qua module src.train với tag thực nghiệm
run_tag = "d_42_spatial_attention_test"
cmd = [
    sys.executable, "-m", "src.train",
    "--model", "d",
    "--epochs", "30",
    "--batch", "8",
    "--lr", "1e-4",
    "--wd", "5e-4",
    "--seed", "42",
    "--patience", "10",
    "--workers", "0",
    "--tag", run_tag
]

print(f"Bắt đầu huấn luyện Model D...")
print(f"Lệnh: {' '.join(cmd)}")
env = {**os.environ, "PYTHONIOENCODING": "utf-8"}

t0 = time.time()
res = subprocess.run(cmd, cwd=str(PROJECT_ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
print(res.stdout)
if res.returncode != 0:
    print(res.stderr)
print(f"Thời gian huấn luyện: {(time.time() - t0) / 60:.1f} phút")
"""
    ),
    md_cell("""## 4. Đánh giá Model D trên Test Set & So sánh với Baseline A"""),
    code_cell(
        """# Đánh giá checkpoint tốt nhất của Model D
run_dir = PROJECT_ROOT / "runs" / f"d_42_{run_tag}"
if not run_dir.exists():
    # Tìm folder mới nhất của model D
    runs_d = sorted(list((PROJECT_ROOT / "runs").glob("d_*")), key=lambda p: p.stat().st_mtime, reverse=True)
    if runs_d:
        run_dir = runs_d[0]

print(f"Đánh giá checkpoint tại: {run_dir}")

cmd_eval = [
    sys.executable, "-m", "src.evaluate",
    "--model", "d",
    "--seed", "42",
    "--run-dir", str(run_dir).replace("\\\\", "/")
]

res_eval = subprocess.run(cmd_eval, cwd=str(PROJECT_ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
print(res_eval.stdout)
"""
    ),
    md_cell("""## 5. Đối chiếu Trực quan Hiệu năng: Baseline A vs Cải tiến D"""),
    code_cell(
        """import json

base_metric_p = PROJECT_ROOT / "runs" / "a_42_local_jupyter_a" / "metrics.json"
d_metric_p = run_dir / "metrics.json"

if base_metric_p.exists() and d_metric_p.exists():
    with open(base_metric_p, encoding="utf-8") as f:
        m_a = json.load(f)["metrics"]
    with open(d_metric_p, encoding="utf-8") as f:
        m_d = json.load(f)["metrics"]

    # Class mapping: ['Acute Otitis Media', 'Cerumen Impaction', 'Chronic Otitis Media', 'Myringosclerosis', 'Normal']
    c_names = m_a.get("class_names", CLASSES)
    myringo_idx = c_names.index("Myringosclerosis")
    normal_idx = c_names.index("Normal")

    cmp_df = pd.DataFrame([
        {
            "Mô hình": "ConvNeXt Baseline (A)",
            "Accuracy": m_a.get("accuracy"),
            "Macro-F1": m_a.get("macro_f1"),
            "Myringosclerosis F1": m_a.get("per_class_f1")[myringo_idx],
            "Normal F1": m_a.get("per_class_f1")[normal_idx],
        },
        {
            "Mô hình": "SGA-Fusion Cải tiến (D)",
            "Accuracy": m_d.get("accuracy"),
            "Macro-F1": m_d.get("macro_f1"),
            "Myringosclerosis F1": m_d.get("per_class_f1")[myringo_idx],
            "Normal F1": m_d.get("per_class_f1")[normal_idx],
        }
    ])
    print("=== BẢNG SO SÁNH HIỆU NĂNG ĐỐI CHỨNG ===")
    print(cmp_df.to_string(index=False))

    # Biểu đồ so sánh
    ax = cmp_df.set_index("Mô hình")[["Macro-F1", "Myringosclerosis F1", "Normal F1"]].plot(
        kind="bar", figsize=(8, 4.5), colormap="Set2"
    )
    plt.title("So sánh Hiệu năng: Baseline A vs Cải tiến Model D (SGA-Fusion)", fontsize=12, fontweight="bold")
    plt.ylabel("Điểm số F1")
    plt.ylim(0.7, 1.02)
    plt.xticks(rotation=0)
    plt.grid(axis="y", linestyle="--", alpha=0.7)

    # Hiển thị số trên cột
    for p in ax.patches:
        ax.annotate(f"{p.get_height():.4f}", (p.get_x() + p.get_width() / 2., p.get_height() + 0.005),
                    ha="center", va="bottom", fontsize=8)

    plt.tight_layout()
    plt.show()

    # Lưu bảng đối chứng + biểu đồ vào logs/figures (tên cố định -> ghi đè).
    save_df = cmp_df.rename(columns={"Mô hình": "Model"})
    fig_paths = metric_visuals.save_comparison_table(
        save_df, tag="test_attention_d_vs_a",
        title="So sánh Baseline A vs SGA-Fusion D")
    print("✓ Đã lưu vào logs/figures:")
    for fp in fig_paths:
        print(f"  • {fp.name}")
else:
    print("Vui lòng hoàn thành bước Train & Eval ở trên để hiển thị biểu đồ đối chứng.")
"""
    ),
]


def main():
    nb_path = out_dir / "01_test_spatial_attention_fusion.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(create_nb(nb_d_cells), f, indent=1, ensure_ascii=False)
    print(f"✓ Đã tạo notebook thử nghiệm thành công tại: {nb_path}")


if __name__ == "__main__":
    main()

