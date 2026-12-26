# Paper Comparison — bản thảo để lấy ý kiến

Trạng thái: bản thảo. Em chỉ cập nhật file plan này. Chưa sửa slide, chưa sửa code model.

## 1. Mô hình sẽ cải tiến

**Model G (đề xuất)** — `ConvNeXt-Tiny + ResNet-18 texture branch`, fusion theo confidence/uncertainty.

- ConvNeXt-Tiny: nhánh semantic, stage sâu.
- ResNet-18: nhánh texture, độ phân giải cao hơn, train from scratch.
- Fusion: giữ ý tưởng sample-specific importance của Panicker 2026, nâng cấp bằng **uncertainty-aware gate** tham khảo UAGF 2026: temperature scaling từng nhánh → entropy / max probability / margin → trọng số per-sample.
- Gate trả 2 trọng số softmax cho 2 nhánh; feature được chiếu về cùng chiều rồi fusion theo `w_convnext·f_convnext + w_resnet·f_resnet`.
- Tách hai loại temperature: temperature cho uncertainty features và temperature scaling classifier để đo ECE; không gộp chung một hệ số.
- Trong slide, confidence là tín hiệu đầu vào; tên cơ chế thống nhất là **uncertainty-aware gate** / **uncertainty gate**.
- Mục tiêu: cải tiến baseline đã có, **không tự nhận kiến trúc mới / first**.
- Protocol: train from scratch, group-aware split sau audit rò rỉ dihedral, 5 lớp Kaggle + external validation Figshare 4 lớp, cùng aug/seed/scheduler với A–F, macro-F1 + ECE + bootstrap CI.

## 2. Ba bài chọn để đối chiếu

Chọn 3, không train lại cả 3. Chỉ train A–F + Model G trong project. Ba bài kia chỉ dùng để đối chiếu ý tưởng/protocol; **không đưa số liệu công bố vào bảng kết quả project**.

### 2.1. Baseline kiến trúc — bắt buộc

**Panicker et al. 2026**, *Adaptive dual backbone feature fusion with compact latent representation learning for pap smear image classification*, Discover Artificial Intelligence. [15] / full PDF [35].
> Full PDF đã tải local: `docs/References/Papers/Panicker2026_ADAF_DualBackbone_PapSmear_DiscoverAI.pdf` (32 trang, publisher OA).

- Luồng xử lý: **ResNet-50 + ConvNeXt-Base** → **Dual Attention Fusion** gán importance theo từng mẫu → **Hierarchical Autoencoder** nén latent.
- Phương pháp: Dual Attention Fusion gán importance theo từng mẫu cho hai luồng đặc trưng; Hierarchical Autoencoder học latent compact; 5-fold cross-validation; McNemar; Grad-CAM; cross-dataset.
- Mô hình: **ResNet-50 + ConvNeXt-Base**.
- Kết quả: 5-fold SIPaKMeD macro-F1 **99.66%**, Herlev **98.15%**; binary F1 **99.65% / 99.41%**. Held-out: SIPaKMeD 5-class macro-F1 **99.51%**, ROC-AUC **0.998**; Herlev 7-class macro-F1 **96.95%**, ROC-AUC **0.996**.
- Độ cải thiện trong paper [35, Table 8]: ADAF F1 **0.9945** so với concatenation **0.9905** → **+0.40 điểm phần trăm**; so với addition/averaging **0.9850** → **+0.95 pp**; so với Concatenation+MLP **0.9890** → **+0.55 pp**; so với global learnable gated fusion **0.9863** → **+0.82 pp**. McNemar: ADAF vs ConvNeXt-B χ²=14.06, p<0.001; vs addition/averaging χ²=6.13, p=0.013.
- Cải tiến của Model G so với bài này: giữ đúng 2 nhánh nhưng lightweight `ConvNeXt-Tiny + ResNet-18`, train from scratch, bỏ autoencoder, giữ sample-specific importance rồi **bổ sung uncertainty gate + temperature calibration**, đổi sang otoscopy có group-aware split chống dihedral leak + external Figshare, báo ECE + bootstrap CI.
- Vì sao chọn: đây là bài có **đúng 2 backbone + adaptive fusion**, sát nhất với ý “chọn bài đã kết hợp rồi cải tiến tiếp” của thầy.
- Repo/code: **không tìm thấy repo công khai**. Không train lại; chỉ trích số liệu. PDF local nêu trên; Table 8 đã đối chiếu trực tiếp từ full text.

