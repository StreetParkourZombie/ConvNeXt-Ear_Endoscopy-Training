"""Chờ model A (seed 42) xong, rồi tự động chạy B, C và evaluate cả 3."""
from __future__ import annotations

import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
WAIT_FILE = ROOT / "runs" / "a_42" / "history.json"


def info(msg: str) -> None:
    print(f"[autorun] {msg}", flush=True)  # ASCII only, tranh loi cp1252


info("waiting for model a_42 to finish...")
while not WAIT_FILE.exists():
    time.sleep(30)

for m in ("b", "c"):
    info(f">>> train model {m}")
    subprocess.run([sys.executable, "-m", "src.train", "--model", m,
                    "--seed", "42", "--epochs", "50"], cwd=ROOT, check=True)

for m in ("a", "b", "c"):
    info(f">>> evaluate model {m}")
    subprocess.run([sys.executable, "-m", "src.evaluate", "--model", m,
                    "--seed", "42"], cwd=ROOT, check=True)

info("DONE - all 3 models trained + evaluated.")