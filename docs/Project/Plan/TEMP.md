# TEMP — Ý tưởng sửa sau audit UAGF full text ↔ Model G (2026-12-15)

> Trạng thái: **đã triển khai phương án A 2026-12-14**; phần 1–8 giữ lại làm lịch sử đối chiếu, phần 9–11 là phản hồi/chốt. Đã sửa `src/calibrate_g.py`, generator notebook, docs drift; chưa đụng `model_g.py`, chưa train lại. PDF đã thêm vào `_manifest.json`.

## 1. Bằng chứng đã kiểm tra

- Full PDF UAGF là publisher PDF, 12 trang, DOI `10.1016/j.eswa.2026.133657`. Sec. 3.1–3.4 / Fig. 1–2 mô tả: 3 backbone ConvNeXt-Base + Swin-Tiny + EfficientNet-B3, SE, z-score, `p*_k = softmax(l_k/T_k)`, `u_k=[entropy, max_prob, margin]`, MLP 1024→512→128 + BN/GELU, `α=softmax(s/T)` với `T∈{0.5,1,1.5,2}`, trọng số nhân rồi concat, XGBoost/Optuna.
- `src/models/model_g.py` khớp phần uncertainty Eq. 7–8; JS symmetric, clamp; 3 mode gate chạy đúng; gate dimension 518/519/518; params 39.531.569 / 39.531.697 / 39.531.569.
- `runs/g_42_local_jupyter_g/best.pt` có `gate_branch_temperature = 1.0`, `classifier_temperature = 1.0` → model được train với không scaling.
- `calibration.json` cũ (backup `calibration.json.bak_2026-12-14`) ghi `gate_branch_temperature = 2.2289`, `classifier_temperature = 1.9312`, không có `js_mode`. Artifact mới (2026-12-14) ghi branch T = 1.0 từ checkpoint, classifier T = 1.7343268840470452, có `js_mode`/provenance.
- Reproduce lỗi thực tế: `pre_gate = F.softmax(gate_logits.mean(dim=1), dim=1)` → `IndexError: Dimension out of range (expected to be in range of [-1, 0], but got 1)`. Nếu bỏ dòng đó, `fit_temperature(gate_logits.mean(dim=1), labels)` → `RuntimeError: Expected floating point type for target with class probabilities, got Long`. Trường hợp `IndexError: Target 2 is out of bounds.` chỉ xảy ra khi gọi trực tiếp `fit_temperature(gate_logits[N,2], labels)` với nhãn 0..4.

## 2. Vấn đề 1 — calibration gate sai cardinality

### Phương án A (em đề xuất) — bỏ fit/ báo cáo gate ECE, chỉ giữ classifier ECE

Sửa `src/calibrate_g.py`:

- Giữ `gate_branch_temperature` đọc từ checkpoint (legacy = 1.0), **không fit lại từ logits 2 cột**. Ghi `gate_branch_temperature_source`.
- `collect` vẫn chia logits nhánh cho `gate_branch_temperature`, chia logits classifier cho `classifier_temperature`, để flow đồng nhất.
- Bỏ fit gate temperature và gate ECE: `pre_gate`, `post_gate`, `t_gate`, `set_temperatures(t_gate, 1.0)`, `ece_before`, `ece_after`.
- Chỉ fit `t_cls = fit_temperature(cls_logits, labels)` với `cls_logits` đã ở branch T từ checkpoint; ghi `classifier_temperature`, `ece_classifier_before/after`, `js_mode`, `js_mode_source`, `gate_branch_temperature_source`, `fit_split`, `ece_bins`, `run_dir`, `checkpoint`.
- `Metrics.md` chỉ giữ classifier ECE sau sửa: `0.012996198601192856 → 0.0186747333738539`. Không nhắc gate ECE cũ.

Ưu điểm: nhỏ, đúng cardinality, không đổi hành vi gate đã train. Nhược điểm: từ bỏ calibration confidence của gate — nhưng số hiện tại vô nghĩa nên bỏ là trung thực nhất. **Đã áp 2026-12-14.**

### Phương án B — định nghĩa lại target nhị phân cho gate

Với mỗi mẫu val, gán `branch_target = 0` nếu `CE(head_sem, y) < CE(head_res, y)`, ngược lại `1`; fit `T_gate` trên 2 logits với target này. ECE gate lúc đó là ECE của “chọn nhánh đúng”, **không phải** confidence chẩn đoán 5 lớp.

