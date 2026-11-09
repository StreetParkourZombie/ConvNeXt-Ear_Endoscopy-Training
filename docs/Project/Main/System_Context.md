# 🏥 SYSTEM CONTEXT — ĐỀ TÀI 6: CONVNEXT-TINY + MULTI-SCALE FEATURE FUSION

**Môn:** IT252DLNA — Học sâu và ứng dụng (Thạc sĩ CNTT HUFLIT)
**Học viên:** Trần Khôi Nguyên (MIT26004)
**Cập nhật:** 2026-10-27 11:30 GMT+7

---

Đồ án phân loại **ảnh nội soi tai** thành 5 lớp bằng mạng **ConvNeXt-Tiny** pretrained, cải tiến bằng **hợp nhất đặc trưng đa tỉ lệ**.

- **Bài toán:** Phân loại 5 lớp: `Acute Otitis Media`, `Cerumen Impaction`, `Chronic Otitis Media`, `Myringosclerosis`, `Normal`.
- **Mô hình gốc:** ConvNeXt-Tiny (ImageNet pretrained, timm 1.0.30).
- **Cải tiến:** Lấy đặc trưng từ stage 2, 3, 4 → GAP → LayerNorm → chiếu → fusion → classifier 5 lớp.
- **Câu hỏi nghiên cứu:** Fusion đa tỉ lệ có cải thiện so với đặc trưng tầng cuối không?
- **Dataset chính:** Kaggle Otoscopic Image Dataset; Figshare chỉ giữ làm lịch sử/phụ lục.

## 2. Workflow

```
data/processed_kaggle/images/{train,val,test}/<class>/
        │
        ▼
src/common/{dataset,transforms,metrics}.py
        │
        ▼
src/models/{baseline,concat_fusion,weighted_fusion}.py
        │
        ▼
src/train.py ───► runs/<model>_<seed>/{best.pt,last.pt,run.log,config.json}
        │
        ▼
src/evaluate.py ──► runs/<model>_<seed>/test_result.json
        │
        ▼
docs/Project/Main/Report/  (báo cáo)
```

| Nguồn | Kaggle Otoscopic Image Dataset |
| Lớp | 5: Acute Otitis Media / Cerumen Impaction / Chronic Otitis Media / Myringosclerosis / Normal |
| Sau chuẩn hóa | Số lượng lấy từ `data/processed_kaggle/prepare_report.md` |
| Split | 70/15/15, group-aware, seed 42 |
| Kích thước ảnh | raw theo dataset; resize về 224×224 khi train |
| Augmentation | RandomResizedCrop, Flip, Rotate, ColorJitter |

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

| Dataset audit/prep | 🔄 Chạy theo raw Kaggle path; report lưu trong `data/processed_kaggle/` |
| Environment | ✅ venv 3.11 + torch cu128 + timm |
| Code pipeline | ✅ 3 models + train/evaluate |
| Colab workflow | ✅ notebook clone branch `feature/colab-reproducible` |
| Run reproducibility | ✅ log/config/checkpoint/metrics theo từng run |
| Train/evaluate Kaggle | ⏳ Chưa ghi kết quả chính thức trước khi chạy notebook |
| Report | ⏳ Viết sau khi có test metrics Kaggle |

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
