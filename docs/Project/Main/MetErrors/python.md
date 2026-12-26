# 🐛 PROBLEMS MET & SOLUTIONS — PYTHON / TORCH / TIMM

**Cập nhật:** 2026-11-12 00:10 GMT+7

---

## 1. Python 3.14 không có torch

- **Vấn đề:** `import torch` → `ModuleNotFoundError` trên Python 3.14.5 (torch chưa hỗ trợ).
- **Giải pháp:** venv Python 3.11 (`uv venv .venv --python 3.11`).
- **Kết quả:** torch 2.11.0+cu128 + CUDA True.

## 2. timm 1.0.30 — `model.norm` không tồn tại

- **Vấn đề:** `ConvNeXt` không có attribute `norm` → `AttributeError` khi viết model (bản timm cũ có `model.norm`).
- **Giải pháp:** dùng `model.forward_features(x)` — đã gồm `norm_pre` ở cuối.
- **Probe:** `stem → stages → norm_pre`, output `[B, 768, 7, 7]`.

## 3. `F.softmax(parameter, dim=0)` — lỗi API torch 2.11

- **Vấn đề:** `F.softmax(self.fusion_weights, dim=0)` với `fusion_weights` là `nn.Parameter` → `TypeError: softmax() received an invalid combination of arguments`.
- **Giải pháp:** `torch.softmax(self.fusion_weights.view(-1), 0)`.

## 4. Batch runner in tiếng Việt → crash

- **Vấn đề:** `autorun_bc.py` in `"chờ model..."` → `UnicodeEncodeError` (stdout cp1252).
- **Giải pháp:** chỉ in ASCII trong script nền.

## 5. `make_loaders` import chéo

- **Vấn đề:** chạy `python -m src.train` từ root — module path cần `src.*`.
- **Giải pháp:** chạy với `-m` từ root; `sys.path.insert` cho absolute import trong train/evaluate.

## 6. Pretrained weights tải lại mỗi lần?

- **Không** — HF Hub cache ở `%LOCALAPPDATA%\huggingface\hub`, tải 1 lần.

## 7. VRAM 6GB — giới hạn

- **Vấn đề:** batch lớn có thể OOM trên RTX 4050 6GB.
- **Giải pháp:** batch 16 @224px OK; nếu OOM → batch 8, hoặc fp16 (chưa bật).

## 8. `torch.load` checkpoint — map_location

- **Vấn đề:** load checkpoint train trên GPU khi eval CPU → lỗi device.
- **Giải pháp:** `torch.load(path, map_location=device)`.

## 9. Jupyter kernel trỏ Python 3.14 hệ thống → `ModuleNotFoundError: No module named 'torch'`

- **Vấn đề:** notebook (`03_backbone_probe.ipynb`) chạy kernel `python3` mặc định = Python 3.14.5 hệ thống (không có torch) → lỗi dù venv có torch 2.11.
- **Nguyên nhân sâu:** venv `.venv` chưa cài `ipykernel` → VS Code không liệt kê kernel venv trong danh sách chọn.
- **Giải pháp:**
  1. `uv pip install ipykernel` vào `.venv`
  2. `.venv\Scripts\python.exe -m ipykernel install --user --name venv-dl --display-name "Python 3.11 (venv DL)"`
  3. Pin metadata `kernelspec.name=venv-dl` cho cả 6 notebook (01–05, results_analysis).
- **Kết quả:** kernel `venv-dl` trỏ `.venv\Scripts\python.exe` — `import torch` OK; verify toàn bộ 03 chạy 0 lỗi qua `nbconvert --execute`.

## 10. Resume training sau khi tắt máy

- **Vấn đề:** train dài (50 epochs, ~2h/model) — tắt máy giữa chừng mất tiến độ, phải train lại từ đầu.
- **Giải pháp:** `src/train.py` ghi mỗi epoch `history.json` + `progress.json` (epoch, best F1, patience_left, lr) + `last.pt` (weights + optimizer + scheduler). Chạy lại với `--resume` → tiếp tục từ epoch dở dang, giữ nguyên lịch scheduler + early-stop patience.

## 11. `ImportError: cannot import name 'CLASSES' from 'src.common.dataset'`

