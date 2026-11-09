# 🏗️ STRUCTURE PLAN — CẤU TRÚC THƯ MỤC & CONVENTIONS

**Cập nhật:** 2026-10-27 11:30 GMT+7

---

## 1. Cấu trúc hiện tại

```
D:\Master Exers\Deep Learning\
├── .gitignore                     chặn .venv/, datasets/, runs/**/*.pt; giữ runs/**/*.json|csv|png
├── LICENSE                        MIT (từ initial commit GitHub, merge unrelated histories)
├── README.md                     Tổng quan + cách chạy
├── .venv\                        Python 3.11 + torch cu128 (không commit)
├── data\
│   └── processed\
│       ├── images\{train,val,test}\<class>\*.jpg   510 ảnh sạch
│       ├── splits.csv            metadata split (src_split, group)
│       └── prepare_report.md     báo cáo chuẩn bị dữ liệu
├── datasets\
│   ├── FigShare\                 Ear Imagery Database (880 ảnh gốc)
│   ├── Challenge@VNUHCM-US\      ENTRep (tham khảo, không dùng)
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
│   └── <model>_<seed>\           best.pt, last.pt, history.json, progress.json, config.json, test_result.json
├── notebooks\                    01..05 + results_analysis.ipynb (kernel venv-dl)
├── scripts\
│   ├── audit_dataset.py          audit dataset → docs/Project/Audit/
│   ├── prepare_data.py           dedupe + split → data/processed/
│   ├── run_all.py                train A→B→C + evaluate
│   └── autorun_bc.py             chờ A xong → tự chạy B, C, evaluate
└── src\
    ├── common\{dataset,transforms,metrics}.py
    ├── models\{baseline,concat_fusion,weighted_fusion}.py
    ├── train.py
    ├── evaluate.py
    └── probe_backbone.py
```

> Repo đã public trên GitHub: `StreetParkourZombie/ConvNeXt-Ear_Endoscopy-Training`, branch `main`.
> Chi tiết ignore policy xem [`.gitignore`](../../../../.gitignore) — model checkpoints `*.pt` (100–318MB) không push, metadata JSON/CSV/PNG giữ lại.

## 2. Conventions

| Quy tắc | Mô tả |
|---|---|
| Model naming | `a`=baseline, `b`=concat, `c`=weighted |
| Run dir | `runs/<model>_<seed>/` |
| Checkpoint | theo val macro-F1 |
| Resume | `--resume` nạp `last.pt` (weights+optimizer+scheduler) — tiếp tục đúng scheduler/early-stop |
| Notebook kernel | `venv-dl` (Python 3.11 venv) — pin sẵn metadata mọi notebook |
| Python | script = python 3.14 hệ thống được; src = venv 3.11 |
| Encoding | file .py/.md lưu UTF-8; chạy Powershell set `$env:PYTHONIOENCODING="utf-8"` nếu in tiếng Việt |
| Log tiếng Việt | script nền tránh in ký tự Unicode (cp1252 stdout) → dùng ASCII |
| Dataset gốc | không sửa; mọi biến đổi qua `data/processed/` |

## 3. Naming & Tag

- Tag run tùy chọn: `--tag <name>` → `runs/<model>_<seed>_<tag>/`.
- Seed mặc định 42; mở rộng 3 seeds (42, 2026, 0) khi cần mean±std.

## 4. Việc còn làm

- [x] Train + evaluate A/B/C (kết quả trong Metrics.md)
- [x] Confusion matrix → `runs/confusion_matrices.png`
- [x] Push repo lên GitHub (public, branch `main`)
- [ ] Plot loss curves (results_analysis.ipynb → `runs/loss_curves.png`)
- [ ] Hoàn thiện Explaination 00–0B (đã tạo khung)
- [ ] Viết báo cáo giữa kỳ