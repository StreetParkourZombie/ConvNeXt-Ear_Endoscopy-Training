"""Chay 5-fold Stratified Group K-Fold: train + evaluate tung fold, gop ket qua.

Chay: .venv\\Scripts\\python.exe scripts/run_kfold.py [--epochs 30] [--folds 1,2,3,4,5]

Moi fold: train tren data/folds/foldK/train, chon best.pt theo val macro-F1,
roi evaluate tren data/folds/foldK/test. Ket qua gop -> runs/_kfold/summary.json
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = str(ROOT / ".venv" / "Scripts" / "python.exe")
KF = ROOT / "runs" / "_kfold"


def run(cmd: list[str], logf):
    t = time.time()
    with logf.open("a", encoding="utf-8") as f:
        f.write("\n>>> " + " ".join(cmd) + "\n")
        f.flush()
        p = subprocess.run(cmd, cwd=str(ROOT), stdout=f, stderr=subprocess.STDOUT,
                           env={**__import__("os").environ,
                                "PYTHONIOENCODING": "utf-8"})
    return p.returncode, time.time() - t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--folds", type=str, default="1,2,3,4,5")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--patience", type=int, default=10)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--wd", type=float, default=5e-4)
    ap.add_argument("--tag", type=str, default="kfold")
    args = ap.parse_args()

    KF.mkdir(parents=True, exist_ok=True)
    logf = KF / "kfold.log"
    folds = [int(x) for x in args.folds.split(",") if x.strip()]
    summary_path = KF / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8")) if summary_path.exists() else {}

    for k in folds:
        root = ROOT / "data" / "folds" / f"fold{k}"
        if not (root / "train").is_dir():
            print(f"[skip] fold {k}: thieu {root}")
            continue
        tag = f"{args.tag}_f{k}"
        run_dir = ROOT / "runs" / f"a_{args.seed}_{tag}"
        cmd = [PY, "-m", "src.train", "--model", "a",
               "--epochs", str(args.epochs), "--batch", str(args.batch),
               "--lr", str(args.lr), "--wd", str(args.wd),
               "--seed", str(args.seed), "--patience", str(args.patience),
               "--workers", "0", "--data-root", str(root).replace("\\", "/"),
               "--tag", tag]
        if (run_dir / "last.pt").exists() and not (run_dir / "best_meta.json").exists():
            cmd.append("--resume")
        print(f"[fold {k}] train -> {run_dir.name}", flush=True)
        rc, dt = run(cmd, logf)
        print(f"[fold {k}] train rc={rc} in {dt/60:.1f} min", flush=True)

        ev = [PY, "-m", "src.evaluate", "--model", "a", "--seed", str(args.seed),
              "--run-dir", f"runs/{run_dir.name}",
              "--data-root", str(root).replace("\\", "/")]
        rc2, dt2 = run(ev, logf)
        print(f"[fold {k}] eval rc={rc2} in {dt2/60:.1f} min", flush=True)

        mp = run_dir / "metrics.json"
        if mp.exists():
            m = json.loads(mp.read_text(encoding="utf-8"))
            bm = json.loads((run_dir / "best_meta.json").read_text(encoding="utf-8"))
            summary[str(k)] = {"run_dir": run_dir.name,
                               "best_epoch": bm["epoch"],
                               "best_val_f1": bm["macro_f1"],
                               "best_val_acc": bm["val_acc"],
                               "test": m["metrics"]}
            summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
            print(f"[fold {k}] test macro-F1 {m['metrics']['macro_f1']:.4f} "
                  f"(val {bm['macro_f1']:.4f} @ ep {bm['epoch']})", flush=True)

    print("\n[done] ", summary_path)


if __name__ == "__main__":
    main()