- **Vấn đề:** Khi refactor notebook tách lớp hoặc import `CLASSES`, module `src/common/dataset.py` thiếu khai báo hằng số danh sách nhãn.
- **Giải pháp:** Bổ sung `CLASSES = ["Acute Otitis Media", "Cerumen Impaction", "Chronic Otitis Media", "Myringosclerosis", "Normal"]` trực tiếp trong `src/common/dataset.py`.

## 12. `ModuleNotFoundError: No module named 'seaborn'` trong notebook đánh giá

- **Vấn đề:** Notebook `04_evaluate.ipynb` import `seaborn` để vẽ ma trận nhầm lẫn (confusion matrix), trong khi môi trường kernel Jupyter local chưa cài gói này.
- **Giải pháp:** Thay thế toàn bộ bằng `sklearn.metrics.ConfusionMatrixDisplay` kết hợp `matplotlib.pyplot`, loại bỏ hoàn toàn sự phụ thuộc vào `seaborn`.

## 13. `RuntimeError: Error(s) in loading state_dict for ConvNeXtBaseline: Missing key(s)... Unexpected key(s): 'state_dict'`

- **Vấn đề:** File checkpoint `best.pt` lưu dictionary dạng `{"state_dict": ..., "epoch": ...}`, trong khi hàm load cũ chỉ kiểm tra `if "model" in ckpt:` rồi fallback sang nạp cả dict gốc.
- **Giải pháp:** Nâng cấp logic nạp checkpoint linh hoạt: trích xuất theo thứ tự ưu tiên `ckpt.get("state_dict")` -> `ckpt.get("model")` -> `ckpt.get("model_state_dict")`, đồng thời chuẩn hóa loại bỏ tiền tố `module.` (nếu train bằng DataParallel).

## 15. `TypeError: ConvNeXtConcatFusion.__init__() got an unexpected keyword argument 'proj_dim'`
- **Vấn đề:** Khi khởi tạo mô hình B hoặc C trong Jupyter notebook bằng `ConvNeXtConcatFusion(..., proj_dim=128)`, chương trình báo lỗi `TypeError` do `__init__` của các class này không nhận đối số `proj_dim` (đã cố định biến toàn cục `PROJECT_DIM = 128` trong module).
- **Giải pháp:** Bỏ tham số `proj_dim=128` khỏi lệnh khởi tạo `ConvNeXtConcatFusion` và `ConvNeXtWeightedFusion`, đồng thời cập nhật script tự động sinh notebook `scripts/generate_jupiter_notebooks_for_testing.py`.

## 16. `evaluate.py: error: unrecognized arguments: --tag ... --split test`
- **Vấn đề:** Lệnh `evaluate.py` dùng `--run-dir <dir>` để chỉ định thư mục chứa checkpoint `best.pt`, không có cờ `--tag` hay `--split` (luôn mặc định đánh giá trên test split).
- **Giải pháp:** Gọi đúng cú pháp chuẩn: `python -m src.evaluate --model b --run-dir runs/b_42_local_jupyter_b`.

- **Giải pháp:** Dùng `zip(classes, metrics["per_class_f1"])` để ghép nhãn và chuyển thành dictionary hiển thị hoặc in ấn an toàn.

## 15. Báo cáo Benchmark `05_compare_runs` hiển thị `0.000000`

- **Vấn đề:** Các file `metrics.json` lưu chỉ số lồng trong key con `"metrics"` (`{"metrics": {"accuracy": 0.994, ...}}`), làm hàm đọc ngoài root level trả về `0.0`.
- **Giải pháp:** Parser đọc cả cấp root lẫn cấp con `m.get("metrics", {})`, đảm bảo mọi run đều trích xuất đúng `accuracy` và `macro_f1`.

## 16. Hiện tượng F1 quá cao (F1 Inflation) do rò rỉ dữ liệu xuyên split

