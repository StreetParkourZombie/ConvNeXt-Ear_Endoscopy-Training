"""Evaluate MAD=1 checkpoints A-F on Figshare external test set.

Writes results to logs/backup/figshare_mad1_all_models.csv and
runs/local_reports/figshare_mad1_all_models.json. Existing backup CSV stays intact.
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
BACKUP = ROOT / "logs" / "backup" / "mad_1"
OUT_CSV = ROOT / "logs" / "backup" / "figshare_mad1_all_models.csv"
OUT_JSON = ROOT / "runs" / "local_reports" / "figshare_mad1_all_models.json"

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
MODEL_CKPTS = {
    "a": BACKUP / "a_42_local_jupyter_a" / "best.pt",
    "b": BACKUP / "b_42_local_jupyter_b" / "best.pt",
    "c": BACKUP / "c_42_local_jupyter_c" / "best.pt",
    "d": BACKUP / "d_42_d_42_spatial_attention_test" / "best.pt",
    "e": BACKUP / "e_42_local_jupyter_e" / "best.pt",
    "f": BACKUP / "f_42_local_jupyter_f" / "best.pt",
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


def main() -> None:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    dataset = FigshareDataset(FIGSHARE)
    loader = DataLoader(dataset, batch_size=8, shuffle=False, num_workers=0)
    allowed = [CLASSES5.index(CLASS_MAP[c]) for c in dataset.classes]
    print("device", device, "n", len(dataset), "classes", dataset.classes)

    results = {}
    for kind, ckpt in MODEL_CKPTS.items():
        if not ckpt.is_file():
            print(f"[skip] {kind}: missing {ckpt}")
            continue
        model = build_model(kind).to(device)
        state = torch.load(ckpt, map_location=device, weights_only=False)
        if isinstance(state, dict) and "state_dict" in state:
            state = state["state_dict"]
        model.load_state_dict(state)
        model.eval()

        y_true, y_pred = [], []
        with torch.no_grad():
            for x, y in loader:
                logits = model(x.to(device))
                probs = torch.softmax(logits, dim=1)
                masked = probs[:, allowed].argmax(dim=1).cpu().numpy()
                y_pred.extend([allowed[int(i)] for i in masked])
                y_true.extend(y.numpy().tolist())

        y_true_arr = np.asarray(y_true)
        y_pred_arr = np.asarray(y_pred)
        acc = float(accuracy_score(y_true_arr, y_pred_arr))
        f1 = float(f1_score(y_true_arr, y_pred_arr, average="macro", labels=allowed))
        cm = confusion_matrix(y_true_arr, y_pred_arr, labels=allowed).tolist()
        results[kind] = {
            "checkpoint": str(ckpt.relative_to(ROOT)).replace("\\", "/"),
            "n": len(y_true_arr),
            "accuracy": acc,
            "macro_f1": f1,
            "confusion_matrix": cm,
        }
        print(f"{kind.upper()}: acc={acc:.6f} macro_f1={f1:.6f} cm={cm}")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["threshold", "model", "checkpoint", "n", "accuracy", "macro_f1", "confusion_matrix_rows_true_cols_pred"])
        for kind, row in results.items():
            writer.writerow([
                1,
                kind,
                row["checkpoint"],
                row["n"],
                f"{row['accuracy']:.12f}",
                f"{row['macro_f1']:.12f}",
                json.dumps(row["confusion_matrix"], separators=(",", ":")),
            ])
    print("saved", OUT_CSV)
    print("saved", OUT_JSON)


if __name__ == "__main__":
    main()

