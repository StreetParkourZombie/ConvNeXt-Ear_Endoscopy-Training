# 08 — Tạo tác reproducibility và giao thức audit

## Tạo tác 1: Dataset provenance manifest

Mỗi file cần các trường: `path`, `class`, `source_id`, `patient_id` nếu có, `split`, `parent_path`, `augmentation_name`, `augmentation_seed`, `sha256`, `created_at`. Manifest cho phép đếm source độc lập và kiểm tra sibling leakage.

## Tạo tác 2: Frozen experiment protocol

Lưu YAML/JSON cho model, stage indices, pooling, projection, classifier, optimizer, scheduler, batch size, image size, epochs, early stopping, seed list, hardware và package versions. Hash config cùng commit code.

## Tạo tác 3: Evaluation audit

1. Audit split/source leakage trước training.
2. Audit class mapping, missing/corrupt image và duplicate sau split.
3. Audit checkpoint selection chỉ bằng validation.
4. Audit test predictions, per-class support, Macro-F1, balanced accuracy và CI.
5. Audit compute/parameter trade-off.

## Output tối thiểu

`manifest.csv`, `split_audit.json`, `configs/*.yaml`, `runs/*/train.log`, `predictions/*.csv`, `metrics/*.json`, `figures/confusion_matrix_*.png`, `hardware.txt`, `requirements-lock.txt`, `README_reproduce.md`.

## Quy tắc diễn giải

Metric cải thiện nhưng CI rộng, seed variance lớn, hoặc source count nhỏ: kết luận thận trọng. Metric giảm vẫn là kết quả hợp lệ. Không suy ra hiệu quả lâm sàng hoặc generalization ngoài dataset.
