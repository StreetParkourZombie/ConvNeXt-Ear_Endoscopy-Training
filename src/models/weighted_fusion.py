"""Model C — Weighted fusion: GAP từng stage → chiếu → trọng số học được (softmax) → tổng có trọng số."""
from __future__ import annotations

import torch
import torch.nn.functional as F
from torch import nn
from timm import create_model

PROJECT_DIM = 128


class ConvNeXtWeightedFusion(nn.Module):
    def __init__(self, num_classes: int = 4, dropout: float = 0.2,
                 pretrained: bool = False, stages: tuple[int, ...] = (2, 3, 4)):
        super().__init__()
        self.stages = stages
        backbone = create_model("convnext_tiny", pretrained=pretrained, num_classes=0)
        self.stem = backbone.stem
        self.stage_blocks = nn.ModuleList(backbone.stages)
        self.stage_norms = nn.ModuleList(nn.LayerNorm(ch) for ch in (96, 192, 384, 768))
        self.projectors = nn.ModuleList(
            nn.Linear(ch, PROJECT_DIM) for ch in (96, 192, 384, 768))
        # trọng số học được cho từng stage trong tập stages
        self.fusion_weights = nn.Parameter(torch.zeros(len(stages)))
        self.classifier = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(PROJECT_DIM, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.stem(x)
        feats = []
        for i, stage in enumerate(self.stage_blocks):
            x = stage(x)
            if (i + 1) in self.stages:
                h = x.mean(dim=(2, 3))
                h = self.stage_norms[i](h)
                feats.append(self.projectors[i](h))
        F = torch.stack(feats, dim=1)              # [B, S, D]
        w = torch.softmax(self.fusion_weights.view(-1), 0)  # [S]
        fused = (F * w.view(1, -1, 1)).sum(dim=1)  # [B, D]
        return self.classifier(fused)


if __name__ == "__main__":
    m = ConvNeXtWeightedFusion()
    print(m(torch.randn(2, 3, 224, 224)).shape)
    print("params:", sum(p.numel() for p in m.parameters()))
