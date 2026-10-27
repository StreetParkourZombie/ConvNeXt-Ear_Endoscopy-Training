"""Hoàn tất pipeline: train C (nếu chưa có) -> evaluate A/B/C -> đánh dấu done.

Chạy DETACHED (Start-Process) để thoát khỏi vòng đời exec session.
Mọi output ghi vào runs/finish_all.log
"""
from __future__ import annotations

import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
LOG = ROOT / "runs" / "finish_all.log"
DONE = ROOT / "runs" / "ALL_DONE.txt"


def log(msg: str) -> None:
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")


def run(script: str, *args: str) -> None:
    log(f">>> {script} {' '.join(args)}")
    try:
        subprocess.run([sys.executable, "-m", script, *args], cwd=ROOT, check=True,
                       timeout=3600)
        log(f"OK   {script}")
    except subprocess.CalledProcessError as e:
        log(f"FAIL {script} rc={e.returncode}")
        raise


def main() -> None:
    log("=== finish_all started ===")
    c_hist = ROOT / "runs" / "c_42" / "history.json"
    if not c_hist.exists():
        run("src.train", "--model", "c", "--seed", "42", "--epochs", "50")
    for m in ("a", "b", "c"):
        run("src.evaluate", "--model", m, "--seed", "42")
    DONE.write_text(f"finished {time.strftime('%Y-%m-%d %H:%M:%S')}\n", encoding="utf-8")
    log("=== ALL DONE ===")


if __name__ == "__main__":
    main()