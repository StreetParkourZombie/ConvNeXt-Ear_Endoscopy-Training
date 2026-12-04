# 05 — Kế hoạch thực nghiệm

## 1. Câu hỏi thực nghiệm

So sánh ba head trên cùng ConvNeXt-Tiny, dữ liệu, split, pretrained initialization, augmentation, optimizer và ngân sách tuning:

- **B0 — Baseline:** global pooling trên stage cuối, classifier tuyến tính/MLP theo baseline đã khóa.
- **B1 — Concatenation fusion:** global pool output của từng stage đã chọn; projection về dimension thống nhất; concatenate; classifier.
- **B2 — Weighted fusion:** pool + project từng stage; học logits trọng số stage; softmax chuẩn hóa; weighted sum; classifier.

Ghi rõ chính xác stage indices, tensor dimensions, projection, dropout, classifier, pretrained source trong config. Không thay đổi backbone giữa các nhánh.

## 2. Dữ liệu và split

- Xem `02_Nguon_du_lieu_va_URL.md` trước khi chạy.
- Group split theo patient nếu ID có; nếu không, theo ảnh gốc/source ID.
- Split trước augmentation; augmented siblings chỉ thuộc train.
- Validation/test không chứa augmentation variants của train sources.
- Tạo duplicate audit; khóa test label access sau khi hoàn tất split.
- Dataset rows, class distribution và source/patient counts ghi từ manifest, không dựa số file augmentation.

## 3. Quy trình chạy

1. Kiểm tra project, loader, class mapping và dataset integrity.
2. Chạy smoke test 1 epoch trên subset nhỏ để xác nhận tensor shapes, loss, backward, checkpoint và evaluation.
3. Chốt image size, batch size, optimizer, LR/scheduler, epochs, early stopping, augmentation và precision mode.
4. Đóng băng config chung; chạy B0/B1/B2 cùng seed list. Seed list chọn trước, không chọn seed đẹp.
5. Validation dùng cho early stopping/checkpoint/model selection.
6. Đánh giá test đúng một lần trên checkpoint đã chọn; xuất prediction-level file cho paired analysis.
7. Lặp và báo mọi lỗi/failed runs cùng lý do, không âm thầm bỏ.

### Re-implementation từ bài báo (lưu ý từ giảng viên)

Nhiều bài báo không công bố repo chính thức. Trường hợp đó, cài lại theo ý tưởng bài báo là **hợp lệ về mặt khoa học**, với điều kiện:

- Mô tả rõ kiến trúc, kích thước tensor, pooling, projection, classifier và pretrained source theo đúng bài báo.
- Ghi vào báo cáo: "Re-implemented from [citation] without official code" và nêu chi tiết khác biệt so với mô tả gốc nếu có.
- **Nếu code tái hiện có thể sai:** không sửa tuỳ tiện. Phải:
  1. Chỉ ra lỗi cụ thể bằng ví dụ số (output shape, loss value, gradient check).
  2. Phân tích nguyên nhân (ví dụ: sai stage index, pooling axis, weight initialization).
  3. Đề xuất sửa và chạy lại sanity check trước khi commit.
- Sanity check tối thiểu trước khi chạy full experiment:
  - Overfit 1 mini-batch cố định trong 100 bước → loss phải xuống < 0.1.
  - Class order trên disk khớp với config.
  - Random-init macro_f1 ở mức chance (~1/N_CLASS ± 0.1).
  - `fusion_weights` B2 thay đổi sau một bước optimizer.
- Lưu kết quả sanity check vào log cùng với run artifacts.
- Nếu sanity check fail → ghi rõ ở đâu fail + ví dụ output → sửa → chạy lại sanity check trước khi tiếp tục.

### Seed

Protocol mục tiêu: 5 seed nếu tài nguyên cho phép; smoke run để ước lượng thời gian trước khi commit. Tối thiểu 3 seed cho phân tích sơ bộ, nhưng ghi rõ hạn chế. Dùng cùng seed set cho ba cấu hình. Lưu Python/NumPy/PyTorch/CUDA seeds, deterministic flags, DataLoader worker seeding, versions và phần cứng.

## 4. Metrics

**Primary:** Macro-F1 trên test.

**Secondary:** balanced accuracy, accuracy, per-class precision/recall/F1, confusion matrix. Báo số lượng mẫu mỗi lớp. Báo tham số, FLOPs/MACs khi công cụ tin cậy, latency và peak memory nếu đo cùng phần cứng/protocol.

Báo per-seed metrics, Mean ± SD và 95% CI. Với dự đoán paired, dùng paired bootstrap theo source/patient group nếu nhóm có sẵn; nếu không, bootstrap theo ảnh kèm cảnh báo tương quan. Không dùng accuracy đơn lẻ cho dataset mất cân bằng.

## 5. Công bằng và tuning

- Cùng backbone weights, input resolution, data split, transforms, epoch/step budget, optimizer family và tuning budget.
- Bất kỳ khác biệt bắt buộc của head (ví dụ LR/head params) phải ghi trước và có ngân sách search bằng nhau.
- Báo tham số trainable và compute, không chỉ metric.
- Checkpoint selection chỉ từ validation; test không tham gia threshold, hyperparameter hay seed selection.
- B0 là baseline thật; không làm yếu baseline có chủ ý.

## 6. Artifact cần lưu

`configs/` (YAML/JSON), git commit/hash, environment packages, hardware log, split manifest, data hashes, seed list, train logs, best checkpoints, test predictions, metric JSON/CSV, figures, error cases. Không commit ảnh y tế/dữ liệu bị license hạn chế nếu chưa được phép.

## 7. Stop criteria và diễn giải

- Nếu split leakage, source IDs không xác định, label mapping lỗi hoặc duplicate vượt split: dừng; sửa split trước train.
- Nếu smoke test thất bại: sửa lỗi kỹ thuật rồi chạy lại; không tính vào kết quả.
- Nếu tài nguyên không đủ cho 5 seed: giảm model sweep, giữ B0/B1/B2; báo số seed thực tế, không tuyên bố độ ổn định mạnh.
- Nếu B1/B2 không vượt B0 hoặc CI chồng lấp: báo kết quả không chứng minh cải thiện.
- Mọi kết luận giới hạn ở dataset/split này; không dùng từ “chẩn đoán”, “lâm sàng”, “generalizable” nếu không có validation phù hợp.
