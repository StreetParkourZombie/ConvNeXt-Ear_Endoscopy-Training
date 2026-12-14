# Synthesis Matrix — Model B/C, D, G đối chiếu prior art

> Trạng thái: cập nhật 2026-12-13. File này là **ma trận định vị**, không phải tuyên bố ưu tiên phát minh. Web search không thay Scopus/WoS; kết luận chỉ là “không tìm thấy bản trùng trong phạm vi tìm kiếm này”.
> Số liệu project lấy từ `docs/Project/Main/Metrics.md`, `logs/backup`, `logs/test`, kiến trúc lấy từ `src/models/*.py`. Số liệu bài ngoài là **số liệu công bố, khác dataset/protocol**, chỉ dùng để định vị.
> Quy ước slide: model nội bộ **A/D/E/G** được hiển thị lần lượt là **A/B/C/D**. Các tên cũ **B/C/F** không nhắc lại trong thân slide.

## 0. Artifact project — đọc từ code, không suy từ tên

### Model B — `src/models/concat_fusion.py::ConvNeXtConcatFusion`

- Backbone `convnext_tiny`; stage (2,3,4) → GAP → LayerNorm → Linear(192/384/768→128) → **concat 384D** → Dropout → Linear(384→5).
- Không attention, không gate, không uncertainty; params **28.008.229**; test macro-F1 **0,869** (thấp hơn A 0,906); latency **33,73 ms**.
- Vai trò thực sự: **baseline ablation** chứng minh nối vector sau GAP không đủ cho tổn thương nhỏ, dẫn tới D/G.

### Model C — `src/models/weighted_fusion.py::ConvNeXtWeightedFusion`

- Cùng projection 128D như B; `fusion_weights = nn.Parameter(torch.zeros(3))` → `softmax` → tổng có trọng số → classifier 128→5.
- ⚠️ Trọng số là **3 scalar cố định toàn cục**, **không phụ thuộc mẫu** (`softmax(self.fusion_weights)` không nhận input). Không được gọi là “adaptive/input-dependent stage weighting”.
- Params **28.006.952**; test macro-F1 **0,868** (thấp hơn A 0,906); latency **37,59 ms**. Cũng là baseline ablation, không phải đóng góp.

### Model D — `src/models/attention_fusion.py::ConvNeXtSpatialAttentionFusion`

- Backbone duy nhất: `convnext_tiny`, `pretrained=False` theo run chính.
- `f_s3 = stage_feats[2]`: 14×14×384 → `Conv2d(384→128, k=1)` + BatchNorm → flatten **196 token** K/V.
- `f_s4 = stage_feats[3]`: 7×7×768 → GAP → LayerNorm → Linear(768→128) → **1 token Q**.
- `SpatialCrossAttention`: 4 head, `head_dim=32`, `scores = QKᵀ/√32`, softmax trên 196 token, `out_proj`, trả thêm `attn_map[B,196]` (trung bình 4 head) để trực quan hóa.
- `fused = Q + sigmoid(gate) * attended_shallow`; `gate` là scalar khởi tạo **0** → ban đầu gần như residual thuần.
- Classifier: LayerNorm(128) → Dropout(0.2) → Linear(128→5). Params **28.035.046**; test macro-F1 **0,943**; Figshare MAD=1 macro-F1 **0,907**; latency artifact **10,33 ms**.
- ⚠️ Docstring cũ nói “Stage 2 & Stage 3”, nhưng code chỉ dùng stage_feats[2] = **stage 3** cho K/V. Khi viết báo cáo phải theo code, không copy docstring.

### Model G — `src/models/model_g.py::ConvNeXtResNetUncertaintyFusion`

