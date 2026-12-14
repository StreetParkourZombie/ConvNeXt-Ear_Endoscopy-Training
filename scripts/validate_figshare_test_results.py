"""Validate Figshare A-G MAD evaluation outputs under logs/test."""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "logs" / "test"
CSV_PATH = OUT_DIR / "figshare_all_mad_all_models_test.csv"
JSON_PATH = OUT_DIR / "figshare_all_mad_all_models_test.json"
LOG_PATH = OUT_DIR / "figshare_all_mad_all_models_test.log"

EXPECTED_THRESHOLDS = set(range(1, 7))
EXPECTED_MODELS = set("ABCDEFG")
EXPECTED_PAIRS = {(t, m) for t in EXPECTED_THRESHOLDS for m in EXPECTED_MODELS}


def main() -> None:
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    payload = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    pairs = [(int(r["threshold"]), r["model"].upper()) for r in rows]
    pair_counts = Counter(pairs)
    duplicates = sorted([p for p, c in pair_counts.items() if c > 1])
    missing = sorted(EXPECTED_PAIRS - set(pairs))
    extra = sorted(set(pairs) - EXPECTED_PAIRS)

    sizes = sorted({int(r["n"]) for r in rows})
    thresholds = sorted({p[0] for p in pairs})
    models = sorted({p[1] for p in pairs})

    json_keys = set(payload)
    expected_keys = {f"{t}_{m.lower()}" for (t, m) in EXPECTED_PAIRS}
    json_missing = sorted(expected_keys - json_keys)
    json_extra = sorted(json_keys - expected_keys)

    cm_mismatch = []
    metric_mismatch = []
    for r in rows:
        key = f"{r['threshold']}_{r['model'].lower()}"
        item = payload.get(key)
        if item is None:
            continue
        if json.loads(r["confusion_matrix_rows_true_cols_pred"]) != item["confusion_matrix"]:
            cm_mismatch.append(key)
        if abs(float(r["accuracy"]) - float(item["accuracy"])) > 1e-10:
            metric_mismatch.append((key, "accuracy"))
        if abs(float(r["macro_f1"]) - float(item["macro_f1"])) > 1e-10:
            metric_mismatch.append((key, "macro_f1"))
        if int(r["n"]) != int(item["n"]):
            metric_mismatch.append((key, "n"))

    report = {
        "csv_rows": len(rows),
        "unique_thresholds": thresholds,
        "unique_models": models,
        "unique_pairs": len(pair_counts),
        "duplicate_pairs": duplicates,
        "missing_pairs": missing,
        "extra_pairs": extra,
        "sample_counts": sizes,
        "json_keys": len(json_keys),
        "json_missing_keys": json_missing,
        "json_extra_keys": json_extra,
        "confusion_matrix_mismatch": cm_mismatch,
        "metric_mismatch": metric_mismatch,
        "log_last_lines": LOG_PATH.read_text(encoding="utf-8").splitlines()[-6:],
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

