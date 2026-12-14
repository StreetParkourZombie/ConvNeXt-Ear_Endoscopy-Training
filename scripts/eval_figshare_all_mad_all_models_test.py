"""Evaluate MAD checkpoints A-G on Figshare/Chile external test set.

Results go to logs/test only. Checkpoints in logs/backup stay untouched.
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
from src.models.model_g import ConvNeXtResNetUncertaintyFusion
from src.models.weighted_fusion import ConvNeXtWeightedFusion

FIGSHARE = ROOT / "datasets" / "Figshare" / "Testing"
BACKUP = ROOT / "logs" / "backup"
OUT_DIR = ROOT / "logs" / "test"
OUT_CSV = OUT_DIR / "figshare_all_mad_all_models_test.csv"
OUT_JSON = OUT_DIR / "figshare_all_mad_all_models_test.json"
OUT_LOG = OUT_DIR / "figshare_all_mad_all_models_test.log"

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
    "g": "g_42_local_jupyter_g",
}
KINDS = "abcdefg"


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
        "g": lambda: ConvNeXtResNetUncertaintyFusion(num_classes=5),
    }
    return builders[kind]()


def find_checkpoint(threshold: int, kind: str) -> Path | None:
    fragments = MODEL_DIR_FRAGMENTS[kind]
    if isinstance(fragments, str):
        fragments = (fragments,)
    root = BACKUP / f"mad_{threshold}"
    for fragment in fragments:
        ckpt = root / fragment / "best.pt"
        if ckpt.is_file():
            return ckpt
    return None


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []

    def emit(text: str) -> None:
        print(text, flush=True)
        lines.append(text)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.backends.cudnn.benchmark = True
    dataset = FigshareDataset(FIGSHARE)
    loader = DataLoader(dataset, batch_size=16, shuffle=False, num_workers=0, pin_memory=True)
    allowed = [CLASSES5.index(CLASS_MAP[c]) for c in dataset.classes]
    emit(f"device={device} n={len(dataset)} classes={dataset.classes} allowed={allowed}")

    results: dict[tuple[int, str], dict] = {}
    skipped: list[tuple[int, str, str]] = []
    failed: list[tuple[int, str, str]] = []
    for threshold in range(1, 7):
        for kind in KINDS:
            ckpt = find_checkpoint(threshold, kind)
            if ckpt is None:
                reason = "missing checkpoint"
                skipped.append((threshold, kind, reason))
                emit(f"[skip] MAD={threshold} {kind.upper()}: {reason}")
                continue
            try:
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
                emit(f"MAD={threshold} {kind.upper()}: acc={acc:.6f} f1={f1:.6f}")
                del model
                torch.cuda.empty_cache()
            except Exception as exc:
                failed.append((threshold, kind, f"{type(exc).__name__}: {exc}"))
                emit(f"[fail] MAD={threshold} {kind.upper()}: {type(exc).__name__}: {exc}")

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
                kind.upper(),
                row["checkpoint"],
                row["n"],
                f"{row['accuracy']:.12f}",
                f"{row['macro_f1']:.12f}",
                json.dumps(row["confusion_matrix"], separators=(",", ":")),
            ])

    emit(f"evaluated={len(results)} skipped={len(skipped)} failed={len(failed)}")
    emit(f"skipped_detail={json.dumps(skipped)}")
    emit(f"failed_detail={json.dumps(failed)}")
    emit(f"saved {OUT_CSV}")
    emit(f"saved {OUT_JSON}")
    OUT_LOG.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

