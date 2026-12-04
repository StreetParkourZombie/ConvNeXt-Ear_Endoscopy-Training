"""Probe ConvNeXt-Tiny (timm): in tên module + shape tensor qua từng stage.

Chạy: python probe_backbone.py
"""
from __future__ import annotations

import argparse

import torch
from timm import create_model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pretrained", action="store_true",
                    help="inspect ImageNet pretrained weights; default is random initialization")
    args = ap.parse_args()
    torch.manual_seed(0)
    model = create_model("convnext_tiny", pretrained=args.pretrained, num_classes=0)
    model.eval()
    x = torch.randn(2, 3, 224, 224)
    print(f"timm convnext_tiny — feature dim: {model.num_features}")
    print("stages:", [s for s in model.stages])

    # forward từng stage để lấy shape
    with torch.no_grad():
        out = model.stem(x)
        print(f"stem      -> {tuple(out.shape)}")
        for i, stage in enumerate(model.stages):
            out = stage(out)
            print(f"stage{i + 1} -> {tuple(out.shape)}")
        feats = model.forward_features(x)
        print(f"forward_features -> {tuple(feats.shape)}")


if __name__ == "__main__":
    main()
