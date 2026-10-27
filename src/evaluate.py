"""Evaluate trên test: metrics đầy đủ + latency + params.

Chạy: .venv\\Scripts\\python.exe -m src.evaluate --model a [--seed 42]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.dataset import make_loaders
from common.metrics import compute_metrics, format_report
from models.baseline import ConvNeXtBaseline
from models.concat_fusion import ConvNeXtConcatFusion
from models.weighted_fusion import ConvNeXtWeightedFusion

MODELS = {
    "a": ConvNeXtBaseline,
    "b": ConvNeXtConcatFusion,
    "c": ConvNeXtWeightedFusion,
}


@torch.no_grad()
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=list(MODELS), required=True)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--img", type=int, default=224)
    args = ap.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    loaders, classes = make_loaders(batch_size=args.batch, img_size=args.img)
    model = MODELS[args.model](num_classes=len(classes)).to(device)
    ckpt = torch.load(f"runs/{args.model}_{args.seed}/best.pt", map_location=device)
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    n_params = sum(p.numel() for p in model.parameters())

    ys, preds = [], []
    for x, y in loaders["test"]:
        x = x.to(device)
        ys.extend(y.tolist())
        preds.extend(model(x).argmax(1).cpu().tolist())

    m = compute_metrics(ys, preds, class_names=classes)

    # latency: 100 lần forward batch 1 (warmup 10)
    dummy = torch.randn(1, 3, args.img, args.img, device=device)
    for _ in range(10):
        model(dummy)
    t = time.perf_counter()
    for _ in range(100):
        model(dummy)
    latency_ms = (time.perf_counter() - t) / 100 * 1000

    result = {"model": args.model, "seed": args.seed, "n_params": n_params,
              "latency_ms": latency_ms, "metrics": m}
    out = Path("runs") / f"{args.model}_{args.seed}" / "test_result.json"
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(format_report(m))
    print(f"\nparams: {n_params:,} | latency: {latency_ms:.2f} ms/inference (batch=1, {device})")
    print(f"saved: {out}")


if __name__ == "__main__":
    main()