# Shortlist: dataset ảnh nội soi tai có nhãn + ground-truth không gian

Mục tiêu: phục vụ đề tài 6 (ConvNeXt-Tiny + hợp nhất đặc trưng đa tỉ lệ). Anh cần ảnh có **nhãn lớp** và **ground-truth vị trí tổn thương** để chồng prediction/Grad-CAM lên mask/box và đo độ trùng.

## Kết luận nhanh

Không có dataset otoscope 2D công khai vừa có nhãn bệnh vừa có **pixel-mask tổn thương do ENT xác nhận**. Các bộ có mask chuẩn thì hoặc là OCT/CT, hoặc "available on request". Bộ public có thể chạy ngay là Roboflow Membran Timpani (nhãn + bounding box). Bộ đúng yêu cầu nhất về mặt khoa học là Yang et al. 2026 (607 ảnh, mask 5 vùng, 3 ENT duyệt) nhưng phải email xin tác giả.

## Bảng quyết định

| Dataset | Modality / quy mô | Nhãn lớp | Ground-truth | Public? | Split chính thức | Dùng được cho |
|---|---|---|---|---|---|---|
| **Otoscopic_Images (Roboflow AI2P)** | Ảnh otoscope, ~2.9k ảnh [10] | Đúng 5 lớp `aom, ci, com, mys, norm` [10] | Bounding box (object detection) [10] | Có qua Roboflow Universe | Không rõ; tự split | **Top pick** — khớp 5 nhãn của đề tài, nhẹ hơn 4.7k |
| Ear-Disease (Roboflow privacydetailsdetection) | Ảnh otoscope, 2.277 ảnh ở bản v3 [11] | 8 lớp gồm Normal, AOM, Cerumen Impaction, COM, Myringosclerosis [11] | Bounding box (object detection), CC BY 4.0 [11] | Có | 3 phiên bản dataset; tự split | **Alternative** — nhiều lớp hơn, box sẵn |
| **Membran Timpani (Roboflow GR)** | Ảnh otoscope, ~4.7k ảnh | 5 lớp: Normal, Myringosclerosis, Otitis Media Akut, Kronis, Supuratif Kronik [1] | Bounding box (object detection) [1] | Có (download qua Roboflow Universe, cần tài khoản free) | Không rõ; tự split theo ảnh/bệnh nhân | Fallback — nặng, tải chậm |
| Yang et al. 2026, Diagnostics | Ảnh otoscope, 607 ảnh (220 normal / 157 AOM / 230 COM) | 3 lớp [3] | Mask 5 vùng giải phẫu, 1 ENT tô + 3 ENT kiểm chứng; U-Net Dice 71.68% [3] | **On request** | Có: 485 train / 122 test [3] | Chuẩn nhất cho luận văn; cần email tác giả |
| DIOME | OCT tai giữa 3D, 43 volume / 29 subject | Có metadata bệnh lý (sclerosis, retraction, cholesteatoma, perforation, otitis media, reconstruction) | Mask 5 cấu trúc, 3 rater + bản merged; landmark [2] | **Có**, OpARA DOI 10.25532/OPARA-279, không cần đăng ký [2] | Không có split kinh điển | Fallback nếu chấp nhận OCT; demo prediction vs mask thật |
| eardrum.zip (Cömert/Polat, 282 ảnh) | Otoscope 500×500, 282 ảnh [4] | 7 lớp [4] | Từng có GT vị trí màng nhĩ do MATLAB Image Labeler + 3 ENT duyệt [5] | Ảnh: có (Figshare CC BY 4.0) [4]. **Annotation: host cũ ctganalysis.com đã NXDOMAIN** | Không | Chỉ dùng được phần ảnh/phân loại; không tin dùng làm GT |
| Otoscopic Image Dataset (UCI, 3k) / eardrum 956 (Başaran) / OCASD 500 | Otoscope | Có [6][7][8] | **Không có mask/box** [6][7][8] | Có | Không | Chỉ train phân loại; giải thích vì anh tìm không ra GT |
| Ear_drum_identification (HuggingFace) | Otoscope, <1k ảnh | Chủ yếu màng nhĩ bình thường, phát hiện phản xạ ánh sáng | Box YOLO/COCO [9] | Có, Apache-2.0 [9] | Không | Quá hẹp cho 3 lớp bệnh của anh |

