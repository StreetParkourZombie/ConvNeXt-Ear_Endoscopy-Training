"""Model E — baseline ConvNeXt-V2-Tiny (GAP → classifier), from scratch only."""
from __future__ import annotations

import torch
from torch import nn
from timm import create_model

BACKBONE = "convnextv2_tiny"


class ConvNeXtV2Baseline(nn.Module):
    def __init__(self, num_classes: int = 5, dropout: float = 0.2,
                 pretrained: bool = False):
        super().__init__()
        if pretrained:
            raise ValueError("Model E is from-scratch only; --pretrained is disabled.")
        self.backbone = create_model(BACKBONE, pretrained=False, num_classes=0)
        self.head = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(self.backbone.num_features, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.backbone.forward_features(x)
        x = x.mean(dim=(2, 3))
        return self.head(x)


if __name__ == "__main__":
    m = ConvNeXtV2Baseline(num_classes=5)
    print(m(torch.randn(2, 3, 224, 224)).shape)
    print("params:", sum(p.numel() for p in m.parameters()))

