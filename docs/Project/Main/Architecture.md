# 🏗️ ARCHITECTURE — ĐỀ TÀI 6: CONVNEXT-TINY + MULTI-SCALE FEATURE FUSION

> **Trạng thái đã đối chiếu (2026-12-02, bổ sung G 2026-12-07):** run A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432; G dùng train `data/augmented_10k` và val/test MAD=1. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Cập nhật:** 2026-11-12
**Trạng thái tại 2026-12-07:** Model A/B/C/D/E/F đã train/evaluate; Model G có checkpoint tốt nhất + test MAD=1, train chưa đủ 30 epoch. Dữ liệu trong run hiện tại dùng `data/processed_kaggle/images` (2.100/468/432). Nội dung split 288/62/62 bên dưới là hồ sơ snapshot cũ, không phải run hiện tại.

---

## 0. Sửa lỗi nền: dataset chỉ có 484 ảnh gốc (412 sau cluster), không phải 2.244

Raw Kaggle có 3000 file nhưng chỉ **484 ảnh gốc**, mỗi ảnh nhân 6 bản qua 6 phép biến đổi dihedral (identity / rot90 / rot180 / rot270 / hflip / vflip). Pipeline cũ chỉ so pixel thô → bỏ sót 5/6 bản sao → split cũ để **99.1% ảnh test có bản sao trong train**. Sau khi sửa (cluster qua cả 6 biến đổi, lấy MAD nhỏ nhất): **412 ảnh sạch**, split 288 / 62 / 62, leak MAD < 6.0 xuyên split = 0.

