"""Metrics: accuracy, macro-F1, per-class precision/recall, confusion matrix."""
from __future__ import annotations

import numpy as np
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score, precision_score,
                             recall_score)


def compute_metrics(y_true, y_pred, class_names=None):
    cm = confusion_matrix(y_true, y_pred)
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro")),
        "macro_precision": float(precision_score(y_true, y_pred, average="macro", zero_division=0)),
        "macro_recall": float(recall_score(y_true, y_pred, average="macro", zero_division=0)),
        "per_class_f1": f1_score(y_true, y_pred, average=None, zero_division=0).tolist(),
        "per_class_precision": precision_score(y_true, y_pred, average=None, zero_division=0).tolist(),
        "per_class_recall": recall_score(y_true, y_pred, average=None, zero_division=0).tolist(),
        "confusion_matrix": cm.tolist(),
        "class_names": class_names or [str(i) for i in range(cm.shape[0])],
    }


def format_report(m: dict) -> str:
    lines = [f"Accuracy: {m['accuracy']:.4f}",
             f"Macro-F1: {m['macro_f1']:.4f}  (P {m['macro_precision']:.4f} / R {m['macro_recall']:.4f})",
             "", "Per-class:", "  class | precision | recall | f1"]
    for i, name in enumerate(m["class_names"]):
        lines.append(f"  {name} | {m['per_class_precision'][i]:.4f} | "
                     f"{m['per_class_recall'][i]:.4f} | {m['per_class_f1'][i]:.4f}")
    lines.append("")
    lines.append("Confusion matrix (rows=truth, cols=pred):")
    header = "      " + "".join(f"{c[:12]:>14}" for c in m["class_names"])
    lines.append(header)
    for i, row in enumerate(m["confusion_matrix"]):
        lines.append(f"{m['class_names'][i][:12]:>6} " + "".join(f"{v:>14}" for v in row))
    return "\n".join(lines)
