"""Model A — Baseline: ConvNeXt-Tiny gốc (GAP → classifier)."""
from __future__ import annotations

import torch
from torch import nn
from timm import create_model


class ConvNeXtBaseline(nn.Module):
    def __init__(self, num_classes: int = 4, dropout: float = 0.2,
                 pretrained: bool = False):
        super().__init__()
        self.backbone = create_model(
            "convnext_tiny", pretrained=pretrained, num_classes=0)
        self.head = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(self.backbone.num_features, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.backbone.forward_features(x)
        x = x.mean(dim=(2, 3))
        return self.head(x)


if __name__ == "__main__":
    m = ConvNeXtBaseline()
    print(m(torch.randn(2, 3, 224, 224)).shape)
    print("params:", sum(p.numel() for p in m.parameters()))