### 2.2. Cơ chế fusion mượn để cải tiến

**UAGF 2026**, *Enhancing Skin Lesion Classification via Uncertainty-Guided Adaptive Gated Fusion of Multiple Backbones*, Expert Systems with Applications. [30].
> Full PDF **đã có local**: `docs/References/Papers/Nguyen2026_Uncertainty-guided_Adaptive_Gated_Fusion_Of_Multiple_Backbones.pdf` (publisher PDF, 12 trang, DOI `10.1016/j.eswa.2026.133657`). Mô hình dưới đây đã đối chiếu với full paper; code công khai vẫn dùng để chỉ khác biệt triển khai.

- Phương pháp: SE block refine từng embedding → per-branch temperature scaling → uncertainty features `[entropy, max_prob, margin]` → MLP sinh trọng số per-sample → weighted fusion → Optuna-XGBoost meta-classifier.
- Mô hình: **ConvNeXt-Base + Swin-Tiny + EfficientNet-B3** (3 backbone).
- Kết quả (trung bình 5 seed): ISIC2018 accuracy **95.39%**, F1 **94.50%**, precision **94.54%**, recall **94.64%**; ISIC2019 accuracy **94.49%**, F1 **91.77%**, precision **92.13%**, recall **91.35%**. Nguồn: full paper Sec. 5.2. Narrative ablation: bỏ SE/temperature giảm **0.96–1.39 pp accuracy** và **0.47–1.15 pp F1**; dùng 1 backbone giảm **3.99–5.66 pp accuracy** trên ISIC2018. Table 4 dạng ảnh nên không trích từng dòng A1–A7; số trên lấy từ narrative.
- Cải tiến của Model G so với bài này: rút **3 backbone → 2**, bỏ SE/XGBoost meta-classifier, dùng uncertainty gate tương tự nhưng gắn vào otoscopy from-scratch, có group split sạch + external validation + ECE/bootstrap CI. Không nhân bản cấu hình 3 nhánh.
- Code: `Biomedical-lab/UAGF`, MIT [34], bản local tại `docs/References/Papers/Code/UAGF/`. Trong code, gate MLP nhận `c_dim + s_dim + e_dim + 9` và trả 3 trọng số softmax; `models/temperature.py` tối ưu nhiệt độ từng nhánh.
- Cách dùng ở đây: **chỉ mượn cơ chế gate**, rút xuống đúng 2 nhánh của Model G. **Không copy bản 3 backbone**, không train lại UAGF.

### 2.3. Đối thủ gần nhất cùng domain

**DBCANet 2026**, *Optimization research on a multi-classification diagnostic model for tympanic membrane images based on a dual-branch cross-attention network*, Scientific Reports. [19].
> Full PDF đã tải local: `docs/References/Papers/Yang2026_DBCANet_Tympanic_SciRep.pdf` (24 trang, Nature OA).

- Phương pháp: augmentation p-explicit + 5 phép degradation ảnh; two-stage backbone fine-tuning; cosine annealing; bidirectional multi-head cross-attention trao đổi chuỗi feature `N×C`; Class-Aware Weighted Focal Loss (CWFL) xử lý mất cân bằng.
- Mô hình: **EfficientNet-B4** (texture local) + **Swin-T** (global) → bidirectional cross-attention → averaging feature → classifier.
- Kết quả: 5.216 ảnh / 2.776 bệnh nhân, patient-level split, 3 seed (42 / 123 / 2024); accuracy **94.05 ± 0.28%**, macro-F1 **92.99 ± 0.27%**, AUC **97.86 ± 0.15%**.
- Độ cải thiện trong paper [19, Table 4]: so với HiFuse, Acc **+1.20 pp**, macro-F1 **+1.41 pp** (p=0.002); so với MedViT, macro-F1 **+1.90 pp** (p<0.001); so với TransFuse, Acc **+1.91 pp**, F1 **+2.22 pp** (p<0.001). So với EfficientNet-B4 đơn lẻ: F1 92.99% so với 89.75% → **+3.24 pp**; so với Swin-T: **+2.60 pp**; so với ConvNeXt-T: **+3.02 pp**. Tất cả 10 baseline có p<0.01. Calibration: ECE **1.86%** sau temperature scaling; ngưỡng giới thiệu τ=0.85 cho coverage **78.6%** với accuracy **98.1%**.
- Ablation từ code local [36, `results/tables/Table6.csv`]: bidirectional CA + CWFL macro-F1 **92.99%** so với concat **91.14%** → **+1.85 pp**; so với bidirectional CA không CWFL **92.41%** → **+0.58 pp**; so với unidirectional CA tốt nhất **92.03%** → **+0.96 pp**. Calibration [`Table12.csv`]: ECE trước temperature **3.92%** → sau **1.86%**.
- Cải tiến của Model G so với bài này: khác backbone (`ResNet-18 + ConvNeXt-Tiny`, từ scratch), không dùng cross-attention hai chiều/Swin/CWFL; thay bằng uncertainty gate 2 nhánh, group split sau audit dihedral leak, external Figshare, macro-F1 + ECE + bootstrap CI. Đây là phần phải nói rõ để không bị coi là trùng domain.
- Code: `a18907052542-lang/DBCANet` [36], research-use; ảnh bệnh nhân không public. Bản local tại `docs/References/Papers/Code/DBCANet/` (repo nằm lồng trong thư mục `DBCANet/`).
- Vì sao chọn: cùng bài toán màng nhĩ, cùng kiểu fusion hai nhánh, có split theo bệnh nhân. Đây là cái dễ bị thầy hỏi “đã có bài này rồi thì cải tiến chỗ nào?”.

