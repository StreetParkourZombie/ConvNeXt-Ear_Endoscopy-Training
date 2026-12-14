# Dataset Selection — Chuyển sang Kaggle Otoscopic Image Dataset

> **Trạng thái đã đối chiếu (2026-12-02, bổ sung G 2026-12-07):** run A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432; G dùng train `data/augmented_10k` và val/test MAD=1. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Cập nhật:** 2026-11-12
**Trạng thái:** THAY ĐỔI QUYẾT ĐỊNH — dataset chính đổi từ Figshare Ear Imagery sang Kaggle Otoscopic Image Dataset. **Số liệu quy mô đã sửa lại sau audit dihedral (xem mục 7): Kaggle không còn 2.244 ảnh sạch mà chỉ còn 412.**
Figshare giữ làm bộ **external validation**, không phải nguồn train chính. Ảnh test nằm ở `datasets/Figshare/Testing` (160 ảnh, 4 lớp); kết quả A–F theo MAD=1..6 nằm ở `logs/backup/figshare_all_mad_all_models.csv`.

---

## 0. ⚠️ Đọc trước — số liệu cũ trong tài liệu này đã SAI

Bản trước của tài liệu ghi Kaggle cho **2.244 ảnh sạch** và dùng con số đó để biện luận đổi dataset. Con số đó **sai** vì pipeline near-dup khi đó chỉ so **pixel thô**, không so qua 6 phép biến đổi dihedral. Dataset Kaggle thực chất chỉ có **484 ảnh gốc**, mỗi ảnh nhân thành 6 bản (identity / rot90 / rot180 / rot270 / hflip / vflip).

