"""Training loop chung cho các thí nghiệm (A–E).

Chạy (từ thư mục gốc D:\\Master Exers\\Deep Learning):
  .venv\\Scripts\\python.exe -m src.train --model a --epochs 50
  .venv\\Scripts\\python.exe -m src.train --model b
  .venv\\Scripts\\python.exe -m src.train --model c
  .venv\\Scripts\\python.exe -m src.train --model e

Tiến trình ghi mỗi epoch (history.json + progress.json + last.pt gồm optimizer/scheduler)
→ nếu tắt máy giữa chừng, chạy lại với --resume sẽ train tiếp từ epoch dở dang.

Checkpoint tốt nhất chọn theo val macro-F1. Test KHÔNG đụng ở phase train.
"""
from __future__ import annotations

import argparse
import json
import random
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR, LinearLR, SequentialLR

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common.dataset import make_loaders
from common.transforms import train_transforms
from torchvision.datasets import ImageFolder
from torch.utils.data import DataLoader
from common.metrics import compute_metrics
from models.baseline import ConvNeXtBaseline
from models.concat_fusion import ConvNeXtConcatFusion
from models.weighted_fusion import ConvNeXtWeightedFusion
from models.attention_fusion import ConvNeXtSpatialAttentionFusion
from models.convnextv2_baseline import ConvNeXtV2Baseline
from models.convnextv2_msf import ConvNeXtV2MsfFusion
from models.model_g import (
    ConvNeXtResNetUncertaintyFusion, JS_MODES, js_mode_from_config,
)

MODELS = {
    "a": ConvNeXtBaseline,
    "b": ConvNeXtConcatFusion,
    "c": ConvNeXtWeightedFusion,
    "d": ConvNeXtSpatialAttentionFusion,
    "e": ConvNeXtV2Baseline,
    "f": ConvNeXtV2MsfFusion,
    "g": ConvNeXtResNetUncertaintyFusion,
}

OUT_DIR = Path("runs")
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)


class _Tee:
    """Write console output to both terminal and the current run log."""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, text):
        for stream in self.streams:
            stream.write(text)
            stream.flush()

    def flush(self):
        for stream in self.streams:
            stream.flush()


