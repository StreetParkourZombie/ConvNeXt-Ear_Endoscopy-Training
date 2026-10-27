"""Batch runner: train A → B → C (mỗi model 1 seed), rồi evaluate cả 3."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PY = sys.executable
ROOT = Path(__file__).resolve().parents[1]
MODELS = ["a", "b", "c"]
SEED = 42


def run(script: str, *args: str):
    cmd = [PY, "-m", script, *args]
    print(f"\n{'=' * 70}\n>>> {' '.join(cmd)}\n{'=' * 70}", flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)


def main():
    for m in MODELS:
        run("src.train", "--model", m, "--seed", str(SEED))
    print("\n--- Evaluate ---", flush=True)
    for m in MODELS:
        run("src.evaluate", "--model", m, "--seed", str(SEED))


if __name__ == "__main__":
    main()