- **Vấn đề:** Quá trình huấn luyện ghi nhận kết quả Val F1 lên tới 0.9914 - 1.0000. Đây không phải do mô hình tối ưu vượt bậc mà do hiện tượng học vẹt (memorization) từ các ảnh chụp cùng bệnh nhân bị lọt vào cả tập Train và tập Val/Test (xem phân tích chi tiết tại `MetErrors/datasets.md` mục 12).
- **Giải pháp:** Sử dụng ma trận tương đồng pairwise MAD để quét sạch toàn bộ near-duplicate trong lớp mà không dùng windowing, sau đó gộp cụm triệt để bằng Disjoint Set Union (Union-Find) trước khi thực hiện Stratified Group Split.

## 17. Notebook 04 đánh giá NHẦM checkpoint do sort thư mục theo tên alphabet

- **Triệu chứng:** Sau khi train 30 epoch đạt Val Macro-F1 = 0.9892, chạy `04_evaluate.ipynb` chỉ ra Test Macro-F1 = 0.6791. Nhìn tưởng mô hình sụp đổ khi sang test, thực chất không phải.
- **Nguyên nhân:** Đoạn chọn run dùng `sorted(...glob("a_*"))[-1]`, tức sắp xếp theo **tên thư mục** rồi lấy phần tử cuối. Thứ tự alphabet của tên không liên quan thời điểm chạy:
  ```
  'a_42_local_jupyter_a'      (train 30 epoch, 20:09)
  'a_42_test_clean_split'     (sanity check 3 epoch, 19:31)
  ```
  So sánh chuỗi thấy `'a_42_test...'` > `'a_42_local...'` vì `'t' > 'l'` ở ký tự thứ 6, nên run **3 epoch chạy dở** bị chọn làm checkpoint đánh giá. Run này chỉ chạy để kiểm tra pipeline, chưa hội tụ.
- **Giải pháp:** Chọn theo `mtime` của `best.pt` — dấu vết thời gian thực của lần ghi checkpoint:
  ```python
  candidates = [d for d in (PROJECT_ROOT / "runs").glob(f"{EVAL_MODEL_TYPE}_*")
                if d.is_dir() and (d / "best.pt").is_file()]
  RUN_DIR = max(candidates, key=lambda d: (d / "best.pt").stat().st_mtime)
  ```
  Notebook cũng in bảng đối chiếu mọi run kèm `mtime` và số epoch đã train, đánh dấu `<== CHỌN`, và cảnh báo khi run được chọn có `len(history) < config["epochs"]` (dấu hiệu chạy dở). `src/evaluate.py` được sửa cùng logic: mặc định chọn `best.pt` mới nhất thay vì hard-code `runs/<model>_<seed>`.
- **Bài học:** Không bao giờ suy ra thứ tự thời gian từ tên file/thư mục. Dùng `mtime`, hoặc ghi timestamp vào tên thư mục ngay từ đầu (`a_42_20261111_200957`).

## 18. Vòng lặp near-duplicate O(N²) bằng Python thuần treo >10 phút

- **Triệu chứng:** `python scripts/prepare_data_kaggle.py` không in thêm dòng nào trong hơn 10 phút ở bước 2 (near-dup clustering). Phải kill task.
- **Nguyên nhân:** bản đầu là double loop Python thuần trên 2922 ảnh × 6 biến đổi dihedral = ~51 triệu phép `np.abs(...).mean()` từng cặp. Mỗi lần cấp phát array mới trong Python → overhead khổng lồ.
- **Sai lầm phổ biến:** vectorize bằng broadcast 3 chiều `np.abs(a[:, None, :] - b[None, :, :])` trên `(2922, 4096)` sẽ cấp phát `2922 × 2922 × 4096 × 4 byte ≈ 137 GB` → OOM hoặc swap chết.
- **Giải pháp:** block-vectorized dùng hằng đẳng thức khai triển bình phương, tránh cấp phát tensor 3 chiều:
  ```python
  BLOCK = 200
  # chuẩn hóa trước: id_norm[i] = |a_i|², tf_norm[t][j] = |b_j|²
  for i in range(0, n, BLOCK):
      a = imgs[i:i + BLOCK]              # (b, D)
      for t, vs in vars_by_tf.items():
          # d2[b, j] = |a|² + |b|² - 2 a·b   -> cấp phát chỉ (BLOCK, N)
          d2 = (id_norm[i:i + BLOCK, None] + tf_norm[t][None, :]
                - 2.0 * (a @ vs.T))
          mad = np.sqrt(np.maximum(d2, 0.0)) / 64.0
          best = np.minimum(best, mad) if best is not None else mad
  ```
  `d2 = |a|² + |b|² − 2ab` cho cùng kết quả với `Σ(a−b)²` nhưng chỉ dùng **một** phép matmul, không tạo tensor 3 chiều. `np.maximum(d2, 0)` chặn sai số âm của float khi hai vector gần trùng → tránh `sqrt` của số âm.
