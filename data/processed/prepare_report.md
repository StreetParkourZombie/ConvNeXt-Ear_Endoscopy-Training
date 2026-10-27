# Prepare Data Report — Ear Imagery Database (Figshare)

- Đầu vào: `D:\Master Exers\Deep Learning\datasets\FigShare\data\Datos` (880 file, 4 lớp)
- **Dedupe chính xác (MD5):** 880 → 811 ảnh unique
- **Near-duplicate (MAD<6.0 trên 64x64):** 122 nhóm, 423 ảnh
- Xung đột nhãn trong nhóm near-dup: 0
- **Số mẫu sạch cuối:** 510 (1 đại diện / nhóm)
- Split theo **nhóm near-dup** (không leak giữa train/val/test): 70/15/15 tầng lớp
- Seed: 42

| Split | Chronic otitis media | Earwax plug | Myringosclerosis | Normal | Tổng |
|---|---:|---:|---:|---:|---:|
| train | 94 | 121 | 66 | 75 | 356 |
| val | 20 | 26 | 14 | 16 | 76 |
| test | 21 | 26 | 15 | 16 | 78 |

- Tổng train/val/test (tỷ lệ):
  - 356 / 76 / 78 (69.8% / 14.9% / 15.3%)

> ⚠️ Vẫn còn nguy cơ: ảnh cùng bệnh nhân/video khác nhau trong cùng nhóm MAD<6 (cluster theo ảnh không biết bệnh nhân). Nếu cần chặt hơn, nâng threshold hoặc kiểm thủ công.