Sau khi sửa: **412 ảnh sạch**, không phải 2.244. Chi tiết đầy đủ ở [MetErrors/datasets.md mục 13](MetErrors/datasets.md#13-rò-rỉ-tầng-sâu-hơn-dataset-chỉ-có-484-ảnh-gốc-mỗi-ảnh-nhân-6-bản-dihedral).

## 1. Lý do đổi (đã sửa lại theo số đúng)

| Tiêu chí | Figshare Ear Imagery | Kaggle Otoscopic |
|---|---:|---:|
| File thô | 880 | 3.000 |
| Ảnh **gốc thực** | 811 (sau MD5) | **484** |
| Ảnh sạch sau cluster | 510 *(chưa audit dihedral)* | **412** |
| Lớp | 4 | 5 |
| Cân bằng lớp | lệch (52–193) | 69–95 sau làm sạch |
| Resolution | không đều | đồng nhất 500×500 |
| Nhãn xung đột trong nhóm gộp | 0 | 0 |

**Lý do đổi phải viết lại trung thực.** Hai lý do cũ — "2.244 ảnh sạch" và "đủ để bootstrap CI hẹp" — **không còn đúng**: 412 < 510, tức Kaggle *nhỏ hơn* Figshare sau làm sạch đúng. Lý do còn đứng vững:

1. **5 lớp thay vì 4**, thêm `Acute Otitis Media` (viêm tai giữa cấp) — lớp lâm sàng quan trọng nhất trong nhi khoa.
2. **Resolution đồng nhất 500×500** → không có artifact kích thước giữa các lớp (đã kiểm: 3000/3000 ảnh đều 500×500).
3. **Không có EXIF** ở cả 3000 ảnh (chỉ JFIF/DPI, giống nhau mọi lớp) → không có artifact thiết bị.
4. **Cân bằng lớp tốt hơn**: 69–95 ảnh/lớp so với 52–193 của Figshare.

**Điểm yếu phải nêu:** cỡ mẫu 412 là nhỏ. Không được khẳng định "gap baseline vs fusion đo được với độ tin cậy cao". Ngược lại — phải báo bootstrap CI và chấp nhận CI rộng.

> Ghi chú phương pháp: pipeline Figshare (510 ảnh) chạy trước khi phát hiện lỗi dihedral. **Chưa kiểm** liệu Figshare cũng có bản sao dihedral hay không. Nếu hội đồng hỏi, trả lời đúng: *"con số 510 của Figshare chưa được audit lại bằng phép so 6 biến đổi; chỉ con số Kaggle đã verify."*

## 2. Pipeline chuẩn bị dữ liệu

Script: [prepare_data_kaggle.py](file:///d:/Master%20Exers/Deep%20Learning/scripts/prepare_data_kaggle.py)

```
python scripts/prepare_data_kaggle.py --threshold 6.0 --out data/processed_kaggle_v2
python scripts/prepare_data_kaggle.py --threshold 4.0   # chặt hơn (ablation)
```

Các bước:

1. **MD5 dedupe:** 3000 → 2922 (bỏ 78 bản trùng byte).
2. **Near-dup union-find trên thumbnail 64×64 xám, MAD < 6.0, so qua CẢ 6 biến đổi dihedral**, lấy MAD nhỏ nhất cho mỗi cặp. Đây là bước quyết định: 2922 ảnh → **412 nhóm**.
3. **Gán nhãn nhóm theo ĐA SỐ.** Nhóm xung đột nhãn: 0.
4. **Split 70/15/15 tầng lớp THEO NHÓM** → 288 / 62 / 62.

## 3. Phân bố sau làm sạch (threshold 6.0, seed 42, `data/processed_kaggle_v2`)

| Split | AOM | Cerumen | COM | Myringo | Normal | Tổng |
|---|---:|---:|---:|---:|---:|---:|
| train | 61 | 66 | 63 | 48 | 50 | **288** |
| val | 13 | 14 | 14 | 10 | 11 | **62** |
| test | 13 | 15 | 13 | 11 | 10 | **62** |

Gộp mạnh nhất ở Cerumen (100 → 66) và Normal (100 → 50) do cụm 12 ảnh; AOM 87 → 61.

## 4. Bài học về Cửa sổ tìm kiếm Near-Duplicate (Lessons Learned)

- Thuật toán tìm ảnh gần trùng bắt buộc chạy trên **toàn bộ cặp ảnh trong cùng lớp**, không dùng cửa sổ chặn $k$ lân cận — frame cùng bệnh nhân có thể cách nhau hàng trăm chỉ số (`ci (1).jpg` vs `ci (598).jpg` cách 553 vị trí).
- **Quan trọng hơn:** phép so phải bất biến với **các phép biến đổi hình học có sẵn trong dataset**. So pixel thô bỏ sót 5/6 bản sao dihedral → leak 99.1% mà assert vẫn pass.
- **Assert chỉ mạnh bằng định nghĩa "trùng" mà nó dùng.** Muốn chứng minh sạch leak phải kiểm độc lập: so từng ảnh val/test với toàn bộ 6 biến đổi của toàn bộ train.

## 5. Ảnh hưởng lên đề tài

- Đề tài vẫn là **ConvNeXt-Tiny + fusion đa tỉ lệ**. Không đổi kiến trúc, không đổi A/B/C.
- Số lớp đổi 4 → 5. Model dùng `num_classes=len(classes)` → tự thích nghi.
- [dataset.py](file:///d:/Master%20Exers/Deep%20Learning/src/common/dataset.py) đọc env `OTOSCOPE_DATA_ROOT` (mặc định `data/processed_kaggle_v2/images` sau khi đổi tên tạm). Chạy lại Figshare: `$env:OTOSCOPE_DATA_ROOT="data/processed/images"`.
- Runs Figshare cũ đã chuyển sang `runs_figshare/`.

## 6. Rủi ro cần nêu trung thực trong báo cáo

1. **Cỡ mẫu nhỏ.** 412 ảnh, test 62 ảnh ≈ 12 ảnh/lớp. Một dự đoán sai = 1.6% macro-F1. **Bắt buộc bootstrap 95% CI**; không báo F1 điểm rời.
Figshare có paper PLOS ONE 2020 (Viscaino et al.) với ENT specialist validate → dùng làm external validation, không phải tập train chính.
3. **Dataset là ảnh dẫn xuất, không phải ảnh lâm sàng độc lập.** 484 ảnh gốc nhân 6 bản dihedral. Mọi con số "3000 ảnh" trong tài liệu cũ **phải bỏ**.
4. **Không cluster theo bệnh nhân.** Không có metadata bệnh nhân → cùng bệnh nhân khác phiên chụp vẫn có thể nằm khác split nếu MAD ≥ 6.0.
5. **16 cụm kích thước 12** có thể là 2 ảnh gốc bị gộp nhầm — cần soi tay.
Cần ablation MAD=4.0/8.0 đã được bổ sung bằng 6 ngưỡng 1..6; dùng `logs/backup/figshare_all_mad_all_models.csv`.
7. **AOM là lớp mới** không có trong Figshare. Thuộc phổ bệnh tai giữa → chấp nhận, nhưng ghi rõ trong mục "phạm vi".

## 7. Trả lời nhanh nếu thầy hỏi

> **"Sao đổi dataset?"** — Kaggle có 5 lớp thay vì 4, thêm AOM; resolution đồng nhất 500×500; không EXIF; cân bằng lớp tốt hơn. Sau làm sạch đúng chỉ còn 412 ảnh (không phải 2.244 như bản tài liệu cũ) — con số cũ sai vì pipeline cũ chỉ so pixel thô.

> **"F1 0.98 có phải overfit hay leak?"** — Là **leak**. Split cũ để 99.1% ảnh test có bản sao dihedral trong train. Đã sửa: split mới 288/62/62, verify 0 cặp leak ở MAD < 6.0 bằng phép kiểm độc lập.

> **"Kaggle không có paper gốc, sao dùng?"** — Dùng làm dataset chính vì 5 lớp + resolution đồng nhất; Figshare (có paper + ENT validate) dùng làm external validation 160 ảnh / 4 lớp. Kết quả Kaggle vẫn là kết quả chính; Figshare chỉ kiểm chứng tổng quát hoá.

> **"Near-dup xử lý thế nào?"** — MD5 → 2922; MAD trên thumbnail 64×64 **so qua 6 biến đổi dihedral**, lấy MAD nhỏ nhất, union-find → 412 nhóm; split theo nhóm. 0 nhóm xung đột nhãn, 0 cặp leak xuyên split.

> **"Độ tin cậy của split 70/15/15 ra sao so với 5-Fold?"** — Kết quả split 70/15/15 đạt Macro-F1 0.9121, hoàn toàn tương thích và nằm trong khoảng tin cậy của 5-Fold Cross Validation trên toàn bộ 404 cụm (Pooled Macro-F1 0.9096, Cluster 95% CI [0.8753, 0.9396]). Ta giữ 70/15/15 làm benchmark so sánh A/B/C để tiết kiệm thời gian tính toán và dùng 5-Fold làm bằng chứng cross-validation.




## Split dùng trong run artifacts hiện tại

`logs/01_preprocessing_and_split.log` ghi 3.000 ảnh sau xử lý, chia 2.100 train / 468 validation / 432 test tại `data/processed_kaggle/images`. Con số 412 ảnh và split 288/62/62 trong nội dung cũ mô tả một pipeline/dataset snapshot khác; không gán cho run hiện tại nếu chưa đối chiếu config và manifest. Dataset hiện có nhãn phân loại ảnh, không có chú giải vị trí tổn thương.

## Model G — dataset selection (2026-12-07)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G; chưa xác nhận ablation gate/no-JS.

- Không đổi dataset gốc. G dùng augment 10k chỉ cho train; MAD=1 val/test giữ nguyên để so sánh nội bộ.
- Figshare vẫn là external validation; artifact G MAD=1..6 nằm ở `logs/test/figshare_all_mad_all_models_test.csv`.
