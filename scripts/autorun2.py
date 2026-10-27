"""Chạy tuần tự: train B -> train C -> evaluate A/B/C.

Lưu ý: KHÔNG chạy song song với process khác để tránh OOM trên GPU 6GB.
"""
from __future__ import annotations

import os
import pathlib
import subprocess
import sys

os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

ROOT = pathlib.Path(__file__).resolve().parents[1]


def info(msg: str) -> None:
    print(f"[autorun2] {msg}", flush=True)


def run(script: str, *args: str) -> None:
    info(f">>> {script} {' '.join(args)}")
    subprocess.run([sys.executable, "-m", script, *args], cwd=ROOT, check=True)


if __name__ == "__main__":
    for m in ("b", "c"):
        run("src.train", "--model", m, "--seed", "42", "--epochs", "50")
    for m in ("a", "b", "c"):
        run("src.evaluate", "--model", m, "--seed", "42")
    info("DONE - B, C trained; A/B/C evaluated.")