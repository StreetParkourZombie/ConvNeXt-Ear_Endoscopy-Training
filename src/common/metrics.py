"""Extended classification metrics for medical image classification.

Backward compatible with compute_metrics(y_true, y_pred, class_names).
Additions use OPTIONAL y_score; old callers keep working.
"""
from __future__ import annotations

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    cohen_kappa_score,
    confusion_matrix,
    f1_score,
    matthews_corrcoef,
    precision_score,
    recall_score,
    roc_auc_score,
    average_precision_score,
)


def _to_numpy(x):
    return np.asarray(x)


def compute_binary_metrics(y_true, y_pred):
    """Specificity/NPV from binary 0/1 arrays (positive class = 1)."""
    y_true = _to_numpy(y_true).astype(int)
    y_pred = _to_numpy(y_pred).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    return {
        "TP": int(tp), "TN": int(tn), "FP": int(fp), "FN": int(fn),
        "sensitivity": float(tp / (tp + fn)) if (tp + fn) else 0.0,
        "specificity": float(tn / (tn + fp)) if (tn + fp) else 0.0,
        "ppv": float(tp / (tp + fp)) if (tp + fp) else 0.0,
        "npv": float(tn / (tn + fn)) if (tn + fn) else 0.0,
    }


def _multiclass_mcc(cm):
    """Matthews correlation coefficient for >2 classes from confusion matrix."""
    cm = np.asarray(cm, dtype=float)
    t = cm.sum(axis=1)   # ground truth per class
    p = cm.sum(axis=0)   # predicted per class
    correct = cm.trace()
    n = cm.sum()
    den = np.sqrt((n * n - (p * p).sum()) * (n * n - (t * t).sum()))
    return float((correct * n - (t * p).sum()) / den) if den > 0 else 0.0


def compute_metrics(y_true, y_pred, class_names=None, y_score=None):
    y_true = _to_numpy(y_true).astype(int)
    y_pred = _to_numpy(y_pred).astype(int)
    supplied = list(class_names) if class_names is not None else []
    n_class = max(int(max(y_true.max(), y_pred.max())) + 1, len(supplied))
    names = supplied + [str(i) for i in range(len(supplied), n_class)]
    labels = np.arange(n_class)
    cm = confusion_matrix(y_true, y_pred, labels=labels)

    out = {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_true, y_pred, average="weighted", zero_division=0)),
        "macro_precision": float(precision_score(y_true, y_pred, average="macro", zero_division=0)),
        "macro_recall": float(recall_score(y_true, y_pred, average="macro", zero_division=0)),
        "mcc": (float(matthews_corrcoef(y_true, y_pred))
                if n_class == 2 else _multiclass_mcc(cm)),
        "cohen_kappa": float(cohen_kappa_score(y_true, y_pred)),
        "per_class_f1": f1_score(y_true, y_pred, labels=labels, average=None, zero_division=0).tolist(),
        "per_class_precision": precision_score(y_true, y_pred, labels=labels, average=None, zero_division=0).tolist(),
        "per_class_recall": recall_score(y_true, y_pred, labels=labels, average=None, zero_division=0).tolist(),
        "per_class_specificity": [],
        "confusion_matrix": cm.tolist(),
        "class_names": names,
    }

    # Specificity per class: TN/(TN+FP) against all other classes.
    for i in range(n_class):
        tp = int(cm[i, i])
        fn = int(cm[i, :].sum() - tp)
        fp = int(cm[:, i].sum() - tp)
        tn = int(cm.sum() - tp - fn - fp)
        out["per_class_specificity"].append(float(tn / (tn + fp)) if (tn + fp) else 0.0)
    out["macro_specificity"] = float(np.mean(out["per_class_specificity"]))

    if y_score is not None:
        scores = np.asarray(y_score, dtype=float)
        if scores.shape == (len(y_true), n_class):
            try:
                out["roc_auc_macro"] = float(roc_auc_score(
                    y_true, scores, average="macro", multi_class="ovr"))
                out["roc_auc_weighted"] = float(roc_auc_score(
                    y_true, scores, average="weighted", multi_class="ovr"))
            except ValueError:
                pass  # one class present in y_true -> AUC undefined
            try:
                out["pr_auc_macro"] = float(average_precision_score(
                    np.eye(n_class)[y_true], scores, average="macro"))
            except ValueError:
                pass
            out["per_class_roc_auc"] = []
            out["per_class_pr_auc"] = []
            for i in range(n_class):
                binary_true = (y_true == i).astype(int)
                try:
                    auc = float(roc_auc_score(binary_true, scores[:, i]))
                except ValueError:
                    auc = 0.0
                try:
                    ap = float(average_precision_score(binary_true, scores[:, i]))
                except ValueError:
                    ap = 0.0
                out["per_class_roc_auc"].append(auc)
                out["per_class_pr_auc"].append(ap)
    return out


def format_report(m: dict) -> str:
    lines = [
        f"Accuracy: {m['accuracy']:.4f}",
        f"Balanced Accuracy: {m.get('balanced_accuracy', 0):.4f}",
        f"Macro-F1: {m['macro_f1']:.4f}  (P {m['macro_precision']:.4f} / R {m['macro_recall']:.4f} / Spec {m.get('macro_specificity', 0):.4f})",
        f"Weighted-F1: {m.get('weighted_f1', 0):.4f} | MCC: {m.get('mcc', 0):.4f} | Kappa: {m.get('cohen_kappa', 0):.4f}",
    ]
    if "roc_auc_macro" in m:
        lines.append(f"ROC-AUC (macro): {m['roc_auc_macro']:.4f} | PR-AUC (macro): {m.get('pr_auc_macro', 0):.4f}")
    lines += ["", "Per-class:", "  class | precision | recall | specificity | f1 | roc_auc | pr_auc"]
    for i, name in enumerate(m["class_names"]):
        roc = m.get("per_class_roc_auc", [0] * len(m["class_names"]))[i]
        ap = m.get("per_class_pr_auc", [0] * len(m["class_names"]))[i]
        lines.append(
            f"  {name} | {m['per_class_precision'][i]:.4f} | {m['per_class_recall'][i]:.4f} | "
            f"{m['per_class_specificity'][i]:.4f} | {m['per_class_f1'][i]:.4f} | {roc:.4f} | {ap:.4f}"
        )
    lines += ["", "Confusion matrix (rows=truth, cols=pred):"]
    header = "      " + "".join(f"{c[:12]:>14}" for c in m["class_names"])
    lines.append(header)
    for i, row in enumerate(m["confusion_matrix"]):
        lines.append(f"{m['class_names'][i][:12]:>6} " + "".join(f"{v:>14}" for v in row))
    return "\n".join(lines)