- Hai backbone từ scratch: `convnext_tiny` (semantic) + `resnet18` (texture); `--pretrained` bị từ chối.
- Mỗi nhánh: GAP → LN → Linear → LN → Linear về 256D.
- Uncertainty mỗi nhánh: entropy, max probability, top-2 margin. JS divergence là tín hiệu bổ sung do project tự thêm; UAGF paper/code **không dùng JS**. Gate MLP `2*256+6` → 128 → 2 trọng số softmax (`js_as_modulator`/`none`), hoặc `2*256+6+1` → 128 → 2 khi `js_as_feature`. `js_as_modulator` dịch logit gate theo ±λ·JS. `gate_branch_temperature` chia logits của **hai branch head** trước khi lấy xác suất uncertainty; trọng số gate vẫn là `softmax(gate_logits)` không chia thêm nhiệt độ gate riêng.
- Checkpoint hiện có: `g_42_local_jupyter_g`, best val **0,9373** ở epoch 9; test nội bộ MAD=1 macro-F1 **0,966883**, accuracy **0,966667**, ROC-AUC macro **0,990883**, PR-AUC macro **0,981400**, 39,5M params, 25 ms. Chưa train đủ 30 epoch; chưa ablation/bootstrap CI.
- Đã chạy Figshare/Chile MAD=1..6: 160 ảnh, 4 lớp. Macro-F1 theo MAD: 1=**0,887303**, 2=0,861634, 3=0,855691, 4=0,867993, 5=0,857841, 6=0,894212. Nguồn: `logs/test/figshare_all_mad_all_models_test.csv`. Ngưỡng chốt vẫn là MAD=1.

---

## 1. Ma trận chính

Risk là rủi ro **cách diễn đạt**: `Cao` = không được gọi là cơ chế mới; `Trung bình` = cần nêu rõ khác biệt; `Thấp` = chỉ là cảm hứng chung. Với UAGF: paper và code lệch nhau ở vài chi tiết nhỏ (activation/gating temperature/head input); khi viết báo cáo dùng **mô tả paper** cho pipeline, dùng **code** để chỉ khác biệt triển khai.

