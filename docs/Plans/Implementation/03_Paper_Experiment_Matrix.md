# Ma trận Đối chiếu Bài báo và Thiết kế Thực nghiệm (Paper-to-Experiment Matrix)

> Nguyên tắc: mỗi bài báo phải **sinh ra một kiểm định cụ thể** trong thực nghiệm. Bài không dùng để kiểm định gì thì không đưa vào ma trận này.

## A. RQ1 — Fusion đa tầng có cải thiện Macro-F1?

| Bài báo | Phát hiện / thiết kế kế thừa được | Thiết kế thực nghiệm trong project | Bằng chứng & Metric |
|---|---|---|---|
| **Paranthaman et al. (2026)** Front. Artif. Intell. **Q1** — *bài neo cũ, ĐÃ LOẠI vì không tái lập được* | Fusion = GAP mỗi nhánh → concat; 3 seed, mean ± SD; ablation CLAHE/CSAM; **fusion cross-backbone**; kết quả âm: thêm module làm giảm mạnh (macro-F1 0.7376 → 0.5586) | **B1**: concat global-pool các stage + projection → classifier; ablation tập stage; **đo delta có ý nghĩa thống kê chứ không chỉ số** | ΔMacro-F1 (B1−B0), Δ balanced acc, paired bootstrap CI, Wilcoxon trên cặp seed — **vi phạm tiêu chí tái lập: không GitHub, không checkpoint, không seed công bố, hardware 2×T4 Kaggle, dữ liệu APTOS võng mạc ≠ ảnh tai** |
| **Zhu et al. (2024)** JVCIR **Q2** — *bài neo RQ1 MỚI* | Multi-scale ConvNeXt fusion (FPN top-down); **có mã nguồn chính thức**, checkpoint + configs + pretrain + train.py/test.py + requirements.txt công bố | Fusion **ở classification head**, task classification → khác; dùng làm cơ sở thiết kế fusion đa tỉ lệ; **là mốc tái lập được để tham chiếu thiết kế B1/B2** | Thiết kế B1/B2 + mốc tái lập (repo `multimediaFor/ConvNeXtFF`) |
| **Hao et al. (2023)** IEEE Access **Q1** | ConvNeXt × Swin fusion (cross-architecture); có ablation; báo params/FLOPs | Tương tự: fusion cross-backbone ≠ cross-stage → đây là lý do ta lặp lại ở cross-stage | Bối cảnh thiết kế |
| **Ren et al. (2025)** Information Fusion **Q1** | Multi-branch CNN + multi-scale multi-dim MLP (ảnh y) | Tiền lệ fusion nhiều nhánh trong ảnh y → related work (chưa có PDF) | Bối cảnh |
| **Zhu et al. (2023)** IEEE CAC | Feature **giữa các stage có redundancy** ảnh hưởng phân loại; ràng buộc decorrelation | Đo **correlation matrix stage 1–4** trên tập val để giải thích cơ chế (tại sao fusion có/không giúp) | Correlation matrix; đối chiếu với ΔMetric |
| **Huo et al. (2024)** BSPC **Q1** | Hierarchical multi-scale fusion (spatial + channel attention) | Hợp nhất **scale** ≠ **stage** → phân biệt rõ với B1/B2 | Bối cảnh lý thuyết |
| **Liu et al. (2022)** CVPR **CORE A\*** | ConvNeXt 4 stage (3,3,27,3), stage cuối 768-d | Backbone **duy nhất** cho A/B/C; stage indices ghi trong config | Params (~28M), FLOPs cross-check |
| **Wang et al. (2026)** Neurocomputing **Q1** | MeCSAFNet — multi-encoder ConvNeXt + smooth attentional fusion; bảng params/FLOPs ConvNeXt-tiny 28M / ~4.5 GFLOPs | Dùng làm **số liệu tham chiếu kiểm tra phép đo FLOPs** của ta | Cross-check FLOPs |
| **Litjens et al. (2017)** MedIA **Q1** | Nguyên tắc đánh giá đúng quy trình, chống rò rỉ | Bắt buộc báo per-class + CI, không chỉ accuracy tổng | Checklist báo cáo |

## B. RQ2 — Tính nhất quán qua lớp, seed, split?

