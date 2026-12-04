"""Inference cho demo Streamlit — Model D (SGA-Fusion).

Logic copy từ notebooks/jupiter/test/04_demo_inference_visualization.ipynb.
Không train lại. Không tải pretrained. Không đọc network.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image
import torchvision.transforms as T

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.common.dataset import CLASSES  # noqa: E402
from src.models.attention_fusion import ConvNeXtSpatialAttentionFusion  # noqa: E402

RUN_DIR = ROOT / "runs" / "d_42_d_42_spatial_attention_test"
CKPT = RUN_DIR / "best.pt"
METRICS_PATH = RUN_DIR / "metrics.json"
TEST_DIR = ROOT / "data" / "processed_kaggle" / "images" / "test"

TRANSFORM = T.Compose([
    T.Resize((224, 224)),
    T.ToTensor(),
    T.Normalize(mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]),
])

ATTN_SHAPE = (14, 14)
_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}
_RESAMPLE_BILINEAR = getattr(Image, "Resampling", Image).BILINEAR


def load_model():
    """Nạp Model D từ checkpoint có sẵn. Trả (model, device)."""
    if not CKPT.is_file():
        raise FileNotFoundError(
            f"Thiếu checkpoint: {CKPT}. Chạy demo từ project root "
            r"D:\Master Exers\Deep Learning."
        )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = ConvNeXtSpatialAttentionFusion(
        num_classes=len(CLASSES), dropout=0.2, pretrained=False
    ).to(device)

    ckpt = torch.load(CKPT, map_location=device)
    state = ckpt.get("state_dict", ckpt.get("model", ckpt)) if isinstance(ckpt, dict) else ckpt
    if not isinstance(state, dict):
        raise TypeError(f"Checkpoint không chứa state_dict dict: {type(state).__name__}")

    stripped = {}
    for key, value in state.items():
        clean_key = key[len("module."):] if key.startswith("module.") else key
        stripped[clean_key] = value

    model.load_state_dict(stripped)
    model.eval()
    return model, device


def predict_with_attention(model, device, image: Image.Image):
    """Dự đoán 1 ảnh. Trả (label, probs[5], attn[14,14], ảnh RGB)."""
    img = image.convert("RGB")
    x = TRANSFORM(img).unsqueeze(0).to(device)
    captured = []

    def capture_attention(module, inputs, output):
        if not isinstance(output, (tuple, list)) or len(output) < 2:
            raise RuntimeError("model.cross_attn không trả (out, attn_map)")
        captured.append(output[1].detach())

    handle = model.cross_attn.register_forward_hook(capture_attention)
    try:
        with torch.no_grad():
            logits = model(x)
            probs = torch.softmax(logits, dim=1)[0].cpu().numpy()
    finally:
        handle.remove()

    if not captured:
        raise RuntimeError("Không lấy được attention map từ model.cross_attn")

    attn_flat = captured[0][0].float().cpu().numpy()
    if attn_flat.size != ATTN_SHAPE[0] * ATTN_SHAPE[1]:
        raise RuntimeError(
            f"Attention flatten có {attn_flat.size} phần tử, kỳ vọng 196"
        )

    attn = attn_flat.reshape(ATTN_SHAPE)
    pred_idx = int(np.argmax(probs))
    return CLASSES[pred_idx], probs, attn, img


def make_attention_overlay(image: Image.Image, attn: np.ndarray, alpha: float = 0.5) -> Image.Image:
    """Resize attention 14x14 -> 224x224, tô jet, trộn lên ảnh với alpha."""
    import matplotlib

    arr = np.asarray(attn, dtype=np.float32)
    if arr.shape != ATTN_SHAPE:
        raise ValueError(f"Attention phải có shape {ATTN_SHAPE}, nhận {arr.shape}")

    lo, hi = float(arr.min()), float(arr.max())
    norm = np.zeros_like(arr) if hi <= lo else (arr - lo) / (hi - lo)
    small = Image.fromarray(np.uint8(norm * 255), mode="L").resize(
        (224, 224), _RESAMPLE_BILINEAR
    )
    cmap = matplotlib.colormaps["jet"]
    colored = cmap(np.asarray(small, dtype=np.float32) / 255.0)[..., :3]
    heat = Image.fromarray(np.uint8(colored * 255), mode="RGB")

    base = image.convert("RGB")
    if heat.size != base.size:
        heat = heat.resize(base.size, _RESAMPLE_BILINEAR)
    return Image.blend(base, heat, alpha)


def list_sample_images():
    """Quét ảnh test theo từng lớp. Trả [(class_name, Path), ...]."""
    if not TEST_DIR.is_dir():
        return []

    items = []
    for class_name in CLASSES:
        class_dir = TEST_DIR / class_name
        if not class_dir.is_dir():
            continue
        for path in sorted(class_dir.iterdir()):
            if path.is_file() and path.suffix.lower() in _IMAGE_SUFFIXES:
                items.append((class_name, path))
    return items


def load_metrics():
    """Đọc metrics.json của run D. KPI hiển thị trong UI lấy từ đây."""
    with METRICS_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)