| Model nội bộ | Bài báo | Điểm trùng (axis) | Khoảng trống trong bài / chỗ Model mình lấp | Risk | Nguồn |
|---|---|---|---|---|---|
| **D** | **CTRL-F 2024** — *Pairing Convolution with Transformer … Multi-Level Feature Cross-Attention and Representation Learning Fusion* | Cùng ý “query từ feature cấp cao đi hỏi feature cấp thấp rồi residual fusion”: CLS/large-branch token làm query, K/V từ small-branch tokens, `X^{l+1}_{cls}=Linear(MCA(X_fused)+X_cls)` [1]. Cùng dùng cross-attention nhiều level và knowledge fusion. | CTRL-F tự dựng MBConv+SE 5 stage, có patch/positional embedding, **2 branch transformer encoder**, trao đổi cross-attention **nhiều lớp, hai chiều**, huấn luyện trên Oxford-102/CUB-200/PlantVillage. Model D dùng **1 backbone ConvNeXt-Tiny có sẵn**, **1 lớp một chiều stage4→stage3**, Q là vector GAP của ảnh (không phải learnable CLS), K/V là 196 vị trí 14×14 qua 1×1 conv, gate scalar init 0, từ scratch, otoscopy 5 lớp + Figshare MAD, attention map 14×14. Không có patch/positional/Transformer encoder/AKF-CKF. | **Cao** nếu viết “first deep-query shallow-key cross-attention”. Phải viết “rút gọn/thích nghi cơ chế cross-attention đã có”. | [1][2] |
| **D** | **H-ConvNeXt–Swin 2026** — *A novel hybrid transformer-based framework … brain tumors using MRI* | Gần nhất về backbone + operator: ConvNeXt-Tiny block 1–2 → feature 28×28×192 → Swin-Tiny; **parallel fusion từ Stage 2 với MHCA 4 head tại 14×14**; residual + concat; GAP → head; attention visualization [3]. MRI 4 lớp, accuracy **95,37%**, precision/F **95,36%**; cao hơn ConvNeXt đơn **93,84%** (+1,53 pp) và Swin **94,27%** (+1,10 pp). | Bài dùng **2 backbone** (~59,4M params), ConvNeXt/Swin **pretrained ImageNet-22K**, fuse *song song* hai luồng và refine bằng concat/residual ở nhiều stage; train 120 epoch, 5-fold, ensemble top-3 checkpoint; không có audit rò rỉ dihedral theo nhóm, không có external otoscopy. Model D dùng **1 backbone 28,0M**, from scratch, **không Swin**, Q lấy từ GAP stage4 thay vì token/feature song song, K/V chỉ từ stage3, cộng thêm scalar gate init 0; đánh giá group-aware Kaggle + Figshare MAD=1..6. D phải được trình bày là **biến thể gọn trong một backbone**, không phải hybrid ConvNeXt+Swin. | **Trung bình–Cao**: cùng ConvNeXt + MHCA 4 head + 14×14. Phải tách rõ “1 backbone, một chiều, từ scratch, có gate” và không so số trực tiếp MRI vs otoscopy. | [3] |
| **D** | **Feature Pyramid Transformer (FPT), ECCV 2020** | Prior art tổng quát cho “feature tương tác qua space và scale”: FPT biến feature pyramid thành pyramid giàu context hơn bằng self-level, top-down (grounding) và bottom-up (rendering) transformer [4]. Cùng ý “level cao hơn hỏi/điều hướng level thấp hơn”. | FPT là **backbone plug-and-play cho detection/instance segmentation**, transform **toàn bộ pyramid**, 3 họ transformer, output vẫn là pyramid dense; số liệu cải thiện +6,4 AP detection và +6,9 mask AP so với baseline BFP [4]. Model D chỉ lấy **một cặp stage (3→4)**, **một query ảnh-level**, **một lớp attention**, **một gate**, output là vector 128D cho classification ảnh-level, kèm map 14×14 để giải thích; không có ST/GT/RT, không dense prediction. | **Trung bình** cho tuyên bố rộng “cross-scale attention”; **Thấp** nếu nói đúng operator của D. | [4] |
| **B** | **AMFF-Net 2026** — *Adaptive Multi-Layer Feature Fusion Network Based on ConvNeXtV2-B* | Cùng ý “chiếu nhiều stage về không gian đại diện chung rồi fusion”: FA của bài đưa 4 stage ConvNeXtV2-B về 256D tại H/32×W/32; Model B cũng đưa stage 2/3/4 về 128D rồi concat [16][25]. Cùng domain y khoa. | AMFF dùng ConvNeXtV2-B, 4 stage, **input-dependent scalar weight từng stage** + ECA; Kvasir-v2 acc **96,72%**, F1 **96,47%** (hơn ConvNeXtV2-B **+2,01 pp acc / +1,83 pp F1**), HAM10000 **95,25% / 91,22%** (+2,10 pp acc / +1,80 pp F1), ChestXray14 macro-AUC **89,86%** (+2,28 pp) [25]. Model B chỉ **concat tĩnh** 3 vector GAP từ ConvNeXt-Tiny from scratch, không weight, không ECA; giá trị là baseline đối chứng, không phải cơ chế mới. | **Cao** nếu gọi concat là fusion thích ứng/cải tiến. Phải nói thẳng B thua A và chỉ làm ablation control. | [16][17][25] |
| **C** | **AMFF-Net 2026** (cùng bài) | Điểm trùng mạnh nhất cho C: “trọng số theo stage” [16][25]. | AMFF tính **một scalar weight phụ thuộc input cho mỗi stage**; Model C chỉ có **3 learnable scalar toàn cục**, softmax rồi weighted sum — **không input-dependent**. AMFF còn FA + ECA, pretrained/backbone V2-B, 3 dataset y khoa khác. C dùng ConvNeXt-Tiny from scratch, otoscopy, group split + Figshare. Không được mượn từ khóa “adaptive” của bài này cho C. | **Cao** nếu viết C là adaptive fusion. Risk thuộc về cách diễn đạt, không về bài. | [16][25] |
| **C** | **Electronics 2021** — *Multi-Scale Feature Fusion with Adaptive Weighting for Diabetic Retinopathy Severity Classification* | Prior art cho adaptive weighting: trích multi-scale, dùng attention module + GAP + phép chia để cập nhật trọng số từng feature block; APTOS 2019 acc **85,32%**, kappa **77,26%**, AUC **0,97** [19]. | Bài gán weight theo feature block từ attention, backbone/task fundus DR; C gán **một softmax toàn cục 3 chiều** cho 3 stage vector, không có attention/GAP-derived per-block weights. C from scratch + group-dihedral split + external Figshare; bài không có protocol otoscopy này. | **Trung bình**: “adaptive multi-scale weighting” đã có; C không được nhận là adaptive. | [19] |
| **B/C** | **ConvNeXt-SAMC 2026** — *A spatial adaptive multi-scale ConvNeXt framework … retinal OCT classification* | Cùng ConvNeXt-Tiny + “stage-wise multi-scale”; OCT-C8 8 lớp, acc **98,39%**, macro-F1 **0,9839** [20][21]. | SAMC **sửa bên trong backbone** bằng parallel dilated depthwise conv + feature fusion rồi mới tiếp tục stage; B/C **không đụng backbone**, chỉ fuse sau GAP. SAMC có ECE/Brier/temperature/MC-dropout/robustness/McNemar/Grad-CAM/LIME — **mạnh hơn B/C về calibration**; không được lấp khoảng trống ngược lại. Chỗ B/C có mà bài chưa nêu: group-dihedral leak audit + external otoscopy Figshare MAD=1..6. | **Trung bình** cho tuyên bố rộng “multi-scale ConvNeXt”; B/C không hơn bài này về reliability. | [20][21] |
| **G** | **Panicker 2026** — *Adaptive dual backbone feature fusion with compact latent representation learning* | Baseline trực tiếp: **2 backbone** ResNet-50 + ConvNeXt-Base, **Dual Attention Fusion gán importance theo từng mẫu**, hierarchical autoencoder. ADAF F1 **0,9945**, hơn concat **0,9905** (+0,40 pp), add/avg **0,9850** (+0,95 pp), global learnable gate **0,9863** (+0,82 pp) [8][9]. | Bài dùng pretrained, autoencoder nén latent, pap smear cytology, 5-fold; không có uncertainty/calibration, không có group-dihedral audit, không external otoscopy. Model G giữ đúng 2 nhánh nhưng đổi `ConvNeXt-Tiny + ResNet-18`, **from scratch**, bỏ autoencoder, thay importance bằng **uncertainty gate + JS disagreement**, thêm group split, Figshare, ECE/bootstrap CI. | **Trung bình**: sample-specific importance đã có; không gọi gate là đóng góp mới. | [8][9] |
| **G** | **UAGF 2026** — *Enhancing skin lesion classification via uncertainty-guided adaptive gated fusion of multiple backbones* | Full PDF xác nhận nguồn cơ chế: SE refine → z-score chuẩn hoá embedding → branch head → temperature riêng từng nhánh → `[entropy, max_prob, margin]` cho **mỗi** nhánh → MLP gate với input `[z̃_k, U]` → temperature gate riêng → `softmax(weights)` → nhân trọng số rồi **concat** feature → XGBoost do Optuna. 3 backbone ConvNeXt-Base + Swin-Tiny + EfficientNet-B3 [10][11][12]. | Bài dùng 3 backbone ImageNet-1K pretrained, 384×384, label smoothing, class-weighted CE, module SE, feature standardization, gating MLP 1024→512→128, gating temperature chọn từ {0.5,1,1.5,2}, XGBoost/Optuna + SHAP, ISIC2018/2019, 5 seed; báo 95,39%/94,49% accuracy và 94,50%/91,77% F1. Không có JS disagreement, không có ECE/classifier temperature trong pipeline, không có otoscopy/group-dihedral/Figshare MAD. Model G rút xuống **2 nhánh ConvNeXt-Tiny + ResNet-18 from scratch**, bỏ SE/z-score/XGBoost/Optuna/SHAP, dùng LayerNorm+GAP projector, temperature branch được fit trên val, JS do project thêm, fuse theo **tổng trọng số của vectors 256D** rồi classifier nn.Linear; có group split, external Figshare MAD, ECE/CI. | **Cao** nếu viết gate/uncertainty là ý tưởng mới. Phải ghi “uncertainty gate adapted from UAGF 2026”; JS là phần mở rộng của project, không phải UAGF. | [10][11][12] |
| **G** | **DBCANet 2026** — *dual-branch cross-attention network* cho màng nhĩ | Đối thủ cùng domain: EfficientNet-B4 + Swin-T, bidirectional MHCA + CWFL, patient-level split, 3 seed; macro-F1 **92,99 ± 0,27%**, +1,41 pp F1 vs HiFuse, +1,90 pp vs MedViT, +2,22 pp vs TransFuse; ECE sau temperature **1,86%** [13][15]. Code ablation: CA+CWFL hơn concat **+1,85 pp**, hơn bidirectional CA không CWFL **+0,58 pp** (artifact local `results/tables/Table6.csv`). | Bài dùng pretrained, 2 backbone, cross-attention **hai chiều**, focal weighting, không có group-aware dihedral leak audit và không nêu external otoscopy. Model G đổi backbone, **một chiều + uncertainty gate**, từ scratch, group split sau audit dihedral, external Figshare, báo ECE/CI. Không train lại DBCANet. | **Trung bình**: cùng otoscopy + dual branch; phải nhấn mạnh khác backbone/fusion/protocol. | [13][14][15] |

