# 00 — Tài liệu tham khảo và trạng thái xác minh

## Nguyên tắc

- Ưu tiên bản xuất bản từ publisher hoặc DOI; arXiv chỉ dùng khi **không có** bản publisher, và phải ghi rõ là preprint.
- DOI và metadata **không tự chứng minh** Scopus-indexing hay quartile. Quartile chỉ ghi khi đã mở trang SCImago source record và đọc được dòng "SJR 2025 / Qn / H-Index".
- Ghi rõ phần nào xác minh từ **full text**, phần nào chỉ dựa **abstract/metadata**.
- Không gộp Recommendation System references vào danh sách DL.

## 1. Bảng trích dẫn chính (đã verify)

Quartile ghi theo **SCImago 2025** (đọc trực tiếp từ scimagojr.com journal detail page, ngày 2026-11-11). Hội nghị không có quartile tạp chí → dùng CORE hoặc ghi "conference proceedings". Preprint không có quartile.

| # | Bài báo | Venue / Publisher | Quartile | SJR | H | File trong `docs/References/Papers/` | RQ | Mức đọc |
|---|---|---|---|---|---|---|---|---|
| 01 | Liu et al. (2022), "A ConvNet for the 2020s" | CVPR 2022 (IEEE/CVF) | **CORE A\*** | — | — | `Liu2022_ConvNet_2020s_CVPR.pdf` (11 tr) | RQ1 | full text |
| 02 | **Paranthaman et al. (2026)**, "Fusion of ConvNeXt-Tiny and Swin-Tiny backbones… diabetic retinopathy" | Frontiers in Artificial Intelligence | **Q1** | 1.007 | 62 | `Li2026_ConvNeXt_SwinTiny_DiabeticRetinopathy_FrontiersAI.pdf` | **RQ1 (bài neo)** | full text |
| 03 | Zhu et al. (2024), "Effective image tampering localization with multi-scale ConvNeXt feature fusion" | J. Visual Comm. Image Repr. (Elsevier) | **Q2** | 0.573 | 107 | `Zhu2024_MultiScale_ConvNeXt_Fusion_Tampering_JVCIR.pdf` (11 tr) | RQ1, RQ3 | full text |
| 04 | Hao et al. (2023), "ConvNeXt-ST-AFF: fusion of ConvNeXt and Swin Transformer" | IEEE Access | **Q1** | 0.884 | 338 | `Hao2023_ConvNeXt_ST_AFF_SkinDisease_IEEEAccess.pdf` (13 tr) | RQ1 | full text |
| 05 | Wang et al. (2026), "Multi-encoder ConvNeXt network with smooth attentional feature fusion" | Neurocomputing (Elsevier) | **Q1** | 1.465 | 233 | `Wang2026_MultiEncoder_ConvNeXt_SmoothAttentionalFusion_Neurocomputing.pdf` (+ bản arXiv) | RQ1, RQ3 | full text |
| 06 | Ren et al. (2025), "Conv-SdMLPMixer: multi-branch CNN + multi-scale multi-dimensional MLP" | Information Fusion (Elsevier) | **Q1** | 4.197 | 201 | ⚠️ **chưa có PDF** (ScienceDirect chặn bot; metadata Crossref + Semantic Scholar) | RQ1 | metadata-only |
| 07 | Zhu et al. (2023), "Multi-stage feature decorrelation constraints for improving CNN classification performance" | 2023 China Automation Congress (IEEE) | conference | — | — | `Zhu2023_MultiStage_Feature_Decorrelation_CNN_ArXiv.pdf` (6 tr, preprint) | RQ1 | full text (preprint) |
| 08 | Huo et al. (2024), "HiFuse: Hierarchical multi-scale feature fusion" | Biomed. Signal Process. Control (Elsevier) | **Q1** | 1.336 | 141 | `Huo2024_HiFuse_Preprint_ArXiv.pdf` (13 tr, preprint) | RQ1 | full text (preprint) |
| 09 | **Konrad et al. (2026)**, "Challenges in deep learning-based small organ segmentation: benchmarking perspective for limited datasets" | Biomed. Signal Process. Control (Elsevier) | **Q1** | 1.336 | 141 | `Konrada2026_SmallOrgan_Benchmarking_LimitedData_BSPC.pdf` (61 tr) | **RQ2 (bài neo)** | full text |
| 10 | Shkolnikov (2026), "Bit-Identical Medical Deep Learning via Structured Orthogonal Initialization" | arXiv preprint (cs.LG) | preprint | — | — | `Shkolnikov2026_BitIdentical_MedicalDL_ArXiv.pdf` (32 tr) | RQ2 | full text |
| 11 | **Mamun et al. (2025)**, "Optimizing DL for Skin Cancer Classification: efficient CNN with minimal accuracy trade-off" | IEEE NCIM 2025 | conference | — | — | `Mamun2025_Efficient_SkinCancer_CNN_Accuracy_Tradeoff_ArXiv.pdf` (6 tr, preprint) | **RQ3 (bài neo)** | full text |
| 12 | Xia et al. (2025), "An Efficient Medical Image Classification Method Based on a Lightweight Improved ConvNeXt-Tiny" | arXiv preprint (cs.CV) | preprint | — | — | `Xia2025_Improved_ConvNeXt_Tiny_Medical_Classification_ArXiv.pdf` (12 tr) | RQ3 | full text |
| 13 | Litjens et al. (2017), "A survey on deep learning in medical image analysis" | Medical Image Analysis (Elsevier) | **Q1** | 3.430 | 201 | `Litjens2017_Survey_Medical_Image_Analysis_ArXiv.pdf` (38 tr, preprint) | SO1 | full text |
| 14 | Cha et al. (2019), "Automated diagnosis of ear disease using ensemble DL with a big otoendoscopy database" | EBioMedicine (Elsevier/Lancet) | **Q1** | 3.742 | 156 | `Cha2019_Ensemble_Otoendoscopy_EBioMedicine.xml` (full text) + PDF cần tải tay | SO1 | full text XML |
| 15 | Khan et al. (2020), "Automatic detection of TM and middle-ear infection via CNN" | Neural Networks (Elsevier) | **Q1** | 1.545 | 197 | metadata-only | SO1 | metadata |
| 16 | Park et al. (2023), "Deep learning techniques for ear diseases based on segmentation of the normal tympanic membrane" | Clin. Exp. Otorhinolaryngol. (Korean OTO-HNS) | **Q1** | 1.039 | 45 | `Park2023_Deep_Learning_Ear_Diseases_CEO.pdf` (9 tr) | RQ2, SO1 | full text |
| 17 | Afify et al. (2024), "Insight into automatic image diagnosis of ear conditions based on optimized DL" | Ann. Biomed. Eng. (Springer) | **Q2** | 0.728 | 170 | `Afify2024_Ear_Conditions_AnnBiomedEng.xml` (full text) + PDF cần tải tay | RQ2, SO1 | full text XML |
| 18 | Guo et al. (2025), "Deep learning for otitis media classification using otoscopic image" | Medicine (Wolters Kluwer) | **Q2** | 0.527 | 193 | `Guo2025_Otitis_Media_Classification_Medicine.xml` (full text) + PDF cần tải tay | RQ2, SO1 | full text XML |
| 19 | Viscaino et al. (2020), "Computer-aided diagnosis of external and middle ear conditions" | PLOS ONE | **Q1** | 0.726 | 500 | `16_PLOS_ONE_2020_Ear_Imagery_Dataset_Original_Paper.pdf` (18 tr) | Dataset provenance | full text |
| 20 | Sundaresan et al. (2026), "Towards reliable use of AI to classify otitis media… bias and data quality" | PLOS ONE | **Q1** | 0.726 | 500 | `15_PLOS_ONE_2026_Reliable_Otitis_Media_Bias_Data_Quality.pdf` (13 tr) | Data quality | full text |
| 21 | Akter et al. (2025), "CBAM-ConvNeXt: channel and spatial attention for brain tumour classification" | IET Image Processing | **Q2** | 0.569 | 74 | ⚠️ **chưa có PDF** (Wiley Cloudflare 403) | RQ1 | metadata-only |
| 22 | Hasan et al. (2025), "SAFF-ConvNeXt: scale-aware feature fusion + SE-attention for kidney disease detection" | IEEE Access | **Q1** | 0.884 | 338 | ⚠️ **chưa có PDF** (IEEE stamp trả rỗng) | RQ1 | metadata-only |
| 23 | Kim et al. (2026), "ConvNeXt with transfer learning for microscopic canine skin disease classification" | J. Applied Informatics and Computing (Springer) | ⚠️ chưa xác minh SCImago | — | — | `JAIC2026_ConvNeXt_TransferLearning_Canine_SkinDisease.pdf` | RQ1 (backup) | full text |