## Top pick — Otoscopic_Images (Roboflow AI2P)

- Nguồn: https://universe.roboflow.com/artificial-intelligence-2-project/otoscopic_images-yeaqf [10]
- ~2.9k ảnh, đúng 5 lớp `aom, ci, com, mys, norm` — khớp 5 nhãn của dataset UCI đang dùng [10]. Có box GT dạng object detection. Page ghi nguồn gốc từ Kaggle, cần ghi credit [10].
- Nếu vẫn nặng: lấy ~200 ảnh/lớp (=1000 ảnh) sau khi tải, hoặc trước khi train. Giữ nguyên box tương ứng.
- Alternative: Ear-Disease (privacydetailsdetection), 2.277 ảnh ở bản v3, 8 lớp, CC BY 4.0, có box [11]. Nếu cần đúng 5 lớp thì dùng cái này và gộp/loại lớp thừa.
- Membran Timpani giữ lại làm fallback nhưng 4.7k ảnh nên tải lâu [1].

Dùng thế nào:
  1. ConvNeXt-Tiny (base + 2 biến thể hợp nhất) predict lớp; lấy Grad-CAM hoặc attention map từ block cuối cùng.
  2. Raster hoá box GT thành mask nhị phân cùng kích thước ảnh.
  3. Ngưỡng heatmap (Otsu hoặc top-k%), tính IoU/Dice giữa heatmap và GT mask. Đây là "đánh giá tương ứng" mà Requirements.md yêu cầu.
  4. Báo cáo IoU/Dice theo lớp, kèm ảnh chồng 3 lớp: ảnh gốc | heatmap | GT mask.

Caveat: annotation do cộng đồng đóng góp, trang không ghi rõ kiểm chứng bởi ENT, không có split official, không có patient ID. Phải tự split theo ảnh, ghi rõ limitation. **Không gọi box này là ground-truth lâm sàng.** Kiểm tra vài box mẫu trước khi tin dùng: có thể box chỉ bao cả ảnh/màng nhĩ chứ không khoanh đúng tổn thương.

## Kiểm chứng trên bản đã tải (Roboflow Otoscopic_Images)

Đường dẫn: `D:\Master Exers\Deep Learning\datasets\Roboflow\Otoscopic_Images Computer Vision Dataset`

- Có thật GT: mỗi split có `_annotations.coco.json` chứa **bbox + polygon segmentation** (1 polygon/annotation). Không chỉ có box.
- Quy mô: 2.922 ảnh JPG; train 2.143 ảnh / 2.126 annotation, valid 521 / 515, test 258 / 256. Tổng 2.897 annotation. 25 ảnh không có annotation (20 train, 6 valid, 2 test) → bỏ khỏi phần đo IoU/Dice.
- 5 lớp GT: `aom, ci, com, mys, norm` (category `ear_conditions` id 0 không dùng). Phân bố: aom 1.307, norm 413, mys 398, com 390, ci 389 → **mất cân bằng nặng**, cần weighted sampler hoặc macro-F1 khi so sánh 3 biến thể ConvNeXt.
- Có split train/valid/test chính thức từ Roboflow — không cần tự split.
- Diện tích polygon: median 63% ảnh, p90 78%, max 89%; bbox median 81%. Kiểm tra trực quan: polygon bao **toàn bộ màng nhĩ nhìn thấy được**, không khoanh riêng ổ viêm/tổn thương.
- Hệ quả: IoU/Dice giữa Grad-CAM và mask này đo độ trùng **vùng màng nhĩ**, không đo khả năng tìm tổn thương nhỏ. Dùng được cho ảnh minh họa + so sánh 3 biến thể, nhưng không viết "phát hiện đúng tổn thương nhỏ" trong báo cáo.

## Tìm thêm: GT quanh đúng tổn thương (không phải cả màng nhĩ)

Kết luận: **không có dataset otoscope 2D nào tải tự do có GT quanh đúng vết bệnh**. Các bộ dưới đây là gần nhất nhưng đều on-request hoặc không dùng được:

