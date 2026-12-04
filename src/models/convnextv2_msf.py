"""Model F — ConvNeXt-V2-Tiny with Multi-Scale Spatial Fusion (MSF), from scratch only."""
from __future__ import annotations

import torch
import torch.nn.functional as F
from torch import nn
from timm import create_model

BACKBONE = "convnextv2_tiny"
PROJECT_DIM = 128


class SpatialCrossAttention(nn.Module):
    """Query (B,1,D) attends over spatial keys/values (B,N,D)."""
    def __init__(self, dim: int = PROJECT_DIM, num_heads: int = 4, dropout: float = 0.1):
        super().__init__()
        self.num_heads = num_heads
        self.head_dim = dim // num_heads
        self.scale = self.head_dim ** -0.5
        self.q_proj = nn.Linear(dim, dim)
        self.k_proj = nn.Linear(dim, dim)
        self.v_proj = nn.Linear(dim, dim)
        self.out_proj = nn.Linear(dim, dim)
        self.attn_drop = nn.Dropout(dropout)

    def forward(self, q: torch.Tensor, kv: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        B, N, D = kv.shape
        Q = self.q_proj(q).view(B, 1, self.num_heads, self.head_dim).transpose(1, 2)
        K = self.k_proj(kv).view(B, N, self.num_heads, self.head_dim).transpose(1, 2)
        V = self.v_proj(kv).view(B, N, self.num_heads, self.head_dim).transpose(1, 2)
        scores = torch.matmul(Q, K.transpose(-2, -1)) * self.scale
        attn = F.softmax(scores, dim=-1)
        attn = self.attn_drop(attn)
        out = torch.matmul(attn, V)
        out = out.transpose(1, 2).contiguous().view(B, 1, D)
        out = self.out_proj(out).squeeze(1)
        attn_map = attn.squeeze(2).mean(dim=1)
        return out, attn_map


class StageProjector(nn.Module):
    """GAP -> LayerNorm -> Linear for one ConvNeXt-V2 stage."""
    def __init__(self, in_ch: int, out_dim: int = PROJECT_DIM):
        super().__init__()
        self.norm = nn.LayerNorm(in_ch)
        self.proj = nn.Linear(in_ch, out_dim)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = x.mean(dim=(2, 3))
        return self.proj(self.norm(x))


class ConvNeXtV2MsfFusion(nn.Module):
    """V2-Tiny + stage-2 skip + cross-attention between stage 4 Q and stage 3 K/V."""
    def __init__(self, num_classes: int = 5, dropout: float = 0.2,
                 pretrained: bool = False):
        super().__init__()
        if pretrained:
            raise ValueError("Model F is from-scratch only; --pretrained is disabled.")
        backbone = create_model(BACKBONE, pretrained=False, num_classes=0)
        self.stem = backbone.stem
        self.stage_blocks = nn.ModuleList(backbone.stages)
        self.norm_pre = backbone.norm_pre

        self.proj_stage2 = StageProjector(192, PROJECT_DIM)
        self.proj_query = StageProjector(768, PROJECT_DIM)
        self.proj_semantic = StageProjector(768, PROJECT_DIM)

        self.norm_shallow = nn.BatchNorm2d(PROJECT_DIM)
        self.proj_shallow = nn.Conv2d(384, PROJECT_DIM, kernel_size=1)

        self.cross_attn = SpatialCrossAttention(dim=PROJECT_DIM, num_heads=4, dropout=dropout)
        self.gate = nn.Parameter(torch.zeros(1))
        self.alpha = nn.Parameter(torch.ones(1))
        self.fused_norm = nn.LayerNorm(PROJECT_DIM)
        self.classifier = nn.Sequential(
            nn.LayerNorm(PROJECT_DIM),
            nn.Dropout(dropout),
            nn.Linear(PROJECT_DIM, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.stem(x)
        feats = []
        for stage in self.stage_blocks:
            x = stage(x)
            feats.append(x)
        x = self.norm_pre(x)

        f2 = self.proj_stage2(feats[1])
        f_s3, f_s4 = feats[2], feats[3]

        q = self.proj_query(f_s4).unsqueeze(1)
        f4 = self.proj_semantic(f_s4)

        kv_map = self.norm_shallow(self.proj_shallow(f_s3))
        B, D, H, W = kv_map.shape
        kv = kv_map.flatten(2).transpose(1, 2)

        attended, _ = self.cross_attn(q, kv)
        u = q.squeeze(1) + torch.sigmoid(self.gate) * attended
        m = self.fused_norm(f2 + f4)
        z = self.fused_norm(u + self.alpha * m)
        return self.classifier(z)


if __name__ == "__main__":
    m = ConvNeXtV2MsfFusion(num_classes=5)
    print(m(torch.randn(2, 3, 224, 224)).shape)
    print("params:", sum(p.numel() for p in m.parameters()))