> **Đính chính:** `Medicine (Baltimore)` trước đây ghi **Q3** → verify lại, đúng là **Q2** (SJR 0.527, H 193). `PLOS ONE` là **Q1** (SJR 0.726, H 500), không phải "Q1/Q2".

## 2. Số liệu đã trích từ full text (dùng làm chuẩn so sánh)

### Paranthaman et al. 2026 — Front. Artif. Intell. **Q1** (bài neo RQ1)
- Dataset: APTOS 2019 (3.662 ảnh fundus, 5 lớp DR) + EyePACS domain adaptation; ảnh resize 224×224; Tesla T4 × 2.
- Fusion = **global average pooling mỗi nhánh → concat theo channel** → classifier (đúng loại B1 của ta, nhưng **cross-backbone**).
- **3 seed**, báo mean ± SD. Deterministic seed cho Python/NumPy/PyTorch/dataloader workers.
- Số liệu (Test):

| Mô hình | Domain adapt. | CLAHE+CSAM | Acc | Prec | Recall | **Macro-F1** |
|---|---|---|---|---|---|---|
| Fusion (ConvNeXt×Swin) | Yes | No | **88.34 ± 1.09** | 0.8063 ± 0.0358 | 0.7063 ± 0.0154 | **0.7376 ± 0.0183** |
| Fusion | Yes | Yes | 84.15 ± 0.27 | 0.7513 | 0.5536 | 0.5586 |
| Fusion | No | No | 86.70 ± 1.03 | 0.7626 | 0.6831 | 0.7096 |
| ConvNeXt-Tiny đơn | Yes | No | 87.52 ± 0.82 | 0.8042 | 0.6915 | **0.7267 ± 0.0177** |
| ConvNeXt-Tiny đơn | Yes | Yes | 75.68 ± 3.43 | 0.5601 | 0.4682 | 0.4656 ± 0.0574 |
| Swin-Tiny đơn | Yes | * | 54.37 ± 0.00 | 0.1087 | 0.2000 | **0.1409 ± 0.0000** |