## 3. Phương pháp — mô hình — kết quả — cải tiến

| Bài                        | Phương pháp                                                                                 | Mô hình sử dụng                  | Ghi chú nguồn (không dùng làm kết quả slide)                                                                                                             | Cải tiến của Model G                                                                                                                                  |
| --------------------------- | ---------------------------------------------------------------------------------------------- | ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Panicker 2026 [15]/[35]     | Dual Attention Fusion sample-specific + Hierarchical Autoencoder + 5-fold + McNemar + Grad-CAM | ResNet-50 + ConvNeXt-Base            | 5-fold macro-F1 99.66% / 98.15%; binary F1 99.65% / 99.41%; ADAF +0.40 pp F1 vs concat, +0.95 pp vs add/avg, +0.55 pp vs concat+MLP, +0.82 pp vs global gate | 2 nhánh gọn hơn, from-scratch, bỏ autoencoder, thêm uncertainty gate + calibration, group split, external Figshare, ECE + CI                        |
| UAGF 2026 [30]/[40]         | SE + temperature scaling + entropy/max-prob/margin + MLP gate + Optuna-XGBoost                 | ConvNeXt-Base + Swin-Tiny + EfficientNet-B3 | 5 seed: ISIC2018 acc 95.39%, F1 94.50%; ISIC2019 acc 94.49%, F1 91.77%; narrative ablation: −0.96–1.39 pp acc, −0.47–1.15 pp F1 khi bỏ SE/temperature; 1 backbone −3.99–5.66 pp acc trên ISIC2018; khác dataset/protocol với project | Rút 3 → 2 backbone, bỏ SE/XGBoost, chuyển sang otoscopy from-scratch + external validation + ECE/CI; chỉ mượn cơ chế gate                       |
| DBCANet 2026 [19]           | p-explicit aug + degradation + two-stage fine-tune + cosine + bidirectional MHCA + CWFL        | EfficientNet-B4 + Swin-T             | acc 94.05 ± 0.28%, macro-F1 92.99 ± 0.27%; +1.41 pp F1 vs HiFuse, +1.90 pp vs MedViT, +2.22 pp vs TransFuse; ECE 1.86%                                     | Đổi backbone và cơ chế fusion: ResNet-18 + ConvNeXt-Tiny, uncertainty gate thay cross-attention, group split chống dihedral leak, external Figshare |
| **Model G (project)** | Same aug/seed/scheduler với A–F; sample-specific + uncertainty gate; bootstrap CI + ECE      | ConvNeXt-Tiny + ResNet-18            | Project hiện có: Test A **0,906**, D **0,943**, F **0,923** macro-F1; Figshare MAD=1 D **0,907**, MAD=2 F **0,857** (`docs/Project/Main/Metrics.md`). Model G chưa train — không tự ghi số.                                                               | So sánh nội bộ A→F→G mới là bằng chứng cải tiến; ba bài kia chỉ đối chiếu ý tưởng/protocol                                            |

## 4. Bảng đối chiếu đề xuất cho slide

