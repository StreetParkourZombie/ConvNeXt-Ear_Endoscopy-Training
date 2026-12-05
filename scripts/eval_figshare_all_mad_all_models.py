"""Evaluate all available MAD checkpoints A-F on Figshare external test set.

Writes:
  logs/backup/figshare_all_mad_all_models.csv
  runs/local_reports/figshare_all_mad_all_models.json

Existing per-threshold backup CSV files are left untouched.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from torch.utils.data import DataLoader, Dataset

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.common.transforms import eval_transforms
from src.models.attention_fusion import ConvNeXtSpatialAttentionFusion
from src.models.baseline import ConvNeXtBaseline
from src.models.concat_fusion import ConvNeXtConcatFusion
from src.models.convnextv2_baseline import ConvNeXtV2Baseline
from src.models.convnextv2_msf import ConvNeXtV2MsfFusion
from src.models.weighted_fusion import ConvNeXtWeightedFusion

FIGSHARE = ROOT / "datasets" / "Figshare" / "Testing"
BACKUP = ROOT / "logs" / "backup"
OUT_CSV = BACKUP / "figshare_all_mad_all_models.csv"
OUT_JSON = ROOT / "runs" / "local_reports" / "figshare_all_mad_all_models.json"

CLASSES5 = [
    "Acute Otitis Media",
    "Cerumen Impaction",
    "Chronic Otitis Media",
    "Myringosclerosis",
    "Normal",
]
CLASS_MAP = {
    "Earwax plug": "Cerumen Impaction",
    "Chronic otitis media": "Chronic Otitis Media",
    "Myringosclerosis": "Myringosclerosis",
    "Normal": "Normal",
}
MODEL_DIR_FRAGMENTS = {
    "a": "a_42_local_jupyter_a",
    "b": "b_42_local_jupyter_b",
    "c": "c_42_local_jupyter_c",
    "d": ("d_42_d_42_spatial_attention_test", "d_42_local_jupyter_d"),
    "e": "e_42_local_jupyter_e",
    "f": "f_42_local_jupyter_f",
}


class FigshareDataset(Dataset):
    def __init__(self, root: Path):
        self.transform = eval_transforms(224)
        self.samples: list[tuple[Path, int]] = []
        self.classes = list(CLASS_MAP)
        for folder in self.classes:
            target = CLASSES5.index(CLASS_MAP[folder])
            for path in sorted((root / folder).glob("*")):
                if path.is_file():
                    self.samples.append((path, target))

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, index: int):
        path, target = self.samples[index]
        with Image.open(path) as image:
            x = self.transform(image.convert("RGB"))
        return x, target


def build_model(kind: str) -> torch.nn.Module:
    builders = {
        "a": lambda: ConvNeXtBaseline(num_classes=5),
        "b": lambda: ConvNeXtConcatFusion(num_classes=5),
        "c": lambda: ConvNeXtWeightedFusion(num_classes=5),
        "d": lambda: ConvNeXtSpatialAttentionFusion(num_classes=5),
        "e": lambda: ConvNeXtV2Baseline(num_classes=5),
        "f": lambda: ConvNeXtV2MsfFusion(num_classes=5),
    }
    return builders[kind]()


def find_checkpoint(threshold: int, kind: str) -> Path | None:
    if kind == "d":
        fragments = MODEL_DIR_FRAGMENTS["d"]
    else:
        fragments = (MODEL_DIR_FRAGMENTS[kind],)
    root = BACKUP / f"mad_{threshold}"
    for fragment in fragments:
        ckpt = root / fragment / "best.pt"
        if ckpt.is_file():
            return ckpt
    return None


def main() -> None:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.backends.cudnn.benchmark = True
    dataset = FigshareDataset(FIGSHARE)
    loader = DataLoader(dataset, batch_size=16, shuffle=False, num_workers=0, pin_memory=True)
    allowed = [CLASSES5.index(CLASS_MAP[c]) for c in dataset.classes]
    print("device", device, "n", len(dataset), "classes", dataset.classes, flush=True)

    results: dict[tuple[int, str], dict] = {}
    for threshold in range(1, 7):
        for kind in "abcdef":
            ckpt = find_checkpoint(threshold, kind)
            if ckpt is None:
                print(f"[skip] MAD={threshold} {kind.upper()}: missing checkpoint", flush=True)
                continue
            model = build_model(kind).to(device)
            state = torch.load(ckpt, map_location=device, weights_only=False)
            if isinstance(state, dict) and "state_dict" in state:
                state = state["state_dict"]
            model.load_state_dict(state)
            model.eval()

            y_true, y_pred = [], []
            with torch.inference_mode():
                for x, y in loader:
                    logits = model(x.to(device, non_blocking=True))
                    probs = torch.softmax(logits, dim=1)
                    masked = probs[:, allowed].argmax(dim=1).cpu().numpy()
                    y_pred.extend([allowed[int(i)] for i in masked])
                    y_true.extend(y.numpy().tolist())

            y_true_arr = np.asarray(y_true)
            y_pred_arr = np.asarray(y_pred)
            acc = float(accuracy_score(y_true_arr, y_pred_arr))
            f1 = float(f1_score(y_true_arr, y_pred_arr, average="macro", labels=allowed))
            cm = confusion_matrix(y_true_arr, y_pred_arr, labels=allowed).tolist()
            results[(threshold, kind)] = {
                "checkpoint": str(ckpt.relative_to(ROOT)).replace("\\", "/"),
                "n": len(y_true_arr),
                "accuracy": acc,
                "macro_f1": f1,
                "confusion_matrix": cm,
            }
            print(f"MAD={threshold} {kind.upper()}: acc={acc:.6f} f1={f1:.6f}", flush=True)
            del model
            torch.cuda.empty_cache()

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    serializable = {f"{t}_{k}": v for (t, k), v in results.items()}
    OUT_JSON.write_text(json.dumps(serializable, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow([
            "threshold", "model", "checkpoint", "n", "accuracy", "macro_f1",
            "confusion_matrix_rows_true_cols_pred",
        ])
        for (threshold, kind), row in sorted(results.items()):
            writer.writerow([
                threshold,
                kind,
                row["checkpoint"],
                row["n"],
                f"{row['accuracy']:.12f}",
                f"{row['macro_f1']:.12f}",
                json.dumps(row["confusion_matrix"], separators=(",", ":")),
            ])
    print("saved", OUT_CSV, flush=True)
    print("saved", OUT_JSON, flush=True)


if __name__ == "__main__":
    main()

