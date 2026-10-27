# 📚 DATASET SELECTION — Tại sao chọn Ear Imagery Database?

**Cập nhật:** 2026-10-27 09:30 GMT+7
**Mục đích:** Giải trình lựa chọn dataset cho báo cáo giữa kỳ (thầy sẽ hỏi).

---

## 1. Yêu cầu của đề tài

Đề tài 6: **Cải tiến ConvNeXt-Tiny bằng hợp nhất đặc trưng đa tỉ lệ cho phân loại ảnh nội soi tai**.
→ Cần dataset **ảnh soi tai (otoscope) 2D** với nhãn **bệnh lý tai ngoài/tai giữa**, phân loại đa lớp.

## 2. So sánh các dataset trong `datasets/References.md`

| Dataset | Nguồn | Quy mô | Nhãn | Khớp đề tài? | Ghi chú |
|---|---|---|---|---|---|
| **Ear Imagery Database** | Figshare 11886630 | 880 ảnh | **4 lớp: Normal ear, Earwax plug, Myringosclerosis, Chronic otitis media** (ENT specialist validate) | ✅ **Khớp chính xác** | Có paper gốc PLOS ONE 2020; license CC0 |
| Otoscopic Image Dataset | Kaggle (UCI ML) | **3.000 ảnh, cân bằng 600/lớp** | **5 lớp: Acute Otitis Media, Cerumen Impaction, Chronic Otitis Media, Myringosclerosis, Normal** | ⚠️ Gần khớp (thêm AOM, tách COM; Cerumen = Earwax) | License CC0; 91 MB JPEG; **đã xác minh trực tiếp trên Kaggle 27/10** — không có mục Authors/Provenance → nguồn gốc nhãn không rõ ràng |
| OtitisMediaKPJ | Kaggle | 793 ảnh | **6 lớp: AOM, CAOM, CIOM, COMC, OME, Normal** (ENT specialist validate) | ⚠️ Khác cấu trúc 4 lớp đề tài | Thu thập tại KPJ Healthcare (Malaysia), digital video otoscope; mới 10 tháng, ít downloads (50), chưa có paper công bố rõ |
| Eardrum / otitis media | Kaggle | 956 ảnh | normal, otitis media, earwax (3 bác sĩ ENT gán) | ❌ Thiếu Myringosclerosis | Không đủ 4 lớp của đề tài |
| OtoMatch / Ohio | Zenodo 4558155 | 445 ảnh | Effusion (170), Normal (179), Tube (96) | ❌ Chỉ 3 lớp, nhãn khác | Dataset phục vụ content-based retrieval |
| OCASD (Sumotosima) | GitHub | 500 ảnh, 5 nhóm | Có nhãn + mô tả y khoa | ⚠️ | **Repo không còn tồn tại (404)** — không tải được |
| eardrum.zip | Figshare | 282 ảnh | — | ❌ | Quá nhỏ, chỉ thử nghiệm nhanh |
| DIOME | Nature Sci. Data | 43 OCT volumes | Segmentation màng nhĩ + xương con | ❌ | OCT 3D, không phải ảnh soi tai 2D |

## 3. Lý do chọn Ear Imagery Database

1. **Khớp 100% bốn lớp** của đề tài đã đăng ký — các dataset còn lại hoặc thiếu lớp (Eardrum 956 thiếu Myringosclerosis; OtoMatch chỉ có Effusion/Normal/Tube), hoặc không tải được (OCASD 404), hoặc không phải ảnh soi tai 2D (DIOME).
2. **Có bài báo gốc** để trích dẫn và đối chiếu kết quả:
   Viscaino, M., Maass, J. C., Delano, P. H., Torrente, M., Stott, C., & Auat Cheein, F. (2020). *Computer-aided diagnosis of external and middle ear conditions: A machine learning approach*. PLOS ONE, 15(3), e0229226. DOI: 10.1371/journal.pone.0229226
3. **Nhãn do chuyên gia Tai Mũi Họng kiểm định**; license **CC0** (public domain) — không ràng buộc sử dụng trong đồ án.
4. Quy mô 880 ảnh phù hợp để **fine-tune ConvNeXt-Tiny** (backbone tiền huấn luyện ImageNet) trong điều kiện GPU 6GB.
5. `References.md` của thầy xếp dataset này vào nhóm **"nên bắt đầu với"** cho bài toán phân loại bệnh tai từ ảnh soi tai.

## 4. Vấn đề chất lượng dữ liệu & cách xử lý (điểm cộng của đồ án)

Audit phát hiện dataset gốc có **leak dữ liệu nghiêm trọng**:

