# 04 — Ma trận tổng quan 5 cột

> Quy tắc: mỗi dòng phải chỉ ra **khoảng trống cụ thể** mà bài báo đó để lại, và khoảng trống đó phải nằm trong phạm vi RQ1–RQ3. Bài không dùng để trả lời RQ nào thì không đưa vào bảng chính.

## A. Nhóm RQ1 — fusion đa tầng có cải thiện không?

| Nguồn | Bài toán / dataset | Phương pháp / baseline | Kết quả / giới hạn | Khoảng trống cho đề tài |
|---|---|---|---|---|
| **Paranthaman et al. (2026)**, Front. Artif. Intell., **Q1**, DOI `10.3389/frai.2026.1812599` | APTOS 2019 (3.662 ảnh fundus, 5 lớp DR) + EyePACS domain adaptation | ConvNeXt-Tiny vs Swin-Tiny vs **fusion** (GAP mỗi nhánh → concat); 2 chiến lược transfer; ablation CLAHE + CSAM | **3 seed, mean ± SD**. Fusion tốt nhất: acc `88.34% ± 1.09`, macro-F1 `0.7376 ± 0.0183`; ConvNeXt-Tiny đơn `87.52% ± 0.82`, macro-F1 `0.7267 ± 0.0177`; Swin-Tiny đơn collapse `54.37%`, macro-F1 `0.1409`. **Kết quả âm:** thêm CLAHE+CSAM **không** cải thiện nhất quán (cấu hình tốt nhất là không có) | Fusion của họ là **cross-backbone**, không phải **cross-stage của cùng ConvNeXt**; task DR, không phải nội soi tai. → Ta lấp đúng lỗ hổng này với B0/B1/B2 |
| **Zhu et al. (2024)**, J. Visual Comm. Image Repr., **Q2**, DOI `10.1016/j.jvcir.2023.103981` | Image tampering localization | ConvNeXt-B encoder + **multi-scale feature fusion** (FPN top-down) ở decoder | Fusion đa tỉ lệ của ConvNeXt đã có; task là **localization** (pixel-level), head không phải classification | Không so sánh head classification; fusion ở decoder chứ không ở classification head → khác B1/B2 |
| **Hao et al. (2023)**, IEEE Access, **Q1**, DOI `10.1109/ACCESS.2023.3324042` | Skin disease classification | **ConvNeXt × Swin Transformer** fusion; có ablation; báo params/FLOPs | Fusion **cross-architecture**; báo chi phí | Không so sánh **các stage của cùng backbone**; không đa seed → gap của ta |
| **Zhu et al. (2023)**, IEEE CAC, DOI `10.1109/CAC59555.2023.10451400` | CNN classification (CIFAR) | Ràng buộc **decorrelation** cho feature front-layer | Chứng minh feature giữa các stage có **redundancy** ảnh hưởng phân loại | Chỉ phân tích redundancy, **không** đề xuất/so sánh cơ chế fusion stage → ta dùng làm giả thuyết giải thích kết quả (correlation matrix stage↔stage) |
| **Liu et al. (2022)**, CVPR, **CORE A***, DOI `10.1109/CVPR52688.2022.01167` | ImageNet + downstream vision | ConvNeXt pure ConvNet, 4 stage (3,3,27,3) | Định nghĩa backbone, code `facebookresearch/ConvNeXt` | Nguồn backbone; không có so sánh multi-stage head |
| **Huo et al. (2024)**, BSPC, **Q1**, DOI `10.1016/j.bspc.2023.105534` | Medical image classification | HiFuse — **hierarchical multi-scale** fusion (spatial + channel attention) | Fusion phân cấp đã có trong ảnh y | Hợp nhất **scale**, không phải **stage** của cùng ConvNeXt → phân biệt rõ với B1/B2 |
| **Ren et al. (2025)**, Information Fusion, **Q1**, DOI `10.1016/j.inffus.2025.102937` | Medical image classification | Conv-SdMLPMixer — multi-branch CNN + multi-scale multi-dim MLP | Cơ chế fusion nhiều nhánh trong ảnh y đã có | Backbone khác, cơ chế học trọng số khác → related work (chưa có PDF) |

## B. Nhóm RQ2 — kết quả có ổn định qua seed và lớp?

