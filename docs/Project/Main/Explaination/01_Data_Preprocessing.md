# 01 — DATA PREPROCESSING

**Cập nhật:** 2026-10-26 00:30 GMT+7

## 🎯 Mục tiêu

Biến 880 ảnh Figshare thô thành dataset sạch, split không rò rỉ dữ liệu (data leakage).

## TỔNG QUAN NGUỒN

| Dataset | Ảnh | Lớp | Dùng? |
|---|---|---|---|
| Figshare Ear Imagery | 880 | 4 lớp bệnh tai | ✅ Chính |
| ENTRep VNUHCM-US | 566 | vị trí giải phẫu + abnormal/normal | ❌ Không (thiếu nhãn bệnh) |

## BƯỚC 1: AUDIT — PHÁT HIỆN LEAK

Chạy `scripts/audit_dataset.py` → `docs/Project/Audit/dataset_audit.md`:

| Phát hiện | Số liệu |
|---|---|
| Ảnh trùng chính xác (MD5) | 66 nhóm |
| Nhóm trùng **xuyên split** (train-val ↔ test) | **65 nhóm** |
| Ảnh test gốc bị lẫn vào train-val | **68 / 160** |
| Near-duplicate (MAD<6, 64×64) | 122 nhóm / 423 ảnh |
| Xung đột nhãn trong nhóm near-dup | 0 ✅ |

**Kết luận:** không dùng split sẵn của Figshare; phải tự dedupe + split.

## BƯỚC 2: DEDUPE + CLUSTER

Chạy `scripts/prepare_data.py`:

1. **MD5 dedupe:** 880 → 811 ảnh unique.
2. **Near-dup clustering:** mỗi ảnh → thumbnail 64×64 grayscale → mean abs diff (MAD).
   - MAD < 6.0 → cùng nhóm (cùng bệnh nhân/video, khác frame).
   - 122 nhóm, 423 ảnh bị gom; **không xung đột nhãn**.
3. **Chọn đại diện:** ưu tiên ảnh từ Training-validation (giữ tối đa dữ liệu) → **510 ảnh sạch**.

## BƯỚC 3: SPLIT THEO NHÓM (CHỐNG LEAK)

- Gom ảnh near-dup thành **group** → split **theo group** (cả nhóm vào cùng 1 split).
- Tỷ lệ 70/15/15, tầng lớp, seed 42.

| Split | Chronic otitis media | Earwax plug | Myringosclerosis | Normal | Tổng |
|---|---:|---:|---:|---:|---:|
| train | 94 | 121 | 66 | 75 | 356 |
| val | 20 | 26 | 14 | 16 | 76 |
| test | 21 | 26 | 15 | 16 | 78 |

## BƯỚC 4: OUTPUT

```
data/processed/
├── images/{train,val,test}/<class>/*.jpg   # ImageFolder
├── splits.csv        # split,class,file,src_split,group
└── prepare_report.md # báo cáo
```

- `src_split` ghi chú ảnh gốc thuộc train-val hay test của Figshare → cho phép thí nghiệm phụ "đánh giá trên test gốc" nếu cần.
- Tên file đổi thành `<idx>_<tên gốc>` để tránh trùng giữa 2 nguồn.

## KEY METRICS

- 880 → 510 ảnh sạch (−42%)
- 0 ảnh trùng trong cùng split; 0 nhóm xuyên split
- Mất dữ liệu có chủ đích: đổi lấy **tính hợp lệ của thực nghiệm** (chống bị chê leak khi chấm điểm)