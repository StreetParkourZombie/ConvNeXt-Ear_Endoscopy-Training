"""Compute ECE and fit scalar temperatures for Model G on validation data.

Temperature scaling follows Guo et al., ICML 2017; per-branch fitting follows
UAGF 2026 (models/temperature.py:14-68). Fifteen equal-width bins match
DBCANet 2026 (src/evaluation/calibration.py:16-38).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from scipy.optimize import minimize_scalar
from torch.utils.data import DataLoader

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.dataset import make_loaders
from models.model_g import (
    ConvNeXtResNetUncertaintyFusion, JS_MODES, js_mode_from_config,
)


@torch.no_grad()
def expected_calibration_error(probs: np.ndarray, labels: np.ndarray,
                               n_bins: int = 15) -> float:
    """Overall ECE with equal-width confidence bins."""
    conf = probs.max(axis=1)
    pred = probs.argmax(axis=1)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    for i in range(n_bins):
        mask = (conf > edges[i]) & (conf <= edges[i + 1])
        if not mask.any():
            continue
        acc = float((pred[mask] == labels[mask]).mean())
        ece += float(mask.mean()) * abs(acc - float(conf[mask].mean()))
    return float(ece)


@torch.no_grad()
def fit_temperature(logits: torch.Tensor, labels: torch.Tensor,
                    bounds: tuple = (0.1, 10.0)) -> float:
    """Minimize NLL over one scalar temperature."""
    def nll(t: float) -> float:
        return float(F.cross_entropy(logits / t, labels).item())
    result = minimize_scalar(nll, bounds=bounds, method="bounded")
    return float(result.x)


@torch.no_grad()
def collect(model, loader: DataLoader, device: torch.device):
    model.eval()
    gate_logits, cls_logits, labels = [], [], []
    for x, y in loader:
        x = x.to(device)
        fused, aux = model._gated_features(x)
        logits_gate = torch.stack([
            model.uncertainty_head_conv[1](aux["features_sem"]) / model.gate_branch_temperature,
            model.uncertainty_head_res[1](aux["features_tex"]) / model.gate_branch_temperature,
        ], dim=1).cpu()
        logits_cls = (model.classifier(fused) / model.classifier_temperature).cpu()
        gate_logits.append(logits_gate)
        cls_logits.append(logits_cls)
        labels.append(y.cpu())
        if device.type == "cuda":
            torch.cuda.empty_cache()
    return torch.cat(gate_logits), torch.cat(cls_logits), torch.cat(labels)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    ap.add_argument("--data-root", default=None)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--img", type=int, default=224)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--js-mode", choices=JS_MODES, default=None,
                     help="Model G only; default reads config.json from --run-dir")
    args = ap.parse_args()
    args.batch = 1
    print(f"[calibration] batch fixed to 1 for memory safety")

    run_dir = Path(args.run_dir)
    device = torch.device(args.device)
    loaders, classes = make_loaders(batch_size=args.batch, img_size=args.img,
                                    root=args.data_root)

    js_mode = js_mode_from_config(run_dir)
    js_mode_source = "from_config"
    if args.js_mode:
        js_mode = args.js_mode
        js_mode_source = "cli_override"
    model = ConvNeXtResNetUncertaintyFusion(num_classes=len(classes), js_mode=js_mode)
    ckpt = torch.load(run_dir / "best.pt", map_location=device)
    model.load_state_dict(ckpt["state_dict"])
    gate_branch_t = float(model.gate_branch_temperature.detach().cpu().item())
    gate_branch_source = "checkpoint"
    if not np.isfinite(gate_branch_t) or gate_branch_t <= 0:
        gate_branch_t = 1.0
        gate_branch_source = "default"
    model.set_temperatures(gate_branch_t, 1.0)
    model.to(device)
    model.eval()
    for p in model.parameters():
        p.requires_grad_(False)

    _, cls_logits, labels = collect(model, loaders["val"], device)
    pre_cls = F.softmax(cls_logits, dim=1).cpu().numpy()
    labels_np = labels.numpy()

    t_cls = fit_temperature(cls_logits, labels)
    model.set_temperatures(gate_branch_t, t_cls)

    _, cls_logits, labels = collect(model, loaders["val"], device)
    post_cls = F.softmax(cls_logits, dim=1).cpu().numpy()

    result = {
        "gate_branch_temperature": gate_branch_t,
        "gate_branch_temperature_source": gate_branch_source,
        "classifier_temperature": t_cls,
        "ece_classifier_before": expected_calibration_error(pre_cls, labels_np),
        "ece_classifier_after": expected_calibration_error(post_cls, labels_np),
        "fit_split": "val",
        "bounds": [0.1, 10.0],
        "ece_bins": 15,
        "classes": classes,
        "js_mode": js_mode,
        "js_mode_source": js_mode_source,
        "run_dir": str(run_dir),
        "checkpoint": str(run_dir / "best.pt"),
    }
    (run_dir / "calibration.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    print(f"saved: {run_dir / 'calibration.json'}")


if __name__ == "__main__":
    main()
