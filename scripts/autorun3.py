"""Chờ train C (orphan process) kết thúc, rồi evaluate A/B/C.

Cách dùng: chạy nền sau khi train C đã được khởi động.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
C_DONE = ROOT / "runs" / "c_42" / "history.json"


def info(msg: str) -> None:
    print(f"[autorun3] {msg}", flush=True)


info("waiting for runs/c_42/history.json ...")
while not C_DONE.exists():
    time.sleep(30)

for m in ("a", "b", "c"):
    info(f">>> evaluate model {m}")
    subprocess.run([sys.executable, "-m", "src.evaluate", "--model", m,
                    "--seed", "42"], cwd=ROOT, check=True)

info("DONE - A/B/C evaluated. See runs/*/test_result.json")