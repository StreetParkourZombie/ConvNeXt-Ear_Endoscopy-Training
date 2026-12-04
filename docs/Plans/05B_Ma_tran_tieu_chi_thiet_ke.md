# 05B — Ma trận tiêu chí thiết kế nghiên cứu

Áp dụng nguyên tắc từ hướng dẫn PPNCKH của project: dữ liệu, baseline, tuning công bằng, code/provenance, seed, phần cứng, split, metric và kiểm định. Đây là checklist thiết kế, không phải chứng nhận bài nào đạt chất lượng.

| Tiêu chí | Cách áp dụng trong đề tài | Bằng chứng phải lưu | Rủi ro nếu thiếu |
|---|---|---|---|
| Dataset/source | Xác minh URL, license, citation, version | dataset audit + README nguồn | Không tái lập/vi phạm điều kiện dữ liệu |
| Đơn vị quan sát | Phân biệt ảnh gốc, patient/source, augmented variant | manifest IDs | Pseudoreplication, leakage |
| Split | Group split theo patient/source; split trước augment | split manifest + duplicate audit | Test contamination |
| Baseline | B0 ConvNeXt-Tiny stage cuối; cùng pretrained initialization | config/model code | Không đo được lợi ích fusion |
| Ablation | B0 vs concat vs weighted fusion | configs + predictions | Không tách được hiệu ứng thiết kế |
| Tuning budget | Cùng số trial/epoch và rule chọn checkpoint | tuning log | So sánh thiên lệch |
| Seeds | Cùng seed list cho từng nhánh, chọn trước | seed/run table | Không đánh giá biến thiên |
| Compute | Ghi GPU/CPU, RAM/VRAM, software versions, wall-clock | hardware log | Không tái lập chi phí |
| Metrics | Macro-F1 primary; balanced accuracy/per-class metrics secondary | metric CSV/JSON | Accuracy che lấp lớp yếu |
| Inference | Locked test, validation-only selection | test predictions + protocol | Test overfitting |
| Statistics | Mean±SD, CI; paired analysis theo source/patient khi khả thi | script + output | Claim thiếu uncertainty |
| Reproducibility | Code commit, configs, hashes, logs | artifact inventory | Không audit được kết quả |
| Re-implementation | Nếu không có repo gốc: ghi rõ "re-implemented from [citation]"; so sánh với bản mô tả gốc; sanity check | sanity log, run artifacts | Lỗi implementation ẩn, không phát hiện được |
| Phản chứng lỗi code | Nếu kết quả bất thường hoặc sanity check fail: chỉ ra lỗi cụ thể bằng ví dụ số → phân tích nguyên nhân → sửa → chạy lại sanity | debug log, trước/sau output | Sửa code tùy tiện không có bằng chứng |
| External validity | Claim giới hạn dataset; external cohort chỉ khi có | limitations | Khái quát hóa quá mức |

## Release gate

Chưa bắt đầu full runs tới khi: dataset source/license audit xong; group split không có sibling leakage; class mapping đúng; B0/B1/B2 implementation được smoke-test; seed/config/hardware log có template; metric code được kiểm trên toy example.
