# 🏗️ STRUCTURE PLAN — CẤU TRÚC THƯ MỤC & CONVENTIONS

> **Trạng thái đã đối chiếu (2026-12-02, bổ sung G 2026-12-07):** run A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432; G dùng train `data/augmented_10k` và val/test MAD=1. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Cập nhật:** 2026-11-12 00:10 GMT+7

---

## 1. Cấu trúc hiện tại

```
D:\Master Exers\Deep Learning\
├── .gitignore                     chặn .venv/, datasets/, runs/**/*.pt; giữ runs/**/*.json|csv|png
├── LICENSE                        MIT (từ initial commit GitHub, merge unrelated histories)
├── README.md                     Tổng quan + cách chạy
├── .venv\                        Python 3.11 + torch cu128 (không commit)
├── data\
│   ├── processed_kaggle\         split CŨ — còn leak dihedral, không dùng
│   │   └── images\{train,val,test}\<class>\*.jpg
│   ├── processed_kaggle_v2\      split SẠCH — 288/62/62 (dùng cái này)
│   │   ├── images\{train,val,test}\<class>\*.jpg   5 lớp
│   │   ├── splits.csv            split,class,file,orig_file,group,group_size
│   │   └── prepare_report.md     báo cáo chuẩn bị dữ liệu
│   └── augmented_10k\            offline augmentation (chưa dùng: USE_AUGMENTED_10K=False)
├── datasets\
│   ├── Kaggle\Otoscopic Image Dataset\ raw dataset chính (3000 file = 484 ảnh gốc × 6 dihedral)
│   ├── FigShare\                 external validation (160 test ảnh, 4 lớp)
│   └── References.md             danh sách dataset tham khảo
├── docs\
│   └── Project\
│       ├── About\                đăng ký đề tài
│       ├── Conversations\        GPT chat
│       ├── Audit\                dataset audit
│       ├── Plan\                 PLAN.md
│       └── Main\                 (documentation chính — file này)
│           ├── Report\           báo cáo + slides
│           ├── Explaination\     giải thích từng bước
│           └── MetErrors\        log lỗi gặp phải
├── runs\
│   ├── <model>_<seed>\           best.pt, last.pt, run.log, config.json, test_result.json
│   └── _archive_leaky_split\     run sinh từ split cũ — chỉ để đối chiếu, không trích dẫn
├── notebooks\
│   ├── jupiter\                  00, 01, 02, 03_<model>_train (A–F), 04, 05 — LOCAL
│   └── colab\                    00..05 + train_colab.ipynb
├── scripts\
│   ├── prepare_data_kaggle.py    chuẩn hóa Kaggle → processed_kaggle[_v2]/ (cluster 6 dihedral)
│   ├── generate_jupiter_notebooks.py  sinh notebook 00..05 từ một nguồn duy nhất
│   ├── audit_dataset.py          audit dataset → docs/Project/Audit/
│   └── run_all.py                train A→B→C + evaluate
└── src\
    ├── common\{dataset,transforms,metrics}.py
    ├── models\{baseline,concat_fusion,weighted_fusion,attention_fusion,convnextv2_baseline,convnextv2_msf}.py
    ├── train.py
    ├── evaluate.py
    └── probe_backbone.py
```

> Repo đã public trên GitHub: `StreetParkourZombie/ConvNeXt-Ear_Endoscopy-Training`.
> Chi tiết ignore policy xem [`.gitignore`](../../../../.gitignore) — model checkpoints `*.pt` (100–318MB) không push, metadata JSON/CSV/PNG giữ lại.

