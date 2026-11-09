# 🔍 AUDIT DATASET MỚI — Kiểm tra trùng lặp & rò rỉ (2026-11-03)

**Mục đích:** trước khi dùng bất kỳ dataset nào cho external validation hoặc mở rộng, phải biết chắc nó **không trùng** với bộ 510 ảnh sạch đang train/val/test, và các kho tải về có **trùng nhau không**.

**Phương pháp:** MD5 (exact) + MAD < 6.0 trên thumbnail 64×64 grayscale — **đúng metric và đúng ngưỡng** mà `scripts/prepare_data.py` của dự án đang dùng (không dùng dHash vì ảnh nội soi tai có vùng tròn đồng nhất → va chạm hash rất nhiều, không đáng tin).

---

## 1. Danh mục kho đã tải về

| Kho | Nguồn | Số ảnh | Nhãn |
|---|---|---|---|
| `chile.rar` | Ear Imagery Database (Figshare 11886630, Chile) | 880 | 4 lớp: COM / Earwax / Myringosclerosis / Normal (mỗi lớp 220) |
| `kpj.zip` | OtitisMediaKPJ (Kaggle) | 793 | 6 lớp |
| `merged.zip` | Tympanic Membrane Dataset | 956 | 9 lớp (aom 119, csom 63, earwax 140, tympanoskleros 28, otitisexterna 41, pseudoMembranes 11, earVentilationTube 16, foreignObjectEar 3, normal 535) |
| `fig_eardrum.zip` | eardrum.zip (Figshare, Van Akdamar Hospital, Thổ Nhĩ Kỳ) | 282 | 7 lớp (Normal 154, AOM 69, Earwax 21, OtitisEksterna 18, CSOM 14, Miringoskleroz 4, TympanostomyTubes 2) |
| `sumotosima.zip` | OCASD / Sumotosima | 500 | 5 lớp × 100 (AOM, Cerumen Impaction, COM, Myringosclerosis, Normal) |

**Lưu ý kỹ thuật:** `merged.zip` và `full.zip` là **spanned ZIP** (magic `50 4B 07 08`) → Python `zipfile` đọc hỏng ("Bad magic number"), phải dùng `tar -xf` (bsdtar) mới giải được. `full.zip` còn bị lỗi ở file `normal (533).png` → chỉ giải được 418/535 file normal.

---

## 2. Kết quả trùng lặp MD5 (exact)

| So sánh | Giao nhau | Nhận xét |
|---|---|---|
| `chile.rar` ↔ `datasets/FigShare` (đã có sẵn) | **811 / 811 = 100%** | **Trùng hoàn toàn.** Tải lại vô ích. |
| `kpj.zip` ↔ `datasets/Kaggle` (đã có sẵn) | **776 / 776 = 100%** | **Trùng hoàn toàn.** Tải lại vô ích. |
| `sumotosima.zip` ↔ `chile` | **400 / 500** | 4 lớp × 100 ảnh **giống hệt** Chile (cùng nguồn). Chỉ lớp **Acute Otitis Media (100 ảnh)** là mới. |
| `merged.zip` (tympanic) ↔ tất cả kho cũ | **0** | **Hoàn toàn mới.** |
| `fig_eardrum.zip` ↔ tất cả kho cũ (MD5) | **0** | Mới theo MD5 — nhưng xem mục 3. |

### Kiểm kê ảnh duy nhất sau dedupe (union toàn bộ các kho)

| Kho | Ảnh unique |
|---|---|
| Chile (Ear Imagery) | 811 |
| KPJ (Kaggle) | 776 |
| VNUHCM | 566 |
| tympanic_membrane | 955 |
| figEardrum | 282 |
| sumotosima (chỉ phần AOM mới) | 87 |
| **TỔNG** | **3.477 ảnh duy nhất** |

---

## 3. Kiểm tra near-duplicate (MAD ≤ 6) — phát hiện quan trọng

### 3.1. `fig_eardrum` nằm trọn trong `tympanic`

- `figEardrum → tympanic`: **282 / 282 ảnh** đều có bản near-dup (MAD ≤ 6).
- `tympanic → figEardrum`: 317 / 956 ảnh tìm thấy near-dup.
- Nhãn khớp hoàn toàn khi tìm được: normal↔Normal (162), aom↔AOM (74), earwax↔Earwax (22), otitisexterna↔OtitisEksterna (22), csom↔CSOM (19), tympanoskleros↔Miringoskleroz (5), earVentilationTube↔TympanostomyTubes (2).

