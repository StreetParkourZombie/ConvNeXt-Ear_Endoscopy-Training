# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

# Heading
doc.add_heading('CÂU 6: KẾT QUẢ THỰC NGHIỆM', 0)

# Mở đầu
doc.add_heading('6.1. Thang đo chính', 1)
p = doc.add_paragraph()
p.add_run('Em sử dụng ')
run = p.add_run('macro-F1')
run.bold = True
p.add_run(' làm thang đo chính để đánh giá các models. ')

p = doc.add_paragraph()
p.add_run('Lý do: ').bold = True
p.add_run('Test set có 450 ảnh (90 ảnh/lớp) nhưng độ khó của từng lớp không giống nhau. Accuracy chỉ đếm số ảnh đúng, dễ bị "lừa" bởi lớp dễ. Macro-F1 là trung bình F1 của từng lớp, nên mô hình phải học tốt CẢ 5 lớp, không được thiên lệch lớp nào.')

p = doc.add_paragraph()
p.add_run('Thêm vào đó, em theo dõi ')
run = p.add_run('Per-class F1')
run.bold = True
p.add_run(' (F1 riêng từng lớp) để biết lớp nào còn yếu. Ví dụ Myringosclerosis là lớp khó nhất vì dễ nhầm với Normal.')

doc.add_paragraph()

# Giai đoạn
doc.add_heading('6.2. Kết quả từng giai đoạn cải tiến', 1)

# Giai đoạn 1
p = doc.add_paragraph()
run = p.add_run('Giai đoạn 1: Baseline A')
run.bold = True

p = doc.add_paragraph()
p.add_run('Mục tiêu: ').bold = True
p.add_run('Thiết lập điểm xuất phát với ConvNeXt-Tiny nguyên bản (chỉ thay classifier head từ 1000 lớp ImageNet xuống 5 lớp otoscopy).')