> ⚠️ **Hiện tại:** run đã xác minh dùng `data/processed_kaggle/images` (2.100/468/432). `data/processed_kaggle_v2` (288/62/62) là snapshot lịch sử. Không trộn kết quả giữa hai dataset; xem [MetErrors/datasets.md mục 13](MetErrors/datasets.md#13-rò-rỉ-tầng-sâu-hơn-dataset-chỉ-có-484-ảnh-gốc-mỗi-ảnh-nhân-6-bản-dihedral).

## 2. Conventions

| Quy tắc | Mô tả |
|---|---|
| Model naming | `a`=baseline, `b`=concat, `c`=weighted, `d`=SGA, `e`=ConvNeXt-V2 baseline, `f`=ConvNeXt-V2 MSF |
| Run dir | `runs/<model>_<seed>/` |
| Checkpoint | theo val macro-F1 |
| Resume | `--resume` nạp `last.pt` (weights+optimizer+scheduler) — tiếp tục đúng scheduler/early-stop |
| Notebook kernel | `venv-dl` (Python 3.11 venv) — pin sẵn metadata mọi notebook |
| Python | script = python 3.14 hệ thống được; src = venv 3.11 |
| Encoding | file .py/.md lưu UTF-8; chạy Powershell set `$env:PYTHONIOENCODING="utf-8"` nếu in tiếng Việt |
| Log tiếng Việt | script nền tránh in ký tự Unicode (cp1252 stdout) → dùng ASCII |
| Dataset gốc | không sửa; mọi biến đổi qua `data/processed_kaggle_v2/` |
| Dataset run đã xác minh | `data/processed_kaggle/images`; đối chiếu `config.json` và split metadata trước tái lập |
| Kiểm leak | so từng ảnh val/test với **toàn bộ 6 biến đổi** của toàn bộ train; không dựa vào `near_dup_pairs` |

## 3. Naming & Tag

- Tag run tùy chọn: `--tag <name>` → `runs/<model>_<seed>_<tag>/`.
- Seed mặc định 42; mở rộng 3 seeds (42, 2026, 0) khi cần mean±std.
- **Không suy ra thứ tự thời gian từ tên thư mục** — chọn run theo `mtime` của `best.pt` (xem [MetErrors/python.md](MetErrors/python.md) mục 17).

## 4. Việc còn làm

- [x] Chạy `prepare_data_kaggle.py` trên raw dataset
- [x] Fix leak dihedral (commit `4b91c93`)
- [ ] Tái sinh `notebooks/jupiter/01_preprocessing_and_split.ipynb` từ `generate_jupiter_notebooks.py` (bản trên đĩa còn logic pixel thô)
- [ ] Chuẩn hóa manifest/provenance giữa snapshot dữ liệu và các run trước khi đổi tên hoặc xóa dữ liệu
- [ ] Archive run split cũ → `runs/_archive_leaky_split/`
- [x] Train artifacts A/B/C/D/E/F; E/F train from scratch, cả hai đã evaluate; đối chiếu `Metrics.md`
- [x] Ablation ngưỡng MAD 1..6 + external validation Figshare A–F; xem `figshare_all_mad_all_models.csv`
- [ ] Bootstrap 95% CI cho test macro-F1
- [ ] Sửa `logs/05_compare_runs.log` (đang trộn run leak với run sạch)
- [ ] Thêm cột `dihedral_cluster` vào `splits.csv`
- [x] Điền `Metrics.md` từ artifact thật
- [x] Confusion matrix, loss curves, report
- [x] Push branch `feature/colab-reproducible` và notebook Colab
- [ ] Hoàn thiện Explaination 00–0B
- [ ] Viết báo cáo cuối kỳ

## Demo inference

App Streamlit `app/streamlit_demo.py` là demo inference chính (checkpoint MAD=1 của D). Notebook `notebooks/jupiter/test/04_demo_inference_visualization.ipynb` chỉ là bản lịch sử. Cả hai là phân loại ảnh/trực quan hóa attention, không phải localization đã kiểm chứng.

## Model G — cấu trúc bổ sung (2026-12-07)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G; chưa xác nhận ablation gate/no-JS.

```
src/models/model_g.py
src/calibrate_g.py
notebooks/jupiter/03_g_train.ipynb
notebooks/jupiter/04_g_evaluate.ipynb
logs/figures/architecture_g_uncertainty_fusion.png/.svg
runs/g_42_local_jupyter_g/
```

- Generator nguồn: `scripts/generate_jupiter_notebooks.py`, `scripts/generate_architecture_figures.py`.