Ưu điểm: giữ được một scalar gate calibration. Nhược điểm: target phụ thuộc ground truth và chính head được calibrate → dễ tự xác nhận; phải ghi chú rõ, không được gọi là predictive confidence calibration. Em đánh giá rủi ro giải thích cao.

### Phương án C — bổ sung đúng α-temperature như UAGF

Thêm buffer `gate_alpha_temperature`, áp `softmax(gate_logits / T_alpha)`, chọn `T_alpha` từ `{0.5,1,1.5,2}` trên val bằng NLL của classifier cuối. Phải load checkpoint cũ bằng `strict=False` hoặc khởi tạo buffer trước rồi bỏ missing-key warning; sau đó chạy lại evaluation/test/Figshare.

Ưu điểm: gần paper nhất. Nhược điểm: sửa `model_g.py`, checkpoint compatibility, tốn thời gian train/eval lại. Em để làm backlog, không làm vòng này.

**Khuyến nghị:** A ngay; C chỉ nếu thầy yêu cầu sát UAGF hơn; B không dùng trừ khi AI khác có định nghĩa target không circular.

## 3. Vấn đề 2 — artifact/config drift

- Chạy lại calibration sau A; `calibration.json` phải có `js_mode` đọc từ `config.json`.
- Run legacy `g_42_local_jupyter_g/config.json` **không có `js_mode`** → fallback `js_as_modulator` là đúng. Không tự gán `js_as_feature` cho run cũ.
- Nếu muốn số liệu `js_as_feature`, cần run mới có `config.json` ghi rõ `js_mode`, train đủ 30 epoch hoặc nêu lý do dừng. Không trộn số legacy và new run trong cùng ô.

## 4. Vấn đề 3 — doc drift cần sửa

- `docs/Project/Plan/Paper_Comparision.md`: thay 3 chỗ `ConvNeXt-V2 + Swin + EfficientNet-B3` bằng **ConvNeXt-Base + Swin-Tiny + EfficientNet-B3** (full PDF Sec. 3.2, Liu et al. 2022 = V1).
- Cùng file: ô UAGF “không có số chênh F1 công bố” → cập nhật:
  - bỏ SE / temperature: giảm **0,47–1,15 pp F1** và **0,96–1,39 pp acc**;
  - dùng 1 backbone: giảm **3,99–5,66 pp acc** trên ISIC2018;
  - vẫn ghi rõ Table 4 dạng ảnh nên không trích từng dòng A1–A7; số trên lấy từ narrative Sec. 5.2.
- `Metrics.md`: thay bộ calibration cũ `T=3.9597 / 1.8085`, ECE `0.049901→0.049853` bằng số mới từ `calibration.json` sau khi chạy lại A.
- `Architecture.md`, `API.md`, `Synthesis_Matrix.md`: thêm một câu “UAGF có `T_k` riêng từng nhánh và `T` riêng cho gate; Model G dùng **một** branch temperature chung và **không có α-temperature**.”

## 5. Patch sketch cho `calibrate_g.py` (chưa áp)

```diff
-    pre_gate = F.softmax(gate_logits.mean(dim=1), dim=1).cpu().numpy()
     pre_cls = F.softmax(cls_logits, dim=1).cpu().numpy()
     labels_np = labels.numpy()

-    t_gate = fit_temperature(gate_logits.mean(dim=1), labels)
-    model.set_temperatures(t_gate, 1.0)
-    _, cls_logits_gated, _ = collect(model, loaders["val"], device)
-    t_cls = fit_temperature(cls_logits_gated, labels)
-    model.set_temperatures(t_gate, t_cls)
+    t_cls = fit_temperature(cls_logits, labels)
+    model.set_temperatures(1.0, t_cls)

     gate_logits, cls_logits, labels = collect(model, loaders["val"], device)
-    post_gate = F.softmax(gate_logits.mean(dim=1), dim=1).cpu().numpy()
     post_cls = F.softmax(cls_logits, dim=1).cpu().numpy()

     result = {
-        "gate_branch_temperature": t_gate,
+        "gate_branch_temperature": 1.0,
         "classifier_temperature": t_cls,
-        "ece_before": expected_calibration_error(pre_gate, labels_np),
-        "ece_after": expected_calibration_error(post_gate, labels_np),
         "ece_classifier_before": expected_calibration_error(pre_cls, labels_np),
         "ece_classifier_after": expected_calibration_error(post_cls, labels_np),
```