- **Bài học số 1:** fusion cộng **+0.0109 macro-F1** so với ConvNeXt-Tiny đơn — rất nhỏ, gần bằng SD (`±0.018`). → Cảnh báo: ở dữ liệu nhỏ, delta fusion có thể nhỏ hơn nhiễu.
- **Bài học số 2 (kết quả âm):** thêm CLAHE + CSAM **làm giảm** hiệu năng ở cả fusion và ConvNeXt đơn (0.7376 → 0.5586; 0.7267 → 0.4656). → Module bổ sung có thể gây hại; phải ablation, không mặc định thêm.
- **Bài học số 3:** domain adaptation dài hơn **không** cải thiện nhất quán, có lúc giảm stability.
- **Bài học số 4:** đánh giá mất cân bằng bằng macro recall / macro F1 thay vì resampling tổng hợp.

### Konrad et al. 2026 — BSPC **Q1** (bài neo RQ2)
- Benchmark: 9 ảnh histology mạch máu (limited data) + generalization set N=153 dưới distribution shift; classical CNN, modern CNN, ViT, foundation models.
- Ablation: data augmentation, input resolution, **random seed stability**; Bayesian hyperparameter optimization.
- Kết luận chính (nguyên văn từ Highlights): *"Benchmarking deep learning models on small medical datasets is highly unstable"*; *"Model rankings are dataset-specific and do not generalize across datasets"*; *"Statistical analysis reveals no significant difference between top models"*; *"Model rankings are sensitive to chosen cross-validation protocol and data splits"*; *"We advocate for uncertainty-aware evaluation in low-data clinical research scenarios."*
- **Bài học:** bắt buộc báo Mean ± SD + kiểm định thống kê; không được kết luận xếp hạng model từ 1–2 lần chạy.