| Tiêu chí        | Panicker 2026 [15]                     | UAGF 2026 [30]                       | DBCANet 2026 [19]             | Model G                                       |
| ----------------- | -------------------------------------- | ------------------------------------ | ----------------------------- | --------------------------------------------- |
| Domain            | Pap smear cytology                     | Skin lesion                          | Tympanic membrane             | Otoscopy, 5 lớp + external Figshare          |
| Backbone          | ResNet-50 + ConvNeXt-Base              | ConvNeXt-Base + Swin-Tiny + EfficientNet-B3 | EfficientNet-B4 + Swin-T      | ResNet-18 + ConvNeXt-Tiny                     |
| Số nhánh chính | 2                                      | 3                                    | 2                             | 2                                             |
| Fusion            | Dual Attention Fusion, sample-specific | Uncertainty-guided gate              | Bidirectional cross-attention | Sample-specific + uncertainty gate 2 nhánh   |
| Nén feature      | Hierarchical Autoencoder               | SE + MLP gate                        | Không                        | Không autoencoder; temperature + ECE         |
| Pretrained        | Có                                    | Có                                  | Có                           | **Không, from scratch**                |
| Split             | 5-fold                                 | ISIC2018/2019                        | Patient-level                 | **Group-aware sau audit dihedral leak** |
| Ngoài dataset    | Cross-dataset                          | ISIC2019                             | Không nêu                   | **Figshare external 4 lớp**            |
| Đánh giá       | macro-F1, McNemar, Grad-CAM            | Accuracy, F1                         | Accuracy, macro-F1, 3 seed    | macro-F1 + ECE + bootstrap CI                 |
| Code              | Không có                             | Có, MIT [34]                        | Có, research-use [36]        | Project hiện có                             |

## 5. Protocol so sánh trong project

- Giữ aug/seed/scheduler giống hệt A→F; thêm G làm biến thể thứ bảy.
- Không train lại Panicker/UAGF/DBCANet. Bảng đối chiếu trong slide **không nêu số liệu công bố**; số trong plan chỉ là ghi chú nguồn.
- So sánh nội bộ A→F→G mới là bằng chứng cải tiến.
- Báo macro-F1, ECE, bootstrap CI; Grad-CAM/CAM để giải thích.
- Không dùng từ “first”, “kiến trúc mới”, “hiệu suất tốt nhất”; dùng “áp dụng có kiểm soát”, “biến thể gọn”, “cải tiến từ baseline [15]”.

### Artifact tối thiểu để G được coi là khác biệt

- Code gate có feature `entropy`, `max_prob`, `margin`; không phải softmax weight đổi tên.
- Có temperature fit trên validation và báo ECE trước/sau.
- Có phân bố trọng số gate theo mẫu hoặc ví dụ confidence cao/thấp.
- Có ablation nội bộ: G vs concat, G vs average, G vs learnable gate cùng split/seed/aug.
- Có bảng A→F→G trên MAD=1; nếu kịp thêm G trên MAD=2..6 và Figshare.

## 6. Rủi ro cần nói thẳng

- Panicker [15] đã có **sample-specific importance**; nếu mình chỉ đổi tên thành gate thì trùng. Phải nhấn mạnh: lightweight từ pretrained → from-scratch, bỏ autoencoder, uncertainty calibration, group split sạch, external validation.
- UAGF [30] đã có uncertainty gating; mình không phát minh cơ chế này, chỉ rút xuống 2 nhánh và đổi domain.
- DBCANet [19] đã có dual-branch trên otoscopy; mình khác EfficientNet-B4+Swin-T, cross-attn hai chiều, bằng ResNet-18+ConvNeXt-Tiny một chiều + uncertainty-aware gate.
- Khác dataset/protocol → bảng đối chiếu chỉ để định vị, không kết luận “vượt”.

## 7. Nếu phải rút còn 2 bài

Giữ **Panicker 2026 [15]** + **DBCANet 2026 [19]**. UAGF lùi thành một footnote: “cơ chế gate tham khảo UAGF 2026 [30]”. Đây là phương án tiết kiệm thời gian nhất.

## 8. Câu hỏi muốn hỏi các AI khác

1. Với ba bài trên, bài nào nên là baseline chính trong slide: Panicker 2026 hay DBCANet 2026?