| Nguồn | GT mức tổn thương | Tình trạng |
|---|---|---|
| Seok et al. 2019, 920 ảnh | Mask LabelMe: TM, malleus, **suspicious perforation**, cerumen, TSP; 1 ENT tô + 1 ENT duyệt; split 548/187/185 [12] | Preprint CC-BY nhưng không có link tải dataset → phải liên hệ tác giả |
| Liu et al. 2026, 1.239 ảnh | Mask R-CNNsegment TM + **perforation**, Dice perforation 0.894 [13] | Dữ liệu bệnh nhân → on request |
| Nwosu et al. 2024 | GT thủng + ranh giới TM do 2 bác sĩ, ảnh nhỏ [14] | Không tìm thấy kho public |

Đã loại: repo `Dentes1999/Tympanic-Membrane-Dataset` [15] có 25 JPG nhưng mở ảnh raw kiểm tra → **không có đường viền/khoanh nào**, dù bài báo có nhắc đến annotation. Không dùng được.

Hướng thực tế nếu cần GT tổn thương ngay: tự gán nhãn một tập con ~150-200 ảnh từ dataset Roboflow đang có (chọn `com`, `aom`, `mys`, `ci`), khoanh vùng bất thường nhìn thấy được bằng CVAT/LabelMe, rồi tính IoU/Dice của Grad-CAM trên tập đó. Ghi rõ đây là GT tự dựng, không có ENT xác nhận → kết luận ở mức "vùng chú ý trùng vùng bất thường được gán nhãn", không quá lên thành chẩn đoán lâm sàng.

## Đào sâu thêm (Roboflow / Kaggle / Zenodo / HF)

- **`maaz-bhatti/dataset-for-ent-2`**: 2.3k ảnh, object detection, 8 lớp gồm `normal, adhesive otitis media, CSOM, external canal abrasion, otitis externa, otitis media, dermatitis` [16]. Ứng viên mạnh nhất cho GT mức bệnh, **chưa verify được kích thước box** (trang chặn bot). Cần tải về rồi đo area ratio như phần kiểm chứng ở trên.
- **`hmahadik/perforation`**: kết quả tìm kiếm báo 2.45k ảnh và class `perforation`, nhưng mở trang project thì **0 ảnh / 0 version** → dữ liệu đã biến mất, loại [17].
- **`has-workspace-s1irr/tympanic-membrane`**: 250 ảnh, class `Tympanic-Membrane` + nhãn abnormalities ở thumbnail, nhưng dataset version báo 0 ảnh → không chắc tải được [18].
- **Zenodo 10973342** (UNet++ "affected areas"): chỉ có PDF bài báo, không có file ảnh/mask [19].
- **Kaggle / Figshare / HuggingFace**: tìm kiếm trực tiếp không ra dataset otoscopy có mask tổn thương. HuggingFace chỉ có `kephalian/Ear_drum_identification` (<1k ảnh, box phản xạ ánh sáng) [9].

Cách verify nhanh nếu tải thêm bộ nào: mở COCO JSON, tính `bbox.w*bbox.h/(img.w*img.h)`. Median ~0.6-0.8 = box quanh cả màng nhĩ (như bộ hiện tại). Median <0.3 = box quanh vùng tổn thương → dùng được cho IoU/Dice mức lesion.

## Dataset phải xin — thông tin liên hệ

- **Yang et al. 2026 (607 ảnh, 3 lớp + mask 5 vùng)**: trang ResearchGate chỉ có PDF bài báo, **không có file dataset đính kèm** [20]. Full-text trên RG cho email liên hệ: tác giả thứ nhất Chien-Yi Yang `wayneyoung680324@gmail.com`; hai tác giả liên hệ Chieh Hsing Liu `t09010@ntnu.edu.tw`, Shao-Cheng Liu `m871435@ndmctsgh.edu.tw` (Tel +886-2-8792-7192) [20]. Gửi lại cho cả 3, kèm mục đích học tập + xin subset test 122 ảnh đã có mask.
- **Seok et al. 2019 (920 ảnh, mask suspicious perforation)**: email tác giả liên hệ trong preprint `choiby2010@gmail.com` (từ phần authors của bioRxiv) [12]. Đây là bộ có GT đúng tổn thương gần nhất.
- **Liu et al. 2026 (1.239 ảnh, mask perforation)**: email liên hệ trong bài `clin@ncu.edu.tw` và `mzlo@ncu.edu.tw` [13].
- **Otoscopy AI (ISBI 2026)**: "first architecture to provide segmentation for such abnormalities", mAP ~0.80 [21]. Chưa rõ dataset có công bố không; liên hệ tác giả qua trang IEEE/ResearchGate nếu cần.