### Mamun et al. 2025 — IEEE NCIM (bài neo RQ3)
- ResNet50+TL (23.9M params) → custom CNN (692.807 params): **−96.7% params**, ΔF1 **< 0.022%**, nhưng **FLOPs +13.216,76%** ở nhánh transfer learning → tăng latency/energy; đo cả energy, memory footprint, inference time.
- **Bài học:** phải đo latency/energy thật, không suy từ FLOPs; metric tăng nhỏ không đồng nghĩa compute tăng nhỏ.

### Xia et al. 2025 — arXiv (RQ3)
- IConvNeXt-Tiny: **dual global pooling** (GAP + GMP concat) + SEVector attention + Feature Smoothing Loss (λ = 0.05); 2 FC (→256, ReLU).
- Dataset: Alzheimer MRI 4 lớp (Kaggle), 6.400 ảnh; đo **CPU-only 8 thread**; acc max **89.10%** trong 10 epoch.
- **Bài học:** mẫu đo hiệu năng trên phần cứng hạn chế; pooling kép + attention nhẹ là lựa chọn low-cost.

### Wang et al. 2026 — Neurocomputing **Q1**
- MeCSAFNet: multi-encoder ConvNeXt + smooth attentional feature fusion (SAFF), task multispectral semantic segmentation (Potsdam, Five-Billion-Pixels); có biến thể lightweight, báo inference speed.
- **Số liệu tham chiếu để kiểm tra phép đo của ta:** ConvNeXt-tiny — channels `[96, 192, 384, 768]`, depths `[3, 3, 9, 3]`, **28M params, ~4.5 GFLOPs @224²**.

### Shkolnikov 2026 — arXiv (RQ2)
- Cùng code, khác seed → **per-class AUC swing > 20 pp** ở lớp hiếm, trong khi macro AUC chỉ dao động ~4.1 pp; structured orthogonal init giảm variance 2–3×; bit-identical training xác minh bằng MD5.

### Zhu et al. 2023 — IEEE CAC (RQ1)
- Đặt **ràng buộc decorrelation** lên feature các stage đầu → giảm redundancy, cải thiện phân loại. Cơ sở để ta đo correlation matrix giữa feature stage 1–4 của ConvNeXt-Tiny (trên tập val) nhằm giải thích kết quả fusion.

## 3. Nguồn tạp chí (đã verify SCImago 2025)

| Tạp chí | ISSN | Publisher | Quartile | SJR | H-Index |
|---|---|---|---|---|---|
| Medical Image Analysis | 1361-8415 | Elsevier | Q1 | 3.430 | 201 |
| Information Fusion | 1566-2535 | Elsevier | Q1 | 4.197 | 201 |
| Neurocomputing | 0925-2312 | Elsevier | Q1 | 1.465 | 233 |
| Neural Networks | 0893-6080 | Elsevier | Q1 | 1.545 | 197 |
| EBioMedicine | 2352-3964 | Elsevier | Q1 | 3.742 | 156 |
| Biomedical Signal Processing and Control | 1746-8094 | Elsevier | Q1 | 1.336 | 141 |
| IEEE Access | 2169-3536 | IEEE | Q1 | 0.884 | 338 |
| Frontiers in Artificial Intelligence | 2624-8212 | Frontiers | Q1 | 1.007 | 62 |
| PLOS ONE | 1932-6203 | PLOS | Q1 | 0.726 | 500 |
| Clinical and Experimental Otorhinolaryngology | 1976-8710 | Korean OTO-HNS | Q1 | 1.039 | 45 |
| J. Visual Communication and Image Representation | 1047-3203 | Elsevier | Q2 | 0.573 | 107 |
| Annals of Biomedical Engineering | 0090-6964 | Springer | Q2 | 0.728 | 170 |
| Medicine (Baltimore) | 0025-7974 | Wolters Kluwer | Q2 | 0.527 | 193 |
| IET Image Processing | 1751-9659/1751-9667 | Wiley (IET) | Q2 | 0.569 | 74 |

