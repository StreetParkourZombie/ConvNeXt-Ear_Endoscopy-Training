# -*- coding: utf-8 -*-
"""Đo latency cho Model G (Uncertainty Fusion)"""

import torch
import time
import json
from pathlib import Path

# Load checkpoint
checkpoint_path = Path("logs/backup/mad_1/g_42_local_jupyter_g/best.pt")
if not checkpoint_path.exists():
    checkpoint_path = Path("runs/g_42_local_jupyter_g/best.pt")

if not checkpoint_path.exists():
    print("Không tìm thấy checkpoint Model G")
    exit(1)

# Load model architecture
from src.models.model_g import ConvNeXtResNetUncertaintyFusion

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Device: {device}")

# Initialize model
model = ConvNeXtResNetUncertaintyFusion(num_classes=5, pretrained=False)
model.to(device)

# Load weights
checkpoint = torch.load(checkpoint_path, map_location=device)
if isinstance(checkpoint, dict):
    if 'model' in checkpoint:
        state_dict = checkpoint['model']
    elif 'state_dict' in checkpoint:
        state_dict = checkpoint['state_dict']
    elif 'model_state_dict' in checkpoint:
        state_dict = checkpoint['model_state_dict']
    else:
        state_dict = checkpoint
else:
    state_dict = checkpoint

# Remove 'module.' prefix if present
state_dict_clean = {}
for k, v in state_dict.items():
    if k.startswith('module.'):
        state_dict_clean[k[7:]] = v
    else:
        state_dict_clean[k] = v

model.load_state_dict(state_dict_clean, strict=False)
model.eval()

print(f"Model loaded. Params: {sum(p.numel() for p in model.parameters()):,}")

# Warmup
print("Warming up...")
dummy_input = torch.randn(1, 3, 224, 224).to(device)
with torch.no_grad():
    for _ in range(10):
        _ = model(dummy_input)

# Measure latency
print("Measuring latency...")
times = []
with torch.no_grad():
    for _ in range(100):
        start = time.perf_counter()
        _ = model(dummy_input)
        if device.type == 'cuda':
            torch.cuda.synchronize()
        end = time.perf_counter()
        times.append((end - start) * 1000)  # ms

latency_ms = sum(times) / len(times)
print(f"\nLatency: {latency_ms:.2f} ms (avg over 100 runs)")
print(f"Min: {min(times):.2f} ms")
print(f"Max: {max(times):.2f} ms")

# Save result
result = {
    "model": "g",
    "latency_ms": latency_ms,
    "latency_min_ms": min(times),
    "latency_max_ms": max(times),
    "n_runs": len(times),
    "device": str(device),
    "params": sum(p.numel() for p in model.parameters())
}

output_path = Path("logs/backup/mad_1/g_42_local_jupyter_g/latency_measurement.json")
output_path.parent.mkdir(parents=True, exist_ok=True)
with open(output_path, 'w') as f:
    json.dump(result, f, indent=2)

print(f"\nSaved to: {output_path}")