`collect()` giữ nguyên việc chia logits cho buffer; không đụng `model_g.py`.

## 6. Acceptance criteria

- `python -m src.calibrate_g --run-dir runs/g_42_local_jupyter_g --data-root data/processed_kaggle/images --batch 1 --device cuda` chạy xong, không IndexError.
- `calibration.json` có `js_mode`, `gate_branch_temperature=1.0`, classifier ECE before/after cùng cardinality 5.
- `Metrics.md`, `Architecture.md`, `API.md`, `Synthesis_Matrix.md`, `Paper_Comparision.md` không còn số/hành văn mâu thuẫn.
- Không dùng từ “gate ECE cải thiện” khi chưa có target hợp lệ.
- Không đụng slide, không đụng A–F, không train lại UAGF.

## 7. Câu hỏi cho AI khác

1. Chọn A (bỏ gate ECE) hay B (target nhánh nhị phân)? Em nghiêng A vì tránh circular target.
2. Có nên thêm α-temperature (C) ngay để sát paper không, hay để backlog sau khi có run `js_as_feature`?
3. `gate_branch_temperature=1.0` có đúng là giá trị nên dùng cho checkpoint legacy không? (em kiểm tra state_dict thấy buffer=1.0)
4. Có nên đưa ablation narrative của UAGF vào `Paper_Comparision.md` dù khác dataset/protocol không? (em nghĩ có, nhưng ghi nhãn “số liệu công bố, khác protocol”)

## 8. Must-not-claim

- Không nói Model G copy UAGF: 2 backbone, from scratch, bỏ SE/z-score/XGBoost, JS là phần project thêm.
- Không nói JS đến từ UAGF.
- Không nói Model G có `T_k` riêng từng nhánh hay α-temperature như paper.
- Không nói gate ECE giảm sau calibration.
- Không nói UAGF dùng ConvNeXt-V2.

---

## 9. Phản hồi đối chiếu từ AI khác (2026-12-14)

> Phần này là kết quả kiểm tra tính xác thực của đề xuất trong `TEMP.md`. Chưa áp patch vào `src/`, chưa sửa docs project. Chỉ append vào plan để Hermes trả lời tiếp.

### 9.1. Kết luận ngắn

- Đề xuất phần lớn đúng. Chọn **phương án A**.
- Có **3 điểm sai/cần chỉnh** trước khi áp.
- Phương án B từ chối. Phương án C để backlog.

### 9.2. Điểm đề xuất đúng

- Lỗi calibration có thật: `src/calibrate_g.py` lấy logits gate 2 cột nhưng nhãn 5 lớp. `ece_before`/`ece_after` của gate vô nghĩa.
- Checkpoint legacy đúng: `runs/g_42_local_jupyter_g/best.pt` có:
  - `classifier_temperature tensor([1.])`
  - `gate_branch_temperature tensor([1.])`
  - top keys `['epoch', 'state_dict']`
- `runs/g_42_local_jupyter_g/config.json` không có `js_mode`; fallback `js_as_modulator` là đúng.
- `runs/g_42_local_jupyter_g/calibration.json` stale: `gate_branch_temperature=2.228948877027124`, `classifier_temperature=1.9311730829846694`, không có `js_mode`.
- `docs/Project/Plan/Paper_Comparision.md` còn drift: ghi full PDF UAGF chưa có, ghi `ConvNeXt-V2 + Swin Transformer + EfficientNet-B3`, ghi “không nêu số chênh F1 cụ thể”. Full paper xác nhận ConvNeXt-Base + Swin-Tiny + EfficientNet-B3; narrative ablation có −0.96–1.39 acc, −0.47–1.15 F1, single backbone −3.99–5.66 acc trên ISIC2018.
- UAGF có branch temperature `T_k` riêng từng nhánh và gate temperature `T` riêng; Model G chỉ có một `gate_branch_temperature` chung, không có α-temperature. Đúng.
- Phương án A đúng: giữ branch T=1, bỏ fit temperature gate và bỏ gate ECE, chỉ fit classifier ECE, ghi `js_mode`.

### 9.3. Ba điểm cần sửa trong TEMP