→ **Không dùng `fig_eardrum` làm external validation** nếu train trên `tympanic`. Hai kho này là **cùng dữ liệu, khác định dạng/nén** (PNG vs JPG, khác tên file). Dùng đồng thời = leak.

### 3.2. Bộ 510 ảnh sạch vs các kho ứng viên external

| Kho ứng viên | Số ảnh 510 bị leak (MAD ≤ 6) | min-MAD p50 |
|---|---|---|
| `tympanic` | **0 / 510** | 38.28 |
| `figEardrum` | **0 / 510** | 39.21 |
| `KPJ` | **0 / 510** | 35.63 |
| `VNUHCM` | **0 / 510** | 46.39 |
| `sumotosima` | **284 / 510** ⚠️ | 0.00 |

- `sumotosima` leak vì 400 ảnh của nó **chính là** ảnh Chile đã nằm trong bộ 510 sạch (đúng MD5 và MAD=0.00) → **loại**.
- Kiểm tra nhãn của bộ 510 so với Chile gốc: **0 xung đột nhãn** (Earwax↔Earwax 173, COM↔COM 135, Normal↔Normal 107, Myringosclerosis↔Myringosclerosis 95).

### 3.3. Near-dup nội bộ mỗi kho (MAD ≤ 6)

| Kho | n | near-pairs nội bộ |
|---|---|---|
| tympanic | 956 | 4 |
| figEardrum | 282 | 0 |
| KPJ | 793 | 9 |
| sumotosima | 500 | 9 |

→ Gần như sạch, không cần dedupe thêm.

---

## 4. VNUHCM — không dùng được cho bài toán này

`Challenge@VNUHCM-US` (566 ảnh) là dataset **ENT đa vùng**, nhãn `Classification`:
`nose-left` 180, `nose-right` 128, `vc-open` 80, `vc-closed` 62, `ear-left` 45, `ear-right` 44, `throat` 27.

→ Chỉ **89/566 ảnh là tai**; còn lại là mũi, thanh quản, họng. Nhãn là **vị trí giải phẫu**, không phải bệnh lý tai → **không map được sang 4 lớp đề tài**. Loại.

---

## 5. Kết luận & khuyến nghị

**Bộ dữ liệu dùng được cho external validation (không leak với 510 ảnh sạch):**

| Hạng | Kho | Quy mô sau map 4 lớp | Nguồn | Lý do |
|---|---|---|---|---|
| 🥇 | **tympanic_membrane** (956) | ~800+ (aom→? , csom→COM, earwax→Earwax, tympanoskleros→Myringosclerosis, normal→Normal) | GitHub tympanic membrane dataset | Sạch, 9 lớp → map được, nghiên cứu có thể dùng làm external test **mạnh nhất** (chỉ cần map 4 lớp) |
| 🥈 | **KPJ** (776 unique) | ~500 (AOM→không có trong 4 lớp → loại; CAOM/CIOM/COMC→COM, OME→không map, normal→Normal) | Kaggle, KPJ Healthcare Malaysia, ENT gán nhãn | Sạch, thu thập lâm sàng, **không leak** |
| 🥉 | **figEardrum** (282) | ~250 | Figshare (Thổ Nhĩ Kỳ) | Sạch, nhưng **trùng với tympanic** → chỉ dùng nếu không dùng tympanic |
| ❌ | sumotosima | — | — | 80% trùng Chile |
| ❌ | VNUHCM | — | — | Đa vùng, nhãn vị trí |
| ❌ | chile.rar, kpj.zip | — | — | Đã có sẵn, trùng 100% |

**Chiến lược đề xuất:** dùng **tympanic (956)** làm tập external validation chính, giữ **KPJ** làm tập thứ hai, và **figEardrum** làm tập thứ ba **nếu** không dùng tympanic — hoặc dùng cả hai nhưng **loại trùng** (union-find) trước khi chia.

**Việc còn lại:** viết script map nhãn 4 lớp cho từng kho + dedupe union trước khi chạy external eval.

---

## Ghi chú kỹ thuật cho lần sau

- `zipfile` Python **không đọc được spanned ZIP** (magic `50 4B 07 08`) → dùng `tar -xf` (bsdtar của Windows).
- **Đừng dùng dHash** cho ảnh nội soi tai: vùng tròn đồng nhất gây va chạm hàng loạt (hamming ≤ 6 cho ~2690 cặp giữa tympanic và figEardrum, trong khi đúng ra chỉ ~317 cặp thật). Dùng MAD trên grayscale 64×64 như dự án.
- `full.zip` hỏng 1 entry (`normal (533).png`) → 417/535 file normal, dùng `merged.zip` (giải được đủ 956).