## Fallback nếu cần mask chuẩn

1. **Yang et al. 2026**: 607 ảnh otoscope, 3 lớp đúng bài toán, mask 5 vùng do ENT + 3 ENT duyệt, split 485/122 rõ ràng [3]. Data on request → email corresponding author. Đây là lựa chọn đúng nhất nếu được cấp.
2. **DIOME**: tải ngay, mask pixel-level thật, 3 rater [2]. Đổi modality sang OCT 3D → cắt slice 2D cho ConvNeXt. Dùng được để minh hoạ "prediction vs GT mask", nhưng **không** dùng để khẳng định nhận diện tổn thương nhỏ trên ảnh otoscope.

## Cảnh báo

Requirements.md cấm khẳng định nhận diện tổn thương nhỏ khi chưa có đánh giá tương ứng. Box của Roboflow cho phép đo độ trùng của vùng chú ý, nhưng không chứng minh mô hình nhìn đúng tổn thương nhỏ nếu box bao cả màng nhĩ. Muốn nói "dấu hiệu nhỏ" thì cần GT khoanh đúng vết nhỏ (như mask perforation của Yang et al. hoặc của Mask R-CNN trong các nghiên cứu perforation).

## Quyết định đã chọn

**Chọn Otoscopic_Images (Roboflow AI2P)** [10]. Lý do: ~2.9k ảnh (>1000), đúng 5 lớp đang dùng, có box GT để xuất IoU/Dice + ảnh minh họa; nhẹ hơn Membran 4.7k [1]. Tác giả bộ 607 ảnh không phản hồi email nên loại hướng on-request [3]. Ear-Disease 2.3k là phương án dự phòng [11]. DIOME chỉ fallback minh họa segmentation, khác modality [2].

Cài đặt khi báo cáo: GT là box do cộng đồng chú thích, không phải mask tổn thương do ENT. Chỉ kết luận "vùng mô hình chú ý trùng với vùng được chú thích", không kết luận "nhận diện đúng tổn thương nhỏ".

## Sources

[1] https://universe.roboflow.com/gr-ya54g/membran-timpani
[2] https://www.nature.com/articles/s41597-024-03000-0
[3] https://pmc.ncbi.nlm.nih.gov/articles/PMC12896723
[4] https://api.figshare.com/v2/articles/13648166
[5] https://acikerisim.samsun.edu.tr/server/api/core/bitstreams/35ebc524-af8f-4753-bb4f-b0ae99a5d55f/content
[6] https://www.kaggle.com/datasets/ucimachinelearning/otoscopic-image-dataset
[7] https://www.kaggle.com/datasets/erdalbasaran/eardrum-dataset-otitis-media
[8] https://arxiv.org/html/2408.06755
[9] https://huggingface.co/datasets/kephalian/Ear_drum_identification
[10] https://universe.roboflow.com/artificial-intelligence-2-project/otoscopic_images-yeaqf
[11] https://universe.roboflow.com/privacydetailsdetection/ear-disease-a4gt0
[12] https://www.biorxiv.org/content/10.1101/515007v1
[13] https://pubmed.ncbi.nlm.nih.gov/41252627
[14] https://pmc.ncbi.nlm.nih.gov/articles/PMC12199715
[15] https://github.com/Dentes1999/Tympanic-Membrane-Dataset
[16] https://universe.roboflow.com/maaz-bhatti/dataset-for-ent-2
[17] https://universe.roboflow.com/hmahadik/perforation
[18] https://universe.roboflow.com/has-workspace-s1irr/tympanic-membrane
[19] https://zenodo.org/records/10973342
[20] https://www.researchgate.net/publication/400382784_Deep_Learning-Based_Semantic_Segmentation_and_Classification_of_Otoscopic_Images_for_Otitis_Media_Diagnosis_and_Health_Promotion
[21] https://ieeexplore.ieee.org/document/11515464