| Bài báo | Phát hiện / thiết kế kế thừa được | Thiết kế thực nghiệm trong project | Bằng chứng & Metric |
|---|---|---|---|
| **Konrad et al. (2026)** BSPC **Q1** — *bài neo* | *"rankings are sensitive to data splits"*, *"no significant difference between top models"*, *"uncertainty-aware evaluation"*; ablation random-seed stability | 3–5 seed × 3 model; Mean ± SD; **rank-stability matrix**; paired test | Mean ± SD Macro-F1; CI; rank stability |
| **Shkolnikov (2026)** arXiv | Cùng code khác seed → per-class AUC swing **> 20 pp** ở lớp hiếm, macro chỉ ~4.1 pp | Tách riêng **per-class** F1/recall cho 5 lớp; không kết luận chỉ từ macro | per-class F1 ± SD; biên độ dao động theo seed |
| **Park et al. (2023)** CEO **Q1** | Báo cáo split **không nhất quán** ("20% val" vs thực tế ~9.2%); 1 split; không báo seed variance | Publish split manifest + số ảnh gốc mỗi split; báo seed variance | `splits.csv`, `prepare_report.md` |
| **Afify et al. (2024)** Ann. Biomed. Eng. **Q2** | **Bayesian optimization** siêu tham số → budget tuning phải công bằng | Ngân sách tuning **bằng nhau** cho B0/B1/B2; ghi số config thử | Tuning budget log |
| **Guo et al. (2025)** Medicine **Q2** | Hyperparameter tham khảo: SGD, lr 0.01, batch 32, 400 epoch, split 60/20/20, 819 ảnh, VGGNet-19 acc 94.51%; **data không public** | Đối chiếu config hiện tại; báo rõ khác biệt | Config table so sánh |
| **Viscaino et al. (2020)** PLOS ONE **Q1** | Bộ dữ liệu ảnh tai gốc (180 bệnh nhân, 880 ảnh, 4 lớp; 720 train-val + 160 test) | Tham chiếu ranh giới lớp & provenance | Per-class P/R/F1 cho 5 lớp |
| **Sundaresan et al. (2026)** PLOS ONE **Q1** | Bias & data quality trong phân loại viêm tai giữa | Data quality + duplicate audit trước khi kết luận | Duplicate/leak audit report |

## C. RQ3 — Lợi ích có tương xứng với chi phí tính toán?

| Bài báo | Phát hiện / thiết kế kế thừa được | Thiết kế thực nghiệm trong project | Bằng chứng & Metric |
|---|---|---|---|
| **Mamun et al. (2025)** IEEE NCIM — *bài neo* | params 23.9M → 692K (−96.7%), ΔF1 < 0.022%, nhưng **FLOPs +13.216,76%** → latency/energy tăng; đo energy, memory, inference time | Đo thống nhất A/B/C: params, FLOPs, **latency thật** (nhiều lặp, có std), peak memory | Bảng trade-off ΔMacro-F1 vs Δparams/ΔFLOPs/Δlatency |
| **Xia et al. (2025)** arXiv | IConvNeXt-Tiny: dual global pooling (GAP+GMP) + SEVector + Feature Smoothing Loss; đo **CPU-only 8 thread**; acc 89.10% | Cùng cách đo latency trên **cùng thiết bị** cho cả 3 model; ghi rõ GPU/CPU, thread, batch, dtype | Latency ms (mean ± std) trên 1 thiết bị cố định |
| **Wang et al. (2026)** Neurocomputing **Q1** | Bảng params/FLOPs ConvNeXt-tiny (28M, ~4.5 GFLOPs) + inference speed cho các biến thể lightweight | Cross-check phép đo FLOPs của ta | FLOPs vs giá trị tham chiếu |
| **Zhu et al. (2024)** JVCIR **Q2** | Fusion multi-scale làm tăng chi phí decoder | Báo thêm chi phí của B1/B2 so với B0 | ΔParams/ΔFLOPs table |

## D. Ma trận "paper nào dùng cho RQ nào"

| Bài báo | RQ1 | RQ2 | RQ3 |
|---|:---:|:---:|:---:|
| **Paranthaman 2026** (FrontAI Q1) | ⚠️ loại — không tái lập | — | — |
| **Zhu 2024** (JVCIR Q2) | ✅ **bài neo RQ1** (repo + checkpoint) | — | ✅ |
| **Konrad 2026** (BSPC Q1) | — | ✅ **bài neo** | — |
| **Mamun 2025** (IEEE NCIM) | — | — | ✅ **bài neo** |
| Liu 2022 (CVPR CORE A*) | ✅ backbone | — | — |
| Zhu 2024 (JVCIR Q2) | ✅ | — | ✅ |
| Hao 2023 (IEEE Access Q1) | ✅ | — | — |
| Ren 2025 (Information Fusion Q1) | ✅ related work | — | — |
| Zhu 2023 (IEEE CAC) | ✅ cơ chế | — | — |
| Huo 2024 (BSPC Q1) | ✅ related work | — | — |
| Wang 2026 (Neurocomputing Q1) | ✅ | — | ✅ |
| Shkolnikov 2026 (arXiv) | — | ✅ | — |
| Park 2023 (CEO Q1) | — | ✅ | — |
| Afify 2024 (Ann Biomed Eng Q2) | — | ✅ | — |
| Guo 2025 (Medicine Q2) | — | ✅ | — |
| Viscaino 2020 (PLOS ONE Q1) | — | ✅ | — |
| Sundaresan 2026 (PLOS ONE Q1) | — | ✅ | — |
| Xia 2025 (arXiv) | — | — | ✅ |
| Litjens 2017 (MedIA Q1) | ✅ phương pháp | ✅ phương pháp | ✅ phương pháp |
| Cha 2019 (EBioMedicine Q1) | related work (bài toán tai) | — | — |
| Khan 2020 (Neural Networks Q1) | related work (bài toán tai) | — | — |