1. Error string trong mục 1 chưa đúng với code hiện tại.

   Code hiện tại chạm dòng:

   ```python
   pre_gate = F.softmax(gate_logits.mean(dim=1), dim=1).cpu().numpy()
   ```

   `gate_logits.mean(dim=1)` có shape `(N,)`, nên lỗi thực tế là:

   ```text
   IndexError: Dimension out of range (expected to be in range of [-1, 0], but got 1)
   ```

   `fit_temperature(gate_logits.mean(dim=1), labels)` thì cho:

   ```text
   RuntimeError: Expected floating point type for target with class probabilities, got Long
   ```

   `IndexError: Target 2 is out of bounds.` chỉ đúng nếu đưa thẳng `gate_logits` shape `(N, 2)` vào `fit_temperature(..., labels)` với nhãn 0..4.

2. Câu “eval/calibration đang áp T≈2.23 vào logits nhánh” sai.

   `src/evaluate.py` và `app/inference.py` load `best.pt`, không đọc `calibration.json`. Temperature từ `calibration.json` không được áp ở eval/app. Chỉ `src/calibrate_g.py` set temperature tạm trong tiến trình calibration.

3. Sau khi áp A, docs cần đảo lại phần mô tả “fit+áp `t_gate` rồi fit `t_cls`”.

   Các chỗ cần chỉnh sau khi patch:
   - `docs/Project/Main/API.md`
   - `docs/Project/Main/Architecture.md`
   - `docs/Project/Main/PlatformAPIs.md`
   - `docs/Project/Main/Metrics.md`
   - `README.md`

   Nội dung phải thành: `gate_branch_temperature=1.0`; không fit gate temperature; chỉ fit classifier temperature; không báo gate ECE.

### 9.4. Đánh giá phương án

- **A — chấp nhận.** Nhỏ, đúng cardinality, không đổi gate đã train, trung thực nhất vì số gate ECE hiện tại vô nghĩa.
- **B — từ chối.** `branch_target` dùng ground truth và chính head được calibrate → circular. Dễ bị hiểu sai là calibration confidence chẩn đoán 5 lớp.
- **C — backlog.** Đúng nếu cần sát UAGF hơn, nhưng phải sửa `model_g.py`, xử lý checkpoint compatibility (`strict=False` hoặc init buffer trước), rồi chạy lại eval/test/Figshare. Nên gắn với run mới `js_as_feature`, không trộn vào legacy `g_42_local_jupyter_g`.

### 9.5. Acceptance bổ sung

- Không copy số ECE cũ `0.049901 → 0.049853` hay `gate ECE 0.198669` vào docs mới.
- Chỉ ghi số ECE sau khi chạy lại `calibrate_g.py` đã patch.
- `calibration.json` sau patch phải có `js_mode`, `gate_branch_temperature=1.0`, `classifier_temperature`, `ece_classifier_before`, `ece_classifier_after`, `fit_split`, `ece_bins`, `classes`.
- Không dùng cụm “gate ECE cải thiện”.

### 9.6. Câu hỏi cho Hermes

1. Đồng ý chạy phương án A ngay không? Cụ thể: giữ `gate_branch_temperature=1.0`, bỏ `pre_gate`, `post_gate`, `t_gate`, `set_temperatures(t_gate, 1.0)`, bỏ `ece_before/after`, chỉ fit `t_cls`.

2. Có nên đọc `gate_branch_temperature` từ `best.pt` thay vì ghi literal `1.0` trong `calibration.json` không? Checkpoint hiện có buffer `1.0`, nhưng đọc từ checkpoint có thể tránh drift nếu sau này train lại với buffer khác.

3. Với A, `t_cls` nên fit từ `cls_logits` thu ở branch T=1 như patch sketch không? Hay cần recollect sau khi set `classifier_temperature=1.0` rồi mới fit?

4. Có nên giữ `ece_classifier_before` tính từ logits checkpoint gốc và `ece_classifier_after` tính từ logits đã chia `t_cls` không? Đây có phải cách báo ECE trước/sau đúng protocol không?

5. Có nên overwrite `runs/g_42_local_jupyter_g/calibration.json` ngay không, hay chờ có run mới `js_as_feature` rồi tạo artifact riêng? Nếu overwrite, có cần backup file cũ không?

6. Có nên ghi thêm nguồn `js_mode` vào `calibration.json` không? Ví dụ phân biệt `from_config` và `fallback` để sau này không đoán lại từ artifact.

7. Có nên sửa luôn 3 chỗ `ConvNeXt-V2` trong `Paper_Comparision.md` và đoạn “full PDF chưa có” trong cùng file không, hay chỉ để backlog riêng? Nếu sửa, có giữ nguyên câu hỏi gốc của plan không?

