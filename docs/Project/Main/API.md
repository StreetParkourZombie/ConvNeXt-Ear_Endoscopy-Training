# 📚 API REFERENCE — ĐỀ TÀI 6: CONVNEXT-TINY + FUSION

> **Trạng thái đã đối chiếu (2026-12-02, bổ sung G 2026-12-07):** run A/B/C/D/E/F dùng `data/processed_kaggle/images`, split 2.100/468/432; G dùng train `data/augmented_10k` và val/test MAD=1. Các mô tả `processed_kaggle_v2` / 288-62-62 bên dưới là snapshot lịch sử, không mô tả các run này. Đối chiếu từng `runs/*/config.json` trước khi tái lập.


**Cập nhật:** 2026-11-12 00:10 GMT+7

Không có HTTP API. "API" ở đây là **giao diện dòng lệnh** + module public của pipeline.

---

## 1. `scripts/prepare_data_kaggle.py`

### Signature

```
python scripts/prepare_data_kaggle.py [--threshold 6.0] [--data-root <RAW>] [--out data/processed_kaggle_v2]
```

### Chức năng

- Đọc raw Kaggle Otoscopic Image Dataset (5 lớp, 3000 file = **484 ảnh gốc × 6 biến đổi dihedral**), tạo dataset chuẩn hóa trong `<out>/images/{train,val,test}/<class>/`.
- MD5 dedupe → cluster near-dup **so qua cả 6 biến đổi dihedral** (lấy MAD nhỏ nhất) → gán nhãn nhóm theo đa số → stratified group split.
- Ghi `<out>/splits.csv` + `<out>/prepare_report.md`.