- **66 nhóm trùng MD5**, trong đó **65 nhóm xuyên split** (train↔test) → 68/160 ảnh test bị leak.
- **122 nhóm near-duplicate** (MAD < 6 trên thumbnail 64×64) chứa 423 ảnh — nguy cơ một ảnh xuất hiện ở cả train lẫn test dưới dạng biến thể.

→ Pipeline `scripts/prepare_data.py` đã xử lý:

1. **Dedupe chính xác (MD5):** 880 → 811 ảnh unique.
2. **Cluster near-duplicate (union-find, MAD < 6):** mỗi nhóm giữ 1 đại diện → **510 ảnh sạch**.
3. **Split theo nhóm** (train 70 / val 15 / test 15, tầng lớp theo class): train 356 / val 76 / test 78 — **không leak giữa các split**.
4. Xung đột nhãn trong nhóm near-dup: **0** (không có ảnh trùng mang nhãn khác nhau).

Kết quả: mọi so sánh A/B/C đều trên bộ 510 ảnh sạch, split không leak → số liệu đáng tin cậy.

## 5. Giới hạn & hướng phát triển (nêu trung thực trong báo cáo)

- **510 ảnh là nhỏ** → overfit dễ xảy ra (train loss ~0, val F1 ~0.95). Giảm thiểu: augmentation mạnh, dropout 0.2, early stop, báo cáo trung thực.
- Cluster theo **ảnh** (MAD) chứ không theo **bệnh nhân/video** → vẫn có nguy cơ ảnh cùng bệnh nhân nằm khác split. Cần kiểm thủ công nếu đòi hỏi chặt hơn.
- Hướng phát triển: kết hợp thêm Kaggle Otoscopic Image Dataset (~3000 ảnh) nếu cần tăng độ khái quát — nhưng phải kiểm tra nhãn và làm lại pipeline.

## 6. Trả lời nhanh nếu thầy hỏi "sao không dùng dataset to hơn?"

> Đề tài tập trung **cải tiến kiến trúc model** (multi-scale fusion), không phải benchmark dataset. Bộ 510 ảnh sạch, split không leak đủ để chứng minh hiệu quả: fusion vượt baseline **+6.5% macro-F1 trên test** (0.919 → 0.984). Dataset to hơn (Kaggle ~3000 ảnh) cần tài khoản + nhãn chưa khớp 4 lớp đề tài; nếu cần sẽ bổ sung ở hướng phát triển.

## 7. Tham khảo thêm — Kaggle Otoscopic Image Dataset (đã xác minh 27/10/2026)

- URL: https://www.kaggle.com/datasets/ucimachinelearning/otoscopic-image-dataset
- **3.000 ảnh JPEG, 5 lớp cân bằng 600 ảnh/lớp**: Acute Otitis Media, Cerumen Impaction, Chronic Otitis Media, Myringosclerosis, Normal.
- License **CC0**; 91 MB; Usability 6.3; 1.317 downloads.
- Điểm mạnh: quy mô lớn gấp ~6 lần bộ hiện tại, cân bằng, đủ các lớp bệnh chính (kể cả Myringosclerosis — lớp khó nhất của đề tài).
- Điểm yếu: không hiển thị Authors/Provenance trên trang dataset (nguồn gốc ảnh + quy trình gán nhãn **không rõ ràng**) → khó trích dẫn chuẩn và khó bảo vệ trước câu hỏi "ai gán nhãn?". Vì vậy chỉ dùng làm **dataset mở rộng / kiểm chứng chéo**, không thay thế Ear Imagery.

## 8. Tham khảo thêm — OtitisMediaKPJ (Kaggle, đã xác minh 27/10/2026)

- URL: https://www.kaggle.com/datasets/zakaurrehmanmmu/otitismediakpj-otoscopic-dataset-for-otitis-media
- **793 ảnh, 6 lớp** (AOM, CAOM, CIOM, COMC, OME, Normal), thu tại KPJ Healthcare (Malaysia) bằng digital video otoscope, ENT chuyên khoa gán nhãn độc lập.
- Điểm mạnh: thu thập thực tế lâm sàng, có chuẩn hóa ánh sáng/độ phân giải; phù hợp nếu muốn làm **kiểm chứng ngoài (external validation)**.
- Điểm yếu: mới (10 tháng), ít downloads (50), chưa có paper trích dẫn ổn định; cấu trúc 6 lớp khác biệt so với 4 lớp đề tài → cần ánh xạ lớp khi dùng.

> **Đề xuất hướng phát triển cho báo cáo cuối kỳ:** huấn luyện trên Ear Imagery (510 ảnh sạch) rồi **external validation trên Otoscopic Image Dataset (Kaggle)** — kiểm tra khả năng khái quát hóa mà không đổi đề tài.
