"""Evaluate trên test: metrics đầy đủ + latency + params.

Chạy: .venv\\Scripts\\python.exe -m src.evaluate --model a [--seed 42]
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

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.dataset import make_loaders
from common.metrics import compute_metrics, format_report
from models.baseline import ConvNeXtBaseline
from models.concat_fusion import ConvNeXtConcatFusion
from models.weighted_fusion import ConvNeXtWeightedFusion
from models.attention_fusion import ConvNeXtSpatialAttentionFusion

MODELS = {
    "a": ConvNeXtBaseline,
    "b": ConvNeXtConcatFusion,
    "c": ConvNeXtWeightedFusion,
    "d": ConvNeXtSpatialAttentionFusion,
}


@torch.no_grad()
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=list(MODELS), required=True)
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
    model = MODELS[args.model](num_classes=len(classes),
                               pretrained=args.pretrained).to(device)
    if args.run_dir:
        run_dir = Path(args.run_dir)
    else:
        # Chọn run MỚI NHẤT theo mtime của best.pt — KHÔNG sort theo tên thư mục,
        # vì thứ tự alphabet không phản ánh thời điểm chạy (a_42_test_clean_split
        # đứng sau a_42_local_jupyter_a dù cũ hơn) và dễ đánh giá nhầm run chạy dở.
        candidates = [d for d in Path("runs").glob(f"{args.model}_*")
                      if (d / "best.pt").is_file()]
        if not candidates:
            raise SystemExit(f"Không tìm thấy runs/{args.model}_*/best.pt để đánh giá")
        run_dir = max(candidates, key=lambda d: (d / "best.pt").stat().st_mtime)
        print(f"[run] chọn run mới nhất: {run_dir} "
              f"(best.pt @ {datetime.fromtimestamp((run_dir / 'best.pt').stat().st_mtime):%Y-%m-%d %H:%M:%S})")
    ckpt = torch.load(run_dir / "best.pt", map_location=device)
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    n_params = sum(p.numel() for p in model.parameters())

    ys, preds, rows = [], [], []
    test_ds = loaders["test"].dataset
    for batch_idx, (x, y) in enumerate(loaders["test"]):
        x = x.to(device)
        logits = model(x)
        probs = logits.softmax(dim=1).cpu().tolist()
        batch_preds = logits.argmax(1).cpu().tolist()
        batch_true = y.tolist()
        start = batch_idx * args.batch
        for offset, (truth, pred, probability) in enumerate(zip(batch_true, batch_preds, probs)):
            sample_path, _ = test_ds.samples[start + offset]
            rows.append({"path": sample_path, "true_index": truth,
                         "true_label": classes[truth], "pred_index": pred,
                         "pred_label": classes[pred],
                         **{f"prob_{name}": probability[i] for i, name in enumerate(classes)}})
        ys.extend(batch_true)
        preds.extend(batch_preds)

    m = compute_metrics(ys, preds, class_names=classes)

    # latency: 100 lần forward batch 1 (warmup 10)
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
    print(format_report(m))
    print(f"\nparams: {n_params:,} | latency: {latency_ms:.2f} ms/inference (batch=1, {device})")
    print(f"saved: {run_dir / 'metrics.json'} and {run_dir / 'predictions.csv'}")


if __name__ == "__main__":
    main()