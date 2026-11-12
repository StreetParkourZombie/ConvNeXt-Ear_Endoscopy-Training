# 🐛 PROBLEMS MET & SOLUTIONS — DATASETS

**Cập nhật:** 2026-11-12 00:10 GMT+7

Các vấn đề gặp phải khi xử lý dataset + cách giải quyết.

---

## 1. Figshare split sẵn bị LEAK train/test

- **Vấn đề:** 65 nhóm ảnh trùng MD5 xuyên qua `Training-validation` và `Testing` (68/160 ảnh test lặp trong train-val). Dùng nguyên = data leakage.
- **Giải pháp:** không tin split sẵn; tự MD5 dedupe + cluster near-dup + split theo nhóm (`scripts/prepare_data.py`).
- **Kết quả:** 510 ảnh sạch, 0 nhóm xuyên split.

## 2. Near-duplicate cùng bệnh nhân (nhiều frame/video)

- **Vấn đề:** 122 nhóm ảnh gần giống (MAD<6) — cùng bệnh nhân quay nhiều frame; random split sẽ để chúng rải cả train/test.
- **Giải pháp:** cluster bằng MAD trên thumbnail 64×64; mỗi nhóm giữ 1 đại diện; split theo nhóm.
- **Kết quả:** không còn ảnh cùng nhóm nằm 2 split; xung đột nhãn = 0.

## 3. ENTRep không có nhãn bệnh tai

- **Vấn đề:** Challenge@VNUHCM-US (566 ảnh) chỉ có `Classification` = vị trí giải phẫu (ear-left/right, nose, vc, throat) + `Type` = abnormal/normal — **thiếu 4 nhãn bệnh**.
- **Giải pháp:** loại khỏi pipeline chính; giữ làm tài liệu tham khảo.

## 4. Tên file trùng giữa 2 nguồn (Testing vs Training-validation)

- **Vấn đề:** ví dụ `o1.jpg` tồn tại ở cả `Testing/Chronic otitis media/` lẫn `Training-validation/Chronic otitis media/` — copy flat sẽ đè file.
- **Giải pháp:** đổi tên `<idx>_<tên gốc>` + copy vào cấu trúc `split/class/` (ImageFolder).
- **Kết quả:** 510 file unique, không đè, đúng chuẩn ImageFolder.

## 5. data.json ENTRep encode UTF-8 + console cp1252

- **Vấn đề:** in JSON có ký tự tiếng Việt ra PowerShell → `UnicodeEncodeError: 'charmap'`.
- **Giải pháp:** set `$env:PYTHONIOENCODING="utf-8"` trước khi chạy, hoặc ghi thẳng ra file.

## 6. ImageFolder cần cấu trúc split/class/ (bug bản đầu)

- **Vấn đề:** bản đầu copy ảnh flat vào `split/` → ImageFolder chỉ thấy 1 class.
- **Giải pháp:** copy vào `split/<class>/`.

## 7. PIL đọc nhanh 880 ảnh

- **Vấn đề:** audit lần đầu mở từng ảnh kiểm size/mode khá chậm.
- **Giải pháp:** chỉ mở ảnh unique sau MD5; thumbnail 64×64 cho clustering (nhanh, đủ độ nhạy).

## 8. Jupyter kernel cwd = `C:\` làm script audit fail

