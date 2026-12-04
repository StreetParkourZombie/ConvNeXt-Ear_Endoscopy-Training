# 05C — Baseline kỹ thuật Deep Learning

Project này không dùng “3 tầng baseline” của Recommendation System. Baseline phù hợp yêu cầu DL:

| Tầng | Mô hình | Vai trò |
|---|---|---|
| B0 | ConvNeXt-Tiny, head trên stage cuối | Baseline bắt buộc |
| B1 | ConvNeXt-Tiny + concat multi-level fusion | Fusion đơn giản |
| B2 | ConvNeXt-Tiny + learned weighted multi-level fusion | Fusion có trọng số |

## Quy tắc

- Cùng pretrained weights, input, transforms, split, optimizer, epochs, seed và tuning budget.
- B0 không được làm yếu để tạo lợi thế cho fusion.
- Báo thêm trainable parameters, compute/latency nếu đo được.
- B1/B2 phải có ablation rõ stage nào dùng, pooling/projection ra sao, classifier nào.
- Nếu B2 dùng thêm tham số, báo trade-off; metric cao hơn chưa đủ để kết luận tốt hơn.
- Không gọi B1/B2 “SOTA” hoặc “mô hình mới” nếu chưa kiểm tra literature đầy đủ.