## 2. Bài để reserve — không đưa vào bảng chính

| Bài | Lý do không chọn làm trụ cột | Nguồn |
|---|---|---|
| CrossFormer (ICLR 2022) | Cross-scale attention nằm ngay trong backbone qua CEL + LSDA + dynamic position bias; khác cơ chế “1 query từ GAP hỏi 196 token”. Chỉ là prior art nền cho ý cross-scale. | [5] |
| Pyramid Fusion Transformer (2023) | Learnable query cross-attend từng pyramid level rồi cross-scale inter-query attention, có attention-weight loss; là segmentation decoder, không phải 1 query ảnh-level cho classification. | [6] |
| INTR (2023) | Learnable **class-specific** queries + Transformer encoder-decoder để tự giải thích; Model D dùng **1 query sinh từ ảnh**, không có C-class queries/encoder-decoder. Gần về mặt trực quan hóa attention, không gần về operator. | [7] |
| AMSF-ConvNeXt 2026 | ConvNeXt + Adaptive Multi-Scale Fusion + ECA trên MedMNIST; abstract nói vượt MedViTV2/ResNet nhưng **không tìm thấy số chênh cụ thể** trong nguồn truy cập được → chỉ giữ ở dạng abstract-reported. | [18][22][23] |
| MSFF 2025 (hyperspectral) | Multi-scale fusion + adaptive multi-scale feature extraction, nhưng khác modality (hyperspectral) và không phải post-GAP stage concat đơn giản. | [24] |
| NeXtSwin-X 2026 | Ablation có “simple concatenation-based fusion” của vector CNN/Swin đã chiếu — gần B về phép nối nhưng là **hai backbone**, không phải 3 stage trong cùng một backbone. | [26] |

