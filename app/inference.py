"""Inference chung cho demo Streamlit: năm mô hình A/B/C/D/E theo slide.

Nhãn slide A/B/C/D/E tương ứng internal a/b/c/d/g.
Không train lại, không tải pretrained, không đọc mạng.
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.common.dataset import CLASSES  # noqa: E402
from src.common.transforms import eval_transforms  # noqa: E402
from src.models.attention_fusion import ConvNeXtSpatialAttentionFusion  # noqa: E402
from src.models.baseline import ConvNeXtBaseline  # noqa: E402
from src.models.concat_fusion import ConvNeXtConcatFusion  # noqa: E402
from src.models.model_g import (
    ConvNeXtResNetUncertaintyFusion, js_mode_from_config,
)  # noqa: E402
from src.models.weighted_fusion import ConvNeXtWeightedFusion  # noqa: E402

BACKUP_DIR = ROOT / "logs" / "backup" / "mad_1"
TEST_DIR = ROOT / "data" / "processed_kaggle" / "images" / "test"
TRANSFORM = eval_transforms(224)
_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}
_RESAMPLE_BILINEAR = getattr(Image, "Resampling", Image).BILINEAR
UNCERTAINTY_NAMES = ("Entropy", "Max prob", "Top-2 margin")


def _make_a() -> torch.nn.Module:
    return ConvNeXtBaseline(num_classes=len(CLASSES), dropout=0.2, pretrained=False)


def _make_b() -> torch.nn.Module:
    return ConvNeXtConcatFusion(
        num_classes=len(CLASSES), dropout=0.2, pretrained=False
    )


def _make_c() -> torch.nn.Module:
    return ConvNeXtWeightedFusion(
        num_classes=len(CLASSES), dropout=0.2, pretrained=False
    )


def _make_d() -> torch.nn.Module:
    return ConvNeXtSpatialAttentionFusion(
        num_classes=len(CLASSES), dropout=0.2, pretrained=False
    )


def _js_mode_for_run(run_dir_path: Path) -> str:
    """Infer Model G JS mode from its config; old runs used js_as_modulator."""
    return js_mode_from_config(run_dir_path)


def _make_e() -> torch.nn.Module:
    return ConvNeXtResNetUncertaintyFusion(
        num_classes=len(CLASSES), dropout=0.2, pretrained=False
    )


@dataclass(frozen=True)
class ModelSpec:
    """Cấu hình nạp checkpoint và cơ chế giải thích của một mô hình demo."""

    internal: str
    label: str
    name: str
    run_dir_name: str
    factory: Callable[[], torch.nn.Module]
    native_attention: bool
    has_aux: bool
    explanation_modes: tuple[str, ...]
    how_it_reads: str
    gradcam_layer: tuple[str, ...]


MODEL_SPECS: dict[str, ModelSpec] = {
    "a": ModelSpec(
        internal="a", label="A", name="ConvNeXt-Tiny baseline",
        run_dir_name="a_42_local_jupyter_a", factory=_make_a,
        native_attention=False, has_aux=False, explanation_modes=("Grad-CAM",),
        how_it_reads=(
            "ConvNeXt-Tiny trích đặc trưng rồi GAP toàn cục. "
            "Không có cross-attention; Grad-CAM chỉ là saliency sau."
        ),
        gradcam_layer=("backbone", "stages", "-1"),
    ),
    "b": ModelSpec(
        internal="b", label="B", name="Concat-Fusion",
        run_dir_name="b_42_local_jupyter_b", factory=_make_b,
        native_attention=False, has_aux=False, explanation_modes=("Grad-CAM",),
        how_it_reads=(
            "GAP ở stage 2/3/4, chiếu về 128 chiều rồi nối vector. "
            "Không có bản đồ cross-attention riêng; Grad-CAM là saliency sau."
        ),
        gradcam_layer=("stage_blocks", "2"),
    ),
    "c": ModelSpec(
        internal="c", label="C", name="Weighted-Fusion",
        run_dir_name="c_42_local_jupyter_c", factory=_make_c,
        native_attention=False, has_aux=False, explanation_modes=("Grad-CAM",),
        how_it_reads=(
            "GAP stage 2/3/4, chiếu về 128 chiều rồi tổng theo trọng số học được. "
            "Grad-CAM phản ánh vùng ảnh tác động đến logit sau fusion."
        ),
        gradcam_layer=("stage_blocks", "2"),
    ),
    "d": ModelSpec(
        internal="d", label="D", name="SGA-Fusion",
        run_dir_name="d_42_d_42_spatial_attention_test", factory=_make_d,
        native_attention=True, has_aux=False,
        explanation_modes=("Cross-attention", "Grad-CAM"),
        how_it_reads=(
            "Query từ stage 4 hỏi key/value không gian của stage 3. "
            "Cross-attention native là bản đồ 14x14; Grad-CAM là saliency sau."
        ),
        gradcam_layer=("stage_blocks", "2"),
    ),
    "g": ModelSpec(
        internal="g", label="E", name="Uncertainty fusion",
        run_dir_name="g_42_local_jupyter_g", factory=_make_e,
        native_attention=False, has_aux=True,
        explanation_modes=("Grad-CAM", "Gate/uncertainty"),
        how_it_reads=(
            "Hai nhánh ConvNeXt-Tiny semantic và ResNet-18 texture. "
            "Gate dùng entropy, max prob, top-2 margin và JS disagreement. "
            "Không có cross-attention native."
        ),
        gradcam_layer=("semantic", "stages", "-1"),
    ),
}
DISPLAY_ORDER = ("a", "b", "c", "d", "g")
MODEL_BY_LABEL = {spec.label: spec for spec in MODEL_SPECS.values()}


def run_dir(internal: str) -> Path:
    """Trả thư mục checkpoint MAD=1 của một model internal."""
    return BACKUP_DIR / MODEL_SPECS[internal].run_dir_name


def _read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _state_dict(ckpt: Any) -> dict[str, Any]:
    state = ckpt.get("state_dict", ckpt.get("model", ckpt)) if isinstance(ckpt, dict) else ckpt
    if not isinstance(state, dict):
        raise TypeError(f"Checkpoint không chứa state_dict dict: {type(state).__name__}")
    return {
        key[len("module."):] if key.startswith("module.") else key: value
        for key, value in state.items()
    }


def load_model(internal: str):
    """Nạp một model từ checkpoint có sẵn. Trả (model, device)."""
    spec = MODEL_SPECS[internal]
    ckpt_path = run_dir(internal) / "best.pt"
    if not ckpt_path.is_file():
        raise FileNotFoundError(f"Thiếu checkpoint: {ckpt_path}")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if internal == "g":
        model = ConvNeXtResNetUncertaintyFusion(
            num_classes=len(CLASSES), dropout=0.2, pretrained=False,
            js_mode=_js_mode_for_run(run_dir(internal)),
        ).to(device)
    else:
        model = spec.factory().to(device)
    ckpt = torch.load(ckpt_path, map_location=device)
    model.load_state_dict(_state_dict(ckpt))
    model.eval()
    return model, device


def load_summary(internal: str) -> dict[str, Any]:
    """Đọc KPI hiển thị từ artifact có sẵn của từng model."""
    directory = run_dir(internal)
    meta_path = directory / "best_meta.json"
    meta = _read_json(meta_path) if meta_path.is_file() else {}

    clinical_path = ROOT / "logs" / "backup" / "mad_1" / "figures" / f"clinical_metrics_evaluate_{internal}.json"
    clinical = _read_json(clinical_path) if clinical_path.is_file() else {}

    metric_path = directory / "metrics.json"
    raw = _read_json(metric_path) if metric_path.is_file() else {}
    metrics = clinical.get("metrics", clinical) if clinical else raw.get("metrics", raw)

    return {
        "accuracy": metrics.get("accuracy"),
        "macro_f1": metrics.get("macro_f1"),
        "val_f1": meta.get("macro_f1"),
        "epoch": meta.get("epoch"),
        "params": meta.get("n_params") or raw.get("n_params"),
        "latency": raw.get("latency_ms", raw.get("latency_ms_text")),
    }


def list_sample_images() -> list[tuple[str, Path]]:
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


def _call_model(model: torch.nn.Module, spec: ModelSpec, x: torch.Tensor,
                return_aux: bool = False):
    if return_aux and spec.has_aux:
        return model(x, return_aux=True)
    return model(x)


def _normalize(arr: np.ndarray) -> np.ndarray:
    values = np.asarray(arr, dtype=np.float32)
    lo, hi = float(values.min()), float(values.max())
    if hi <= lo:
        return np.zeros_like(values)
    return (values - lo) / (hi - lo)


def _heat_image(heat: np.ndarray, size: tuple[int, int]) -> Image.Image:
    small = Image.fromarray(np.uint8(_normalize(heat) * 255), mode="L").resize(
        size, _RESAMPLE_BILINEAR
    )
    import matplotlib

    cmap = matplotlib.colormaps["jet"]
    colored = cmap(np.asarray(small, dtype=np.float32) / 255.0)[..., :3]
    return Image.fromarray(np.uint8(colored * 255), mode="RGB")


def make_attention_overlay(
    image: Image.Image, attn: np.ndarray, alpha: float = 0.5
) -> Image.Image:
    """Resize bản đồ 2D lên ảnh gốc, tô jet, trộn với ảnh."""
    arr = np.asarray(attn, dtype=np.float32)
    if arr.ndim != 2:
        raise ValueError(f"Attention phải có 2 chiều, nhận {arr.shape}")
    base = image.convert("RGB")
    heat = _heat_image(arr, base.size)
    return Image.blend(base, heat, alpha)


def _gradcam_target(model: torch.nn.Module, spec: ModelSpec) -> torch.nn.Module:
    module: Any = model
    for part in spec.gradcam_layer:
        module = module[int(part)] if part == "-1" else getattr(module, part)
    if not isinstance(module, torch.nn.Module):
        raise TypeError(f"Grad-CAM target không phải nn.Module: {spec.gradcam_layer}")
    return module


def make_gradcam_overlay(
    model: torch.nn.Module,
    spec: ModelSpec,
    x: torch.Tensor,
    image: Image.Image,
    target_idx: int,
    alpha: float = 0.5,
) -> Image.Image:
    """Tính Grad-CAM cho lớp đích từ feature map cuối của nhánh chính."""
    target = _gradcam_target(model, spec)
    activation: dict[str, torch.Tensor] = {}
    gradient: dict[str, torch.Tensor] = {}

    def capture_activation(module, inputs, output):
        tensor = output[0] if isinstance(output, (tuple, list)) else output
        if isinstance(tensor, torch.Tensor) and tensor.ndim == 4:
            activation["value"] = tensor.detach()

    def capture_gradient(module, inputs, grad_output):
        tensor = grad_output[0]
        if isinstance(tensor, torch.Tensor) and tensor.ndim == 4:
            gradient["value"] = tensor.detach()

    handle_fwd = target.register_forward_hook(capture_activation)
    handle_bwd = target.register_full_backward_hook(capture_gradient)
    try:
        logits = _call_model(model, spec, x)
        score = logits[0, target_idx]
        score.backward()
    finally:
        handle_fwd.remove()
        handle_bwd.remove()

    if "value" not in activation or "value" not in gradient:
        raise RuntimeError(f"Không lấy được feature/gradient tại {spec.gradcam_layer}")

    feat = activation["value"]
    grad = gradient["value"]
    if feat.shape[2:] != grad.shape[2:]:
        raise RuntimeError(
            f"Grad-CAM shape không khớp: feature {tuple(feat.shape)}, gradient {tuple(grad.shape)}"
        )

    weights = grad.mean(dim=(2, 3), keepdim=True)
    cam = F.relu((weights * feat).sum(dim=1, keepdim=True))
    cam = F.interpolate(
        cam, size=(image.height, image.width), mode="bilinear", align_corners=False
    )[0, 0].detach().cpu().numpy()
    return make_attention_overlay(image, cam, alpha)


def _aux_info(aux: dict[str, torch.Tensor]) -> dict[str, Any]:
    def first(name: str) -> np.ndarray:
        return aux[name][0].detach().cpu().numpy()

    return {
        "gate_weights": first("gate_weights"),
        "p_sem": first("p_sem"),
        "p_tex": first("p_tex"),
        "uncertainty_sem": first("uncertainty_sem"),
        "uncertainty_tex": first("uncertainty_tex"),
        "js_disagreement": float(aux["js_disagreement"][0, 0].detach().cpu()),
    }


def predict(
    model: torch.nn.Module,
    spec: ModelSpec,
    image: Image.Image,
    explanation_mode: str,
    target_idx: int | None = None,
):
    """Dự đoán một ảnh kèm bản đồ/ thông tin giải thích theo chế độ đã chọn."""
    rgb = image.convert("RGB")
    x = TRANSFORM(rgb).unsqueeze(0).to(next(model.parameters()).device)
    captured: list[torch.Tensor] = []
    handles = []

    try:
        if explanation_mode == "Cross-attention" and spec.native_attention:
            def capture_attention(module, inputs, output):
                if not isinstance(output, (tuple, list)) or len(output) < 2:
                    raise RuntimeError("model.cross_attn không trả (out, attn_map)")
                captured.append(output[1].detach())

            handles.append(model.cross_attn.register_forward_hook(capture_attention))

        with torch.no_grad():
            output = _call_model(
                model, spec, x, return_aux=explanation_mode == "Gate/uncertainty"
            )
        logits, aux = output if isinstance(output, tuple) else (output, None)
    finally:
        for handle in handles:
            handle.remove()

    probs = torch.softmax(logits.detach(), dim=1)[0].cpu().numpy()
    pred_idx = int(np.argmax(probs))
    native = None
    if captured:
        flat = captured[0][0].float().cpu().numpy().reshape(-1)
        side = math.isqrt(flat.size)
        if side * side != flat.size:
            raise RuntimeError(
                f"Attention flatten có {flat.size} phần tử, không phải bình phương"
            )
        native = flat.reshape(side, side)

    gradcam = None
    if explanation_mode == "Grad-CAM":
        gradcam = make_gradcam_overlay(
            model, spec, x, rgb, pred_idx if target_idx is None else target_idx
        )

    return {
        "label": CLASSES[pred_idx],
        "pred_idx": pred_idx,
        "probs": probs,
        "rgb": rgb,
        "native_attention": native,
        "gradcam": gradcam,
        "aux": _aux_info(aux) if isinstance(aux, dict) else None,
    }