## E. Cơ chế dự kiến (hypothesis → kiểm chứng)

| Giả thuyết | Nguồn | Phép thử |
|---|---|---|
| H1: Fusion đa tầng tăng Macro-F1 so với stage cuối | Quy nạp từ Paranthaman 2026 (delta +0.0109, gần bằng SD) | ΔMacro-F1 + paired CI + Wilcoxon trên cặp seed |
| H2: Δ giữa các model nhỏ hơn nhiễu seed → không kết luận xếp hạng | Konrad 2026; Shkolnikov 2026 | Mean ± SD; rank-stability matrix; nếu SD ≥ |Δ| → kết luận không phân biệt được |
| H3: Feature các stage có redundancy → giải thích vì sao fusion không giúp | Zhu 2023 | Correlation matrix stage↔stage trên val |
| H4: Fusion tăng params/FLOPs/latency không tương xứng với Δmetric | Mamun 2025 | Bảng trade-off; nếu Δmetric CI chồng 0 nhưng Δcost > 0 → "không đáng" |

## F. Kiểm định tái lập theo Bài 03 (Đối chuẩn & tái lập)

Tiêu chí trích từ Bài 03 — slide 05/74 ("Mã nguồn gốc: Official Code, Random Seed cố định") và slide 07–08/74 ("Tính trung thực và tái lập: mở mã nguồn GitHub/GitLab trong phụ lục; khai báo learning rate, epochs, phần cứng; random seed để người phản biện chạy lại ra cùng kết quả").

| Bài báo | RQ | Mã nguồn | Checkpoint | Seed | Dữ liệu | Phần cứng | Kết luận |
|---|:--:|---|---|---|---|---|
| Paranthaman 2026 (FrontAI) | RQ1 cũ | ❌ không | ❌ không | ⚠️ 3 seed báo cáo, không nêu seed số | ⚠️ APTOS võng mạc, không phải ảnh tai | ⚠️ 2×T4 Kaggle | **KHÔNG ĐẠT — loại** |
| **Zhu 2024 (JVCIR)** | **RQ1 mới** | ✅ `multimediaFor/ConvNeXtFF` | ✅ `checkpoints/` | ✅ MMSeg pipelined | ✅ VOCdevkit công khai | ✅ requirements.txt | **ĐẠT** |
| Konrad 2026 (BSPC) | RQ2 | ❌ không | ❌ không | ✅ 19 lần nhắc seed, LOOCV | ⚠️ "on request" | ✅ Bayesian 100 trials, 200 epochs | **ĐẠT MỘT PHẦN** |
| Mamun 2025 (IEEE NCIM) | RQ3 | ❌ không | ❌ không | ❌ 0 lần nhắc seed | ⚠️ skin cancer, không phải tai | ⚠️ FLOPs/latency báo, không chi tiết máy | **ĐẠT MỘT PHẦN** |
| Wang 2026 (Neurocomputing) | RQ1/RQ3 | ✅ `Leo-Thomas/mecsafnet` | ⚠️ không | ❌ | ✅ Potsdam/ISPRS | ✅ | **ĐẠT MỘT PHẦN** |
| Huo 2024 (HiFuse) | RQ1 nền | ✅ `huoxiangzuo/HiFuse` | ⚠️ không | ❌ | ✅ công khai | ✅ | **ĐẠT MỘT PHẦN** |
| Liu 2022 (CVPR) | backbone | ✅ `facebookresearch/ConvNeXt` | ✅ | ✅ | ✅ ImageNet | ✅ | **ĐẠT** |
| Xia 2025 (arXiv) | RQ3 | ❌ không | ❌ không | ❌ | ⚠️ | ✅ CPU 8 thread khai báo | **KHÔNG ĐẠT** |
| Shkolnikov 2026 (arXiv) | RQ2 | ❌ không | ❌ không | ✅ 44 lần nhắc seed | ⚠️ | ⚠️ | **ĐẠT MỘT PHẦN** |
| Ren 2025, Akter 2025, Hasan 2025 | RQ1 nền | ❌ chưa có PDF | — | — | — | — | **CHƯA KIỂM ĐƯỢC** |

**Quy tắc áp dụng cho báo cáo:** chỉ gọi là "bài neo" khi đạt ≥ 3/5 tiêu chí (mã nguồn, checkpoint, seed, dữ liệu công khai, phần cứng). Paranthaman đạt 0/5 → loại. Zhu 2024 đạt 5/5 → thay thế.
