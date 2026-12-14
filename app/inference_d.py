"""Wrapper tương thích cho demo Model D (SGA-Fusion, slide D).

Code mới nên dùng app.inference với năm mô hình A/B/C/D/E.
"""
from __future__ import annotations

from PIL import Image

from .inference import (  # noqa: F401
    BACKUP_DIR,
    CLASSES,
    MODEL_SPECS,
    ROOT,
    TEST_DIR,
    _read_json,
    list_sample_images,
    load_model as _load_model,
    make_attention_overlay,
    predict as _predict,
)

INTERNAL = "d"
SPEC = MODEL_SPECS[INTERNAL]
RUN_DIR = BACKUP_DIR / SPEC.run_dir_name
CKPT = RUN_DIR / "best.pt"
METRICS_PATH = RUN_DIR / "metrics.json"
ATTN_SHAPE = (14, 14)


def load_model():
    """Nạp model D theo tên slide (internal d)."""
    return _load_model(INTERNAL)


def predict_with_attention(model, device, image: Image.Image):
    """Giữ chữ ký cũ: (label, probs[5], attn[14,14], ảnh RGB)."""
    result = _predict(model, SPEC, image, "Cross-attention")
    return result["label"], result["probs"], result["native_attention"], result["rgb"]


def load_metrics() -> dict:
    """Giữ chữ ký cũ: trả JSON metrics của run D."""
    return _read_json(METRICS_PATH)

__all__ = [
    "CKPT",
    "CLASSES",
    "METRICS_PATH",
    "ROOT",
    "RUN_DIR",
    "TEST_DIR",
    "predict_with_attention",
    "list_sample_images",
    "load_metrics",
    "load_model",
    "make_attention_overlay",
]