**Trả lời:** Không nên gọi bài ngoài là “baseline chính” của project. Baseline chính trong slide vẫn là A–F do tự dựng cùng dataset/protocol. Nếu bắt chọn giữa hai bài để đối chiếu: dùng **Panicker 2026 làm baseline phương pháp/fusion**, vì bài này có dual backbone + adaptive/sample-specific fusion nên trực tiếp giải thích vì sao Model G đổi fusion. Dùng **DBCANet 2026 làm baseline domain/đối thủ gần nhất**, đặt ở slide riêng hoặc cạnh bảng đối chiếu ngoài để trả lời câu hỏi “đã có bài cùng màng nhĩ rồi thì cải tiến gì”. DBCANet có patient-level split, pretrained, dataset khác nên không nên làm baseline so số trực tiếp với A–F/G. Tóm lại: Panicker = baseline cơ chế; DBCANet = baseline bài toán; A–F = baseline nội bộ.

**Bổ sung:** Liu2022 ConvNeXt gốc đã được đối chiếu ở slide 3.4; giữ nguyên vai trò nền tảng backbone, không thêm vào nhóm baseline cải tiến fusion. Slide nên chia rõ: (1) Liu2022 = nền kiến trúc ConvNeXt; (2) Panicker/UAGF/DBCANet = nguồn ý tưởng fusion/uncertainty/domain; (3) A–F/G = kết quả kiểm chứng nội bộ; **không đưa số liệu công bố của ba bài vào slide kết quả** vì khác domain, dataset, split, protocol. Dùng ba bài để giải thích “G thích nghi ý tưởng nào, khác chỗ nào”, không dùng để kết luận G vượt bài.
2. Model G có đủ khác Panicker 2026 không, hay vẫn bị coi là trùng sample-specific fusion?

**Trả lời:** Model G **vẫn trùng ý tưởng sample-specific importance** nếu chỉ đổi tên gate. Đủ khác chỉ khi thể hiện rõ 4 điểm: (1) lightweight `ConvNeXt-Tiny + ResNet-18` thay `ConvNeXt-Base + ResNet-50`, train **from scratch**; (2) bỏ autoencoder/latent compression của Panicker; (3) bổ sung uncertainty features + temperature calibration/ECE thay vì chỉ attention weights; (4) protocol group-aware sau audit dihedral + external Figshare + bootstrap CI. Trong slide phải viết “cải tiến có kiểm soát từ Panicker”, không viết “kiến trúc mới/first”. Nếu phần uncertainty chỉ là softmax weights đổi tên thì chưa đủ; cần có entropy/max-prob/margin và hệ số nhiệt được hiệu chỉnh trên validation.

**Bổ sung:** Slide nên dùng cụm “làm rõ khác biệt” thay vì “chứng minh không trùng”. Muốn khác biệt có sức thuyết phục, code/report phải có artifact thật: gate nhận `entropy/max_prob/margin`, temperature được fit trên validation, bảng ECE trước/sau, và so sánh A→F→G cùng split. Nếu thiếu các artifact này, G chỉ là biến thể fusion gọn, không nên nói hơn Panicker về mặt phương pháp.
3. Có nên đưa UAGF vào bảng chính không, hay chỉ để footnote do nó dùng 3 backbone?

**Trả lời:** Theo định hướng mới, không đưa số liệu UAGF vào bảng chính. Nếu slide còn chỗ và thầy yêu cầu đối chiếu 3 bài, đưa UAGF vào bảng ý tưởng ở cột **“cơ chế mượn”**, không xếp ngang hàng về hiệu suất. Nếu slide bị chật hoặc chỉ giữ 2 bài, đưa UAGF vào footnote: “cơ chế uncertainty gating tham khảo UAGF 2026”. Câu hỏi và trả lời mục 8 giữ nguyên. Câu hỏi và trả lời mục 9.6 giữ nguyên. Mục 7 chỉ là phương án rút bài, không chứa câu hỏi cần giữ.

**Bổ sung:** Với định hướng mới — chỉ đối chiếu ý tưởng, không nêu số bài — UAGF nên để footnote hoặc dòng phụ. Bảng slide chính chỉ cần 4 cột: “Ý tưởng bài / Cách G thích nghi / Điểm khác / Bằng chứng project”. Nếu bắt buộc có 3 bài, vẫn giữ UAGF nhưng không đưa accuracy/F1 của bài vào slide.
4. Việc dùng uncertainty gate từ UAGF trên đúng 2 nhánh có bị coi là mượn ý tưởng quá sát không?

