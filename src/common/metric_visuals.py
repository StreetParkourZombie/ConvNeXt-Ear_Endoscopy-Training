"""Figures and JSON for extended medical classification evaluation.

Every writer uses a FIXED filename per tag; calling a notebook again overwrites
the previous artifact. Output root: logs/figures/
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    ConfusionMatrixDisplay,
    average_precision_score,
    precision_recall_curve,
    roc_curve,
    auc,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FIGURE_DIR = PROJECT_ROOT / "logs" / "figures"


def figure_dir() -> Path:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    return FIGURE_DIR


def save_figure(fig, name: str) -> Path:
    path = figure_dir() / name
    fig.savefig(path, dpi=150, bbox_inches="tight")
    return path


def save_json(payload, name: str) -> Path:
    path = figure_dir() / name
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def plot_confusion_matrix(cm, classes, title, name, normalize=False):
    cm = np.asarray(cm)
    fig, ax = plt.subplots(figsize=(max(6, len(classes) * 1.6), max(5, len(classes) * 1.3)))
    if normalize:
        row_sums = cm.sum(axis=1, keepdims=True)
        values = np.divide(cm, row_sums, out=np.zeros_like(cm, dtype=float), where=row_sums != 0)
        fmt = ".2f"
    else:
        values = cm
        fmt = "d"
    disp = ConfusionMatrixDisplay(confusion_matrix=values, display_labels=classes)
    disp.plot(cmap="Blues", values_format=fmt, ax=ax, colorbar=True)
    ax.set_title(title, fontweight="bold")
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Ground truth")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    path = save_figure(fig, name)
    plt.close(fig)
    return path


def plot_roc_curves(y_true, y_score, class_names, name, title="ROC — One-vs-Rest"):
    y_true = np.asarray(y_true).astype(int)
    y_score = np.asarray(y_score, dtype=float)
    fig, ax = plt.subplots(figsize=(7, 6))
    for i, cname in enumerate(class_names):
        binary_true = (y_true == i).astype(int)
        if binary_true.sum() == 0 or binary_true.sum() == len(binary_true):
            continue
        fpr, tpr, _ = roc_curve(binary_true, y_score[:, i])
        roc_auc = auc(fpr, tpr)
        ax.plot(fpr, tpr, lw=2, label=f"{cname} (AUC={roc_auc:.3f})")
    ax.plot([0, 1], [0, 1], "k--", lw=1, alpha=0.5)
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.set_title(title, fontweight="bold")
    ax.legend(loc="lower right", fontsize=8)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    path = save_figure(fig, name)
    plt.close(fig)
    return path


def plot_precision_recall_curves(y_true, y_score, class_names, name,
                                 title="Precision-Recall — One-vs-Rest"):
    y_true = np.asarray(y_true).astype(int)
    y_score = np.asarray(y_score, dtype=float)
    fig, ax = plt.subplots(figsize=(7, 6))
    for i, cname in enumerate(class_names):
        binary_true = (y_true == i).astype(int)
        if binary_true.sum() == 0:
            continue
        precision, recall, _ = precision_recall_curve(binary_true, y_score[:, i])
        ap = average_precision_score(binary_true, y_score[:, i])
        ax.plot(recall, precision, lw=2, label=f"{cname} (AP={ap:.3f})")
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.set_title(title, fontweight="bold")
    ax.legend(loc="lower left", fontsize=8)
    ax.grid(alpha=0.3)
    plt.tight_layout()
    path = save_figure(fig, name)
    plt.close(fig)
    return path


def plot_per_class_metrics(metrics, name, title="Per-class metrics"):
    names = metrics["class_names"]
    series = {
        "Precision": metrics.get("per_class_precision", []),
        "Recall": metrics.get("per_class_recall", []),
        "Specificity": metrics.get("per_class_specificity", []),
        "F1": metrics.get("per_class_f1", []),
        "ROC AUC": metrics.get("per_class_roc_auc", []),
    }
    series = {k: v for k, v in series.items() if len(v) == len(names)}
    x = np.arange(len(names))
    width = 0.8 / max(len(series), 1)
    fig, ax = plt.subplots(figsize=(max(9, len(names) * 2), 5))
    for offset, (label, values) in enumerate(series.items()):
        ax.bar(x + offset * width, values, width, label=label)
    ax.set_xticks(x + width * (len(series) - 1) / 2)
    ax.set_xticklabels(names, rotation=20, ha="right")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Score")
    ax.set_title(title, fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=8)
    plt.tight_layout()
    path = save_figure(fig, name)
    plt.close(fig)
    return path


def save_clinical_evaluation(y_true, y_pred, y_score, class_names, tag,
                             metrics=None, title_prefix="Evaluation"):
    """Save all extended-evaluation artifacts. Fixed names => overwrite each run."""
    from src.common.metrics import compute_metrics

    if metrics is None:
        metrics = compute_metrics(y_true, y_pred, class_names=class_names, y_score=y_score)
    paths = []
    paths.append(plot_confusion_matrix(
        metrics["confusion_matrix"], class_names,
        f"{title_prefix} — Confusion Matrix (counts)",
        f"confusion_matrix_{tag}.png"))
    paths.append(plot_confusion_matrix(
        metrics["confusion_matrix"], class_names,
        f"{title_prefix} — Confusion Matrix (row-normalized)",
        f"confusion_matrix_normalized_{tag}.png", normalize=True))
    if y_score is not None:
        paths.append(plot_roc_curves(
            y_true, y_score, class_names, f"roc_curve_{tag}.png",
            title=f"{title_prefix} — ROC (OvR)"))
        paths.append(plot_precision_recall_curves(
            y_true, y_score, class_names, f"precision_recall_curve_{tag}.png",
            title=f"{title_prefix} — Precision-Recall (OvR)"))
    paths.append(plot_per_class_metrics(
        metrics, f"per_class_metrics_{tag}.png",
        title=f"{title_prefix} — Per-class metrics"))
    payload = {
        "tag": tag,
        "title": title_prefix,
        "n_samples": int(len(np.asarray(y_true))),
        "metrics": metrics,
        "figures": [p.name for p in paths],
    }
    paths.append(save_json(payload, f"clinical_metrics_{tag}.json"))
    return metrics, paths


def save_training_curves(history, tag, title="Training history"):
    """Save loss/F1 curves + numeric history. Fixed names => overwrite."""
    epochs = np.arange(1, len(history) + 1)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    axes[0].plot(epochs, [h.get("train_loss", 0) for h in history], label="Train loss", lw=2)
    axes[0].plot(epochs, [h.get("val_loss", 0) for h in history], label="Val loss", lw=2)
    axes[0].set_title("Loss")
    axes[0].set_xlabel("Epoch")
    axes[0].grid(alpha=0.3)
    axes[0].legend()
    axes[1].plot(epochs, [h.get("val_macro_f1", 0) for h in history],
                 color="forestgreen", lw=2, label="Val macro-F1")
    axes[1].set_title("Validation macro-F1")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylim(0, 1.05)
    axes[1].grid(alpha=0.3)
    axes[1].legend()
    fig.suptitle(title, fontweight="bold")
    plt.tight_layout()
    paths = [save_figure(fig, f"training_curves_{tag}.png")]
    plt.close(fig)
    # Extended curves: accuracy, precision, recall when trainer logged them.
    extra_keys = [k for k in ("train_acc", "val_acc", "val_macro_precision", "val_macro_recall")
                  if any(k in h for h in history)]
    if extra_keys:
        fig, ax = plt.subplots(figsize=(9, 4.5))
        for k in extra_keys:
            ax.plot(epochs, [h.get(k, np.nan) for h in history], label=k, lw=2)
        ax.set_title("Training history — extended metrics", fontweight="bold")
        ax.set_xlabel("Epoch")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
        plt.tight_layout()
        paths.append(save_figure(fig, f"training_curves_extended_{tag}.png"))
        plt.close(fig)
    paths.append(save_json({"tag": tag, "history": history,
                            "figures": [p.name for p in paths]},
                           f"training_history_{tag}.json"))
    return paths


def save_comparison_table(df, tag, title="Model comparison", columns=None):
    """Bar chart + JSON for compare_runs notebook. Fixed names => overwrite."""
    if df is None or getattr(df, "empty", True):
        return []
    cols = columns or [c for c in ("Accuracy", "Macro-F1", "Balanced Accuracy",
                                   "Macro Sensitivity", "Macro Specificity",
                                   "ROC-AUC") if c in df.columns]
    plot_df = df.set_index("Model")[cols] if "Model" in df.columns else df[cols]
    fig, ax = plt.subplots(figsize=(max(9, len(plot_df) * 1.8), 5))
    plot_df.plot(kind="bar", ax=ax, colormap="tab10", width=0.8)
    ax.set_title(title, fontweight="bold")
    ax.set_ylabel("Score")
    ax.set_ylim(0, 1.05)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=8)
    plt.xticks(rotation=0)
    plt.tight_layout()
    paths = [save_figure(fig, f"model_comparison_{tag}.png")]
    plt.close(fig)
    payload = {
        "tag": tag,
        "columns": cols,
        "rows": df.to_dict(orient="records"),
        "figures": [p.name for p in paths],
    }
    paths.append(save_json(payload, f"model_comparison_{tag}.json"))
    return paths