## 3. Known / Critical Gap / Proposed

**Cho Model B/C**

- **Known**: concat đặc trưng đa tỉ lệ là prior art phổ thông; trọng số stage learnable/adaptive đã có AMFF-Net 2026 và Electronics 2021; multi-scale ConvNeXt stage-wise đã có ConvNeXt-SAMC 2026.
- **Critical Gap**: sau tìm kiếm này, không có bằng chứng cho thấy B/C là cơ chế mới — và thực tế B (0,869) / C (0,868) **đều thua A (0,906)**. Điểm duy nhất có thể nói là protocol: ConvNeXt-Tiny từ scratch, group-dihedral split, external Figshare MAD=1..6, cùng aug/seed với A–G. C còn có hạn chế riêng: trọng số là scalar toàn cục, **không input-dependent**.
- **Proposed**: giữ B/C là **baseline ablation kiểm soát** để chứng minh “GAP sớm + concat/weighted sum tĩnh chưa đủ”, dẫn đến D/G. Không trình bày B/C là cải tiến hay đóng góp. Đây là cách nói trung thực nhất, không cần “ma đạo”.

**Cho Model D**

- **Known**: deep-query → shallow spatial K/V + residual fusion đã xuất hiện ở CTRL-F; cross-scale interaction đã được FPT formal hóa; hybrid ConvNeXt+Swin + MHCA 4 head tại 14×14 đã có trong H-ConvNeXt–Swin.
- **Critical Gap**: các bài đó hoặc dùng 2 backbone/Transformer encoder/pyramid đầy đủ, hoặc là dense prediction/MRI; chưa có bằng chứng trong phạm vi tìm kiếm cho cấu hình **một ConvNeXt-Tiny from-scratch, 1 query GAP stage4 → 196 token stage3, 4 head, gate scalar init 0, otoscopy 5 lớp, group-dihedral split + Figshare MAD**.
- **Proposed**: trình bày D là **SGA-Fusion — rút gọn có kiểm soát** của deep-to-shallow cross-attention; đóng góp nằm ở phạm vi áp dụng, protocol sạch, external validation và artifact attention map, **không phải phát minh operator attention**.

