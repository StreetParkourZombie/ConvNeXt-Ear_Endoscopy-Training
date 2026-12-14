# 🏥 SYSTEM CONTEXT — ĐỀ TÀI 6: CONVNEXT-TINY + MULTI-SCALE FEATURE FUSION

> **Trạng thái đã đối chiếu (2026-12-02, bổ sung G 2026-12-07):** run A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432; G dùng train `data/augmented_10k` và val/test MAD=1. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Môn:** IT252DLNA — Học sâu và ứng dụng (Thạc sĩ CNTT HUFLIT)
**Học viên:** Trần Khôi Nguyên (MIT26004)
**Cập nhật:** 2026-11-12 00:10 GMT+7

---

Đồ án phân loại **ảnh nội soi tai** thành 5 lớp bằng mạng **ConvNeXt-Tiny** huấn luyện **from scratch**, cải tiến bằng **hợp nhất đặc trưng đa tỉ lệ**.

- **Bài toán:** Phân loại 5 lớp: `Acute Otitis Media`, `Cerumen Impaction`, `Chronic Otitis Media`, `Myringosclerosis`, `Normal`.
- **Mô hình gốc:** ConvNeXt-Tiny **from scratch** (`pretrained=False`; timm 1.0.30). `--pretrained` là opt-in, **không** dùng cho kết quả chính.
- **Cải tiến:** Lấy đặc trưng từ stage 2, 3, 4 → GAP → LayerNorm → chiếu → fusion → classifier 5 lớp.
- **Câu hỏi nghiên cứu:** Fusion đa tỉ lệ có cải thiện so với đặc trưng tầng cuối không?
- **Dataset chính:** Kaggle Otoscopic Image Dataset; Figshare là external validation 160 ảnh / 4 lớp, không dùng train.
- **Snapshot lịch sử:** mô tả 3.000 file / 484 ảnh gốc / 412 ảnh sau cluster và split 288/62/62. Run hiện tại đã xác minh dùng 2.100/468/432 tại `data/processed_kaggle/images`; không suy diễn snapshot khác nhau là cùng dataset.

## 2. Workflow

```
data/processed_kaggle_v2/images/{train,val,test}/<class>/
        │
        ▼
src/common/{dataset,transforms,metrics}.py
        │
        ▼
src/models/{baseline,concat_fusion,weighted_fusion,attention_fusion,convnextv2_baseline,convnextv2_msf}.py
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
| Sau chuẩn hóa | **412 ảnh**: train 288 / val 62 / test 62 |
| Split | group-aware, cluster qua 6 biến đổi dihedral, seed 42 |
| Kích thước ảnh | raw 500×500 đồng nhất; resize về 224×224 khi train |
| Augmentation | RandomResizedCrop, Flip ngang, Rotate ±12°, ColorJitter — **không vertical flip** |

## 4. Key changes (so với hướng ban đầu từ ChatGPT)

| # | Thay đổi | Lý do |
|---|---|---|
| 1 | **Không dùng split sẵn của Figshare** (train-val/test) | Test gốc bị trùng ảnh với train-val (68/160 ảnh leak) |
| 2 | Thêm bước **dedupe + cluster near-dup** | 66 nhóm trùng MD5, 122 nhóm near-dup (cùng bệnh nhân/video) |
| 3 | Split **theo nhóm near-dup** | Chống rò rỉ dữ liệu giữa train/val/test |
| 4 | ENTRep dataset **không dùng** | Chỉ có nhãn vị trí giải phẫu + abnormal/normal, thiếu 4 nhãn bệnh |
| 5 | Dùng **Python 3.11 venv + torch 2.11 cu128** | Python 3.14 hệ thống không hỗ trợ torch; GPU RTX 4050 6GB |
| 6 | Notebook kernel **`venv-dl`** + root fallback cứng | VS Code mở kernel với cwd `C:\` → lỗi path; fallback cứng `D:\Master Exers\Deep Learning` giúp notebook chạy ổn định |
| 7 | Merge 2 lịch sử git by `--allow-unrelated-histories` | GitHub tạo initial commit `LICENSE` không chung tổ tiên với local → pull merge thay vì force push (chi tiết MetErrors/io.md #8) |
| 8 | **Cluster near-dup phải so qua 6 biến đổi dihedral** | Dataset Kaggle = 484 ảnh gốc × 6 bản (identity/rot90/rot180/rot270/hflip/vflip). So pixel thô bỏ sót 5/6 → leak 99.1% ảnh test. Đã sửa ở commit `4b91c93` |
| 9 | **Train from scratch, `pretrained=False` mặc định** | `--pretrained` là opt-in; không dùng ImageNet weights cho kết quả chính |
| 10 | **Không bật vertical flip** khi augment | Lật dọc đảo cấu trúc giải phẫu (cán búa, tam giác sáng) → model học sai tri thức y khoa |

| Dataset audit/prep | Có pipeline lịch sử 412 ảnh; run hiện tại sử dụng artifact split 3.000 ảnh, cần giữ provenance riêng |
| Environment | ✅ venv 3.11 + torch cu128 + timm |
| Code pipeline | ✅ 6 models (A–F) + train/evaluate (from scratch) |
| Colab workflow | ✅ notebook clone branch `feature/colab-reproducible` |
| Run reproducibility | ✅ log/config/checkpoint/metrics theo từng run |
| Split run hiện tại | ✅ `data/processed_kaggle/images` 2.100/468/432 theo log/config; không áp kết luận audit snapshot khác nếu chưa đối chiếu manifest |
| Train/evaluate | ✅ Có train artifacts A/B/C/D/E/F; E/F đã evaluate; xem `Metrics.md` và `runs/*/config.json` |
| Report | ⏳ Viết sau khi có test metrics + bootstrap CI |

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


## Cập nhật trạng thái

Run hiện hành dùng `data/processed_kaggle/images` với split 2.100/468/432. Model A–F có artifacts train/test trong `logs/backup/mad_1`; external validation Figshare A–F theo MAD=1..6 nằm ở `logs/backup/figshare_all_mad_all_models.csv`. Inference demo chính là app Streamlit; attention map không xác nhận localization tổn thương.

## Model G — trạng thái hệ thống (2026-12-07)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G; chưa xác nhận ablation gate/no-JS.

- Code pipeline hiện có 7 model A–G; G là biến thể đối chiếu bài báo, không thay A–F.
- A–F có Figshare MAD 1..6 trong `logs/backup/figshare_all_mad_all_models.csv`; G có MAD 1..6 trong `logs/test/figshare_all_mad_all_models_test.csv`.
- App Streamlit hiện tại vẫn demo Model D; chưa có app G.