Chi tiết + bằng chứng: [MetErrors/datasets.md mục 13](MetErrors/datasets.md#13-rò-rỉ-tầng-sâu-hơn-dataset-chỉ-có-484-ảnh-gốc-mỗi-ảnh-nhân-6-bản-dihedral).

> Hệ quả kiến trúc: **train from scratch trên 288 ảnh là rất ít.** Đây là lý do bắt buộc dùng augmentation mạnh (trừ vertical flip) và là lý do mọi kết luận A/B/C phải kèm bootstrap CI.

## 1. Kiến trúc tổng thể

Pipeline 4 lớp, chạy tuần tự, offline:

```
data/processed_kaggle_v2/images/{train,val,test}/<class>/
   │  (ImageFolder, 5 lớp; 288/62/62 ảnh — xem prepare_report.md)
   ▼
LỚP 1 — DATA: src/common/
   dataset.py        (make_loaders: train/val/test DataLoader)
   transforms.py     (train aug vs eval transform)
   metrics.py        (accuracy, macro-F1, per-class PR, confusion matrix)
   ▼
LỚP 2 — MODEL: src/models/
   baseline.py       (A) ConvNeXt-Tiny gốc
   concat_fusion.py  (B) Concatenation fusion 3 stage
   weighted_fusion.py(C) Weighted fusion (trọng số học được)
   ▼
LỚP 3 — TRAIN: src/train.py
   AdamW + Cosine + warmup 5 + early stop (patience 10)
   Chọn checkpoint theo VAL macro-F1
   from scratch (pretrained=False mặc định)
   ▼
LỚP 4 — EVAL: src/evaluate.py
   Test metrics + params + latency → runs/<model>_<seed>/test_result.json

Mỗi run lưu thêm `run.log`, `config.json`, checkpoint và metrics. Raw dataset nằm ngoài Git.
```

**Bước tiền xử lý bắt buộc** (`scripts/prepare_data_kaggle.py`): MD5 dedupe → cluster near-dup **so qua 6 biến đổi dihedral** (block-vectorized MAD, `BLOCK=200`) → gán nhãn nhóm theo đa số → stratified group split. Bỏ bước dihedral = leak 99.1%, xem mục 0.

## 2. Thí nghiệm & câu hỏi nghiên cứu

| # | Model | Ý tưởng |
|---|---|---|
| A | Baseline | ConvNeXt-Tiny gốc, GAP → classifier. Mốc so sánh. |
| B | Concatenation | GAP từng stage (2,3,4) → LayerNorm → Linear chiếu 128 → concat 384 → classifier. |
| C | Weighted | GAP từng stage → chiếu 128 → trọng số học được (softmax) → tổng có trọng số → classifier. |
| D | SGA-Fusion | Stage 3 K/V + stage 4 Q → cross-attention + gate → classifier. |
| E | ConvNeXt-V2 Baseline | `convnextv2_tiny` + GRN → GAP → head 5 lớp; from scratch. |
| F | ConvNeXt-V2 MSF | V2 stage-2 skip `f2`, stage-4 semantic `f4`, stage-3 K/V, stage-4 Q, `z = LN(u + alpha*m)`. |
| G | Uncertainty Fusion | ConvNeXt-Tiny semantic + ResNet-18 texture → GAP/LN/projection 256D → uncertainty gate + JS → classifier. |

**RQ:** Hợp nhất đặc trưng nông + sâu có cải thiện phân loại ảnh nội soi tai so với chỉ dùng đặc trưng tầng cuối?

## 3. Shapes ConvNeXt-Tiny (timm 1.0.30, đã probe)

| Khối | Output shape @224px | Ghi chú |
|---|---|---|
| stem | (B, 96, 56, 56) | ConvNeXt stem |
| stage1 | (B, 96, 56, 56) | — |
| **stage2** | (B, **192**, 28, 28) | fused (B) |
| **stage3** | (B, **384**, 14, 14) | fused (B) |
| **stage4** | (B, **768**, 7, 7) | fused (B) |
| forward_features | (B, 768, 7, 7) | gồm norm_pre |

> ⚠️ timm 1.0.30 không có thuộc tính `model.norm` riêng — `forward_features()` đã gồm `norm_pre`.

## 4. Chi tiết các models

### 4.1 A — Baseline (`ConvNeXtBaseline`)
```

img 224 → backbone.forward_features → GAP(768) → Dropout(0.2) → Linear(768→5)
Params: phụ thuộc phiên bản backbone/head; ghi trong `config.json` và `test_result.json`

```

### 4.2 B — Concat (`ConvNeXtConcatFusion`)
```

img → stem → stage1 → stage2 → [GAP→LN(192)→L(192→128)]
                    → stage3 → [GAP→LN(384)→L(384→128)]
                    → stage4 → [GAP→LN(768)→L(768→128)]
concat [128*3=384] → Dropout → Linear(384→5)
Params: 28,007,844

```

### 4.3 C — Weighted (`ConvNeXtWeightedFusion`)
```

img → stem → stage1 → stage2 → [GAP→LN(192)→L(128)]
                    → stage3 → [GAP→LN(384)→L(128)]
                    → stage4 → [GAP→LN(768)→L(128)]
stack [B,3,128] → trọng số học được w=[w2,w3,w4] (softmax) → Σ w_i·h_i → Dropout → Linear(128→5)
Params: 28,006,823

```

### 4.4 D — Cải tiến Spatial-Guided Cross-Attention (`ConvNeXtSpatialAttentionFusion` / SGA-Fusion)
```
Khắc phục nhược điểm mất chi tiết do GAP sớm ở Model B và C:
img → stem → stage1 → stage2 
                    → stage3 (384, 14x14) → Conv2d 1x1 + BN → Keys/Values K, V ∈ R^[B, 196, 128]
                    → stage4 (768, 7x7)   → GAP + LN + Linear → Query Q ∈ R^[B, 1, 128]

Cross-Attention: Attended_Shallow = Softmax(Q · K^T / √d) · V ∈ R^[B, 128]
Gated Residual : Fused = Q + σ(Gate) · Attended_Shallow
Classifier     : LayerNorm(128) → Dropout(0.2) → Linear(128 → 5)
Params: 28,035,046 (chỉ tăng ~0.7% tham số so với Baseline, Latency ~8.35ms)
```


## 5. Training protocol (kiểm soát thực nghiệm)

| Hạng mục | Giá trị |
|---|---|
| Optimizer | AdamW, lr 1e-4, weight decay 5e-4 |
| Scheduler | CosineAnnealing (T_max=45) + warmup 5 epoch |
| Epochs | 50 (early stop patience 10) |
| Batch | 16 |
| Loss | CrossEntropy |
| Image size | 224×224 |
| Seed | 42 (có thể mở rộng 3 seeds) |
| Dataset / split | Kaggle Otoscopic, `processed_kaggle_v2` 288/62/62 (group-aware, cluster qua 6 biến đổi dihedral) |
| Init | **From scratch** — `pretrained=False` mặc định; `--pretrained` là opt-in, không dùng cho kết quả chính |
| Raw data | Không commit; truyền qua `OTOSCOPE_DATA_ROOT` hoặc `RAW_DATA` trong Colab |
| Reproducibility | seed, config, log, checkpoint, metrics lưu từng run |

> Với 288 ảnh train, early stop patience 10 trên 50 epoch dễ kích hoạt trước khi hội tụ. Ghi rõ epoch dừng thật trong báo cáo, không mặc định "chạy đủ 50 epoch".

## 7. Output schema

- `runs/<model>_<seed>/best.pt` — state_dict checkpoint
- `runs/<model>_<seed>/last.pt` — weights + optimizer + scheduler + epoch (cho `--resume`)
- `runs/<model>_<seed>/history.json` — epoch logs
- `runs/<model>_<seed>/progress.json` — epoch, best F1, patience_left, lr
- `runs/<model>_<seed>/config.json` — hyperparams
- `runs/<model>_<seed>/test_result.json` — `{model, seed, n_params, latency_ms, metrics:{accuracy, macro_f1, macro_precision, macro_recall, per_class_*, confusion_matrix, class_names}}`

## 8. Rủi ro

| Rủi ro | Phương án |
|---|---|
| Dataset chỉ 412 ảnh gốc → overfit | Early stop, theo dõi train/val gap, augmentation mạnh (không vflip); báo cáo trung thực + bootstrap CI |
| Fusion không cải thiện | Chấp nhận được — phân tích nguyên nhân (dữ liệu nhỏ, đặc trưng nông ít giá trị) |
| Near-dup còn sót (MAD 6–12) | Đã chạy ablation MAD=1..6; báo cáo cả internal + Figshare, không chọn ngưỡng theo điểm test |
| Test chỉ 62 ảnh | 1 dự đoán sai = 1.6% macro-F1; **bắt buộc** bootstrap 95% CI, không báo điểm rời |
| Kết quả cũ bị leak nhiễm | Không trích dẫn run sinh từ split cũ; archive sang `runs/_archive_leaky_split/` |



## Cập nhật triển khai và kết quả (2026-11-14)

Sáu mô hình A/B/C/D/E/F đã có run artifacts và test metrics. Split được dùng: `data/processed_kaggle/images` — 2.100/468/432 (train/validation/test). Tham số trainable: A 27,823,973; B 28,008,229; C 28,006,952; D 28,035,046; E 27,870,341; F 28,206,727. Model D dùng `stem`, `stage_blocks`, `cross_attn`; Model F dùng thêm `proj_query`, `proj_shallow`, `gate`, `alpha`; cả hai không có thuộc tính `backbone`. F best val macro-F1 `0.9515` ở epoch 27; test macro-F1 `0.9228`.

Slide/Hình: A–D dùng shape trong `scripts/generate_presentation_slides.py`; E/F dùng figure từ `scripts/generate_presentation_architecture_figures.py` trong `docs/Project/Main/Presentation/Slides/figures/`. Kết quả Figshare MAD=1..6 nằm ở `logs/backup/figshare_all_mad_all_models.csv` và đã được script slide đọc.

Demo inference chính là app Streamlit `app/streamlit_demo.py` (checkpoint MAD=1 của D). Bản đồ 14×14 là attention visualization, không phải localization lâm sàng hay xác nhận vị trí tổn thương. Dữ liệu hiện có nhãn ảnh cấp lớp, không có mask/bounding box. E/F đều from scratch; E test macro-F1 `0,9120`, F test macro-F1 `0,9228`.

## 7. Model G — kiến trúc và trạng thái (2026-12-14)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G; chưa xác nhận ablation gate/no-JS.

- Shape probe: `convnext_tiny (1,768,7,7)`, `resnet18 (1,512,7,7)` @224px.
- Projector mỗi nhánh: GAP → LayerNorm → Linear → LayerNorm → Linear(256).
- Train/run mới mặc định `js_mode='js_as_feature'`: input `2*256 + 6 + 1 = 519`, MLP `519→128→2`, softmax 2 trọng số; `js_disagreement` per-sample được nối vào gate. Constructor class giữ `js_mode='js_as_modulator'` để tương thích legacy. `config.json` ghi rõ `js_mode`.
- Legacy `js_as_modulator`: input `2*256 + 6 = 518`, MLP `518→128→2`; cộng `+λ·JS` vào logit nhánh semantic và `-λ·JS` vào logit nhánh texture trước softmax, `λ=0.25` mặc định. `js_divergence` per-sample, clamp xác suất để tránh `log(0)`.
- Fused feature: `w_sem*f_sem + w_tex*f_tex` → LayerNorm → classifier 5 lớp.
- Figure: `logs/figures/architecture_g_uncertainty_fusion.png/.svg`.
- Gate uncertainty thích nghi từ UAGF 2026 (3 backbone ConvNeXt-Base/Swin-Tiny/EfficientNet-B3, SE, z-score, branch temperature, entropy/maxprob/margin, gate có temperature, weighted reweight+concat, Optuna-XGBoost trên ISIC). UAGF không dùng JS. Model G giữ 2 backbone train từ đầu, không SE/z-score/XGBoost/cross-attention/pretrained; JS là mở rộng riêng của project.