| Nguồn | Bài toán / dataset | Phương pháp / baseline | Kết quả / giới hạn | Khoảng trống cho đề tài |
|---|---|---|---|---|
| **Konrad et al. (2026)**, BSPC, **Q1**, DOI `10.1016/j.bspc.2026.111226` | Benchmark 9 ảnh histology mạch máu + generalization set 153 ảnh | Classical CNN + modern CNN + ViT + foundation model; **ablation augmentation / input resolution / random-seed stability**; Bayesian HPO | *"model rankings are sensitive to chosen cross-validation protocol and data splits"*; *"statistical analysis reveals no significant difference between top models"*; *"rankings are dataset-specific and do not generalize"*; **"we advocate for uncertainty-aware evaluation in low-data clinical research scenarios"** | Họ **không** so sánh head đa stage; nhưng họ chứng minh **bắt buộc** phải báo bất định → cơ sở để RQ2 bắt buộc đa seed + CI |
| **Shkolnikov (2026)**, arXiv preprint `10.48550/arXiv.2603.28040` | PTB-XL ECG rhythm classification | Structured orthogonal init + golden-ratio batch order; bit-identical verification bằng MD5 | Cùng code khác seed → **per-class AUC swing > 20 pp** ở lớp hiếm, trong khi macro AUC chỉ dao động ~4.1 pp | Cho thấy **per-class metric nhạy seed hơn aggregate** → RQ2 phải tách per-class, không chỉ mean |
| **Park et al. (2023)**, Clin. Exp. Otorhinolaryngol., **Q1**, DOI `10.21053/ceo.2022.00675` | Ear disease, segmentation TM bình thường | Mask R-CNN segmentation + ResNet; AUC `0.911` | Báo cáo split **không nhất quán** (nói "20% validation" nhưng số liệu thực ~9.2%: 2.358 train / 239 val); chỉ 1 split; không báo seed variance | Ví dụ điển hình của **thiếu kiểm soát** → lý do phải publish split manifest + báo seed variance |
| **Afify et al. (2024)**, Ann. Biomed. Eng., **Q2**, DOI `10.1007/s10439-023-03422-8` | 880 ảnh tai, 4 lớp; 616 train / 264 test | CNN + **Bayesian optimization** siêu tham số; acc `98.10%` | Cho thấy **ngân sách tuning phải công bằng** giữa các head, nếu không A/B/C không so sánh được | Phải khai báo tuning budget bằng nhau cho B0/B1/B2 |
| **Guo et al. (2025)**, Medicine (Baltimore), **Q2**, DOI `10.1097/MD.0000000000046218` | 819 ảnh nội soi tai, 4 lớp (199 N / 367 AOM / 142 OME / 111 CSOM) | ResNet-18, GoogLeNet, AlexNet, MobileNet-V3, VGGNet-19; SGD lr 0.01, batch 32, 400 epoch; split 60/20/20 | VGGNet-19 acc `94.51%`; **data nội bộ, không công khai** | Mẫu báo cáo hyperparameter cụ thể để đối chiếu; không phải baseline trực tiếp (khác backbone, 4 lớp) |
| **Viscaino et al. (2020)**, PLOS ONE, **Q1**, DOI `10.1371/journal.pone.0229226` | 180 bệnh nhân, 880 ảnh tai, 4 lớp | SVM / k-NN / decision tree; 720 train-val + 160 test | Bộ dữ liệu gốc public (Figshare, CC0) | Chuẩn ranh giới lớp + provenance cho bộ 5 lớp hiện dùng |
| **Sundaresan et al. (2026)**, PLOS ONE, **Q1**, DOI `10.1371/journal.pone.0338867` | Otitis media, 3 nguồn (Chile / Ohio / Türkiye) | Phân tích bias + data quality | Cảnh báo bias dữ liệu địa lý; yêu cầu Microsoft repository | Lý do phải làm **data quality / duplicate audit** trước khi kết luận |
| **Litjens et al. (2017)**, Med. Image Anal., **Q1**, DOI `10.1016/j.media.2017.07.005` | Survey | — | Nguyên tắc đánh giá đúng quy trình, rò rỉ dữ liệu, generalization | Nền phương pháp cho checklist báo cáo |

## C. Nhóm RQ3 — lợi ích có tương xứng chi phí không?

| Nguồn | Bài toán / dataset | Phương pháp / baseline | Kết quả / giới hạn | Khoảng trống cho đề tài |
|---|---|---|---|---|
| **Mamun et al. (2025)**, IEEE NCIM 2025, DOI `10.1109/NCIM65934.2025.11159853` | Skin cancer (ISIC) | ResNet50+TL vs custom CNN | params **23.9M → 692K (−96.7%)**, Δacc **< 0.022%**, nhưng **FLOPs transfer learning +13.216,76%** → latency/energy tăng; đo cả energy, memory, inference time | Cho **mẫu số liệu trade-off**: metric tăng nhỏ ≠ compute tăng nhỏ; và bắt buộc **đo latency thật**, không suy từ FLOPs |
| **Xia et al. (2025)**, arXiv preprint `10.48550/arXiv.2508.11532` | Alzheimer MRI 4 lớp (6.400 ảnh Kaggle) | **IConvNeXt-Tiny**: dual global pooling (GAP+GMP concat) + SEVector + Feature Smoothing Loss (λ=0.05) | Đo **CPU-only 8 thread**; acc `89.10%` trong 10 epoch | Cho mẫu đo hiệu năng **trên phần cứng hạn chế** → latency phải đo cùng thiết bị, cùng protocol |
| **Wang et al. (2026)**, Neurocomputing, **Q1**, DOI `10.1016/j.neucom.2026.133533` | Multispectral semantic segmentation (Potsdam, Five-Billion-Pixels) | MeCSAFNet — **multi-encoder ConvNeXt + smooth attentional feature fusion**; có biến thể lightweight | Bảng tham chiếu: **ConvNeXt-tiny** channels `[96,192,384,768]`, depths `[3,3,9,3]`, **28M params, ~4.x GFLOPs**; có bảng params/FLOPs/inference speed | Dùng làm **số liệu tham chiếu để kiểm tra phép đo** của ta; cũng là tiền lệ fusion multi-encoder ConvNeXt trong **Q1** |
| **Zhu et al. (2024)**, JVCIR, **Q2**, DOI `10.1016/j.jvcir.2023.103981` | Tampering localization | Multi-scale ConvNeXt fusion | Fusion **không miễn phí** — tăng chi phí decoder | Cơ sở: phải báo thêm chi phí của B1/B2 so với B0 |

