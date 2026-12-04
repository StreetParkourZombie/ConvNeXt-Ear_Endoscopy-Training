# Kế hoạch triển khai theo Phase — Deep Learning

> Mỗi phase có **gate** rõ ràng. Không sang phase sau nếu chưa đạt gate. Thời gian ước lượng ghi để giúp anh cắt từng phần nếu khan thời gian.

## Phase 0 — Data Audit, Split & Provenance Control  *(ưu tiên tuyệt đối, chặn mọi phase sau)*

**Vì sao chạy trước:** Konrada et al. 2026 (BSPC Q1) cho thấy kết luận trên dữ liệu nhỏ vô nghĩa nếu split sai; Sundaresan et al. 2026 (PLOS ONE Q1) cảnh báo bias chất lượng dữ liệu otoscopy.

- [ ] Kiểm kê 3.000 ảnh gốc (5 lớp × 600), 2.922 unique SHA-256.
- [ ] Tạo `source_id` cho mỗi ảnh gốc → manifest `source_id, path, class, split, parent_id, augmentation_config, seed`.
- [ ] **Review 19 near-duplicate candidate hiện cắt ngang split** → dánh nhãn duplicate / gần trùng / độc lập.
- [ ] **Regenerate split theo `source_id`** (stratified), rồi mới augment train-only. Val/test = ảnh gốc nguyên bản.
- [ ] Duplicate audit sau split: hash chính xác + perceptual hash (pHash/dHash) trong và giữa các split.
- [ ] Kiểm tra phân bố lớp sau split; ghi rõ số ảnh gốc mỗi lớp mỗi split.

**Gate G0:** split manifest có số liệu đếm chính xác; 0 ảnh augment trong val/test; 0 duplicate chính xác cắt ngang split; 19 candidate đã được phán quyết. → Đạt mới sang Phase 1.

**Nếu thiếu thời gian:** tối thiểu review 19 candidate + regenerate split. Không được bỏ.

---

## Phase 1 — Pipeline Setup & Pilot Run (Seed 42)  *(đã có sẵn một phần)*

- [x] Cố định framework: PyTorch + `timm`/ConvNeXt official (`facebookresearch/ConvNeXt`), pretrained ImageNet-1K.
- [x] Pilot Gate G4: kiểm tra luồng train, logging, checkpoint.
- [x] Chạy 3 mô hình seed 42:
  - **Model A (B0)** — Stage 4 features only: Acc `0.9970`, Macro-F1 `0.9962`, latency `9.41 ms`
  - **Model B (B1)** — Concat Fusion: Acc `0.9941`, Macro-F1 `0.9930`
  - **Model C (B2)** — Learned Weighted Fusion: Acc `0.9852`, Macro-F1 `0.9818`
- [ ] **Ghi config đầy đủ** của cả 3 mô hình vào `configs/`: stage indices, tensor dims, projection, dropout, classifier, pretrained source, optimizer, LR/scheduler, epochs, early stopping, batch size, image size, precision mode, augmentation.
- [ ] Ghi hardware log: GPU, CPU, RAM, `nvidia-smi`, phiên bản torch/timm/cuda, Python.
- [ ] Lưu **theo seed 42**: predictions từng ảnh (để paired analysis sau).

**Gate G1:** 3 config đầy đủ + hardware log + predictions seed 42 lưu. → Đạt mới sang Phase 2.

---

## Phase 2 — Multi-seed Controlled Comparison *(phần tốn thời gian nhất)*

- [ ] Seed set cố định: **42, 2024, 7** (mục tiêu 5: thêm 123, 2025). Chọn trước, **không** chọn theo kết quả.
- [ ] Chạy A/B/C × seed set với **cùng** hyperparameters, kiến trúc, optimizer, scheduler, epoch budget, tuning budget.
- [ ] Lưu logs + predictions từng run.
- [ ] Tính **Mean ± SD** cho Macro-F1, balanced accuracy, accuracy, per-class F1/recall.

**Gate G2:** ≥ 3 seed cho cả 3 model, không có run lỗi chưa báo. → Đạt mới sang Phase 3.

**Cắt giảm nếu khan thời gian:** giữ 3 model + 3 seed (tối thiểu). Không được giảm số model xuống 2.

---

## Phase 3 — Đo chi phí tính toán *(RQ3, 1 lần duy nhất)*

Theo Mamun et al. 2025 (đo latency/energy **thật**, không suy từ FLOPs) và Xia et al. 2025 (đo trên thiết bị hạn chế):

- [ ] Params (trainable / total) cho A/B/C.
- [ ] FLOPs/MACs bằng công cụ tin cậy (`fvcore` hoặc `thop`); **cross-check** với số liệu tham chiếu ConvNeXt-tiny ~28M params / ~4.5 GFLOPs @224² (Wang et al. 2026, Neurocomputing Q1).
- [ ] **Latency**: warmup → N lần lặp, báo mean ± std; ghi rõ GPU/CPU, số thread, batch size, dtype, input size.
- [ ] Peak memory (GPU nếu có).
- [ ] Lập bảng trade-off: ΔMacro-F1 vs Δparams / ΔFLOPs / Δlatency.

**Gate G3:** 3 model × 3 đại lượng trên cùng máy, có std. → Sang Phase 4.

---

## Phase 4 — Phân tích & Báo cáo

- [ ] **RQ1:** ΔMacro-F1 (B1−B0, B2−B0, B2−B1) + paired bootstrap CI theo ảnh; Wilcoxon signed-rank trên cặp seed.
- [ ] **RQ2:** bảng Mean ± SD; per-class F1/recall ± SD; **rank-stability matrix**; đối chiếu Konrada 2026.
- [ ] **RQ3:** bảng trade-off (Phase 3).
- [ ] Confusion matrix cho 3 model (seed tốt nhất theo validation **và** seed 42 để so sánh công bằng).
- [ ] **Giải thích cơ chế:** correlation matrix giữa feature stage 1–4 của ConvNeXt-Tiny trên tập val (theo Zhu et al. 2023 — feature các stage có redundancy) → giải thích vì sao fusion có/không giúp.
- [ ] Bảng so sánh với Paranthaman 2026 (cùng metric macro-F1, khác dataset → chỉ so **mức độ delta**, không so số tuyệt đối).
- [ ] Báo cáo IMRAD/IEEE: Introduction (gap hẹp + RQ), Methods (protocol, DSRM, biến số, H0/H1, validity threats), Results (RQ1–RQ3, negative results), Discussion (trade-off, hạn chế, external validity), Conclusion.
- [ ] **Limitations bắt buộc:** dataset 1 nguồn, n=3.000 ảnh gốc, không patient-group split, không external validation, số seed hạn chế.

**Deliverables cuối:** configs/seeds/hardware log · split manifest + leak audit · predictions từng ảnh · metric JSON/CSV · figures · bảng trade-off · báo cáo IMRAD.

---

## Ưu tiên nếu thiếu thời gian (thứ tự cắt)

1. **Không cắt:** Phase 0 (split/duplicate) — sai thì mọi thứ sau vô nghĩa.
2. **Không cắt:** 3 model A/B/C.
3. **Cắt được:** seed 5 → 3.
4. **Cắt được:** split thứ hai (kiểm tra độ nhạy split) — nêu rõ hạn chế.
5. **Cắt được:** correlation matrix stage↔stage (nice-to-have, không bắt buộc cho RQ1–RQ3).
6. **Cắt được:** calibration, Grad-CAM.
