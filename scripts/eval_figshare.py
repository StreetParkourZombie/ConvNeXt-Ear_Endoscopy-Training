"""Đánh giá model đã train trên dataset Figshare (external validation).

Lưu ý mapping lớp:
  Figshare "Earwax plug"          -> "Cerumen Impaction"
  Figshare "Chronic otitis media" -> "Chronic Otitis Media"
  Figshare chỉ có 4 lớp (KHÔNG có Acute Otitis Media) → eval 4 lớp,
  dự đoán bị mask bỏ AOM để không tính sai.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import torch
import numpy as np
from torchvision.datasets import ImageFolder
from sklearn.metrics import f1_score, confusion_matrix

from src.common.transforms import eval_transforms
from src.models.baseline import ConvNeXtBaseline
from src.models.concat_fusion import ConvNeXtConcatFusion
from src.models.weighted_fusion import ConvNeXtWeightedFusion
from src.models.attention_fusion import ConvNeXtSpatialAttentionFusion

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIGSHARE = PROJECT_ROOT / "datasets" / "Figshare" / "Testing"
CLASSES5 = ["Acute Otitis Media", "Cerumen Impaction", "Chronic Otitis Media",
            "Myringosclerosis", "Normal"]

MODELS = {
    "a": PROJECT_ROOT / "runs" / "a_42_local_jupyter_a" / "best.pt",
    "b": PROJECT_ROOT / "runs" / "b_42_local_jupyter_b" / "best.pt",
    "c": PROJECT_ROOT / "runs" / "c_42_local_jupyter_c" / "best.pt",
    "d": PROJECT_ROOT / "runs" / "d_42_d_42_spatial_attention_test" / "best.pt",
}

# Checkpoint đã train với MAD_THRESHOLD = 6.0 (backup), tồn tại cho cả 4 model
MODELS_MAD6 = {
    "a": PROJECT_ROOT / "runs" / "mad6_checkpoints" / "a_42_local_jupyter_a_mad6.pt",
    "b": PROJECT_ROOT / "runs" / "mad6_checkpoints" / "b_42_local_jupyter_b_mad6.pt",
    "c": PROJECT_ROOT / "runs" / "mad6_checkpoints" / "c_42_local_jupyter_c_mad6.pt",
    "d": PROJECT_ROOT / "runs" / "mad6_checkpoints" / "d_42_d_42_spatial_attention_test_mad6.pt",
}


def build_model(kind):
    if kind == "a":
        return ConvNeXtBaseline(num_classes=5)
    if kind == "b":
        return ConvNeXtConcatFusion(num_classes=5)
    if kind == "c":
        return ConvNeXtWeightedFusion(num_classes=5)
    return ConvNeXtSpatialAttentionFusion(num_classes=5)


def run_eval(models: dict, tag: str, results: dict):
    device = "cuda" if torch.cuda.is_available() else "cpu"
    for kind, ckpt in models.items():
        if not ckpt.exists():
            print(f"[skip] {kind}: khong thay {ckpt}")
            continue
        model = build_model(kind).to(device)
        state = torch.load(ckpt, map_location=device, weights_only=False)
        if isinstance(state, dict) and "state_dict" in state:
            state = state["state_dict"]
        model.load_state_dict(state)
        model.eval()

        y_true, y_pred = [], []
        with torch.no_grad():
            for img, fs_label in ds:
                x = img.unsqueeze(0).to(device)
                logits = model(x)
                probs = torch.softmax(logits, dim=1)[0]
                cand = [(i, probs[i].item()) for i in fs_to_model]
                best = max(cand, key=lambda t: t[1])
                y_pred.append(best[0])
                y_true.append(fs_to_model[fs_label])

        y_true, y_pred = np.array(y_true), np.array(y_pred)
        acc = float((y_true == y_pred).mean())
        f1 = float(f1_score(y_true, y_pred, average="macro"))
        cm = confusion_matrix(y_true, y_pred)
        results[f"{kind}_{tag}"] = {"n": int(len(y_true)), "acc": acc, "macro_f1": f1, "cm": cm.tolist()}
        print(f"\n=== Model {kind.upper()} [{tag}] (Figshare external, n={len(y_true)}) ===")
        print(f"Accuracy: {acc:.4f} | Macro-F1: {f1:.4f}")
        names = [CLASSES5[i] for i in fs_to_model]
        print("CM (rows=truth, cols=pred), cols:", names)
        for row in cm:
            print("  ", row.tolist())


def main():
    global ds, fs_to_model
    ds = ImageFolder(str(FIGSHARE), transform=eval_transforms(224))
    print("Figshare classes:", ds.classes)
    name_map = {"Earwax plug": "Cerumen Impaction",
                "Chronic otitis media": "Chronic Otitis Media",
                "Myringosclerosis": "Myringosclerosis",
                "Normal": "Normal"}
    fs_to_model = [CLASSES5.index(name_map[c]) for c in ds.classes]

    results = {}
    if "--mad6" in sys.argv:
        run_eval(MODELS_MAD6, "mad6", results)
    else:
        run_eval(MODELS, "thr2", results)

    out = PROJECT_ROOT / "runs" / "local_reports" / "figshare_external_eval.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    json.dump(results, open(out, "w"), indent=1)
    print("\nDa luu:", out)


if __name__ == "__main__":
    main()

