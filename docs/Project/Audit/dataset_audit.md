# Dataset Audit — Đề tài 6 (ConvNeXt-Tiny + multi-scale fusion)

_Sinh tự động bởi `scripts/audit_dataset.py`_

## 1. Ear Imagery Database (Figshare 11886630)

- Tổng file: **880**
- Số ảnh duy nhất (MD5): **811**
- Kích thước ảnh: {(420, 380): 880}
- Mode màu: {'RGB': 880}

### Phân bố lớp (theo split có sẵn)

| Lớp | Training-validation | Testing | Tổng |
|---|---|---|---|
| Chronic otitis media | 180 | 40 | 220 |
| Earwax plug | 180 | 40 | 220 |
| Myringosclerosis | 180 | 40 | 220 |
| Normal | 180 | 40 | 220 |

### Trùng lặp chính xác (MD5)

- Nhóm trùng: **66**
- Nhóm trùng **xuyên split** (leak train↔test): **65**
- Số ảnh **test** bị leak sang train-val: **68** / 160 test
- Số ảnh duy nhất sau dedupe: **811**
- Phân bố lớp trong các nhóm leak: {'Chronic otitis media': 18, 'Earwax plug': 8, 'Myringosclerosis': 17, 'Normal': 22}

### Trùng lặp gần (dHash, Hamming ≤ 6)

- Cặp gần trùng (khác MD5): **1807**
- Trong đó **xuyên split**: **334**
  - d=0: Testing/Chronic otitis media/o17.jpg ↔ Testing/Chronic otitis media/o2.jpg
  - d=0: Testing/Chronic otitis media/o17.jpg ↔ Testing/Chronic otitis media/o38.jpg
  - d=0: Testing/Chronic otitis media/o17.jpg ↔ Training-validation/Chronic otitis media/o2.jpg
  - d=0: Testing/Chronic otitis media/o2.jpg ↔ Testing/Chronic otitis media/o38.jpg
  - d=0: Testing/Chronic otitis media/o2.jpg ↔ Training-validation/Chronic otitis media/o3.jpg
  - d=0: Testing/Chronic otitis media/o21.jpg ↔ Training-validation/Chronic otitis media/o156.jpg
  - d=0: Testing/Chronic otitis media/o27.jpg ↔ Training-validation/Chronic otitis media/o105.jpg
  - d=0: Testing/Chronic otitis media/o27.jpg ↔ Training-validation/Chronic otitis media/o25.jpg

## 2. ENTRep / Challenge@VNUHCM-US (bản public tải về)

- Bản ghi trong data.json: **566**
- Ảnh có trên đĩa: **566**
- Bản ghi thiếu ảnh: **0**
- Trường dữ liệu: `Classification, Description, DescriptionEN, Path, Type`
- Nhãn `Classification` (vị trí giải phẫu): {'vc-open': 80, 'nose-left': 180, 'ear-left': 45, 'vc-closed': 62, 'nose-right': 128, 'throat': 27, 'ear-right': 44}
- Nhãn `Type`: {'abnormal': 563, '': 3}

- Ảnh **vùng tai**: **89** — nhãn bệnh: {'abnormal': 88, '': 1}
- Kết luận: chỉ có nhãn vị trí giải phẫu + abnormal/normal, **không có nhãn 4 bệnh tai** → không dùng trực tiếp cho Đề tài 6.

## 3. Tóm tắt

```json
{
  "figshare": {
    "total": 880,
    "unique": 811,
    "exact_dup_groups": 66,
    "cross_split_groups": 65,
    "cross_split_test_images": 68,
    "near_pairs": 1807,
    "near_cross": 334,
    "per_class_unique": {
      "Chronic otitis media": 201,
      "Earwax plug": 212,
      "Myringosclerosis": 203,
      "Normal": 195
    }
  },
  "entrep": {
    "rows": 566,
    "images": 566,
    "missing": 0,
    "ear": 89
  }
}
```