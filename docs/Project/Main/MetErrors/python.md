# 🐛 PROBLEMS MET & SOLUTIONS — PYTHON / TORCH / TIMM

**Cập nhật:** 2026-10-27 01:35 GMT+7

---

## 1. Python 3.14 không có torch

- **Vấn đề:** `import torch` → `ModuleNotFoundError` trên Python 3.14.5 (torch chưa hỗ trợ).
- **Giải pháp:** venv Python 3.11 (`uv venv .venv --python 3.11`).
- **Kết quả:** torch 2.11.0+cu128 + CUDA True.

## 2. timm 1.0.30 — `model.norm` không tồn tại

- **Vấn đề:** `ConvNeXt` không có attribute `norm` → `AttributeError` khi viết model (bản timm cũ có `model.norm`).
- **Giải pháp:** dùng `model.forward_features(x)` — đã gồm `norm_pre` ở cuối.
- **Probe:** `stem → stages → norm_pre`, output `[B, 768, 7, 7]`.

## 3. `F.softmax(parameter, dim=0)` — lỗi API torch 2.11

- **Vấn đề:** `F.softmax(self.fusion_weights, dim=0)` với `fusion_weights` là `nn.Parameter` → `TypeError: softmax() received an invalid combination of arguments`.
- **Giải pháp:** `torch.softmax(self.fusion_weights.view(-1), 0)`.

## 4. Batch runner in tiếng Việt → crash

- **Vấn đề:** `autorun_bc.py` in `"chờ model..."` → `UnicodeEncodeError` (stdout cp1252).
- **Giải pháp:** chỉ in ASCII trong script nền.

## 5. `make_loaders` import chéo

- **Vấn đề:** chạy `python -m src.train` từ root — module path cần `src.*`.
- **Giải pháp:** chạy với `-m` từ root; `sys.path.insert` cho absolute import trong train/evaluate.

## 6. Pretrained weights tải lại mỗi lần?

- **Không** — HF Hub cache ở `%LOCALAPPDATA%\huggingface\hub`, tải 1 lần.

## 7. VRAM 6GB — giới hạn

- **Vấn đề:** batch lớn có thể OOM trên RTX 4050 6GB.
- **Giải pháp:** batch 16 @224px OK; nếu OOM → batch 8, hoặc fp16 (chưa bật).

## 8. `torch.load` checkpoint — map_location

- **Vấn đề:** load checkpoint train trên GPU khi eval CPU → lỗi device.
- **Giải pháp:** `torch.load(path, map_location=device)`.

## 9. Jupyter kernel trỏ Python 3.14 hệ thống → `ModuleNotFoundError: No module named 'torch'`

- **Vấn đề:** notebook (`03_backbone_probe.ipynb`) chạy kernel `python3` mặc định = Python 3.14.5 hệ thống (không có torch) → lỗi dù venv có torch 2.11.
- **Nguyên nhân sâu:** venv `.venv` chưa cài `ipykernel` → VS Code không liệt kê kernel venv trong danh sách chọn.
- **Giải pháp:**
  1. `uv pip install ipykernel` vào `.venv`
  2. `.venv\Scripts\python.exe -m ipykernel install --user --name venv-dl --display-name "Python 3.11 (venv DL)"`
  3. Pin metadata `kernelspec.name=venv-dl` cho cả 6 notebook (01–05, results_analysis).
- **Kết quả:** kernel `venv-dl` trỏ `.venv\Scripts\python.exe` — `import torch` OK; verify toàn bộ 03 chạy 0 lỗi qua `nbconvert --execute`.

## 10. Resume training sau khi tắt máy

- **Vấn đề:** train dài (50 epochs, ~2h/model) — tắt máy giữa chừng mất tiến độ, phải train lại từ đầu.
- **Giải pháp:** `src/train.py` ghi mỗi epoch `history.json` + `progress.json` (epoch, best F1, patience_left, lr) + `last.pt` (weights + optimizer + scheduler). Chạy lại với `--resume` → tiếp tục từ epoch dở dang, giữ nguyên lịch scheduler + early-stop patience.