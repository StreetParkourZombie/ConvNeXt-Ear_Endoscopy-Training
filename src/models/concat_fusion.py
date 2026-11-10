"""Model B — Concatenation fusion: GAP từng stage (2,3,4) → Linear chiếu → concat → classifier."""
from __future__ import annotations

import torch
from torch import nn
from timm import create_model

PROJECT_DIM = 128  # chiều mỗi nhánh sau khi chiếu


class ConvNeXtConcatFusion(nn.Module):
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
        self.classifier = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(PROJECT_DIM * len(stages), num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.stem(x)
        feats = []
        for i, stage in enumerate(self.stage_blocks):
            x = stage(x)
            if (i + 1) in self.stages:
                h = x.mean(dim=(2, 3))            # GAP
                h = self.stage_norms[i](h)         # LayerNorm trên channel
                feats.append(self.projectors[i](h))
        f = torch.cat(feats, dim=-1)
        return self.classifier(f)


if __name__ == "__main__":
    m = ConvNeXtConcatFusion()
    print(m(torch.randn(2, 3, 224, 224)).shape)
    print("params:", sum(p.numel() for p in m.parameters()))
