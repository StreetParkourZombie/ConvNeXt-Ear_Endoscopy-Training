"""Tạo ảnh gốc/heatmap và metadata cho 5 slide chú ý theo lớp bệnh."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.inference import (  # noqa: E402
    MODEL_SPECS,
    ModelSpec,
    _state_dict,
    make_attention_overlay,
    predict,
)
from src.common.dataset import CLASSES  # noqa: E402
from src.models.concat_fusion import ConvNeXtConcatFusion  # noqa: E402
from src.models.weighted_fusion import ConvNeXtWeightedFusion  # noqa: E402

TEST_DIR = ROOT / "data" / "processed_kaggle" / "images" / "test"
BACKUP_DIR = ROOT / "logs" / "backup" / "mad_1"
OUT_DIR = ROOT / "docs" / "Project" / "Main" / "Presentation" / "Slides" / "figures" / "attention_classes"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SLUGS = ("aom", "cerumen", "com", "mys", "normal")


def _make_b():
    return ConvNeXtConcatFusion(num_classes=len(CLASSES), dropout=0.2, pretrained=False)


def _make_c():
    return ConvNeXtWeightedFusion(num_classes=len(CLASSES), dropout=0.2, pretrained=False)


SPECS = {
    "A": MODEL_SPECS["a"],
    "B": ModelSpec(
        internal="b", label="B", name="Concat-Fusion",
        run_dir_name="b_42_local_jupyter_b", factory=_make_b,
        native_attention=False, has_aux=False, explanation_modes=("Grad-CAM",),
        how_it_reads="GAP ở stage 2/3/4 rồi nối vector; Grad-CAM chỉ là saliency sau.",
        gradcam_layer=("stage_blocks", "2"),
    ),
    "C": ModelSpec(
        internal="c", label="C", name="Weighted-Fusion",
        run_dir_name="c_42_local_jupyter_c", factory=_make_c,
        native_attention=False, has_aux=False, explanation_modes=("Grad-CAM",),
        how_it_reads="GAP stage 2/3/4 rồi tổng theo trọng số học; saliency phụ thuộc tầng được trọng số.",
        gradcam_layer=("stage_blocks", "2"),
    ),
    "D": MODEL_SPECS["d"],
    "E": MODEL_SPECS["g"],
}

HOW_SHORT = {
    "A": "GAP stage 4; saliency sau, không cross-attention native.",
    "B": "Nối GAP stage 2/3/4; saliency dàn trên nhiều tầng.",
    "C": "Tổng trọng số stage; saliency theo tầng được trọng số.",
    "D": "Q stage 4 hỏi K/V stage 3; attention native 14×14.",
    "E": "Hai nhánh semantic/texture + gate; Grad-CAM lấy nhánh semantic.",
}


def load(spec: ModelSpec):
    path = BACKUP_DIR / spec.run_dir_name / "best.pt"
    if not path.is_file():
        raise FileNotFoundError(path)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = spec.factory().to(device)
    model.load_state_dict(_state_dict(torch.load(path, map_location=device)))
    model.eval()
    return model


def region_from_heat(heat: np.ndarray, size: tuple[int, int]) -> tuple[str, str]:
    arr = np.asarray(heat, dtype=np.float32)
    arr = (arr - arr.min()) / max(float(arr.max() - arr.min()), 1e-8)
    small = Image.fromarray(np.uint8(arr * 255), mode="L").resize(size, Image.Resampling.BILINEAR)
    weight = np.asarray(small, dtype=np.float32) ** 2
    total = float(weight.sum())
    if total <= 0:
        return "không rõ", "phân tán"
    ys, xs = np.mgrid[0:size[1], 0:size[0]]
    cx = float((xs * weight).sum() / total) / size[0]
    cy = float((ys * weight).sum() / total) / size[1]
    flat = np.sort(weight.ravel())[::-1]
    top_share = float(flat[: max(1, flat.size // 10)].sum() / total)
    concentration = "tập trung" if top_share >= 0.25 else ("trung bình" if top_share >= 0.12 else "phân tán")
    hx = "trái" if cx < 0.38 else ("phải" if cx > 0.62 else "giữa")
    vy = "trên" if cy < 0.38 else ("dưới" if cy > 0.62 else "giữa")
    if hx == "giữa" and vy == "giữa":
        region = "trung tâm"
    elif hx == "giữa":
        region = vy
    elif vy == "giữa":
        region = hx
    else:
        region = f"{vy} {hx}"
    return region, concentration


def main() -> None:
    models = {label: load(spec) for label, spec in SPECS.items()}
    payload = {"models": list(SPECS), "classes": []}

    for slug, class_name in zip(SLUGS, CLASSES):
        class_dir = TEST_DIR / class_name
        paths = sorted(p for p in class_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
        if not paths:
            raise FileNotFoundError(class_dir)
        image_path = paths[0]
        image = Image.open(image_path).convert("RGB")
        orig_path = OUT_DIR / f"{slug}_orig.png"
        image.save(orig_path)

        entry = {
            "slug": slug,
            "name": class_name,
            "source": str(image_path.relative_to(ROOT)).replace("\\", "/"),
            "models": {},
        }
        for label, spec in SPECS.items():
            model = models[label]
            mode = "Cross-attention" if label == "D" else "Grad-CAM"
            result = predict(model, spec, image, mode)
            native = result["native_attention"]
            if mode == "Cross-attention":
                if native is None:
                    raise RuntimeError("D không trả attention native")
                overlay = make_attention_overlay(image, native)
                heat = native
            else:
                overlay = result["gradcam"]
                if overlay is None:
                    raise RuntimeError(f"{label} không trả Grad-CAM")
                heat = np.abs(
                    np.asarray(overlay, dtype=np.float32) - np.asarray(image, dtype=np.float32)
                ).mean(axis=2)
            overlay.save(OUT_DIR / f"{slug}_{label.lower()}.png")
            region, concentration = region_from_heat(heat, image.size)
            entry["models"][label] = {
                "pred": result["label"],
                "mode": mode,
                "region": region,
                "concentration": concentration,
                "how": HOW_SHORT[label],
            }
            print(f"{slug:8s} {label}: pred={result['label']:22s} region={region:10s} {concentration}")
        payload["classes"].append(entry)

    meta_path = OUT_DIR / "attention_class_slides.json"
    meta_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved", meta_path)


if __name__ == "__main__":
    main()

