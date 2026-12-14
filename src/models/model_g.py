"""Model G — ConvNeXt-Tiny semantic + ResNet-18 texture, uncertainty-aware fusion.

The uncertainty utilities are adapted from UAGF 2026
(Biomedical-lab/UAGF, MIT; models/fusion_module.py:83-93). Reduced from three
SE-refined backbones to two from-scratch branches; no SE/XGBoost/meta-classifier.
"""
from __future__ import annotations

import json
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F
from timm import create_model

BACKBONE_SEMANTIC = "convnext_tiny"
BACKBONE_TEXTURE = "resnet18"
PROJECT_DIM = 256
GATE_HIDDEN = 128
JS_MODES = ("js_as_modulator", "js_as_feature", "none")


def js_mode_from_config(run_dir: Path, fallback: str = "js_as_modulator") -> str:
    """Read Model G JS mode from run config; old configs used js_as_modulator."""
    config_path = run_dir / "config.json"
    if not config_path.is_file():
        return fallback
    mode = json.loads(config_path.read_text(encoding="utf-8")).get("js_mode", fallback)
    if mode not in JS_MODES:
        raise ValueError(f"unknown js_mode {mode!r}; expected {JS_MODES}")
    return mode


def uncertainty_from_probs(probs: torch.Tensor) -> torch.Tensor:
    """Entropy, max probability and top-2 margin. Adapted from UAGF 2026."""
    entropy = -(probs * (probs + 1e-12).log()).sum(dim=1, keepdim=True)
    max_prob = torch.max(probs, dim=1, keepdim=True)[0]
    sorted_p = torch.topk(probs, 2, dim=1)[0]
    margin = sorted_p[:, 0:1] - sorted_p[:, 1:2]
    return torch.cat([entropy, max_prob, margin], dim=1)


def js_divergence(p: torch.Tensor, q: torch.Tensor) -> torch.Tensor:
    """Jensen-Shannon divergence between two per-sample categoricals."""
    eps = 1e-12
    p_s = p.clamp_min(eps)
    q_s = q.clamp_min(eps)
    m = 0.5 * (p_s + q_s)
    kl_pm = (p * (p_s.log() - m.log())).sum(dim=1, keepdim=True)
    kl_qm = (q * (q_s.log() - m.log())).sum(dim=1, keepdim=True)
    return 0.5 * (kl_pm + kl_qm)


def _feature_map(model: nn.Module, x: torch.Tensor) -> torch.Tensor:
    feat = model.forward_features(x)
    if feat.ndim != 4:
        raise RuntimeError(f"expected 4D feature map, got {tuple(feat.shape)}")
    # ResNet timm outputs may be NHWC in some builds.
    if feat.shape[1] not in (768, 512) and feat.shape[-1] in (768, 512):
        feat = feat.permute(0, 3, 1, 2)
    return feat


class BranchProjector(nn.Module):
    """GAP -> LayerNorm -> Linear -> LayerNorm -> Linear to shared dim."""

    def __init__(self, in_channels: int, out_dim: int = PROJECT_DIM):
        super().__init__()
        self.norm1 = nn.LayerNorm(in_channels)
        self.proj1 = nn.Linear(in_channels, out_dim)
        self.norm2 = nn.LayerNorm(out_dim)
        self.proj2 = nn.Linear(out_dim, out_dim)

    def forward(self, feat: torch.Tensor) -> torch.Tensor:
        v = feat.mean(dim=(2, 3))
        return self.proj2(self.norm2(self.proj1(self.norm1(v))))


class ConvNeXtResNetUncertaintyFusion(nn.Module):
    """Two-branch from-scratch fusion with uncertainty-aware per-sample gate."""

    def __init__(self, num_classes: int = 5, dropout: float = 0.2,
                 pretrained: bool = False, dim: int = PROJECT_DIM,
                 js_mode: str = "js_as_modulator", lambda_js: float = 0.25):
        super().__init__()
        if pretrained:
            raise ValueError("Model G is from-scratch only; --pretrained is disabled.")
        if js_mode not in JS_MODES:
            raise ValueError(f"unknown js_mode {js_mode!r}; expected one of {JS_MODES}")

        self.dim = dim
        self.js_mode = js_mode
        self.lambda_js = lambda_js

        self.semantic = create_model(BACKBONE_SEMANTIC, pretrained=False, num_classes=0)
        self.texture = create_model(BACKBONE_TEXTURE, pretrained=False, num_classes=0)
        self.proj_semantic = BranchProjector(768, dim)
        self.proj_texture = BranchProjector(512, dim)

        self.uncertainty_head_conv = nn.Sequential(nn.Dropout(dropout), nn.Linear(dim, num_classes))
        self.uncertainty_head_res = nn.Sequential(nn.Dropout(dropout), nn.Linear(dim, num_classes))

        gate_in = 2 * dim + 6 + (1 if js_mode == "js_as_feature" else 0)
        self.gate_network = nn.Sequential(
            nn.Linear(gate_in, GATE_HIDDEN),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
            nn.Linear(GATE_HIDDEN, 2),
        )
        self.fused_norm = nn.LayerNorm(dim)
        self.classifier = nn.Sequential(
            nn.LayerNorm(dim),
            nn.Dropout(dropout),
            nn.Linear(dim, num_classes),
        )
        self.last_aux = None
        self.register_buffer("gate_branch_temperature", torch.ones(1))
        self.register_buffer("classifier_temperature", torch.ones(1))

    def _gated_features(self, x: torch.Tensor):
        f_sem = self.proj_semantic(_feature_map(self.semantic, x))
        f_tex = self.proj_texture(_feature_map(self.texture, x))

        logits_sem = self.uncertainty_head_conv(f_sem) / self.gate_branch_temperature
        logits_tex = self.uncertainty_head_res(f_tex) / self.gate_branch_temperature
        p_sem = F.softmax(logits_sem, dim=1)
        p_tex = F.softmax(logits_tex, dim=1)

        u_sem = uncertainty_from_probs(p_sem)
        u_tex = uncertainty_from_probs(p_tex)
        j_s = js_divergence(p_sem, p_tex)

        gate_parts = [f_sem, f_tex, u_sem, u_tex]
        if self.js_mode == "js_as_feature":
            gate_parts.append(j_s)
        gate_logits = self.gate_network(torch.cat(gate_parts, dim=1))
        if self.js_mode == "js_as_modulator":
            gate_logits = gate_logits + torch.cat(
                (self.lambda_js * j_s, -self.lambda_js * j_s), dim=1
            )
        weights = F.softmax(gate_logits, dim=1)
        fused = self.fused_norm(weights[:, 0:1] * f_sem + weights[:, 1:2] * f_tex)
        aux = {
            "gate_weights": weights,
            "p_sem": p_sem,
            "p_tex": p_tex,
            "uncertainty_sem": u_sem,
            "uncertainty_tex": u_tex,
            "js_disagreement": j_s,
            "features_sem": f_sem,
            "features_tex": f_tex,
        }
        return fused, aux

    def forward(self, x: torch.Tensor, return_aux: bool = False):
        fused, aux = self._gated_features(x)
        logits = self.classifier(fused) / self.classifier_temperature
        if return_aux:
            return logits, aux
        return logits

    def set_temperatures(self, gate_branch: float, classifier: float) -> None:
        """Copy validation-fitted temperatures into registered buffers."""
        self.gate_branch_temperature.fill_(float(gate_branch))
        self.classifier_temperature.fill_(float(classifier))