**Cho Model G**

- **Known**: dual backbone + sample-specific fusion có Panicker; uncertainty gate có UAGF; dual-branch otoscopy có DBCANet.
- **Critical Gap**: chưa có trong phạm vi tìm kiếm một biến thể **đúng 2 nhánh ConvNeXt-Tiny+ResNet-18 from scratch** với **uncertainty + JS disagreement**, bỏ autoencoder/meta-classifier, group-dihedral split và external Figshare.
- **Proposed**: G là **thích nghi có trích dẫn**, không phải kiến trúc mới. Đã có Figshare MAD=1..6; vẫn cần train đủ/ablation/bootstrap trước khi nói cải tiến mạnh.

## 4. Trạng thái project — có / thiếu / việc cần làm

| Hạng mục | Có | Thiếu | Việc cần làm | Priority |
|---|---|---|---|---|
| B/C | Artifacts đầy đủ, test macro-F1 B 0,869 / C 0,868, Figshare MAD=1..6 | B/C đều thua A 0,906; weighting của C là global scalar, không adaptive; thiếu bootstrap CI | Giữ làm ablation control, trích dẫn AMFF/Electronics/SAMC trong related work; không đưa vào slide dưới tên B/C | Trung bình |
| D | A/B/C/D/E/F artifacts, config/checkpoint/metrics, test macro-F1 0,943, Figshare MAD=1..6, attention map 14×14, demo Streamlit | Multi-seed + bootstrap CI cho D; GT bbox/mask để đánh giá localization; so sánh trực tiếp D với CTRL-F/H-ConvNeXt–Swin cùng protocol (không bắt buộc train lại bài ngoài) | Giữ nguyên D; thêm bootstrap CI; ghi rõ attention map không phải bằng chứng định vị; dùng ma trận này trong related work | Cao |
| G | Checkpoint epoch 9, test nội bộ MAD=1 macro-F1 0,966883, ROC-AUC macro 0,990883, calibration.json, Figshare MAD=1..6 trong `logs/test` | Train đủ 30 epoch; ablation gate/no-JS; bootstrap CI; ECE classifier gần như không giảm | Resume/retune G nếu cần; chạy ablation gate/no-JS; báo ECE thật dù không cải thiện | Cao |
| Prior art | 3 bài cho D + 3 bài cho G + 3 bài cho B/C, PDF local đa số đã có | Không có Scopus/WoS; chưa kiểm tra code chính thức H-ConvNeXt–Swin/FPT | Khi cần, đọc full text các bài còn lại; search thêm exact operator trên Google Scholar; ghi coverage gap | Trung bình |
| Trình bày | `Paper_Comparision.md` đã có plan G; file này có matrix D+G; `Slide_Adjustment.md` lập plan rename slide A/D/E/G -> A/B/C/D | Slide generator vẫn chưa cập nhật; dễ bị hiểu nhầm là “phát minh” hoặc lộ tên model cũ | Dùng cụm “thích nghi/rút gọn có kiểm soát”; cấm first/novel architecture; chỉ giữ 4 model trong thân slide | Cao |

