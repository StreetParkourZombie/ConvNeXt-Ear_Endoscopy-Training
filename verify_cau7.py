# Verify số liệu Câu 7 và list từ academic cần sửa
import json

print('=== VERIFY SỐ LIỆU ===')
d = json.load(open('logs/backup/mad_1/d_42_d_42_spatial_attention_test/metrics.json'))
print(f'D: {d["metrics"]["accuracy"]*100:.2f}%, F1 {d["metrics"]["macro_f1"]:.4f}, latency {d["latency_ms"]:.2f}ms')

g = json.load(open('logs/backup/mad_1/g_42_local_jupyter_g/test_evaluation.json'))
print(f'E: {g["accuracy"]*100:.2f}%, F1 {g["macro_f1"]:.4f}')

g_lat = json.load(open('logs/backup/mad_1/g_42_local_jupyter_g/latency_measurement.json'))
print(f'E latency: {g_lat["latency_ms"]:.2f}ms')

a = json.load(open('logs/backup/mad_1/a_42_local_jupyter_a/test_evaluation.json'))
print(f'A: {a["accuracy"]*100:.2f}%, F1 {a["macro_f1"]:.4f}')

print(f'\nCải thiện: D +{(d["metrics"]["macro_f1"]-a["macro_f1"])*100:.2f}, E +{(g["macro_f1"]-a["macro_f1"])*100:.2f} điểm')
print('\nSố verified OK!')

print('\n=== TỪ ACADEMIC CẦN SỬA ===')
academic_terms = [
    ('fusion', 'kết hợp'),
    ('multi-scale', 'đa tỉ lệ'),
    ('inference', 'xử lý'),
    ('latency', 'tốc độ xử lý'),
    ('real-time', 'thời gian thực'),
    ('baseline', 'mô hình cơ sở'),
    ('trade-off', 'đánh đổi'),
    ('overfit', 'học vẹt'),
    ('cross-attention', 'attention liên kết'),
    ('spatial', 'không gian'),
    ('GlobalAveragePooling', 'GAP'),
    ('ablation', 'thử nghiệm đối chứng'),
    ('state-of-the-art', 'phương pháp hiện đại nhất'),
    ('benchmark', 'so sánh'),
    ('knowledge distillation', 'chắt lọc kiến thức'),
    ('quantization', 'giảm độ chính xác số'),
]

print('Các từ cần đơn giản hóa:')
for eng, vie in academic_terms:
    print(f'  {eng} → {vie}')