- **Vấn đề:** chạy `01_dataset_audit.ipynb` — kernel khởi động với cwd `C:\` → gọi `!python scripts/...` và `Path.cwd()` tìm root fail → `The system cannot find the path specified`.
- **Giải pháp:** notebook dùng path tuyệt đối `{ROOT.as_posix()}/scripts/...` + hardcoded fallback `ROOT = Path(r"D:\Master Exers\Deep Learning")` nếu không thấy `src/`.
- **Kết quả:** notebook chạy được dù VS Code mở kernel từ đâu.

## 9. `scripts/audit_dataset.py` in tiếng Việt crash trên console

- **Vấn đề:** print ký tự tiếng Việt → stdout Windows cp1252 → `UnicodeEncodeError`.
- **Giải pháp:** `sys.stdout.reconfigure(encoding="utf-8")` đầu script (đã patch).

## 10. Mất thư mục `data/processed_kaggle` do xóa nhầm

- **Vấn đề:** Khi thư mục dữ liệu đã qua tiền xử lý bị xóa, notebook báo lỗi `AssertionError: Không tìm thấy thư mục dataset`.
- **Giải pháp:** Bổ sung cơ chế dò tìm đa điểm `DATA_CANDIDATES` trong notebook (ưu tiên `processed_kaggle`, tự động fallback sang dataset thô tại `datasets/Kaggle/Otoscopic Image Dataset` hoặc `data/raw_kaggle`). Đồng thời notebook tiền xử lý có code xuất vật lý `shutil.copy2` tự tái tạo cây thư mục split.

## 11. Quy tắc Augmentation chuyên biệt cho ảnh màng nhĩ tai

- **Vấn đề:** Lật dọc (Vertical Flip) ảnh nội soi tai làm đảo lộn cấu trúc giải phẫu trên/dưới của cán búa (malleus handle) và tam giác sáng (cone of light), làm mô hình học sai tri thức y khoa.
- **Giải pháp:** Chỉ áp dụng xoay nhẹ (±12°), lật ngang (RandomHorizontalFlip p=0.5), điều chỉnh nhẹ độ sáng/tương phản (ColorJitter 0.2). Đồng thời áp dụng kiểm tra Idempotency (kiểm tra nếu đã đủ 10.000 ảnh thì bỏ qua để tránh sinh trùng lặp tốn tài nguyên).

## 12. Lỗi rò rỉ dữ liệu xuyên split (Cross-Split Data Leakage) do cửa sổ 40 trong Near-Duplicate Search

> ⚠️ **Đã bị vượt qua bởi mục 13.** Mục này chỉ sửa lỗi *cửa sổ tìm kiếm*; nó vẫn so **pixel thô**, nên bỏ sót 5/6 bản sao dihedral của cùng một ảnh. Assert "zero-leakage" ở bước 3 của mục này **pass nhưng rỗng** — xem mục 13. Đọc mục 13 trước khi tin bất kỳ con số leakage nào.

- **Vấn đề:** 
  - Mô hình đạt Val F1 và Test F1 cao bất thường (~0.99 - 1.00) ở 3 lớp `Acute Otitis Media`, `Cerumen Impaction`, `Chronic Otitis Media` dù huấn luyện *from scratch*.
  - Kiểm tra tương đồng thị giác chéo giữa các tập phát hiện **64 cặp ảnh gần trùng** (MAD < 6.0) giữa Train và Val, và **49 cặp** giữa Train và Test.
  - Điển hình: `ci (598).jpg` (Train) và `ci (1).jpg` (Val) có độ sai khác pixel MAD chỉ là 2.67 (cùng một bệnh nhân/cảnh chụp).
  - **Nguyên nhân gốc:** Ở Bước 3 của notebook tiền xử lý, thuật toán tìm ảnh gần trùng dùng cửa sổ chặn `min(i + 40, n)` trên giả định các ảnh cùng bệnh nhân sẽ nằm kề nhau theo tên file sau khi sắp xếp. Tuy nhiên, `ci (1).jpg` nằm ở vị trí index 0 còn `ci (598).jpg` ở index 553 (khoảng cách 553 > 40), khiến hai ảnh này không bao giờ được so sánh với nhau. Union-Find không gom chúng chung cụm, dẫn đến một ảnh bị gán vào Train và một ảnh rơi vào Val.
- **Giải pháp:**
  1. Loại bỏ cửa sổ chặn 40: quét toàn bộ các cặp ảnh trong cùng lớp ($O(n^2)$ cho từng lớp). Với mỗi lớp tối đa 600 ảnh, việc so sánh toàn bộ ma trận thumbnail 64×64 chỉ mất dưới 3 giây qua vectorized broadcasting của NumPy.
  2. Bổ sung cơ chế **Stratified Group Split theo từng lớp** để đảm bảo tỷ lệ phân chia 70/15/15 đồng đều cho mọi lớp bệnh lý, tránh hiện tượng lệch tỷ lệ do bốc thăm cụm thuần ngẫu nhiên.
  3. Thêm assert/kiểm định chéo tự động MAD giữa các tập sau khi chia: cảnh báo ngay lập tức nếu còn tồn tại bất kỳ cặp ảnh nào có MAD < 6.0 xuyên tập.

## 13. Rò rỉ tầng sâu hơn: dataset chỉ có 484 ảnh gốc, mỗi ảnh nhân 6 bản dihedral

> Trạng thái: **đã sửa trong code, chưa tái sinh `data/processed_kaggle`.** Split sạch đã verify ở `data/processed_kaggle_v2`; cây `data/processed_kaggle` hiện vẫn là split cũ còn leak.

### 13.1 Phát hiện

Raw `datasets/Kaggle/Otoscopic Image Dataset` có 3000 file nhưng **chỉ 484 ảnh gốc**. Mỗi ảnh gốc xuất hiện đúng **6 lần** dưới 6 phép biến đổi dihedral:

| Biến đổi | Công thức |
|---|---|
| identity | `a` |
| rot90 | `np.rot90(a, 1)` |
| rot180 | `np.rot90(a, 2)` |
| rot270 | `np.rot90(a, 3)` |
| hflip | `a[:, ::-1]` |
| vflip | `a[::-1, :]` |

Quy luật chỉ số: ảnh gốc tại `n`, bản sao tại `n+100`, `n+200`, `n+300`, `n+400`, `n+500` (600 chỉ số / lớp = 100 gốc × 6 biến đổi). Hệ số phình: **3000 / 484 = 6.20×**.

Số ảnh gốc theo lớp: AOM 87, Cerumen 100, COM 98, Myringosclerosis 99, Normal 100.

Kiểm chứng ở resolution gốc 500×500, cụm `aom (17)`:

| File | Split cũ | Biến đổi | MAD |
|---|---|---|---:|
| `aom (17).jpg` | train | identity | 0.000 |
| `aom (106).jpg` | train | rot90 | 0.552 |
| `aom (217).jpg` | **test** | rot180 | 0.625 |
| `aom (317).jpg` | train | rot270 | 0.554 |
| `aom (417).jpg` | **test** | hflip | 0.550 |
| `aom (517).jpg` | train | vflip | 0.555 |

MAD ~0.55 không phải 0 vì nén JPEG không giao hoán với phép xoay/lật.

### 13.2 Mức độ leak của split cũ (`data/processed_kaggle`)

| Chỉ số | Giá trị |
|---|---:|
| Cụm ảnh gốc bị rải >1 split | 421 / 484 (87.0%) |
| Ảnh **test** có bản sao dihedral trong train | 441 / 445 (**99.1%**) |
| Ảnh **val** có bản sao dihedral trong train | 453 / 455 (**99.6%**) |
| Ảnh test thực sự độc lập | **4** |
| Ảnh val thực sự độc lập | **2** |
| Tổ hợp cụm | `test+train+val` 179, `train+val` 126, `test+train` 115, `test+val` 1 |

Kiểm lại trên cây đang nằm trên đĩa (đếm theo `index % 100`): 500 cụm, **441 cụm rải nhiều split**, **445/445 (100%) ảnh test có bản sao ở train**. Khớp với ước lượng 99.1% ở trên.

### 13.3 Vì sao assert "zero-leakage" của mục 12 vẫn pass

Assert ở bước 4.4 chỉ duyệt danh sách `near_dup_pairs`, mà danh sách đó do **cùng một phép so pixel thô** sinh ra. Bản `rot180`/`hflip`/`vflip` lệch 180° hoặc lật gương so với bản gốc, nên MAD pixel thô rất lớn → không vào `near_dup_pairs` → không vào Union-Find → assert `leak_count == 0` **đúng nhưng vô nghĩa**.

**Bài học:** assert chỉ mạnh bằng định nghĩa "trùng" mà nó dùng. Muốn chứng minh sạch leak phải kiểm **độc lập** với thuật toán cluster — so từng ảnh val/test với **toàn bộ 6 biến đổi của toàn bộ train**.

### 13.4 Vì sao F1 = 0.9886 không phải overfit mà là leak

1. Đường hội tụ **mượt** (0.34 → 0.99 qua 26 epoch), không có cú nhảy epoch 1 — đây chính là lý do audit trước bị lừa. Leak kiểu này không tạo spike vì bản `rot180` của ảnh train trông "khác" với model đang học.
2. Run trên split leak `a_42_baseline_seed42` **có** signature cổ điển: ep1 val_f1 0.9054, ep2 0.9849, train acc 100% từ ep10.
3. Chỉ 5 dự đoán sai / 445 ảnh test: 3× COM→Normal, 1× Myringosclerosis→Normal, 1× Normal→Myringosclerosis — toàn cặp khó về lâm sàng, dấu hiệu model đang nhận ra ảnh chứ không suy luận.

### 13.5 Cách sửa (đã commit `4b91c93`)

`scripts/prepare_data_kaggle.py`:
- Thêm dict `DIHEDRAL` (6 lambda) + helper `dihedral_variants()`.
- Thay vòng lặp near-dup Python O(N²) bằng bản **block-vectorized NumPy** (`BLOCK = 200`): tính `MAD = sqrt(max(d2, 0)) / 64` cho **cả 6 biến đổi** rồi lấy `np.minimum`, sau đó Union-Find trên các cặp `j > i` có `best < th`.
- Dùng hằng đẳng thức `d2 = |a|² + |b|² − 2ab` để tránh broadcast 3 chiều → nhanh hơn nhiều bậc, chạy ~1 phút thay vì >10 phút.

`scripts/generate_jupiter_notebooks.py` (notebook 01): thay cell 3.2 bằng logic tương đương — `DIHEDRAL`, `MAD_THRESHOLD = 6.0`, `pair_transform` lưu lại biến đổi khớp nhất, variant của từng lớp tính trước 1 lần, vòng lặp block tính `best`/`best_tf` bằng `np.minimum`, in phân bố biến đổi.

### 13.6 Kết quả verify `data/processed_kaggle_v2`

```
raw: 3000 | md5 unique: 2922
sau dedupe MD5: 2922 (bỏ 78 bản trùng byte)
near-dup (MAD<6.0): 412 nhóm, 2922 ảnh
mục sau khi gộp nhóm: 412 | nhóm xung đột nhãn: 0
{'train': 288, 'val': 62, 'test': 62}
```

Kiểm tra độc lập (mỗi ảnh val/test so với **cả 6 biến đổi** của toàn bộ train, grayscale 128×128):

| split | n | leak MAD<1 | leak MAD<2 | leak MAD<6 | min MAD | p05 |
|---|---:|---:|---:|---:|---:|---:|
| val | 62 | 0 | 0 | 0 | 6.90 | 8.03 |
| test | 62 | 0 | 0 | 0 | 6.31 | 7.20 |

Trùng MD5 xuyên split: **0**. Tổng nhóm trùng MD5: 0.

Phân bố lớp v2:

| Class | train | val | test | total |
|---|---:|---:|---:|---:|
| Acute Otitis Media | 61 | 13 | 13 | 87 |
| Cerumen Impaction | 66 | 14 | 15 | 95 |
| Chronic Otitis Media | 63 | 14 | 13 | 90 |
| Myringosclerosis | 48 | 10 | 11 | 69 |
| Normal | 50 | 11 | 10 | 71 |
| **Tổng** | **288** | **62** | **62** | **412** |

### 13.7 Hệ quả bắt buộc với mọi kết quả cũ

- Mọi run sinh từ `data/processed_kaggle` cũ (kể cả `a_42_local_jupyter_a` 30 epoch, Val Macro-F1 0.98–0.99) **không dùng làm kết quả chính**. Phải archive sang `runs/_archive_leaky_split/`.
- `logs/05_compare_runs.log` trộn run split leak với run split sạch → bảng benchmark hiện tại **sai**. Phải ghi rõ split version từng dòng hoặc tái sinh sau khi archive.
- Dataset sạch chỉ còn **412 ảnh (288 train / 62 test)**. Test 62 ảnh ≈ 12 ảnh/lớp → 1 dự đoán sai = 1.6% macro-F1. **Bắt buộc báo bootstrap 95% CI**, không báo F1 điểm rời.
- `splits.csv` cột `group` là root Union-Find trên pixel thô; cần thêm cột `dihedral_cluster` để truy vết cụm 6 biến đổi.

### 13.8 Rủi ro còn lại (nêu trung thực trong báo cáo)

1. Không có metadata bệnh nhân → ảnh cùng bệnh nhân khác phiên chụp vẫn có thể nằm dưới ngưỡng MAD 6.0 và lọt khác split.
2. 16 cụm kích thước 12 (thay vì 6) có thể là **2 ảnh gốc bị gộp nhầm** — cần soi tay.
3. Ngưỡng MAD 6.0 là lựa chọn, chưa chứng minh độc lập ngưỡng. Cần ablation tại 4.0 và 8.0 để chứng minh kết luận không phụ thuộc ngưỡng.
4. Mẫu test nhỏ (62) → khoảng tin cậy rộng; không được khẳng định "fusion tốt hơn baseline" nếu CI chồng lấn.

---

## 14. Kiểm chứng 5-Fold Stratified Group K-Fold & Quyết định Split

**Cập nhật:** 2026-11-12 20:15 GMT+7

### 14.1 Kết quả kiểm định 5-Fold Cross Validation trên 3.000 ảnh (404 cụm dihedral)
- Đã chạy đủ 5 folds cho ConvNeXt Baseline (Model A) from scratch trên `data/folds/fold{1..5}` (`scripts/build_kfold.py` và `scripts/run_kfold.py`):
  - Fold 1: Test Macro-F1 = 0.9372 (n=546)
  - Fold 2: Test Macro-F1 = 0.9325 (n=648)
  - Fold 3: Test Macro-F1 = 0.9309 (n=648)
  - Fold 4: Test Macro-F1 = 0.9076 (n=558)
  - Fold 5: Test Macro-F1 = 0.8324 (n=600)
- **Tổng hợp 5-Fold:**
  - Macro-F1 trung bình từng fold: **0.9081 ± 0.0438**
  - Pooled (toàn bộ 3.000 mẫu được test đúng 1 lần): Accuracy = **0.9100**, Macro-F1 = **0.9096**
  - **Cluster Bootstrap 95% CI** (trên 404 cụm độc lập): **[0.8753, 0.9396]**
  - Naive 95% CI (không tính cụm): [0.8993, 0.9195]

### 14.2 Quyết định thực nghiệm
- Kết quả split 70/15/15 sạch (clean split: Test Acc 0.9167, Macro-F1 0.9121) hoàn toàn nằm trọn trong khoảng tin cậy của 5-fold (`0.9096`, 95% CI `[0.8753, 0.9396]`).
- Do đó, giữ split 70/15/15 làm luồng thực nghiệm chính cho cả Model B và Model C để tối ưu hóa thời gian tính toán (~20-25 phút/model thay vì 2.5 tiếng nếu chạy 5-fold), đồng thời dùng số liệu 5-Fold của Model A làm bằng chứng cross-validation cho tính ổn định của mô hình.

