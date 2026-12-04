"""Model D — Spatial-Guided Cross-Attention Fusion (SGA-Fusion).

Khắc phục nhược điểm của GAP sớm:
- Stage 4 (Deep semantic context) được GAP thành Query vector: Q in R^{B x 1 x D}.
- Stage 2 & Stage 3 (Shallow detail features) giữ nguyên không gian (H x W), chiếu thành Keys/Values.
- Query bệnh học hỏi bản đồ không gian nông: "Vùng nào có tổn thương nhỏ/vi cấu trúc bất thường?"
- Residual Gate học được (alpha in [0, 1]) kết hợp đặc trưng sâu với đặc trưng cục bộ được chọn lọc.
"""
from __future__ import annotations

import torch
import torch.nn.functional as F
from torch import nn
from timm import create_model

PROJECT_DIM = 128


class SpatialCrossAttention(nn.Module):
    """Query (B, 1, D) attends over Spatial Keys/Values (B, H*W, D)."""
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
        # q: [B, 1, D], kv: [B, N, D] where N = H*W
        B, N, D = kv.shape
        Q = self.q_proj(q).view(B, 1, self.num_heads, self.head_dim).transpose(1, 2)     # [B, H, 1, d]
        K = self.k_proj(kv).view(B, N, self.num_heads, self.head_dim).transpose(1, 2)    # [B, H, N, d]
        V = self.v_proj(kv).view(B, N, self.num_heads, self.head_dim).transpose(1, 2)    # [B, H, N, d]

        scores = torch.matmul(Q, K.transpose(-2, -1)) * self.scale                       # [B, H, 1, N]
        attn = F.softmax(scores, dim=-1)
        attn = self.attn_drop(attn)

        out = torch.matmul(attn, V)                                                      # [B, H, 1, d]
        out = out.transpose(1, 2).contiguous().view(B, 1, D)                             # [B, 1, D]
        out = self.out_proj(out).squeeze(1)                                              # [B, D]
        
        # Mean attention map across heads for interpretability [B, N]
        attn_map = attn.squeeze(2).mean(dim=1)                                           # [B, N]
        return out, attn_map


class ConvNeXtSpatialAttentionFusion(nn.Module):
    def __init__(self, num_classes: int = 5, dropout: float = 0.2, pretrained: bool = False):
        super().__init__()
        backbone = create_model("convnext_tiny", pretrained=pretrained, num_classes=0)
        self.stem = backbone.stem
        self.stage_blocks = nn.ModuleList(backbone.stages)

        # Kích thước kênh các stage ConvNeXt-Tiny: [96, 192, 384, 768]
        # Chiếu không gian của Stage 3 (384) và Stage 4 (768) về PROJECT_DIM (128)
        self.proj_deep = nn.Linear(768, PROJECT_DIM)
        self.norm_deep = nn.LayerNorm(768)

        self.proj_shallow = nn.Conv2d(384, PROJECT_DIM, kernel_size=1)
        self.norm_shallow = nn.BatchNorm2d(PROJECT_DIM)

        self.cross_attn = SpatialCrossAttention(dim=PROJECT_DIM, num_heads=4, dropout=dropout)

        # Cổng Gate học được: khởi tạo bằng 0 để ổn định ban đầu (hoạt động như residual)
        self.gate = nn.Parameter(torch.zeros(1))

        self.classifier = nn.Sequential(
            nn.LayerNorm(PROJECT_DIM),
            nn.Dropout(dropout),
            nn.Linear(PROJECT_DIM, num_classes)
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.stem(x)
        stage_feats = []
        for stage in self.stage_blocks:
            x = stage(x)
            stage_feats.append(x)

        # Stage 3: spatial resolution 14x14, 384 channels
        f_s3 = stage_feats[2] 
        # Stage 4: spatial resolution 7x7, 768 channels
        f_s4 = stage_feats[3]

        # 1. Deep Semantic Query từ Stage 4
        h_deep_raw = f_s4.mean(dim=(2, 3))                                               # GAP [B, 768]
        h_deep = self.proj_deep(self.norm_deep(h_deep_raw)).unsqueeze(1)                 # [B, 1, D]

        # 2. Shallow Spatial Keys/Values từ Stage 3 (bảo toàn 14x14 = 196 vị trí)
        h_shallow_map = self.norm_shallow(self.proj_shallow(f_s3))                       # [B, D, 14, 14]
        B, D, H, W = h_shallow_map.shape
        h_shallow_kv = h_shallow_map.flatten(2).transpose(1, 2)                           # [B, 196, D]

        # 3. Cross Attention: Deep Query trích chọn tổn thương cục bộ từ Shallow Map
        attended_shallow, _ = self.cross_attn(h_deep, h_shallow_kv)                       # [B, D]

        # 4. Gated Residual Fusion
        fused = h_deep.squeeze(1) + torch.sigmoid(self.gate) * attended_shallow          # [B, D]

        # 5. Phân loại 5 bệnh học
        return self.classifier(fused)


if __name__ == "__main__":
    m = ConvNeXtSpatialAttentionFusion(num_classes=5)
    dummy = torch.randn(2, 3, 224, 224)
    out = m(dummy)
    print("Output shape:", out.shape)
    print("Total params:", sum(p.numel() for p in m.parameters()))