def set_seed(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def train_epoch(model, loader, criterion, optimizer, device):
    model.train()
    tot, corr, loss_sum = 0, 0, 0.0
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad()
        out = model(x)
        loss = criterion(out, y)
        loss.backward()
        optimizer.step()
        loss_sum += loss.item() * x.size(0)
        corr += (out.argmax(1) == y).sum().item()
        tot += x.size(0)
    return loss_sum / tot, corr / tot


@torch.no_grad()
def evaluate(model, loader, device):
    model.eval()
    ys, preds, loss_sum, tot = [], [], 0.0, 0
    criterion = nn.CrossEntropyLoss()
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        out = model(x)
        loss_sum += criterion(out, y).item() * x.size(0)
        ys.extend(y.cpu().tolist())
        preds.extend(out.argmax(1).cpu().tolist())
        tot += x.size(0)
    m = compute_metrics(ys, preds)
    m["loss"] = loss_sum / tot
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=list(MODELS), required=True)
    ap.add_argument("--epochs", type=int, default=50)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--wd", type=float, default=5e-4)
    ap.add_argument("--warmup", type=int, default=5)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--patience", type=int, default=10)
    ap.add_argument("--img", type=int, default=224)
    ap.add_argument("--workers", type=int, default=0)
    ap.add_argument("--data-root", type=str, default=None,
                    help="dataset split root; overrides OTOSCOPE_DATA_ROOT")
    ap.add_argument("--pretrained", action="store_true",
                    help="opt in to ImageNet pretrained ConvNeXt weights; default is from scratch")
    ap.add_argument("--tag", type=str, default="",
                    help="stable run suffix; omit for a unique timestamped run")
    ap.add_argument("--resume", action="store_true",
                    help="continue from last.pt if present")
    ap.add_argument("--train-root", type=str, default=None,
                    help="override train root; val/test stay under --data-root")
    ap.add_argument("--js-mode", choices=JS_MODES, default="js_as_feature",
                     help="Model G only: how JS disagreement enters the gate")
    ap.add_argument("--lambda-js", type=float, default=0.25,
                     help="Model G only: strength when --js-mode=js_as_modulator")
    args = ap.parse_args()

    tag = (f"{args.model}_{args.seed}_{args.tag}" if args.tag else
           f"{args.model}_{args.seed}_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    run_dir = OUT_DIR / tag
    last_ckpt = run_dir / "last.pt"

    set_seed(args.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    init_mode = "imagenet_pretrained" if args.pretrained else "random_from_scratch"
    print(f"[env] device={device} model={args.model} seed={args.seed} init={init_mode}")

    loaders, classes = make_loaders(batch_size=args.batch,
                                    num_workers=args.workers, img_size=args.img,
                                    root=args.data_root)
    if args.train_root:
        train_ds = ImageFolder(f"{args.train_root}/train",
                               transform=train_transforms(args.img))
        if train_ds.classes != classes:
            raise SystemExit(f"class mismatch: train={train_ds.classes} val/test={classes}")
        loaders["train"] = DataLoader(
            train_ds, batch_size=args.batch, shuffle=True,
            num_workers=args.workers, drop_last=False)
    model_kwargs = {"num_classes": len(classes), "pretrained": args.pretrained}
    if args.model == "g":
        if args.resume and last_ckpt.exists():
            args.js_mode = js_mode_from_config(run_dir)
        model_kwargs.update({"js_mode": args.js_mode, "lambda_js": args.lambda_js})
    model = MODELS[args.model](**model_kwargs).to(device)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[model] {args.model} params={n_params:,} classes={classes}")

    criterion = nn.CrossEntropyLoss()
    optimizer = AdamW(model.parameters(), lr=args.lr, weight_decay=args.wd)
    base = torch.optim.lr_scheduler.LambdaLR(optimizer, lambda e: 0.0)  # placeholder
    scheduler = SequentialLR(
        optimizer,
        [LinearLR(optimizer, start_factor=0.05, total_iters=args.warmup),
         CosineAnnealingLR(optimizer, T_max=args.epochs - args.warmup)],
        milestones=[args.warmup])

    run_dir.mkdir(parents=True, exist_ok=True)
    log_file = (run_dir / "run.log").open("a", encoding="utf-8")
    sys.stdout = _Tee(sys.__stdout__, log_file)
    sys.stderr = _Tee(sys.__stderr__, log_file)
    print(f"[run] log={run_dir / 'run.log'}", flush=True)
    (run_dir / "config.json").write_text(json.dumps({**vars(args),
        "device": device, "classes": classes, "n_params": n_params,
        "initialization_mode": init_mode,
        "data_root": str(args.data_root or "OTOSCOPE_DATA_ROOT/default"),
        "train_root": str(args.train_root or "same as data_root")},
        indent=2), encoding="utf-8")

    best = {"macro_f1": -1.0}
    hist = []
    t0 = time.time()
    patience_left = args.patience
    start_ep = 1

    # ---- resume: load last.pt + lịch sử + tiến trình (an toàn khi tắt máy giữa chừng)
    if args.resume and last_ckpt.exists():
        ck = torch.load(last_ckpt, map_location=device)
        model.load_state_dict(ck["state_dict"])
        optimizer.load_state_dict(ck["optimizer"])
        scheduler.load_state_dict(ck["scheduler"])
        start_ep = ck["epoch"] + 1
        hp = run_dir / "history.json"
        if hp.exists():
            hist = json.loads(hp.read_text(encoding="utf-8"))
            best = {"macro_f1": max(e["val_macro_f1"] for e in hist)}
        pp = run_dir / "progress.json"
        if pp.exists():
            prog = json.loads(pp.read_text(encoding="utf-8"))
            patience_left = prog["patience_left"]
            if best["macro_f1"] < 0:
                best = {"macro_f1": prog["best_macro_f1"]}
        # best cần đủ keys (epoch/val_acc/val_loss) cho early-stop print và best_meta.json
        if "epoch" not in best:
            best_f1 = best["macro_f1"]
            be = max((e for e in hist if e["val_macro_f1"] >= best_f1), key=lambda e: e["epoch"])
            best = {"macro_f1": best_f1, "epoch": be["epoch"],
                    "val_acc": be["val_acc"], "val_loss": be["val_loss"]}
        print(f"[resume] {tag} tiếp tục từ epoch {start_ep} "
              f"(best macro-F1 {best['macro_f1']:.4f}, patience {patience_left})", flush=True)
    elif args.resume:
        print(f"[resume] không thấy {last_ckpt} — train mới từ đầu", flush=True)

    for ep in range(start_ep, args.epochs + 1):
        tr_loss, tr_acc = train_epoch(model, loaders["train"], criterion, optimizer, device)
        val = evaluate(model, loaders["val"], device)
        hist.append({"epoch": ep, "train_loss": tr_loss, "train_acc": tr_acc,
                     "val_loss": val["loss"], "val_acc": val["accuracy"],
                     "val_macro_f1": val["macro_f1"]})
        print(f"[ep {ep:02d}] loss {tr_loss:.4f} acc {tr_acc:.4f} | "
              f"val loss {val['loss']:.4f} acc {val['accuracy']:.4f} f1 {val['macro_f1']:.4f} "
              f"({time.time() - t0:.0f}s)", flush=True)

        if val["macro_f1"] > best["macro_f1"]:
            best = {"macro_f1": val["macro_f1"], "epoch": ep,
                    "val_acc": val["accuracy"], "val_loss": val["loss"]}
            torch.save({"state_dict": model.state_dict(), "epoch": ep}, run_dir / "best.pt")
            patience_left = args.patience
        else:
            patience_left -= 1

        scheduler.step()
        (run_dir / "history.json").write_text(json.dumps(hist, indent=2), encoding="utf-8")
        prog = {"epoch": ep, "best_macro_f1": best["macro_f1"],
                "patience_left": patience_left, "lr": optimizer.param_groups[0]["lr"]}
        (run_dir / "progress.json").write_text(json.dumps(prog, indent=2), encoding="utf-8")
        torch.save({"state_dict": model.state_dict(), "optimizer": optimizer.state_dict(),
                    "scheduler": scheduler.state_dict(), "epoch": ep}, run_dir / "last.pt")

        if patience_left <= 0:
            print(f"[early stop] epoch {ep} (best val F1 {best['macro_f1']:.4f} @ ep {best['epoch']})")
            break

    # lưu history + thông số
    (run_dir / "history.json").write_text(json.dumps(hist, indent=2), encoding="utf-8")
    # config.json được ghi ngay khi tạo run để bảo toàn cấu hình kể cả khi bị gián đoạn.
    best["n_params"] = n_params
    best["classes"] = classes
    (run_dir / "best_meta.json").write_text(json.dumps(best, indent=2), encoding="utf-8")
    print(f"[done] {tag} best val macro-F1 = {best['macro_f1']:.4f} @ epoch {best['epoch']}")
    print(f"       run dir: {run_dir}")


if __name__ == "__main__":
    main()