Không tạp chí nào trong danh mục là predatory.

## 4. Dataset paper và provenance

| Nguồn | DOI / publisher | Đã xác minh | Trạng thái |
|---|---|---|---|
| Viscaino et al. (2020) | `10.1371/journal.pone.0229226`, PLOS ONE | 180 bệnh nhân; 720 train-val + 160 test; SVM/k-NN/decision trees | PDF publisher 18 tr, đã tải |
| Figshare Ear imagery database | `10.6084/m9.figshare.11886630.v1` | Public API ghi CC0, 880 ảnh, 4 lớp; `Datos.rar`, MD5 `4631b558a716bbbdbaadf97e5fcd7413` | Metadata verified. **Không đạt 10.000 independent images.** |
| PLOS ONE 2026 (bias & data quality) | `10.1371/journal.pone.0338867` | Chile / Ohio / Türkiye; yêu cầu Microsoft repository cho 3 dataset | PDF 13 tr đã cache; Türkiye source không truy cập được |
| Kaggle Otoscopic Image Dataset (dataset của project) | Kaggle listing | 3.000 file JPEG, 2.922 unique SHA, 5 lớp × 600 | Owner/license đã xác nhận; **chưa chứng minh độc lập theo bệnh nhân/source** |

## 5. Literature gap, stated narrowly

- Feature fusion và ensemble learning **đã có** trong medical imaging và otoscopy (Cha, HiFuse, Zhu 2024, Hao 2023, Ren 2025, Paranthaman 2026, Wang 2026). ConvNeXt không phải là điểm mới.
- Guo et al. (2025) so sánh nhiều CNN trên otoscopic data → thuộc related work.
- **Gap có thể bảo vệ được (hẹp, có điều kiện):** chưa xác nhận nghiên cứu nào đánh giá *đúng protocol* B0/B1/B2 (ConvNeXt-Tiny final-stage vs concat multi-level vs learned weighted multi-level) trên bộ 5 lớp hiện có, với cùng split, train-only augmentation, cùng tuning budget, đa seed, kèm đo compute.
- **Không được viết:** "chưa ai làm fusion ảnh nội soi tai", "mô hình đầu tiên", "SOTA", "Q1" nếu thiếu evidence.

## 6. Search log