- **Kết quả:** cùng bài toán chạy ~1 phút thay vì >10 phút (nhanh hơn ~1 bậc độ lớn, RAM đỉnh giảm từ ~137 GB lý thuyết xuống vài chục MB).
- **Chia 64:** `imgs` lưu thumbnail đã `reshape(-1)` từ ma trận 64×64, nên `sqrt(Σd²)` là norm L2 trên **4096 phần tử**; chia `64` (= √4096) để về đúng thang **MAD trung bình mỗi pixel**, khớp ngưỡng 6.0 đang dùng.
- **Bài học:** N ≥ 1000 ảnh × so toàn cặp = không bao giờ viết double loop Python. Hoặc block-vectorize, hoặc dùng cây/ANN index.

## 19. `arr[:, ::-1]` trên mảng đã flatten làm rot180, không phải hflip

- **Triệu chứng:** script audit báo "flip leakage" nhưng số liệu lệch và nhỏ hơn thực tế; đổi cách đo thì kết quả đổi theo.
- **Nguyên nhân:** thumbnail được lưu phẳng `(N, 4096)` để tính MAD nhanh. Viết `tr_thumbs[:, ::-1]` trên mảng phẳng đó **đảo ngược cả vector 4096 phần tử**, tức đảo thứ tự hàng-rồi-cột ngược từ cuối về đầu — tương đương **rot180**, không phải lật ngang.
- **Giải pháp:** phải giữ đúng 2 chiều ảnh trước khi lật:
  ```python
  im2 = im.reshape(64, 64)
  hflip = im2[:, ::-1].reshape(-1)   # lật ngang đúng nghĩa
  vflip = im2[::-1, :].reshape(-1)   # lật dọc
  rot90 = np.rot90(im2, 1).reshape(-1)
  ```
  Với mảng 3 chiều `(B, H, W)` thì `arr[:, :, ::-1]` mới là hflip; `arr[:, ::-1]` là lật theo trục H.
- **Bài học:** trước khi lật/xoay phải xác nhận lại shape bằng `arr.shape` và một test nhỏ trên ảnh biết trước kết quả. Flatten sớm để tối ưu tốc độ rất dễ làm sai ngữ nghĩa hình học.

## 20. Assert "zero-leakage" pass nhưng rỗng

- **Triệu chứng:** notebook 01 in `✓ XÁC NHẬN ZERO-LEAKAGE` với `leak_count = 0`, trong khi 99.1% ảnh test có bản sao dihedral nằm trong train.
- **Nguyên nhân:** assert chỉ duyệt `near_dup_pairs` — danh sách do **chính phép so pixel thô** sinh ra. Cặp bị bỏ sót ở bước sinh danh sách thì cũng không bao giờ được assert nhìn thấy. Assert đúng logic nhưng **miền kiểm tra hẹp hơn miền rủi ro**.
- **Giải pháp:** kiểm định phải **độc lập** với thuật toán cluster, và phải rộng hơn: so từng ảnh val/test với **toàn bộ 6 biến đổi của toàn bộ train**, không dựa vào `near_dup_pairs`.
  ```python
  for name, ref, key_other in [("identity", tr, "id"), ("hflip", trf, "f"),
                               ("vflip", trv, "v"), ("rot180", tr180, "180")]:
      mad = np.sqrt(np.maximum(
          ref_norm[key_other][None, :] + va_norm[:, None]
          - 2.0 * (va @ ref.T), 0.0)) / 128.0
      print(name, (mad < 2.0).sum())
  ```