## 5. Cách viết an toàn cho slide/báo cáo

- B/C nội bộ: “Concat và weighted sum sau GAP là baseline ablation, không phải đóng góp; cơ chế này có prior art (AMFF-Net, Electronics, ConvNeXt-SAMC). Theo quy ước slide hiện tại, tên B/C/F cũ không xuất hiện trong thân slide.”
- D / slide B: “SGA-Fusion áp dụng có kiểm soát cơ chế deep-query/shallow-key cross-attention đã thấy ở CTRL-F 2024 và tương tự cross-scale interaction trong FPT 2020; khác ở chỗ dùng **một ConvNeXt-Tiny, một chiều stage4→stage3, gate scalar, từ scratch**, đánh giá trên otoscopy có group split và Figshare. H-ConvNeXt–Swin 2026 là đối thủ gần nhất về ConvNeXt+Swin/MHCA 14×14 nhưng dùng hai backbone pretrained trên MRI; không so số trực tiếp.”
- G / slide D: “Model slide D cải tiến có kiểm soát từ Panicker 2026, mượn uncertainty gate từ UAGF 2026. Full paper UAGF xác nhận: entropy/max-prob/margin được lấy sau temperature riêng từng nhánh, đưa vào MLP gate cùng embedding để tạo trọng số per-sample. UAGF dùng 3 backbone pretrained, SE, z-score, gating temperature, fused concat và XGBoost/Optuna trên ISIC; Model G dùng 2 backbone từ scratch, không SE/z-score/XGBoost/Optuna, có JS disagreement và đánh giá otoscopy/group-split/Figshare. JS là mở rộng của project, không phải UAGF.”
- Không dùng: “first”, “kiến trúc mới”, “vượt bài báo” khi khác dataset/protocol. Không gộp số công bố của bài ngoài vào bảng kết quả project.
- Trong thân slide, không nhắc đến model cũ B/C/F. A/D/E/G chỉ dùng tên slide A/B/C/D.

## Sources

[1] https://arxiv.org/abs/2407.06673
[2] https://github.com/hosamsherif/CTRL-F
[3] https://www.nature.com/articles/s41598-026-63915-z
[4] https://arxiv.org/html/2007.09451
[5] https://arxiv.org/html/2108.00154
[6] https://arxiv.org/html/2201.04019
[7] https://arxiv.org/html/2311.04157v3
[8] https://link.springer.com/article/10.1007/s44163-026-01989-4
[9] https://link.springer.com/content/pdf/10.1007/s44163-026-01989-4.pdf
[10] https://doi.org/10.1016/j.eswa.2026.133657
[11] https://cvis.hcmute.edu.vn/News/Details/8
[12] https://github.com/Biomedical-lab/UAGF
[13] https://doi.org/10.1038/s41598-026-70158-5
[14] https://github.com/a18907052542-lang/DBCANet
[15] https://www.nature.com/articles/s41598-026-70158-5.pdf
[16] https://doi.org/10.3390/bioengineering13090983
[17] https://www.mdpi.com/2306-5354/13/9/983
[18] https://doi.org/10.1145/3820664.3820701
[19] https://www.mdpi.com/2079-9292/10/12/1369
[20] https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1898978/full
[21] https://pmc.ncbi.nlm.nih.gov/articles/PMC13572616
[22] https://api.crossref.org/works/10.1145/3820664.3820701
[23] https://api.semanticscholar.org/graph/v1/paper/DOI:10.1145/3820664.3820701?fields=title,abstract,year,venue,externalIds
[24] https://www.mdpi.com/2079-9292/14/4/797
[25] https://pmc.ncbi.nlm.nih.gov/articles/PMC13603392
[26] https://www.nature.com/articles/s41598-026-50158-1