| Date | Query / source | Result |
|---|---|---|
| 2026-11-10 | Crossref `otoscopic image classification deep learning` | Guo metadata + reference trail (Cha, Khan, Park, Afify) |
| 2026-11-10 | Crossref DOI `10.1109/CVPR52688.2022.01167`, `10.1016/j.media.2017.07.005`, `10.1016/j.bspc.2023.105534` | ConvNeXt / Litjens / HiFuse metadata verified |
| 2026-11-11 | Figshare API `api.figshare.com/v2/articles/11886630` | CC0 record, file size/hash, 880 ảnh / 4 lớp |
| 2026-11-11 | Publisher full text `e-ceo.org` (Park 2023) | Cohort, split counts, metrics; ghi nhận mâu thuẫn "20% validation" vs thực tế (~9.2%) |
| 2026-11-11 | PMC efetch (PMC12662458 / PMC6642402 / PMC10940396) | Full-text XML cho Guo 2025, Cha 2019, Afify 2024 |
| 2026-11-11 | Unpaywall + Semantic Scholar + Crossref | Xác định bản published cho 4 bài: Zhu 2024 (JVCIR), Hao 2023 (IEEE Access), Konrad 2026 (BSPC), Ren 2025 (InfFusion — không OA PDF) |
| 2026-11-11 | arXiv API: `ConvNeXt AND feature fusion`, `multi-stage feature fusion AND ConvNeXt`, `intermediate feature AND ConvNeXt` | Lọc: Zhu 2024 (2208.13739), Xia 2025 (2508.11532), Zhu 2023 MFD (2308.12880), Konrad 2026 (2509.05892), Shkolnikov 2026 (2603.28040), Mamun 2025 (2505.21597), Wang 2026 (2602.10137) |
| 2026-11-11 | SCImago journal detail pages (14 venue) | Đọc trực tiếp SJR 2025 / Q / H; sửa lỗi "Medicine Q3" → Q2 |
| 2026-11-11 | arXiv API: `data leakage AND medical image AND cross-validation`, `augmentation AND leakage AND deep learning`, `patient-level AND split AND medical imaging` | **Không** có bài khớp trực tiếp → giữ gap ở dạng "hẹp, có điều kiện" |
| 2026-11-11 | Crossref: `ConvNeXt multi-stage feature fusion`, `ConvNeXt stage feature fusion medical attention`, `lightweight ConvNeXt Tiny medical classification FLOPs`, `ConvNeXt pyramid feature fusion`, `ConvNeXt stages feature reuse` | Lọc thêm: SAFF-ConvNeXt (IEEE Access **Q1**), CBAM-ConvNeXt (IET IP **Q2**), Hybrid Learnable Fusion ConvNeXt+Swin (MDPI IoT), AEConvNeXt (MDPI AI), Sensors SAR ConvNeXt FIPN, HEMF (PeerJ CS), MultiEncoder ConvNeXt (Neurocomputing **Q1**) |
| 2026-11-11 | OpenAlex title search (published versions of 5 arXiv preprints) | Xác định published: Konrad 2026 (BSPC), Zhu 2023 (IEEE CAC), Mamun 2025 (IEEE NCIM); Xia 2025 & Shkolnikov 2026 **chỉ có preprint** |
| 2026-11-11 | Unpaywall OA download (vòng 2–3) | Tải OK: Li2026 Frontiers AI, Wang2026 Neurocomputing, JAIC2026. **403**: MDPI (4 bài), Wiley IET, IEEE Access stamp, ScienceDirect, PeerJ → giữ metadata-only, ghi rõ trong bảng |

## 6A. Forward citation audit — 2026-11-12

### Phương pháp và giới hạn

- Nguồn chính: **OpenAlex Works API**, truy vấn `filter=cites:<OpenAlex work ID>` theo DOI của 5 bài neo.
- Ngày truy vấn: **2026-11-12 (GMT+7)**.
- Tiêu chí giữ bài để đọc tiếp: bài phải liên quan trực tiếp đến ConvNeXt feature fusion, multi-stage/multi-level fusion, medical-image classification, seed/split stability, hoặc compute audit.
- Loại khỏi gap set: bài chỉ dùng ConvNeXt như backbone không fusion; task segmentation/localization/forensics khác bản chất; fusion giữa kiến trúc khác nhưng không kiểm tra B0/B1/B2; review hoặc paper không có protocol đủ gần.
- OpenAlex citation graph có thể trễ hoặc thiếu record; kết quả này **không phải exhaustive search trên mọi database**. Không dùng nó để viết "chưa ai làm".