## D. Nhóm "bài toán nội soi tai" (đặt bối cảnh, không phải baseline trực tiếp)

| Nguồn | Bài toán / dataset | Phương pháp | Kết quả | Vai trò |
|---|---|---|---|---|
| **Cha et al. (2019)**, EBioMedicine, **Q1**, DOI `10.1016/j.ebiom.2019.06.050` | 10.544 ảnh otoendoscopy, 6 lớp | Ensemble Inception-V3 + ResNet-101, 5-fold CV | Acc `93.67%`; **data không public** (bảo mật bệnh nhân) | Bối cảnh: ensemble đã có tiền lệ mạnh trong bài toán này → không được tuyên bố "chưa ai kết hợp mô hình" |
| **Khan et al. (2020)**, Neural Networks, **Q1**, DOI `10.1016/j.neunet.2020.03.023` | 2.484 ảnh, 3 lớp | DenseNet + CAM | Acc `95%`, AUROC `0.99` | Bối cảnh bài toán; khác nhãn/thiết kế |
| **Park et al. (2023)**, CEO, **Q1**, DOI `10.21053/ceo.2022.00675` | 2.597 ảnh | Segmentation TM + ResNet | AUC `0.911` | Bối cảnh + ví dụ báo cáo thiếu kiểm soát |
| **Afify et al. (2024)**, Ann. Biomed. Eng., **Q2**, DOI `10.1007/s10439-023-03422-8` | 880 ảnh, 4 lớp | CNN + Bayesian optimization | Acc `98.10%`; "data available upon request" | Bối cảnh + chuẩn tuning budget |

---

## Venue audit — đã verify trực tiếp trên SCImago (đọc dòng "SJR 2025 / Qn / H-Index", ngày 2026-11-11)

| Tạp chí / Hội nghị | ISSN | Publisher | Quartile | SJR 2025 | H-Index |
|---|---|---|---|---|---|
| Medical Image Analysis | 1361-8415 | Elsevier | **Q1** | 3.430 | 201 |
| Information Fusion | 1566-2535 | Elsevier | **Q1** | 4.197 | 201 |
| Neurocomputing | 0925-2312 | Elsevier | **Q1** | 1.465 | 233 |
| Neural Networks | 0893-6080 | Elsevier | **Q1** | 1.545 | 197 |
| EBioMedicine | 2352-3964 | Elsevier | **Q1** | 3.742 | 156 |
| Biomedical Signal Processing and Control | 1746-8094 | Elsevier | **Q1** | 1.336 | 141 |
| IEEE Access | 2169-3536 | IEEE | **Q1** | 0.884 | 338 |
| Frontiers in Artificial Intelligence | 2624-8212 | Frontiers Media SA | **Q1** | 1.007 | 62 |
| PLOS ONE | 1932-6203 | PLOS | **Q1** | 0.726 | 500 |
| Clinical and Experimental Otorhinolaryngology | 1976-8710 | Korean OTO-HNS | **Q1** | 1.039 | 45 |
| Journal of Visual Communication and Image Representation | 1047-3203 | Elsevier | **Q2** | 0.573 | 107 |
| Annals of Biomedical Engineering | 0090-6964 | Springer | **Q2** | 0.728 | 170 |
| Medicine (Baltimore) | 0025-7974 | Wolters Kluwer | **Q2** | 0.527 | 193 |
| IET Image Processing | 1751-9659 / 1751-9667 | Wiley (IET) | **Q2** | 0.569 | 74 |
| IEEE/CVF CVPR | Conference | IEEE / CVF | **CORE A\*** | — | — |

**Đính chính so với bảng cũ:** `Medicine (Baltimore)` trước đây ghi **Q3** → đã verify lại, đúng là **Q2** (SJR 0.527, H 193). `PLOS ONE` là **Q1** (SJR 0.726, H 500), không phải "Q1/Q2". `CEO` là **Q1** (SJR 1.039, H 45).

> **Lưu ý chuẩn PPNCKH:**
> 1. Hội nghị (CVPR) dùng **CORE Ranking** (A*), không dùng quartile tạp chí.
> 2. Tạp chí định kỳ đều thuộc publisher uy tín (Elsevier, Springer, Wiley/IET, Wolters Kluwer, PLOS, IEEE, Frontiers). **Không tạp chí nào trong danh mục là predatory.**
> 3. **Preprint (arXiv) không có quartile** → ghi rõ "preprint", dùng làm tài liệu tham khảo kỹ thuật, không làm nguồn chính cho claim.