> ⚠️ Bỏ bước 6 biến đổi = leak 99.1% ảnh test. Chi tiết: [MetErrors/datasets.md mục 13](MetErrors/datasets.md#13-rò-rỉ-tầng-sâu-hơn-dataset-chỉ-có-484-ảnh-gốc-mỗi-ảnh-nhân-6-bản-dihedral).

### Output

| File | Ý nghĩa |
|---|---|
| `<out>/images/*` | ảnh đã chuẩn hóa, tên `<idx>_<tên gốc>` |
| `<out>/splits.csv` | `split,class,file,orig_file,group,group_size` |
| `<out>/prepare_report.md` | báo cáo số liệu |

Snapshot lịch sử: `data/processed_kaggle_v2` từng ghi 288/62/62. Run đã xác minh hiện dùng `data/processed_kaggle/images` với 2.100/468/432; xem cập nhật cuối tài liệu.

> `splits.csv` cột `group` là root Union-Find; **còn nợ** thêm cột `dihedral_cluster` để truy vết cụm 6 biến đổi.

## 3. `src/probe_backbone.py`

```
.venv\Scripts\python.exe -m src.probe_backbone
```

In shapes stem/stages/forward_features của `convnext_tiny` theo timm version đang cài.

## 4. `src/train.py` — training loop chung

```
.venv\Scripts\python.exe -m src.train --model {a|b|c|d|e|f|g} [options]
```

### Tham số

| Flag | Default | Ý nghĩa |
|---|---|---|
| `--model` | bắt buộc | a=baseline, b=concat, c=weighted, d=SGA, e=ConvNeXt-V2 baseline, f=ConvNeXt-V2 MSF, g=ConvNeXt-Tiny+ResNet-18 uncertainty fusion |
| `--epochs` | 50 | số epoch tối đa |
| `--batch` | 16 | batch size |
| `--lr` | 1e-4 | learning rate |
| `--wd` | 5e-4 | weight decay |
| `--warmup` | 5 | epoch warmup |
| `--seed` | 42 | random seed |
| `--patience` | 10 | early stop |
| `--img` | 224 | image size |
| `--workers` | 2 | dataloader workers |
| `--tag` | "" | tag run |
| `--resume` | — | tiếp tục từ `last.pt` thay vì train mới |
| `--train-root` | — | override riêng thư mục train; val/test vẫn lấy từ `--data-root` (dùng cho G + augment 10k) |
| `--js-mode` | `js_as_feature` | chỉ dành cho G: `js_as_feature` (gate 519), `js_as_modulator` (legacy, gate 518), `none` (gate 518); `--resume` đọc mode từ `config.json` của run |
| `--lambda-js` | `0.25` | hệ số JS cho `js_as_modulator`; chỉ dùng cho checkpoint legacy |
| `--pretrained` | **tắt** | bật ImageNet weights; mặc định **train from scratch** — không dùng cho kết quả chính |
| `--data-root` | `data/processed_kaggle/images` | mặc định loader; xác nhận config run trước chạy |

### Output (runs/<model>_<seed>[/_<tag>]/)

- `best.pt` — checkpoint theo val macro-F1
- `last.pt` — state mới nhất: weights + optimizer + scheduler + epoch (để `--resume`)
- `history.json` — epoch logs
- `progress.json` — epoch, best F1, patience_left, lr (cập nhật mỗi epoch)
- `config.json` — hyperparams; với G ghi rõ `js_mode`, `lambda_js`
- `best_meta.json` — thông tin best

## 5. `src/evaluate.py`

```
.venv\Scripts\python.exe -m src.evaluate --model {a|b|c|d|e|f|g} [--seed 42]
```

Đánh giá test: accuracy, macro-F1, per-class P/R, confusion matrix, params, latency (batch 1, 100 lần). Ghi `runs/<model>_<seed>/test_result.json`.

## 6. `scripts/run_all.py` / `scripts/autorun_bc.py`

- `run_all.py`: train a→b→c rồi evaluate cả 3.
- `autorun_bc.py`: chờ `runs/a_42/history.json` tồn tại → train b, c → evaluate cả 3. (Dùng khi train A đang chạy nền.)

## 7. Model API (Python)

```python
model = ConvNeXtConcatFusion(num_classes=5, dropout=0.2, pretrained=False)
logits = model(x)  # [B, 5]
```

### Gotcha

- Chạy từ thư mục gốc `D:\Master Exers\Deep Learning` (import `src.*`, `data/`).
- `F.softmax(param, dim=0)` lỗi torch 2.11 → `torch.softmax(w.view(-1), 0)`.
- Pretrained tải lần đầu từ HF Hub.

---

## 8. Danh mục Notebooks

### 8.1 Jupyter Notebook chạy Local (`notebooks/jupiter/`)
Tối ưu cho tài nguyên máy trạm (RTX 4050 6GB VRAM, `num_workers=0`, kernel `venv-dl`, gọi trực tiếp module `src/`):

| Notebook | Nội dung |
|---|---|
| `00_setup_and_audit.ipynb` | Kiểm tra GPU/CPU/RAM, audit và cấu hình đường dẫn dataset |
| `01_preprocessing_and_split.ipynb` | MD5 dedupe → near-dup **qua 6 biến đổi dihedral** → Union-Find → stratified group split → anti-leak audit |
| `02_data_augmentation.ipynb` | Augment offline (Resize/Rotate ±12°/HFlip/ColorJitter — **không vflip**) → `data/augmented_10k` |
| `03_a_train.ipynb` … `03_g_train.ipynb` | Huấn luyện từng mô hình A–G, hỗ trợ resume; `03_g` dùng augment 10k + val/test MAD=1 |
| `04_evaluate.ipynb` | Nạp `best.pt` **mới nhất theo mtime**, confusion matrix, Accuracy, Macro-F1 |
| `05_compare_runs.ipynb` | Bảng tổng hợp các run có artifact |

> Sinh lại toàn bộ bằng `python scripts/generate_jupiter_notebooks.py` — đây là nguồn duy nhất, `.ipynb` là output. Sửa `.ipynb` trực tiếp sẽ bị ghi đè lần sinh sau.

### 8.2 Google Colab Notebooks (`notebooks/colab/`)
- `notebooks/colab/00_setup_and_audit.ipynb` đến `05_compare_runs.ipynb`: Đồng bộ style môn học, hỗ trợ Google Drive mount và GPU Colab (T4/V100).
- `notebooks/colab/train_colab.ipynb`: Pipeline train trọn gói trên cloud.

> Lưu ý: Khi nạp `state_dict` cho model trong evaluation hoặc inference, sử dụng helper trích xuất tự động `ckpt.get("state_dict", ckpt.get("model", ckpt))` và gọt tiền tố `module.` để tương thích mọi checkpoint.

## Inference demo và data root (2026-11-14)

Notebook `notebooks/jupiter/test/04_demo_inference_visualization.ipynb` trình diễn dự đoán ảnh đơn, xác suất theo lớp và attention map cho Model D. Chạy từ project root, dùng checkpoint đã train và transform khớp với pipeline. Map chỉ thể hiện vùng model chú ý; không được diễn giải là vị trí tổn thương đã xác nhận.

Data loader mặc định dùng `data/processed_kaggle/images`; split đã chạy là 2.100 train / 468 validation / 432 test. Model D lưu backbone theo `stem` và `stage_blocks`, attention tại `cross_attn`; không truy cập `model.backbone`. Model F dùng `stem`, `stage_blocks`, `proj_query`, `proj_shallow`, `cross_attn`, `gate`, `alpha`; không có `backbone`. Model E/F chặn `pretrained=True`.

## Streamlit demo (app web thay notebook)

Chạy từ project root:

```powershell
.venv\Scripts\python.exe -m pip install streamlit
Set-Location 'D:\Master Exers\Deep Learning'
$env:PYTHONIOENCODING='utf-8'
.venv\Scripts\python.exe -m streamlit run app\streamlit_demo.py --server.port 8501
```

Mở `http://localhost:8501`. Chi tiết: [app/README.md](file:///D:/Master%20Exers/Deep%20Learning/app/README.md).

- Chế độ **Ảnh mẫu từ tập test** quét `data/processed_kaggle/images/test/<class>`; chế độ **Upload ảnh** nhận JPG/JPEG/PNG.
- Module `app.inference_d` cung cấp `load_model()`, `predict_with_attention(model, device, image)`, `make_attention_overlay(image, attn)`, `list_sample_images()`, `load_metrics()`.
- KPI lấy từ `logs/backup/mad_1/d_42_d_42_spatial_attention_test/metrics.json` (MAD=1, khớp slide/README). Không train lại, không tải pretrained/network.
- Transform app dùng `src.common.transforms.eval_transforms(224)` (Resize 256 + CenterCrop 224), khớp evaluation. Không dùng `T.Resize((224,224))` như notebook cũ.
- Chạy nhanh: `app\run_demo.bat` hoặc `.venv\Scripts\python.exe -m streamlit run app\streamlit_demo.py --server.port 8501`.
- Đã smoke test bằng `AppTest`: không exception, 432 ảnh mẫu, model nạp CUDA, projection 5 lớp + attention 14×14.

## Figshare evaluation scripts (2026-12-05)

- `scripts/eval_figshare_mad1_all.py`: đánh giá A–F tại MAD=1; artifact G MAD=1 nằm ở `logs/test/figshare_all_mad_all_models_test.csv`.
- `scripts/eval_figshare_all_mad_all_models.py`: đánh giá A–F cho MAD=1..6 (checkpoint có sẵn); artifact G MAD=1..6 nằm ở `logs/test/figshare_all_mad_all_models_test.csv`.
- Output: `logs/backup/figshare_mad1_all_models.csv`, `logs/backup/figshare_all_mad_all_models.csv`, `logs/test/figshare_all_mad_all_models_test.csv`, `runs/local_reports/figshare_all_mad_all_models.json`.
- Cả hai script **không ghi đè** `figshare_bestpt_metrics_mad_1_to_6.csv` cũ; script slide đọc cả CSV mới để điền bảng kết quả.
- Attention map chỉ thể hiện vùng model chú ý; **không** được diễn giải là vị trí tổn thương đã xác nhận.

## 9. Model G API (2026-12-14)

> **Cập nhật Model G (2026-12-14):** `g` dùng ConvNeXt-Tiny + ResNet-18 train từ đầu. Gate uncertainty thích nghi từ UAGF, kết quả của UAGF không được nêu do khác domain/dataset; JS là mở rộng riêng của project, UAGF không dùng JS. New run mặc định `js_mode='js_as_feature'` (gate 519, `js_mode` được ghi trong `config.json`). `runs/g_42_local_jupyter_g` là checkpoint cũ `js_as_modulator` (gate 518, `λ=0.25`), train dùng `data/augmented_10k/train`, val/test dùng `data/processed_kaggle/images` MAD=1. Checkpoint cũ không đủ 30 epoch do server restart/crash CUDA; best epoch 9. Có artifact Figshare MAD=1..6 cho G; chưa xác nhận ablation gate/no-JS.

- Class: `src/models/model_g.py::ConvNeXtResNetUncertaintyFusion`.
- `g` có trong `MODELS` của `src/train.py` và `src/evaluate.py`.
- `forward(x, return_aux=True)` trả logits + `gate_weights`, `js_disagreement`, uncertainty của 2 nhánh.
- `src/calibrate_g.py --run-dir <run> --data-root <root>` ghi `calibration.json`; đọc `js_mode` từ `config.json` (override bằng `--js-mode`), đọc branch T từ checkpoint, không fit gate temperature/gate ECE, chỉ fit classifier T; ghi provenance `js_mode_source`, `gate_branch_temperature_source`, `run_dir`, `checkpoint`.

**Calibration behavior differences (JS vs non-JS):**
- JS models (`js_as_feature`): gate temperature fixed = 1.0 (from checkpoint), gate branch not calibrated
- Non-JS models: gate temperature calibrated (often near 10.0 upper bound)
- Temperature scaling bounds: [0.1, 10.0] for both classifier and gate
- JS divergence increases calibration difficulty (higher ECE variance)
- `js_as_feature` vs `js_as_modulator` have different calibration settings
- `js_as_modulator` (legacy): gate 518, `λ=0.25`, calibration reads λ from checkpoint

- `src/evaluate.py` và `app/inference.py` cũng đọc `js_mode` từ `config.json`; khi thiếu config, app fallback `js_as_modulator`.
- `pretrained=True` bị từ chối.