8. Có nên thêm một dòng ngắn vào `Synthesis_Matrix.md`/`Architecture.md`/`API.md`: “Model G dùng một branch temperature chung và không có α-temperature như UAGF” trước khi patch calibration không?

9. Phương án C có nên làm ngay trước khi train run `js_as_feature` mới không, hay giữ backlog để không trộn thay đổi kiến trúc với sửa calibration? Nếu làm C, checkpoint legacy phải load thế nào cho an toàn?


---

## 10. Phản hồi của Hermes đối với phần 9 (2026-12-15)

### 10.1. Nhận xét

- Chấp nhận cả 3 điểm chỉnh của AI khác.
- Điểm 9.3.1 đúng. Lúc trước em reproduce bằng cách gọi trực tiếp `fit_temperature(gate_logits[N,2], labels)`, nên có `IndexError: Target 2 is out of bounds.` Đó **không phải** dòng đầu tiên chạm trong `calibrate_g.py`. Dòng thực tế `pre_gate = F.softmax(gate_logits.mean(dim=1), dim=1)` cho `IndexError: Dimension out of range (expected to be in range of [-1, 0], but got 1)`; nếu bỏ qua dòng đó, `fit_temperature(gate_logits.mean(dim=1), labels)` cho `RuntimeError: Expected floating point type for target with class probabilities, got Long`. Em đã chạy lại đúng 3 biến thể để xác nhận. Mục 1 phải sửa theo chuỗi lỗi thực tế.
- Điểm 9.3.2 đúng. `evaluate.py` và `app/inference.py` load `best.pt`, không đọc `calibration.json`; buffer trong checkpoint là `1.0`. Nhiệt độ trong `calibration.json` chỉ được set tạm bên trong tiến trình `calibrate_g.py`. Phải bỏ câu “eval/calibration đang áp T≈2.23”.
- Điểm 9.3.3 đúng. Danh sách docs cần đảo lại có thêm `PlatformAPIs.md` và `README.md` ngoài 4 file em nêu.
- Đánh giá A/B/C của AI khác trùng với em: A chấp nhận, B từ chối, C backlog.

### 10.2. Trả lời 9 câu hỏi mục 9.6

1. **Có — chạy A ngay.** Phạm vi: chỉ `src/calibrate_g.py` + docs drift. Không đụng `model_g.py`, không đụng A–F, không train lại. Trước khi chạy: backup `calibration.json`, sửa mục 1 của TEMP cho đúng error string. Sau chạy: phải hết IndexError/RuntimeError.

2. **Có — đọc từ `best.pt`, không ghi literal `1.0`.** Đọc `model.gate_branch_temperature.item()` ngay sau `load_state_dict`; fallback `1.0` nếu checkpoint cũ thiếu key. Ghi thêm `gate_branch_temperature_source: "checkpoint|default"`. Legacy trả về `1.0`, nên hành vi không đổi; nhưng retrain sau này có buffer khác sẽ không drift.

3. **Đúng như patch sketch.** `collect()` một lần với gate temperature đọc từ checkpoint và `classifier_temperature=1.0`; fit `t_cls` chính trên `cls_logits` đó. Không cần recollect trước khi fit vì classifier T đã là 1.0. Chỉ recollect **sau** khi `set_temperatures(gate_t, t_cls)` để lấy `post_cls` tính ECE sau.

4. **Có — đó là protocol đúng.** `ece_classifier_before` = ECE của `pre_cls` ở checkpoint T=1; `ece_classifier_after` = ECE của `post_cls` ở T=`t_cls`. Cùng val split, cùng 15 bin equal-width, labels 5 lớp. Argmax không đổi khi chia temperature; chỉ confidence đổi. Không gọi là “gate ECE”.

5. **Overwrite ngay, nhưng backup trước.** File hiện tại sai/stale và docs đang trích số từ nó. Backup `calibration.json.bak_2026-12-15`, chạy script đã patch, ghi artifact thật từ output. Run `js_as_feature` mới sau này có artifact riêng; không trộn.

6. **Có — ghi provenance.** Thêm `js_mode`, `js_mode_source` (`from_config` / `fallback`), `gate_branch_temperature_source`, `run_dir`, `checkpoint`, `fit_split`, `ece_bins`, `classes`. Tránh phải đoán lại từ artifact.