**Trả lời:** Có bị coi là mượn ý tưởng nếu trình bày là đóng góp mới. Cách an toàn: ghi rõ “adapted from UAGF 2026” và định nghĩa Model G là **phiên bản rút gọn 2 nhánh**, không copy cấu hình 3 backbone/SE/XGBoost. Triển khai nên khác ở chỗ: chỉ lấy entropy/max-prob/margin + temperature scaling để tạo trọng số 2 nhánh, huấn luyện end-to-end với classifier otoscopy, không dùng meta-classifier. Đây là cải tiến về phạm vi áp dụng và kiểm chứng, không phải phát minh gate. Tránh các từ first/novel architecture; dùng “kết hợp có kiểm soát”, “đơn giản hoá cho 2 nhánh”, “đánh giá trên otoscopy”.

**Bổ sung:** Nếu cách tiếp cận là “thích nghi có trích dẫn”, rủi ro bị coi là mượn ý tưởng giảm nhưng không biến mất. Bắt buộc ghi trích dẫn ngay cạnh ô “uncertainty gate”, và slide phải có dòng: “Cơ chế gate không phải đóng góp mới; đóng góp là rút gọn 2 nhánh + đánh giá group-split/external/ECE trên otoscopy”. Không dùng cụm “chứng minh không trùng”; dùng “trình bày rõ nguồn và phạm vi thích nghi”.
5. Nếu chỉ train được thêm 1 model ngoài A–F, nên train Model G hay một biến thể đổi backbone đơn (RegNet/InceptionNeXt)?

**Trả lời:** Nên train **Model G**. Đổi backbone đơn (RegNet/InceptionNeXt) chỉ trả lời câu “backbone khác có tốt hơn không”, không trả lời yêu cầu của thầy là đối chiếu bài báo và có cải tiến mới so với fusion đã công bố. Model G tạo được câu chuyện so sánh: A–F là baseline nội bộ, Panicker/DBCANet là đối chiếu ngoài, G là cải tiến fusion có kiểm chứng. Nếu lo tài nguyên 6GB VRAM, giữ ConvNeXt-Tiny + ResNet-18, freeze/giảm batch hoặc dùng feature-level fusion sau backbone thay vì train hai backbone từ đầu cùng lúc; nhưng vẫn giữ uncertainty gate và ECE. Chỉ chọn backbone đơn nếu mục tiêu là ablation backbone, không phải cải tiến so với bài báo.

**Bổ sung:** Vì mục tiêu mới là trình bày Model G như cải tiến có kiểm soát, G càng phải có kết quả nội bộ. Tối thiểu train/evaluate G trên MAD=1, rồi so trực tiếp với D/F và A trên cùng split. Nếu kịp, chạy thêm G trên MAD=2..6 và Figshare để đưa vào bảng đã có. Không cần train lại Panicker/UAGF/DBCANet.

## 9. Sources

[15] https://link.springer.com/article/10.1007/s44163-026-01989-4
[19] https://doi.org/10.1038/s41598-026-70158-5
[30] https://www.sciencedirect.com/science/article/pii/S0957417426025650
[34] https://github.com/Biomedical-lab/UAGF
[35] https://link.springer.com/content/pdf/10.1007/s44163-026-01989-4.pdf
[36] https://github.com/a18907052542-lang/DBCANet
[40] https://cvis.hcmute.edu.vn/News/Details/8


## 10. Local artifacts đã tải (2026-12-07)

PDF trong `docs/References/Papers/`:

- `Panicker2026_ADAF_DualBackbone_PapSmear_DiscoverAI.pdf` — baseline fusion, full text.
- `Yang2026_DBCANet_Tympanic_SciRep.pdf` — đối thủ otoscopy, full text.
- `CTRL-F_2024_ArXiv.pdf` — cross-attention/reference mechanism.
- `Yu2024_InceptionNeXt_CVPR2024.pdf` — backbone variant reference.
- `AlSebaay2026_ARA-ConvNeXt_FrontiersAI.pdf` — attention-fusion variant reference.

Code trong `docs/References/Papers/Code/`:

- `UAGF/` — MIT; đọc `models/fusion_module.py`, `models/temperature.py`, `models/se_block.py`.
- `DBCANet/` — research-use; bảng kết quả trong `DBCANet/results/tables/` đã đối chiếu ở mục 2.3.

`docs/References/Papers/_manifest.json` ghi provenance, số trang, bytes và SHA-256 cho 5 PDF trên. `docs/References/Papers/_paper_comparison_download_log.json` ghi lý do UAGF và AMFF-Net chưa có PDF. UAGF vẫn chờ phản hồi request full text trên ResearchGate; khi có sẽ đọc và cập nhật mục 2.2 nếu số liệu khác abstract.