p = doc.add_paragraph()
p.add_run('Kết quả: ')
doc.add_paragraph('Accuracy: 90.44%', style='List Bullet')
doc.add_paragraph('Macro-F1: 0.9059', style='List Bullet')
doc.add_paragraph('Myringosclerosis F1: 0.9091', style='List Bullet')
doc.add_paragraph('Latency: 7.79 ms/ảnh', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Nhận xét: ').bold = True
p.add_run('Điểm xuất phát tốt (90% đúng), nhưng vẫn nhầm nhiều giữa Chronic Otitis Media/Myringosclerosis với Normal. Val F1 đạt 0.9353 ở epoch 26.')

doc.add_paragraph()

# Giai đoạn 2
p = doc.add_paragraph()
run = p.add_run('Giai đoạn 2: Thử nghiệm fusion đơn giản (B, C)')
run.bold = True

p = doc.add_paragraph()
p.add_run('Mục tiêu: ').bold = True
p.add_run('Thử gộp đặc trưng từ stage 2, 3, 4 bằng cách đơn giản (concat hoặc weighted sum).')

p = doc.add_paragraph()
p.add_run('Model B (Concat Fusion):')
doc.add_paragraph('GAP stage 2/3/4 → LN → Linear 128D → concat 384D → classifier', style='List Bullet')
doc.add_paragraph('Macro-F1: 0.8686 (giảm 2.73 điểm so với A)', style='List Bullet')
doc.add_paragraph('Latency: 33.73 ms (tăng gấp 4.3 lần)', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Model C (Weighted Fusion):')
doc.add_paragraph('Tương tự B nhưng dùng weighted sum thay concat', style='List Bullet')
doc.add_paragraph('Macro-F1: 0.8684 (giảm 2.75 điểm so với A)', style='List Bullet')
doc.add_paragraph('Latency: 37.59 ms', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Kết luận: ').bold = True
run = p.add_run('THẤT BẠI')
run.bold = True
run.underline = True
p.add_run('. Fusion đơn giản không những không cải thiện mà còn làm giảm F1 so với baseline.')

p = doc.add_paragraph()
p.add_run('Lý do: ').bold = True
p.add_run('GAP sớm làm mất thông tin không gian (spatial). Stage 3 có độ phân giải 14×14 với chi tiết quan trọng, nhưng GAP "san phẳng" thành 1 vector → mất vị trí các đặc trưng. Thêm vào đó, latency tăng cao do xử lý nhiều nhánh song song.')

doc.add_paragraph()

# Giai đoạn 3
p = doc.add_paragraph()
run = p.add_run('Giai đoạn 3: SGA-Fusion (D - Đề xuất chính)')
run.bold = True

p = doc.add_paragraph()
p.add_run('Mục tiêu: ').bold = True
p.add_run('Giữ lại thông tin không gian bằng cross-attention: stage 4 (ngữ cảnh toàn cục) "hỏi" stage 3 (chi tiết không gian 14×14) thông qua Q-K-V attention.')

p = doc.add_paragraph()
p.add_run('Kết quả: ')
doc.add_paragraph('Accuracy: 94.22% (+3.78 điểm so với A)', style='List Bullet')
doc.add_paragraph('Macro-F1: 0.9430 (+3.71 điểm so với A)', style='List Bullet')
doc.add_paragraph('Myringosclerosis F1: 0.8966', style='List Bullet')
doc.add_paragraph('Latency: 10.33 ms (chỉ tăng 2.54 ms so với A)', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Cải thiện: ').bold = True
p.add_run('Giảm rõ nhầm lẫn giữa COM/Myringo với Normal. Val F1 đạt 0.9666 ở epoch 27 (cao hơn A 3.13 điểm).')

p = doc.add_paragraph()
p.add_run('Lý do thành công: ').bold = True
p.add_run('Cross-attention cho phép mô hình "nhìn lại" vùng không gian quan trọng ở stage 3 dựa trên hiểu biết toàn cục từ stage 4. Gate khởi tạo 0 giúp mô hình học dần cách kết hợp, không ép buộc ngay từ đầu.')

doc.add_paragraph()

# Giai đoạn 4
p = doc.add_paragraph()
run = p.add_run('Giai đoạn 4: Uncertainty Fusion (E)')
run.bold = True

p = doc.add_paragraph()
p.add_run('Mục tiêu: ').bold = True
p.add_run('Thêm nhánh ResNet-18 chạy song song với ConvNeXt-Tiny, dùng uncertainty gate để gộp dự đoán từ 2 nhánh. Thêm JS divergence đo độ bất đồng giữa hai nhánh.')

p = doc.add_paragraph()
p.add_run('Kết quả: ')
doc.add_paragraph('Accuracy: 96.67% (+6.23 điểm so với A)', style='List Bullet')
doc.add_paragraph('Macro-F1: 0.9669 (+6.10 điểm so với A)', style='List Bullet')
doc.add_paragraph('Myringosclerosis F1: 0.9333 (cao nhất)', style='List Bullet')
doc.add_paragraph('Val F1: 0.9845 ở epoch 26', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Trade-off: ').bold = True
p.add_run('Params tăng lên 39.53M (so với 28M của D) vì thêm nhánh ResNet-18. Latency chưa đo được trong artifacts.')

doc.add_paragraph()

# Bảng tổng hợp
p = doc.add_paragraph()
run = p.add_run('Bảng 6.1: Tổng hợp kết quả 5 models theo từng giai đoạn')
run.bold = True

table = doc.add_table(rows=6, cols=7)
table.style = 'Light Grid Accent 1'
hdr = table.rows[0].cells
hdr[0].text = 'Giai đoạn'
hdr[1].text = 'Model'
hdr[2].text = 'Params'
hdr[3].text = 'Val F1'
hdr[4].text = 'Test Acc'
hdr[5].text = 'Macro-F1'
hdr[6].text = 'Latency'

row = table.rows[1].cells
row[0].text = '1 Baseline'
row[1].text = 'A'
row[2].text = '27,82M'
row[3].text = '0,9353'
row[4].text = '90,44%'
row[5].text = '0,9059'
row[6].text = '7,79 ms'

row = table.rows[2].cells
row[0].text = '2 Fusion'
row[1].text = 'B Concat'
row[2].text = '28,01M'
row[3].text = '0,9235'
row[4].text = '86,44%'
row[5].text = '0,8686'
row[6].text = '33,73 ms'

row = table.rows[3].cells
row[0].text = '2 Fusion'
row[1].text = 'C Weighted'
row[2].text = '28,01M'
row[3].text = '0,9289'
row[4].text = '86,44%'
row[5].text = '0,8684'
row[6].text = '37,59 ms'

row = table.rows[4].cells
row[0].text = '3 SGA'
row[1].text = 'D'
row[2].text = '28,04M'
row[3].text = '0,9666'
row[4].text = '94,22%'
row[5].text = '0,9430'
row[6].text = '10,33 ms'

row = table.rows[5].cells
row[0].text = '4 Uncertainty'
row[1].text = 'E'
row[2].text = '39,53M'
row[3].text = '0,9845'
row[4].text = '96,67%'
row[5].text = '0,9669'
row[6].text = '—'

p = doc.add_paragraph()
p.add_run('Nguồn: logs/backup/mad_1/*/test_evaluation.json, metrics.json, best_meta.json')

doc.add_paragraph()

# Clinical metrics
doc.add_heading('6.3. Clinical metrics (Model D và E)', 1)

p = doc.add_paragraph()
p.add_run('Ngoài accuracy và F1, em báo cáo thêm các clinical metrics để đánh giá toàn diện:')

p = doc.add_paragraph()
run = p.add_run('Bảng 6.2: Clinical metrics (D và E so với A)')
run.bold = True

table = doc.add_table(rows=4, cols=6)
table.style = 'Light Grid Accent 1'
hdr = table.rows[0].cells
hdr[0].text = 'Model'
hdr[1].text = 'Precision'
hdr[2].text = 'Recall'
hdr[3].text = 'MCC'
hdr[4].text = 'Kappa'
hdr[5].text = 'ROC-AUC'

row = table.rows[1].cells
row[0].text = 'A'
row[1].text = '0,9132'
row[2].text = '0,9044'
row[3].text = '0,8822'
row[4].text = '0,8806'
row[5].text = '0,9859'

row = table.rows[2].cells
row[0].text = 'D'
row[1].text = '0,9458'
row[2].text = '0,9422'
row[3].text = '0,9284'
row[4].text = '0,9278'
row[5].text = '0,9824'

row = table.rows[3].cells
row[0].text = 'E'
row[1].text = '0,9673'
row[2].text = '0,9667'
row[3].text = '0,9584'
row[4].text = '0,9583'
row[5].text = '0,9909'

p = doc.add_paragraph()
p.add_run('Giải thích:')
doc.add_paragraph('MCC (Matthews Correlation): đo tương quan giữa dự đoán và thực tế, từ -1 (sai hoàn toàn) đến +1 (đúng hoàn toàn)', style='List Bullet')
doc.add_paragraph('Kappa: đo độ nhất quán, loại bỏ yếu tố đoán may', style='List Bullet')
doc.add_paragraph('ROC-AUC: diện tích dưới đường cong ROC, đo khả năng phân biệt lớp ở mọi ngưỡng', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Model E đạt ROC-AUC 0.9909 (gần hoàn hảo), MCC 0.9584 và Kappa 0.9583 (rất cao).')

doc.add_paragraph()

# Confusion matrix
doc.add_heading('6.4. Phân tích nhầm lẫn (Model D)', 1)

p = doc.add_paragraph()
p.add_run('Ma trận nhầm lẫn cho thấy model nhầm ở đâu:')

p = doc.add_paragraph()
run = p.add_run('Bảng 6.3: Confusion matrix Model D')
run.bold = True

table = doc.add_table(rows=6, cols=6)
table.style = 'Light Grid Accent 1'
hdr = table.rows[0].cells
hdr[0].text = 'Thực tế \\ Dự đoán'
hdr[1].text = 'AOM'
hdr[2].text = 'Cer'
hdr[3].text = 'COM'
hdr[4].text = 'Myr'
hdr[5].text = 'Normal'

row = table.rows[1].cells
row[0].text = 'AOM'
row[1].text = '90'
row[2].text = '0'
row[3].text = '0'
row[4].text = '0'
row[5].text = '0'

row = table.rows[2].cells
row[0].text = 'Cerumen'
row[1].text = '0'
row[2].text = '88'
row[3].text = '2'
row[4].text = '0'
row[5].text = '0'

row = table.rows[3].cells
row[0].text = 'COM'
row[1].text = '0'
row[2].text = '0'
row[3].text = '84'
row[4].text = '0'
row[5].text = '6'

row = table.rows[4].cells
row[0].text = 'Myringo'
row[1].text = '0'
row[2].text = '0'
row[3].text = '0'
row[4].text = '78'
row[5].text = '12'

row = table.rows[5].cells
row[0].text = 'Normal'
row[1].text = '0'
row[2].text = '0'
row[3].text = '0'
row[4].text = '6'
row[5].text = '84'

p = doc.add_paragraph()
p.add_run('Nhận xét:')
doc.add_paragraph('AOM: 90/90 đúng (100%) - lớp dễ nhất vì đặc trưng rõ (đỏ, phồng)', style='List Bullet')
doc.add_paragraph('Cerumen: 88/90 (nhầm 2 vào COM) - cũng khá tốt', style='List Bullet')
doc.add_paragraph('COM: 84/90 (nhầm 6 vào Normal) - bắt đầu có nhầm', style='List Bullet')
doc.add_paragraph('Myringo: 78/90 (nhầm 12 vào Normal) - khó nhất', style='List Bullet')
doc.add_paragraph('Normal: 84/90 (nhầm 6 vào Myringo) - nhầm qua lại', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Lý do nhầm giữa COM/Myringo với Normal: ').bold = True
p.add_run('Cả 3 lớp đều có màng nhĩ tương đối "sáng" và không có dấu hiệu viêm cấp rõ. Myringo có các mảng trắng (vôi hóa) nhỏ, dễ bị bỏ sót nếu chỉ nhìn toàn cục. Model E cải thiện bằng cách thêm nhánh ResNet-18 bắt đặc trưng khác góc.')

doc.add_paragraph()

# External validation
doc.add_heading('6.5. External Validation (Figshare Chile)', 1)

p = doc.add_paragraph()
p.add_run('Để kiểm tra khả năng tổng quát hóa, em test models trên bộ Figshare Chile (160 ảnh, 4 lớp - bỏ AOM). Bộ này từ Chile, thiết bị và dân số khác Kaggle.')

p = doc.add_paragraph()
run = p.add_run('Bảng 6.4: Kết quả external validation')
run.bold = True

table = doc.add_table(rows=6, cols=4)
table.style = 'Light Grid Accent 1'
hdr = table.rows[0].cells
hdr[0].text = 'Model'
hdr[1].text = 'Nội bộ F1 (4 lớp)'
hdr[2].text = 'Figshare F1'
hdr[3].text = 'Giảm'

row = table.rows[1].cells
row[0].text = 'A'
row[1].text = '0,8823'
row[2].text = '0,8375'
row[3].text = '4,48 điểm'

row = table.rows[2].cells
row[0].text = 'B'
row[1].text = '0,8357'
row[2].text = '0,7813'
row[3].text = '5,44 điểm'

row = table.rows[3].cells
row[0].text = 'C'
row[1].text = '0,8355'
row[2].text = '0,7875'
row[3].text = '4,80 điểm'

row = table.rows[4].cells
row[0].text = 'D'
row[1].text = '0,9287'
row[2].text = '0,9070'
row[3].text = '2,17 điểm'

row = table.rows[5].cells
row[0].text = 'E'
row[1].text = '0,9586'
row[2].text = '0,8870'
row[3].text = '7,16 điểm'

p = doc.add_paragraph()
p.add_run('Lưu ý: "Nội bộ F1 (4 lớp)" = bỏ AOM ở test Kaggle để so với Figshare (chỉ có 4 lớp).')

p = doc.add_paragraph()
p.add_run('Nhận xét:')
doc.add_paragraph('D giảm ít nhất (2.17 điểm) → tổng quát hóa tốt nhất', style='List Bullet')
doc.add_paragraph('E giảm nhiều (7.16 điểm) → có thể overfit test nội bộ', style='List Bullet')
doc.add_paragraph('B/C giảm vừa (4-5 điểm) nhưng F1 vốn thấp', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Lý do D tốt: ').bold = True
p.add_run('Attention map 14×14 giúp mô hình tập trung vào vùng quan trọng (màng nhĩ), không phụ thuộc quá nhiều vào đặc trưng chỉ có trong tập Kaggle. E dùng 2 nhánh nên học "quá khớp" với test nội bộ.')

doc.add_paragraph()

# Lưu ý so sánh
doc.add_heading('6.6. Lưu ý về so sánh với paper gốc', 1)

p = doc.add_paragraph()
run = p.add_run('Em KHÔNG so sánh trực tiếp với paper ConvNeXt gốc (Liu et al. 2022).')
run.bold = True

p = doc.add_paragraph()
p.add_run('Lý do:')
doc.add_paragraph('Paper gốc: ImageNet-1K (1000 lớp), top-1 accuracy 82.1%', style='List Bullet')
doc.add_paragraph('Project này: Otoscopy (5 lớp), macro-F1 0.9669', style='List Bullet')
doc.add_paragraph('Hai task hoàn toàn khác (general vs medical, 1000 vs 5 lớp)', style='List Bullet')
doc.add_paragraph('Paper gốc không có bộ ảnh tai này', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Điểm chung duy nhất: ').bold = True
p.add_run('Em giữ nguyên backbone ConvNeXt-Tiny (29M params → 28M sau khi thay classifier), chứng tỏ architecture này hoạt động tốt cho cả general và medical imaging.')

doc.add_paragraph()

# Tóm tắt
doc.add_heading('6.7. Tóm tắt theo giai đoạn', 1)

p = doc.add_paragraph()
p.add_run('Timeline cải tiến:')

p = doc.add_paragraph()
run = p.add_run('Giai đoạn 1 (A): ')
run.bold = True
p.add_run('Baseline 0.9059 F1 - điểm xuất phát tốt')

p = doc.add_paragraph()
run = p.add_run('Giai đoạn 2 (B/C): ')
run.bold = True
p.add_run('Thử fusion đơn giản → ')
run = p.add_run('THẤT BẠI')
run.bold = True
run.underline = True
p.add_run(' (giảm xuống ~0.87 F1)')

p = doc.add_paragraph()
run = p.add_run('Giai đoạn 3 (D): ')
run.bold = True
p.add_run('SGA-Fusion → ')
run = p.add_run('THÀNH CÔNG')
run.bold = True
p.add_run(' (+3.71 điểm, 0.9430 F1, latency 10.33ms)')

p = doc.add_paragraph()
run = p.add_run('Giai đoạn 4 (E): ')
run.bold = True
p.add_run('Uncertainty fusion → ')
run = p.add_run('CAO NHẤT')
run.bold = True
p.add_run(' (0.9669 F1) nhưng trade-off params (39.53M) và giảm nhiều external (7.16 điểm)')

doc.add_paragraph()
doc.add_paragraph('─' * 60)

p = doc.add_paragraph()
run = p.add_run('Kết luận cuối cùng:')
run.bold = True
doc.add_paragraph('✓ Đã thử 4 giai đoạn cải tiến rõ ràng', style='List Bullet')
doc.add_paragraph('✓ D là đóng góp chính: cân bằng hiệu năng (0.9430 F1) và tốc độ (10.33ms)', style='List Bullet')
doc.add_paragraph('✓ D tổng quát tốt nhất (giảm 2.17 điểm Figshare)', style='List Bullet')
doc.add_paragraph('✓ E cao nhất nội bộ nhưng có thể overfit', style='List Bullet')
doc.add_paragraph('✓ B/C chứng minh fusion đơn giản không đủ (baseline ablation)', style='List Bullet')

doc.save(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau6_draft.docx')
print('Đã tạo xong Cau6_draft.docx với 4 giai đoạn rõ ràng')
