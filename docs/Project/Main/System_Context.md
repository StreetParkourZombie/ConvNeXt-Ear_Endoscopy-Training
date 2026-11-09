# 🏥 SYSTEM CONTEXT — ĐỀ TÀI 6: CONVNEXT-TINY + MULTI-SCALE FEATURE FUSION

**Môn:** IT252DLNA — Học sâu và ứng dụng (Thạc sĩ CNTT HUFLIT)
**Học viên:** Trần Khôi Nguyên (MIT26004)
**Cập nhật:** 2026-10-27 11:30 GMT+7

---

## 1. Tổng quan

Đồ án phân loại **ảnh nội soi tai** (otoscopy) thành 4 lớp bệnh lý bằng mạng **ConvNeXt-Tiny** pretrained, cải tiến bằng **hợp nhất đặc trưng đa tỉ lệ** (multi-scale feature fusion).

- **Bài toán:** Phân loại ảnh y khoa 4 lớp: `Normal`, `Earwax plug`, `Myringosclerosis`, `Chronic otitis media`.
- **Mô hình gốc:** ConvNeXt-Tiny (ImageNet pretrained, timm 1.0.30).
- **Cải tiến:** Lấy đặc trưng từ **3 stage cuối** (stage 2, 3, 4) của backbone → GAP → LayerNorm → chiếu → hợp nhất → classifier.
- **Câu hỏi nghiên cứu:** Hợp nhất đặc trưng nông + sâu có giúp phân biệt dấu hiệu nội soi tai tốt hơn đặc trưng tầng cuối không?

## 2. Workflow

```
data/processed/images/{train,val,test}/<class>/
        │
        ▼
src/common/{dataset,transforms,metrics}.py
        │
        ▼
src/models/{baseline,concat_fusion,weighted_fusion}.py
        │
        ▼
src/train.py ───► runs/<model>_<seed>/best.pt + last.pt + history.json + progress.json
        │
        ▼
src/evaluate.py ──► runs/<model>_<seed>/test_result.json
        │
        ▼
docs/Project/Main/Report/  (báo cáo giữa kỳ / cuối kỳ)
```

## 3. Dataset specs

| Hạng mục | Giá trị |
|---|---|
| Nguồn | Figshare — Ear Imagery Database (880 ảnh gốc) |
| Lớp | 4: Chronic otitis media / Earwax plug / Myringosclerosis / Normal |
| Sau audit + dedupe | **510 ảnh sạch** (1 đại diện/nhóm near-dup) |
| Split | train 356 / val 76 / test 78 (70/15/15, theo nhóm, chống leak) |
| Kích thước ảnh | 420×380 (resize về 224×224 khi train) |
| Augmentation | RandomResizedCrop, Flip, Rotate 12°, ColorJitter |

## 4. Key changes (so với hướng ban đầu từ ChatGPT)

| # | Thay đổi | Lý do |
|---|---|---|
| 1 | **Không dùng split sẵn của Figshare** (train-val/test) | Test gốc bị trùng ảnh với train-val (68/160 ảnh leak) |
| 2 | Thêm bước **dedupe + cluster near-dup** | 66 nhóm trùng MD5, 122 nhóm near-dup (cùng bệnh nhân/video) |
| 3 | Split **theo nhóm near-dup** 70/15/15 | Chống rò rỉ dữ liệu giữa train/val/test |
| 4 | ENTRep dataset **không dùng** | Chỉ có nhãn vị trí giải phẫu + abnormal/normal, thiếu 4 nhãn bệnh |
| 5 | Dùng **Python 3.11 venv + torch 2.11 cu128** | Python 3.14 hệ thống không hỗ trợ torch; GPU RTX 4050 6GB |
| 6 | Notebook kernel **`venv-dl`** + root fallback cứng | VS Code mở kernel với cwd `C:\` → lỗi path; fallback cứng `D:\Master Exers\Deep Learning` giúp notebook chạy ổn định |
| 7 | Merge 2 lịch sử git by `--allow-unrelated-histories` | GitHub tạo initial commit `LICENSE` không chung tổ tiên với local → pull merge thay vì force push (chi tiết MetErrors/io.md #8) |

## 5. Status

| Hạng mục | Trạng thái |
|---|---|
| Dataset audit | ✅ Xong — `docs/Project/Audit/dataset_audit.md` |
| Dataset prep | ✅ Xong — 510 ảnh, `data/processed/` |
| Environment | ✅ Xong — venv 3.11 + torch cu128 + timm |
| Code pipeline | ✅ Xong — 3 models + train/evaluate |
| Train A (baseline) | ✅ Xong — val F1 0.9495 @ ep4, test F1 0.9190 |
| Train B (concat) | ✅ Xong — val F1 0.9321, test F1 0.9838 |
| Train C (weighted) | ✅ Xong — val F1 0.9495 @ ep7, test F1 0.9838 |
| Evaluate + report | 🔄 Evaluate xong; report đang viết |
| Push GitHub | ✅ Xong — repo public, branch `main` + LICENSE |

## 6. Rules & conventions

- **Checkpoint** chọn theo **val macro-F1** (không đụng test khi train).
- **Test chỉ dùng 1 lần cuối cùng** để đánh giá.
- 3 thí nghiệm dùng **chung** dataset, aug, scheduler, epoch → chỉ khác kiến trúc fusion.
- Báo cáo **trung thực** cả trường hợp cải thiện lẫn không cải thiện.

## 7. Project references

- `docs/Project/About/Đăng kí đề tài.xlsx` — danh sách đề tài lớp
- `docs/Project/Conversations/GPT_Chat_1.md` — trao đổi với ChatGPT
- `docs/Project/Plan/PLAN.md` — plan chi tiết
- `docs/Project/Audit/dataset_audit.md` — audit dataset
- `datasets/References.md` — danh sách dataset tham khảo