- **Bài học:** một assert chỉ mạnh bằng **định nghĩa "trùng"** mà nó dùng. Khi chứng minh "không leak", phải hỏi: *phép so này có nhìn thấy đúng loại trùng mà mình lo không?* Ở đây câu trả lời là không — và đó chính là lỗi.

---

## 21. Lỗi `AttributeError: 'list' object has no attribute 'get'` khi đọc `per_class_f1` từ `metrics.json`

- **Vấn đề:** Trong notebook so sánh mô hình, truy xuất `metrics["per_class_f1"].get("Myringosclerosis")` bị văng ngoại lệ `AttributeError: 'list' object has no attribute 'get'`.
- **Nguyên nhân:** Hàm `compute_metrics` trong `src/common/metrics.py` xuất trường `per_class_f1` dưới dạng danh sách số thực `[f1_c0, f1_c1, ...]`, khớp theo thứ tự của danh sách `class_names` (`['Acute Otitis Media', 'Cerumen Impaction', 'Chronic Otitis Media', 'Myringosclerosis', 'Normal']`), chứ không phải cấu trúc `dict`.
- **Giải pháp:** Lấy chỉ số `index` từ `class_names` rồi truy xuất theo vị trí: `per_class_f1[class_names.index(target_class)]`.
- **Kết quả:** Đã patch vào `scripts/generate_test_attention_notebook.py` và `notebooks/jupiter/test/01_test_spatial_attention_fusion.ipynb`.



## 22. `AttributeError: ConvNeXtSpatialAttentionFusion has no attribute backbone` trong inference demo

- **Nguyên nhân:** notebook dựa vào `model.backbone.stages[2]`, nhưng Model D không định nghĩa `backbone`; model giữ stage trong `stage_blocks` và attention tại `cross_attn`.
- **Cách sửa:** lấy attention weights bằng forward hook trên `model.cross_attn`; bỏ hook ngay sau forward. Reshape 196 weights thành bản đồ 14×14 chỉ khi shape tương ứng.
- **Giới hạn:** attention map là visualization, không xác nhận localization tổn thương nếu chưa có ground truth bbox/mask và metric phù hợp.

## 19. Model G — CUDNN crash và OOM calibration

- **Vấn đề 1:** resume train Model G crash ở epoch 13: `CUDNN_STATUS_EXECUTION_FAILED_CUDART` / `StackOverflowException`. Server restart cũng dừng tiến trình.
- **Xử lý:** giữ `best.pt` từ epoch 9, phát lại bằng `--resume`; nếu crash lặp, dùng checkpoint tốt nhất để evaluate thay vì giả định train xong.
- **Vấn đề 2:** `src/calibrate_g.py` batch 8 CUDA → `CUDA error: out of memory`; batch 4 CPU → `DefaultCPUAllocator: not enough memory`.
- **Xử lý:** batch 1 CUDA, freeze params, gom logits CPU từng ảnh, `torch.cuda.empty_cache()` mỗi batch.
- **Vấn đề 3:** notebook `03_g` lỗi `NameError: sample_b0` do nhánh G in info riêng nhưng không gán block mẫu.
- **Xử lý:** generator set `sample_b0 = sample_model.semantic.stages[0].blocks[0]` rồi sinh lại notebook.

- **Vấn đề 4:** calibration gate sai cardinality: logits nhánh 2 cột nhưng nhãn 5 lớp. Đường `pre_gate = F.softmax(gate_logits.mean(dim=1), dim=1)` cho `IndexError: Dimension out of range ... got 1`; nếu bỏ dòng đó, `fit_temperature(gate_logits.mean(dim=1), labels)` cho `RuntimeError: Expected floating point type for target with class probabilities, got Long`. `IndexError: Target 2 is out of bounds.` chỉ xảy ra khi gọi trực tiếp `fit_temperature(gate_logits[N,2], labels)`.
- **Xử lý (2026-12-14):** bỏ fit gate temperature và gate ECE; đọc branch T từ checkpoint (`1.0`); chỉ fit classifier T; ghi provenance `js_mode_source`/`gate_branch_temperature_source`. Backup artifact cũ `calibration.json.bak_2026-12-14`, chạy lại calibration, cập nhật generator notebook.
