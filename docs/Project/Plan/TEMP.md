# Plan triển khai Model G — ConvNeXt-Tiny + ResNet-18 Uncertainty-Aware Fusion

**Trạng thái:** plan triển khai. Chưa tạo code model, chưa train, chưa sửa A–F.
**Cập nhật 2026-12-07:** đã audit full text/code các bài trong `docs/References/Papers/`. Plan chuyển từ tông "cải tiến riêng" sang **thích nghi có trích dẫn, có đối chiếu trùng lặp**.

## 1. Mục tiêu & phạm vi

- Xây Model G theo [Paper_Comparision.md](file:///d:/Master%20Exers/Deep%20Learning/docs/Project/Plan/Paper_Comparision.md): `ConvNeXt-Tiny + ResNet-18 texture branch`, fusion có `uncertainty-aware gate`.
- Huấn luyện **from scratch**. Không dùng trọng số pretrained. `src/train.py` vẫn truyền `pretrained=args.pretrained`; Model G phải từ chối khi tham số này bật.
- Giữ nguyên protocol A–F: split theo nhóm, MAD=1 làm cấu hình chính, seed cố định, cùng `make_loaders`, cùng tiền xử lý 224×224. Audit dihedral leak và near-duplicate theo từng split; ghi số liệu vào artifact. Không dùng split image-level của `15_PLOS_ONE_2026_Reliable_Otitis_Media_Bias_Data_Quality.pdf` (paper đó giữ duplicate và báo 52% test có near-duplicate trong train, p5–6 Table 7).
- Dataset chính: Kaggle 5 lớp. Dataset ngoại kiểm chứng: Figshare 4 lớp, đo ở MAD 1..6 theo script hiện có của project.
- Không ghi số liệu của bài báo vào bảng kết quả slide. Bảng slide chỉ dùng kết quả đo được trong project A–F/G.
- Không đổi artifact của A–F. Mọi file mới nằm ở run tag riêng hoặc file mới.
- **Không nhận "kiến trúc mới/first/dynamic fusion mới".** Các thành phần sau đã có prior art và phải trích ngay khi nhắc tới: ConvNeXt-T + GAP/LN (Liu2022); dual ConvNeXt+ResNet, GAP→projection→per-sample softmax weights (Panicker 2026 ADAF); dual-branch AFF + GAP/LN head (Hao2023); entropy/max_prob/margin + validation temperature + MLP gate (UAGF 2026 code, `models/fusion_module.py:1-7,61-93,112-130`, `models/temperature.py:14-68`, `train.py:40-147`); dual-branch C=256, 7×7 + ECE before/after temperature fit val (DBCANet 2026 code, `src/models/dbcanet.py:24-47,74-167`, `src/models/cross_attention.py:26-45`).
- Contribution được phép nói: **kết hợp có kiểm soát** semantic ConvNeXt-T + texture ResNet-18 **from scratch**, gate 2 nhánh dùng uncertainty đã trích nguồn, JS-divergence disagreement term làm hệ số điều hòa gate, calibration/classifier tách riêng, group-split sạch + Figshare external + ECE/CI trên otoscopy. Đây là cải tiến có kiểm soát, không phải phát minh cơ chế.

## 2. Thiết kế Model G

### 2.1 Kiến trúc

```text
ảnh 224×224
├── ConvNeXt-Tiny backbone  → feature map [B,768,7,7]  → GAP → f_c [B,768] → LayerNorm → Linear → LayerNorm → Linear project → f_c' [B,256]
└── ResNet-18 texture branch → feature map [B,512,7,7]  → GAP → f_r [B,512] → LayerNorm → Linear → LayerNorm → Linear project → f_r' [B,256]

f_c' ─┬─→ branch head C → logits_c → softmax → p_c
      └─→ feature cho gate
f_r' ─┬─→ branch head R → logits_r → softmax → p_r
      └─→ feature cho gate

uncertainty_c = [entropy(p_c), max_prob(p_c), margin(p_c)]
uncertainty_r = [entropy(p_r), max_prob(p_r), margin(p_r)]

gate_input = concat(f_c', f_r', uncertainty_c, uncertainty_r)  # 2*DIM + 6 = 518
j_s = JS_divergence(p_c, p_r)                              # disagreement giữa 2 nhánh
gate = MLP(gate_input) → softmax 2 chiều → w_c, w_r
w = normalize(w * (1 + λ * j_s))                           # λ trong config, mặc định 0.25

fused = w[:, 0:1] * f_c' + w[:, 1:2] * f_r'
logits = classifier(LayerNorm(fused))                         # 5 lớp Kaggle
```

- `DIM = 256`. Shape đã probe bằng `.venv\Scripts\python.exe` với `timm` 224×224: `convnext_tiny (1, 768, 7, 7)`, `resnet18 (1, 512, 7, 7)`. Vẫn probe lại trong smoke test của run; nếu khác, ghi shape thực tế vào `run.log`, không giả định.
- C=256 + spatial 7×7 + GAP + ECE trước/sau temperature fit val cũng xuất hiện ở DBCANet (code `src/models/dbcanet.py:34,42,77-78`, `configs/default.yaml:55-56,90`; paper p6 Table1, p18 Table12). Không dùng các con số đó làm bằng chứng mới.
- Branch head là `Linear(DIM, num_classes)` sau `Dropout`. Branch head chỉ tạo uncertainty cho gate; không cộng trực tiếp vào logits cuối. Tránh dùng y hệt tên `head_c/head_r` của UAGF; dùng `uncertainty_head_conv`, `uncertainty_head_res`.
- **Gate là partial adaptation của UAGF 2026, không phải thiết kế độc lập.** Code UAGF `models/fusion_module.py` lines 1–7, 61–64, 66–81, 83–93, 112–129 đã có branch head, `[entropy,max_prob,margin]`, gate MLP và weighted fusion. Giữ formula nhưng ghi `adapted from UAGF 2026` trong code/doc.
- **Code-level chống copy UAGF:** không dùng tên `AdaptiveFusionModule`, `se_c/se_s/se_e`, `head_c/head_s/head_e`, `gate_mlp`, `T_c/T_s/T_e`, `set_branch_temps`, `ProxyClassifier`, CSV feature loader. Dùng tên/class riêng trong `src/models/model_g.py`. Dù vậy gate vẫn là partial adaptation — bắt buộc ghi `adapted from UAGF 2026` và trích 3 file code ở mục 1.

- Gate dùng formula uncertainty giống UAGF `models/fusion_module.py:83-93`. Copy ngắn đoạn 4 dòng này có trích dẫn; không copy phần `SEBlock`, `gate_mlp` 1024→512→128→3, `ProxyClassifier`, `LabelSmoothingCE`, `train.py` pipeline, hoặc `utils/data_loader.py` feature CSV. Model G học end-to-end từ ảnh, không extract feature CSV rồi fusion như UAGF `train.py:40-147` và `utils/data_loader.py:18-80`.

```python
entropy = -(probs * (probs + 1e-12).log()).sum(dim=1, keepdim=True)
max_prob = torch.max(probs, dim=1, keepdim=True)[0]
sorted_p = torch.topk(probs, 2, dim=1)[0]
margin = sorted_p[:, 0:1] - sorted_p[:, 1:2]
```

- Topology MLP gate phải khác UAGF: Model G dùng 2 lớp nhẹ `Linear(518,128) → ReLU → Dropout(0.2) → Linear(128,2)`, không dùng `Linear(gate_in,1024)→BN→ReLU→Dropout→Linear(1024,512)→BN→...` của UAGF `fusion_module.py:68-81`. Ghi rõ đây là rút gọn có trích dẫn, không phải thiết kế mới.
- Gọi cơ chế là `uncertainty-aware gate`, ghi rõ `adapted from UAGF 2026` trong doc/code comment. Không gọi là confidence gate.
- **Structural axis bổ sung để tránh trùng UAGF/ADAF:** chọn một phương án rõ ràng trong config, không làm cả hai:
  - `js_as_feature`: gate input = `concat(f_c', f_r', u_c, u_r, JS)` → 519;
  - `js_as_modulator` (mặc định): gate input giữ 518, `w = normalize(w * (1 + λ * JS))`, `λ=0.25`.
  JS đo disagreement giữa hai nhánh — khác entropy/max_prob/margin nội nhánh. Ablation bắt buộc: gate không JS vs gate có JS.
- **Code-level chống copy DBCANet:** không dùng `DimensionAligner` (`Conv2d(1x1)→BN→ReLU→interpolate`) của DBCANet `src/models/cross_attention.py:26-45`; Model G dùng `LayerNorm→Linear→LayerNorm→Linear` trên vector đã GAP, không giữ feature map 7×7 để attention. Không dùng `CrossAttentionFusion`, `UnidirectionalCrossAttentionFusion`, `FFN`, `xavier_init_module`, `ClassificationHead` (`GAP→FC512→BN→ReLU→Dropout→FC`) của `src/models/dbcanet.py:24-55,118-139`. Không dùng sigmoid gate kiểu BiFusion của `src/models/baselines.py:42-57`; gate G là 518→2 softmax weight, không phải `Conv→BN→Sigmoid` nhân feature map. Không dùng `freeze_backbones/unfreeze_backbones`, two-stage fine-tune (`src/models/dbcanet.py:169-200`, `src/training/trainer.py:45-57,95-108`) hay `ClassAwareWeightedFocalLoss` (`src/losses/cwfl.py:24-85`). Average fusion của DBCANet (`src/models/dbcanet.py:162`) bị loại; average chỉ giữ làm ablation baseline. Split group-aware của DBCANet (`src/data/dataset.py:105-138`) là prior art protocol; giữ split A–F, không nhận là mới.

### 2.2 API đề xuất

File mới `src/models/model_g.py`, class `ConvNeXtResNetUncertaintyFusion`:

```python
ConvNeXtResNetUncertaintyFusion(
    num_classes=5,
    dropout=0.2,
    pretrained=False,
    dim=256,
    js_mode="js_as_modulator",
    lambda_js=0.25,
)
```

- `forward(x)` trả `logits`.
- `forward(x, return_aux=True)` trả `(logits, aux)`, với:

```python
aux = {
    "gate_weights": w,                                  # [B,2], sau JS modulator
    "gate_weights_pre_js": torch.cat([w_c, w_r], dim=1), # [B,2]
    "js_disagreement": j_s,                             # [B,1]
    "p_c": p_c,
    "p_r": p_r,
    "uncertainty_c": uncertainty_c,                    # [B,3]
    "uncertainty_r": uncertainty_r,                    # [B,3]
}
```

- Nếu `pretrained` truthy: raise ngay trong `__init__`. Không âm thầm bỏ qua tham số.
- Dùng `timm.create_model("convnext_tiny", num_classes=0)` cho semantic branch và `timm.create_model("resnet18", num_classes=0)` cho texture branch.

## 3. Calibration & ECE

- Fit **hai temperature riêng**: một cho branch uncertainty dùng trong gate, một cho classifier output. Gate-branch temperature mượn cơ chế UAGF `models/temperature.py:14-68` (fit NLL trên val, `bounds=(0.1,10.0)`, `minimize_scalar`); UAGF chỉ fit 3 branch temp, **không có classifier temperature** — classifier temp là phần bổ sung của project. DBCANet p18 Table12 cũng có temperature fit val; không gọi là mới.
- Fit trên validation set, không dùng test set. Dùng NLL scalar search như UAGF reference: `bounds=(0.1, 10.0)`, `scipy.optimize.minimize_scalar`. Temperature scaling gốc: Guo et al., ICML 2017 — phải trích. ECE 15 bin + temperature fit trên val đã có trong DBCANet code `src/evaluation/calibration.py:16-38,62-77` và `experiments/run_calibration.py:4-6`; không gọi là mới.
- Lưu `calibration.json` trong run dir:

```json
{
  "gate_branch_temperature": 0.0,
  "classifier_temperature": 0.0,
  "ece_before": 0.0,
  "ece_after": 0.0,
  "fit_split": "val",
  "bounds": [0.1, 10.0],
  "lambda_js": 0.25,
  "ece_bins": 15
}
```
- 15 bin equal-width trùng DBCANet code `src/evaluation/calibration.py:16-38` và `configs/default.yaml:90`; giữ để so sánh công bằng, không gọi là thiết kế mới.

- ECE dùng 15 bin equal-width, macro theo lớp hoặc overall — chọn một và ghi rõ trong file. Giữ cách tính nhất quán giữa before/after và giữa A–G.
- Disagreement term cũng gần với multi-view disagreement benchmarks (Konrada 2026). Không gọi là mới; gọi là hệ số điều hòa gate lấy từ sự bất đồng giữa 2 nhánh.
- Nếu `ece_after` không giảm hoặc giảm không đáng kể, vẫn giữ số liệu và ghi nhận âm; không chỉnh tay để đẹp kết quả.
- Slide chỉ nói: cơ chế calibration được mượn có trích dẫn từ UAGF cho nhánh uncertainty; classifier temperature tách riêng do project bổ sung; áp dụng cho otoscope 2 nhánh và protocol split riêng.

## 4. Files sẽ thêm/sửa

### File mới

- `src/models/model_g.py` — định nghĩa Model G.
- `src/calibrate_g.py` — fit temperature, tính ECE before/after, ghi `calibration.json`.
- `scripts/eval_figshare_g_all_mad.py` — chạy Figshare 4 lớp cho G qua MAD 1..6, xuất CSV tổng hợp.

### File sửa tối thiểu

- `src/train.py`:
  - import `ConvNeXtResNetUncertaintyFusion`;
  - thêm `"g": ConvNeXtResNetUncertaintyFusion` vào `MODELS`.
  - Không sửa `make_loaders`, loss, scheduler, early-stop.
- `src/evaluate.py`:
  - import class G;
  - thêm `"g"` vào `MODELS`;
  - đọc `aux` khi có để lưu gate weight examples.
- `src/common/metrics.py` — chỉ thêm helper ECE + JS divergence nếu chưa có. Không đổi hàm `compute_metrics` hiện hữu.
- Docs cập nhật sau khi có kết quả thật: `docs/Project/Main/Architecture.md`, `Metrics.md`, `Drawbacks.md`, và bảng so sánh trong `Paper_Comparision.md`. Không cập nhật trước khi chạy.

## 5. Lệnh chạy

Smoke test shape + aux trước khi train:

```bash
cd "d:\Master Exers\Deep Learning"
python -c "import torch; from src.models.model_g import ConvNeXtResNetUncertaintyFusion as G; m=G(num_classes=5,pretrained=False).eval(); x=torch.randn(2,3,224,224); logits,aux=m(x,return_aux=True); print(logits.shape, aux['gate_weights'].shape, aux['uncertainty_c'].shape)"
```

Train cấu hình chính MAD=1:

```bash
python src/train.py --model g --seed 42 --epochs 30 --batch 8 --lr 1e-4 --wd 5e-4 --warmup 5 --patience 10 --img 224 --workers 0 --tag local_jupyter_g
```

- Không truyền tham số pretrained.
- Run dir kỳ vọng: `runs/g_42_local_jupyter_g`.
- Nếu OOM: giữ `--batch 8`, giảm workers hoặc image size theo cấu hình đã dùng cho A–F; ghi lý do vào `run.log`. Không đổi seed giữa các lần so sánh.

Evaluate Kaggle:

```bash
# Đối chiếu tên flag trong src/evaluate.py trước khi chạy; dùng run tag g_42_local_jupyter_g.
python src/evaluate.py --model g --run g_42_local_jupyter_g
```

Calibration:

```bash
python src/calibrate_g.py --run g_42_local_jupyter_g
```

Figshare MAD 1..6:

```bash
python scripts/eval_figshare_g_all_mad.py --run g_42_local_jupyter_g --out runs/g_42_local_jupyter_g/figshare_all_mad.csv
```

Nếu flag CLI của evaluator/Figshare khác mô tả ở trên, ưu tiên argparse trong file tương ứng và ghi lệnh chạy thật vào `run.log`.

## 6. Artifacts bắt buộc

Trong `runs/g_42_local_jupyter_g/`:

- `config.json`, `run.log`, `history.json`, `progress.json`, `best_meta.json`, `best.pt`, `last.pt`.
- `metrics.json`, `predictions.csv`.
- Clinical figures từ `metric_visuals.save_clinical_evaluation`: confusion matrix, ROC/PR theo lớp, clinical summary.
- `calibration.json` với temperature và ECE before/after.
- `gate_examples.csv`: 20 mẫu có `gate_weights`, `entropy`, `max_prob`, `margin` của hai branch, kèm nhãn thật và dự đoán.
- `gate_weight_distribution.png` + `js_vs_no_js.png`: histogram trọng số gate và phân bố JS theo nhãn; bắt nguồn từ ý gate-weight plot của UAGF `visualize.py:116-137`, nhưng vẽ bằng `metric_visuals` của project.
- `ablation_g.csv`: so sánh G với concat fusion, average fusion, learnable gate tĩnh, gate không JS, gate có JS (mặc định). Cùng split, cùng seed.
- `prior_art_matrix.md`: bảng đối chiếu Panicker/UAGF/DBCANet/Hao2023/Liu2022/Li2026/Konrada2026/Shkolnikov2026 với G, kèm trích dẫn và page/line evidence đã audit. Li2026 = dual-branch local/global GAP fusion; Konrada2026 = uncertainty/split/bootstrap background; Shkolnikov2026 = seed-variance/reproducibility. Thêm DBCANet `src/models/baselines.py:42-57` = sigmoid gated dual-branch prior art; `src/evaluation/calibration.py:16-38,62-77` = 15-bin ECE + val-fitted temperature prior art. Vì `models/fusion_module.py:89-93` được copy ngắn, thêm MIT license notice của UAGF: `Copyright (c) 2026 Biomedical-lab` (`docs/References/Papers/Code/UAGF/LICENSE:1-3`).
- `figshare_all_mad.csv`: kết quả MAD 1..6 cho G.
- `model_g_smoke.log`: shape backbone, shape feature sau GAP, shape gate input.

## 7. Bảng so sánh & slide

- Bảng chính: A → B → C → D → E → F → G, MAD=1, Kaggle 5 lớp, cùng seed. Chỉ số: accuracy, macro-F1, macro-AUC nếu có, ECE, params, epochs.
- Bảng phụ: G vs concat, G vs average, G vs learnable gate tĩnh, G vs gate không JS. Mục đích: đo đóng góp của uncertainty gate và disagreement term so với fusion đơn giản.
- Bảng đối chiếu prior art: G chỉ claim là thích nghi có trích dẫn; Liu2022 = nền backbone; Panicker = kỹ thuật fusion; UAGF = nguồn gate/uncertainty; DBCANet = đối thủ otoscopy + calibration; Hao2023/Li2026 = dual-branch fusion; PLOS2026/Konrada2026 = split/uncertainty rationale; Shkolnikov2026 = seed variance.
- Bảng ngoại: G trên Figshare 4 lớp, MAD 1..6. So sánh với A–F nếu đã có artifact cùng cấu hình.
- Slide 3.4 giữ nguyên: Liu2022 là nền tảng backbone đã so sánh qua A. Không thêm G vào nhóm "backbone gốc".
- Slide đối chiếu bài báo: nói về điểm trùng và điểm khác về method/protocol. Không chép bảng số liệu công bố vào slide kết quả.

## 8. Rủi ro & tiêu chí dừng

| Rủi ro | Dấu hiệu | Xử lý / dừng |
|---|---|---|
| OOM | CUDA out of memory ở batch 8 | Giảm batch hoặc tắt workers; nếu vẫn OOM, dừng và báo cáo, không đổi kiến trúc ngầm |
| Shape feature khác dự kiến | smoke log không khớp `[B,768,7,7]` / `[B,512,7,7]` | Dừng train, sửa projection, chạy lại smoke test |
| Gate collapse | `gate_weights` gần như constant trên validation | Ghi `gate_examples.csv`, chạy ablation; nếu G không hơn learnable gate tĩnh, kết luận gate không có ích |
| Temperature overfit | ECE val giảm nhưng ECE test tăng | Giữ số liệu thật, báo cáo overfit; không tune thêm trên test |
| Gain yếu | macro-F1 G ≤ D hoặc F trên MAD=1 | Vẫn giữ artifact; slide nói G là thích nghi có trích dẫn, không khẳng định vượt trội |
| Trùng prior art | reviewer chỉ ra ADAF/UAGF/DBCANet đã làm cùng | Đã có `prior_art_matrix.md`; slide dùng từ "thích nghi", không claim novelty |
| JS làm gate lệch | weight sụp về 1 nhánh trên val | Giảm `lambda_js`, ghi ablation; nếu không ổn, bỏ JS và đổi thành "replication có kiểm soát" |
| Sai protocol | split không group-aware hoặc seed khác A–F | Dừng, xóa run tag thử, train lại từ đầu |

## 9. Checklist nghiệm thu

- [ ] Smoke test in đúng shape logits/aux, không lỗi pretrained.
- [ ] `g` có trong `MODELS` của cả `src/train.py` và `src/evaluate.py`.
- [ ] Train chạy xong MAD=1, seed 42, từ scratch, artifact đầy đủ.
- [ ] Evaluate chạy xong, `metrics.json` và predictions có số liệu thật.
- [ ] `calibration.json` có ECE before/after và temperature fit trên validation.
- [ ] `gate_examples.csv`, `ablation_g.csv`, `figshare_all_mad.csv` có số liệu thật.
- [ ] Có ablation gate có/không JS; weight distribution không collapse.
- [ ] `prior_art_matrix.md` có trích dẫn rõ cho từng thành phần trùng, kể cả MIT notice cho đoạn uncertainty formula copy từ UAGF.
- [ ] code Model G có comment `adapted from UAGF 2026` ngay tại hàm uncertainty; không dùng `AdaptiveFusionModule`, `SEBlock`, `ProxyClassifier`, XGBoost/Optuna, CSV feature loader, sigmoid BiFusion gate của DBCANet.
- [ ] Bảng slide dùng kết quả project A–F/G, không dùng số liệu bài báo.
- [ ] Plan này khớp `Paper_Comparision.md`; `Paper_Comparision.md` không bị sửa trong bước triển khai.