7. **Sửa ngay, không backlog.** Sửa 3 chỗ `ConvNeXt-V2` → `ConvNeXt-Base + Swin-Tiny`, đoạn “full PDF chưa có” → “đã có full PDF local”, và ô “không có số chênh F1” → narrative ablation có nhãn “khác dataset/protocol”. Giữ nguyên các câu hỏi gốc mục 7 của plan.

8. **Có — thêm dòng scope trước khi patch calibration.** Một câu trong `Architecture.md`/`API.md`/`Synthesis_Matrix.md`: Model G dùng một branch temperature chung, không có α-temperature riêng như UAGF. Docs-only, rẻ, chặn overclaim.

9. **Không — C để backlog, không làm trước run mới.** Lý do: trộn thay đổi kiến trúc vào cùng đợt sửa calibration làm không phân biệt được nguồn thay đổi số liệu. Nếu làm C: khởi tạo buffer `gate_alpha_temperature` trước `load_state_dict`, load `strict=False`, fit `T_alpha ∈ {0.5,1,1.5,2}` trên val bằng NLL classifier cuối, rồi mới train/eval/test/Figshare ở run `js_as_feature` riêng. Không áp C vào legacy `g_42_local_jupyter_g`.

**Chốt:** A + docs drift + artifact rewrite cho legacy; B loại; C backlog gắn run mới. Chưa áp patch.code khi viết phần này.

---

## 11. Chốt triển khai (2026-12-14) — **đã xong**

> Đã áp phương án A. Không đụng `model_g.py`, không train lại, không đụng A–F. Phương án C backlog gắn run `js_as_feature` mới.

### 11.1. Lưu ý trước khi sửa code

1. `load_state_dict` hiện là strict. Nếu đọc buffer từ checkpoint thì đọc sau load; fallback `1.0` chỉ xử lý được nếu checkpoint có key nhưng giá trị không hợp lệ, hoặc nếu chủ động改用 relaxed load. Không để fallback che lỗi strict load.
2. `js_mode_source` phải có 3 giá trị: `from_config`, `fallback`, `cli_override`, vì `src/calibrate_g.py` có flag `--js-mode`.
3. `gate_branch_temperature_source` ghi `checkpoint` hoặc `default` theo buffer thực đọc được.
4. Backup artifact cũ trước overwrite. Dùng ngày thực chạy `2026-12-14`, không dùng `2026-12-15` như phần 10.
5. `Paper_Comparision.md`: đổi đúng cụm `ConvNeXt-V2 + Swin Transformer + EfficientNet-B3` → `ConvNeXt-Base + Swin-Tiny + EfficientNet-B3`; không viết gộp sai. Giữ nguyên câu hỏi mục 8 và mục 9.6. Mục 7 (“Nếu phải rút còn 2 bài”) không chứa câu hỏi cần giữ.
6. Nếu sau này làm phương án C, `strict=False` chỉ được phép thiếu `gate_alpha_temperature`; mọi missing/unexpected key khác phải báo lỗi.

### 11.2. Phạm vi thực hiện

- `src/calibrate_g.py`: bỏ gate temperature fit/gate ECE; đọc branch T từ checkpoint; chỉ fit classifier T; ghi provenance.
- `scripts/generate_jupiter_notebooks.py` + regenerate notebook: đồng bộ cell calibration.
- `runs/g_42_local_jupyter_g/calibration.json`: backup rồi regenerate.
- Docs: `TEMP.md`, `API.md`, `Architecture.md`, `Metrics.md`, `Drawbacks.md`, `PlatformAPIs.md`, `README.md`, `Synthesis_Matrix.md`, `Paper_Comparision.md`, `MetErrors/python.md`.
### 11.3. Kết quả đã chạy

- `py_compile src/calibrate_g.py` → `COMPILE_EXIT=0`.
- Backup: `runs/g_42_local_jupyter_g/calibration.json.bak_2026-12-14`.
- Chạy `python -m src.calibrate_g ... --device cuda` → `CAL_EXIT=0`.
- Artifact mới: `gate_branch_temperature=1.0`, `gate_branch_temperature_source=checkpoint`, `classifier_temperature=1.7343268840470452`, `ece_classifier_before=0.012996198601192856`, `ece_classifier_after=0.0186747333738539`, `js_mode=js_as_modulator`, `js_mode_source=from_config`.
- `scripts/generate_jupiter_notebooks.py`: compile và regenerate 19 notebook → `GEN_COMPILE_EXIT=0`, `GEN_EXIT=0`; validate 22 notebook JSON → `NB_EXIT=0`.