| Bài nguồn | OpenAlex ID | Cited-by count tại ngày audit | Kết quả forward đáng chú ý | Quyết định đối với gap |
|---|---|---:|---|---|
| Liu et al. (2022), *A ConvNet for the 2020s* | `W4312443924` | 9.995 | Các record nổi bật gồm **ConvNeXt V2** (CVPR 2023), large-kernel CNN, YOLOv9, Medical Image Analysis transformer survey. Đây là citation nền tảng/backbone, không phải controlled comparison B0/B1/B2 trên otoscopy. | **Không bác bỏ gap** |
| Zhu et al. (2024), *Effective image tampering localization with multi-scale ConvNeXt feature fusion* | `W4388599513` | 64 | Có các bài kế thừa về image manipulation localization: dynamic cross-modality fusion (Neurocomputing 2024), enhanced transformer/co-attention fusion (ICASSP 2024), multi-scale noise-guided network (ESWA 2024), multi-view pixel contrast (TIFS 2025). Tất cả khác task localization/forensics; không phải 5-class otoscopic classification. | **Không bác bỏ gap; bổ sung related work** |
| Hao et al. (2023), *ConvNeXt-ST-AFF* | `W4387587551` | 55 | Có **A novel hybrid ConvNeXt-based approach for enhanced skin lesion classification** (ESWA 2025), cùng hướng medical classification và ConvNeXt fusion; các bài khác dùng ConvNeXt/Swin cho skin/medical tasks. Chưa record nào cho thấy exact B0/B1/B2 cùng ConvNeXt-Tiny với learned stage weighting trên otoscopy. | **Không bác bỏ gap; cần đọc ESWA 2025 nếu dùng related work** |
| Paranthaman et al. (2026), *Fusion of ConvNeXt-Tiny and Swin-Tiny backbones* | `W7167230217` | 0 | Bài mới xuất bản 2026-07-03; OpenAlex chưa có forward citation. | **Không có bằng chứng đối nghịch từ forward graph** |
| Konrad et al. (2026), *Challenges in deep learning-based small organ segmentation* | `W4414756153` | 3 | EPRA U-Net (BMC Medical Imaging 2026), MedFuse dual-stream CNN/ViT (Frontiers in Medicine 2026), corneal thickness quantification (PLOS ONE 2026). Các bài khác task segmentation/medical fusion, chưa khớp seed/split benchmark của project. | **Không bác bỏ gap; xác nhận hướng fusion/stability vẫn đang mở** |

### Kết luận sau forward audit

1. **Gap vẫn giữ được ở dạng hẹp, có điều kiện**, nhưng phải ghi rõ nguồn kiểm tra là OpenAlex và giới hạn coverage.
2. Forward citations xác nhận literature đã có nhiều hướng gần: ConvNeXt V2, cross-backbone fusion, multi-scale fusion, medical fusion, image-forensics fusion.
3. Không tìm thấy record nào trong các citation set trả về khớp đồng thời: **cùng ConvNeXt-Tiny + B0 final-stage + B1 concat multi-stage + B2 learned weighted multi-stage + 5-class otoscopy + source-level split trước augmentation + equal tuning budget + multi-seed + compute audit**.
4. Bài cần đọc tiếp: **A novel hybrid ConvNeXt-based approach for enhanced skin lesion classification** (ESWA 2025, DOI `10.1016/j.eswa.2025.127721`) vì là forward citation gần nhất của Hao về medical classification. Nó chỉ là related work cho tới khi full text xác minh protocol.
5. Cách viết được phép: *"Trong phạm vi forward-citation audit bằng OpenAlex ngày 2026-11-12, chưa xác nhận nghiên cứu đáp ứng đồng thời protocol B0/B1/B2 và bối cảnh otoscopy của đề tài."* Cách viết không được phép: *"chưa ai làm"* hoặc *"mô hình đầu tiên"*.



1. **Forward citation search** từ Liu 2022, Zhu 2024, Hao 2023, Paranthaman 2026, Konrad 2026 — bước quan trọng nhất còn lại để chốt gap.
2. Tải tay 3 PDF PMC (Cha 2019, Afify 2024, Guo 2025) qua browser — bị reCAPTCHA Enterprise / HTTP 403. Đã có full-text XML thay thế.
3. PDF Conv-SdMLPMixer (ScienceDirect), SAFF-ConvNeXt (IEEE), CBAM-ConvNeXt (Wiley), các bài MDPI (Cloudflare).
4. Hỏi giảng viên cách tính ngưỡng 10.000 rows; đến khi có trả lời, coi 10.000 là **ảnh augment, không phải 10.000 quan sát độc lập**.
5. Đọc `Requirements.md`, dataset license và code model; xác nhận 5 lớp và cách tách hiện tại.

## 8. Quality checklist

Với mỗi bài: authors/year, DOI, publisher/venue, task, dataset + class counts, split unit, model/baseline, metrics, limitations, code/data availability, index state (`verified` / `metadata_only` / `not verified`). Abstract-only evidence **không được** viết thành protocol thực nghiệm đã xác nhận.
