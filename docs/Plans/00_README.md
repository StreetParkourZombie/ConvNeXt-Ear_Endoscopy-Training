# Deep Learning — Kế hoạch nghiên cứu

**Đề tài:** Đánh giá fusion đặc trưng đa tầng trong ConvNeXt-Tiny cho phân loại ảnh nội soi tai.

**English:** Evaluating Multi-Level Feature Fusion in ConvNeXt-Tiny for Otoscopic Image Classification.

## Mục lục

| File | Nội dung |
|---|---|
| `00_README.md` | Phạm vi, trạng thái, nguyên tắc |
| `01_De_tai_va_Ke_hoach.md` | GO/SO, RQ, W5H2, FINER, gap, thiết kế |
| `02_Nguon_du_lieu_va_URL.md` | Dataset, nguồn, license, manifest, leakage |
| `03_Tai_lieu_tham_khao.md` | Tài liệu published, DOI, trạng thái xác minh |
| `04_Ma_tran_tong_quan_5_cot.md` | Synthesis matrix |
| `05_Ke_hoach_thuc_nghiem.md` | Protocol A/B/C, metric, seed, thống kê |
| `05B_Ma_tran_tieu_chi_thiet_ke.md` | Tiêu chí đánh giá nghiên cứu và reproducibility |
| `05C_Baseline_3_tang_DL.md` | Baseline kỹ thuật DL, không phải 3 tầng recommender |
| `06_Du_phong_va_phuong_an_B.md` | Phương án khi thiếu GPU, dữ liệu hoặc thời gian |
| `07_Gap_3_phan_Known_CriticalGap_Proposed.md` | Gap ba phần, không claim quá mức |
| `08_Tao_tac_va_giao_thuc_audit.md` | Tạo tác reproducibility và audit leakage |
| `09_Dataset_FigShare_Provenance_Audit.md` | Nguồn Figshare/PLOS đã xác minh, license, size, rủi ro đổi dataset |
| `10_Kaggle_Dataset_Inventory_Provenance.md` | Kaggle source, inventory, duplicate screen and current split provenance gap |
| kaggle_otoscopic_image_manifest.jsonl | File inventory with hashes and image metadata |
| kaggle_dataset_source_metadata.json | Kaggle source metadata snapshot |

## Trạng thái

- Kaggle source verified 2026-11-11: `ucimachinelearning/otoscopic-image-dataset`, dataset ID 6933021/version 1, owner UCI Machine Learning, CC0, 3,000 JPEGs and five classes x 600. Local folder matches. Source paper and patient/source IDs remain unknown; no patient-independent claims. Details: `02_Nguon_du_lieu_va_URL.md`, `10_Kaggle_Dataset_Inventory_Provenance.md`.
- 14 Recommendation System PDFs and 14 TXT extractions moved intact to docs/References/Papers/Recommendation_System/. The DL folder keeps two validated PLOS PDFs; manifest SHA-256 values match and PDFs open (13 and 18 pages). PLOS One Scopus Source ID 10600153309 reports CiteScore 2025 4.8, rank 38/223, percentile 83, SJR 0.726, SNIP 1.081; percentile is not restated as quartile.
- The processed `train/val/test` folders contain all 3,000 originals (2,112/479/409); source-manifest cross-check finds zero exact-MD5 groups across splits. Snapshot current membership and file hashes in `current_processed_split_manifest.jsonl`, with counts and generator SHA-256 in `current_split_audit.json`. But no original `splits.csv` or `prepare_report.md` exists, and documented preparation code says it deduplicates to one representative per near-duplicate group. Treat generation provenance as unresolved. Diagnostic screen produced 19 cross-split near-duplicate candidates; manual review remains pending, so do not treat them as confirmed leakage. Details: `10_Kaggle_Dataset_Inventory_Provenance.md`..
- Figshare Ear imagery database is a different public CC0 dataset (880 images/four classes). Original PLOS paper verified and PDF saved. Do not switch datasets without course/instructor approval.
- Kaggle metadata confirms listing license, not per-image source provenance. Split by near-duplicate cluster to reduce image-level leakage; patient-independent claims require IDs not presently available.

- Dataset hiện có khoảng 3.000 ảnh gốc, 5 lớp.
- `data/augmented_10k/train/` có 10.000 file, 2.000/lớp. Đây là augmentation variants, không phải 10.000 mẫu độc lập.
- ConvNeXt-Tiny là backbone bắt buộc.
- Ba cấu hình: baseline stage cuối, concat fusion, weighted fusion.
- Chưa được phép khẳng định fusion tốt hơn trước khi chạy đủ protocol.
- Scopus/SCImago và quartile chưa ghi nếu chưa có source record/screenshot.

## Ranh giới

Recommendation System và Big Data là project riêng. Không nhập kết quả, dataset, claim novelty hoặc tài liệu của hai project vào kế hoạch này.

## Việc cần chốt với giảng viên

1. 10.000 augmented files có được tính vào yêu cầu tối thiểu 10.000 rows không.
2. Dataset cần bao nhiêu ảnh gốc, và split có bắt buộc theo patient/source không.
3. Số seed tối thiểu và yêu cầu Spark/Big Data có áp dụng cho project DL không.

## Nguyên tắc

- Chia train/validation/test theo ảnh gốc trước augmentation.
- Augment train-only; không để sibling variants rơi vào nhiều split.
- Khóa protocol trước khi mở test.
- Báo kết quả âm, Mean ± SD, CI, per-class metrics, tài nguyên và giới hạn.
- Không gọi output là chẩn đoán lâm sàng.
- **Nếu không có repo gốc của bài báo:** cài lại theo ý tưởng bài báo là hợp lệ; ghi rõ "re-implemented from [citation]" trong báo cáo.
- **Nếu code tái hiện có thể sai:** không sửa tuỳ tiện; phải phản chứng bằng ví dụ số (output cụ thể) → phân tích nguyên nhân → sửa → sanity check lại. Metric tốt không phải bằng chứng code đúng.
