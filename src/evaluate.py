"""Evaluate trên test: metrics đầy đủ + latency + params.

Chạy: .venv\\Scripts\\python.exe -m src.evaluate --model a [--seed 42]
      .venv\\Scripts\\python.exe -m src.evaluate --model g --run-dir runs/g_42_local_jupyter_g
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import torch
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.dataset import make_loaders
from common.metrics import compute_metrics, format_report
from common import metric_visuals
from models.baseline import ConvNeXtBaseline
from models.concat_fusion import ConvNeXtConcatFusion
from models.weighted_fusion import ConvNeXtWeightedFusion
from models.attention_fusion import ConvNeXtSpatialAttentionFusion
from models.convnextv2_baseline import ConvNeXtV2Baseline
from models.convnextv2_msf import ConvNeXtV2MsfFusion
from models.model_g import ConvNeXtResNetUncertaintyFusion, JS_MODES, js_mode_from_config

MODELS = {
    "a": ConvNeXtBaseline,
    "b": ConvNeXtConcatFusion,
    "c": ConvNeXtWeightedFusion,
    "d": ConvNeXtSpatialAttentionFusion,
    "e": ConvNeXtV2Baseline,
    "f": ConvNeXtV2MsfFusion,
    "g": ConvNeXtResNetUncertaintyFusion,
}


@torch.no_grad()
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=list(MODELS), required=True)
    ap.add_argument("--js-mode", choices=JS_MODES, default=None,
                     help="Model G only; default reads config.json from --run-dir")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--run-dir", type=str, default=None,
                    help="training run directory; default best.pt with newest mtime "
                         "among runs/<model>_*")
    ap.add_argument("--data-root", type=str, default=None)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--img", type=int, default=224)
    ap.add_argument("--pretrained", action="store_true",
                    help="match a run trained with ImageNet pretrained weights")
    args = ap.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    loaders, classes = make_loaders(batch_size=args.batch, img_size=args.img,
                                    root=args.data_root)
    if args.run_dir:
        run_dir = Path(args.run_dir)
    else:
        candidates = [d for d in Path("runs").glob(f"{args.model}_*")
                      if (d / "best.pt").is_file()]
        if not candidates:
            raise SystemExit(f"Không tìm thấy runs/{args.model}_*/best.pt để đánh giá")
        run_dir = max(candidates, key=lambda d: (d / "best.pt").stat().st_mtime)
        print(f"[run] chọn run mới nhất: {run_dir} "
              f"(best.pt @ {datetime.fromtimestamp((run_dir / 'best.pt').stat().st_mtime):%Y-%m-%d %H:%M:%S})")
    model_kwargs = {"num_classes": len(classes), "pretrained": args.pretrained}
    if args.model == "g":
        js_mode = js_mode_from_config(run_dir)
        if args.js_mode:
            js_mode = args.js_mode
        model_kwargs["js_mode"] = js_mode
    model = MODELS[args.model](**model_kwargs).to(device)
    ckpt = torch.load(run_dir / "best.pt", map_location=device)
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    n_params = sum(p.numel() for p in model.parameters())

    ys, preds, probs_all, rows = [], [], [], []
    gate_rows = []
    test_ds = loaders["test"].dataset
    sample_cursor = 0
    for x, y in loaders["test"]:
        x = x.to(device)
        if isinstance(model, ConvNeXtResNetUncertaintyFusion):
            logits, aux = model(x, return_aux=True)
        else:
            logits, aux = model(x), None
        if isinstance(model, ConvNeXtResNetUncertaintyFusion):
            for i in range(x.size(0)):
                gate_rows.append({
                    "gate_conv": float(aux["gate_weights"][i, 0]),
                    "gate_res": float(aux["gate_weights"][i, 1]),
                    "js": float(aux["js_disagreement"][i, 0]),
                    "entropy_sem": float(aux["uncertainty_sem"][i, 0]),
                    "entropy_tex": float(aux["uncertainty_tex"][i, 0]),
                    "true_label": classes[int(y[i])],
                })
        probs = logits.softmax(dim=1).cpu().tolist()
        batch_preds = logits.argmax(1).cpu().tolist()
        batch_true = y.tolist()
        for offset, (truth, pred, probability) in enumerate(zip(batch_true, batch_preds, probs)):
            sample_path, _ = test_ds.samples[sample_cursor + offset]
            rows.append({"path": sample_path, "true_index": truth,
                         "true_label": classes[truth], "pred_index": pred,
                         "pred_label": classes[pred],
                         **{f"prob_{name}": probability[i] for i, name in enumerate(classes)}})
        sample_cursor += x.size(0)
        ys.extend(batch_true)
        preds.extend(batch_preds)
        probs_all.extend(probs)

    score = np.asarray(probs_all) if probs_all else None
    m = compute_metrics(ys, preds, class_names=classes, y_score=score)

    metric_visuals.save_clinical_evaluation(
        ys, preds, score, classes, tag=f"eval_cli_{args.model}",
        metrics=m, title_prefix=f"Model {args.model.upper()} (CLI)")

    dummy = torch.randn(1, 3, args.img, args.img, device=device)
    for _ in range(10):
        model(dummy)
    t = time.perf_counter()
    for _ in range(100):
        model(dummy)
    latency_ms = (time.perf_counter() - t) / 100 * 1000

    result = {"model": args.model, "seed": args.seed, "run_dir": str(run_dir),
              "n_params": n_params, "latency_ms": latency_ms,
              "device": device, "metrics": m}
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    with (run_dir / "predictions.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    if gate_rows:
        with (run_dir / "gate_examples.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(gate_rows[0].keys()))
            writer.writeheader()
            writer.writerows(gate_rows[:20])
    print(format_report(m))
    print(f"\nparams: {n_params:,} | latency: {latency_ms:.2f} ms/inference (batch=1, {device})")
    print(f"saved: {run_dir / 'metrics.json'} and {run_dir / 'predictions.csv'}")
    if gate_rows:
        print(f"saved: {run_dir / 'gate_examples.csv'}")


if __name__ == "__main__":
    main()
