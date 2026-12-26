# -*- coding: utf-8 -*-
"""Viết lại Cau6 với ngôn ngữ tự nhiên hơn, ít từ academic"""
from docx import Document
from docx.shared import Pt

doc = Document()

doc.add_heading('CÂU 6: KẾT QUẢ THỰC NGHIỆM', 0)

# 6.1
doc.add_heading('6.1. Thang đo chính', 1)
p = doc.add_paragraph()
p.add_run('Em dùng ')
run = p.add_run('macro-F1')
run.bold = True
p.add_run(' làm thang đo chính.')

p = doc.add_paragraph()
p.add_run('Lý do: ').bold = True
p.add_run('Test set có 450 ảnh (90 ảnh/lớp) nhưng độ khó mỗi lớp không giống nhau. Accuracy chỉ đếm số ảnh đúng, dễ bị "lừa" bởi lớp dễ. Macro-F1 lấy trung bình F1 của từng lớp riêng, nên mô hình phải học tốt CẢ 5 lớp.')

p = doc.add_paragraph()
p.add_run('Thêm vào đó, em theo dõi F1 riêng từng lớp để biết lớp nào còn yếu. Ví dụ Myringosclerosis là lớp khó nhất vì dễ nhầm với Normal.')

doc.add_paragraph()

# 6.2 - Viết lại tự nhiên hơn
doc.add_heading('6.2. Kết quả từng giai đoạn', 1)

p = doc.add_paragraph()
run = p.add_run('Giai đoạn 1: Baseline A')
run.bold = True

p = doc.add_paragraph()
p.add_run('Em bắt đầu với ConvNeXt-Tiny nguyên bản (chỉ đổi phần cuối từ 1000 lớp ImageNet xuống 5 lớp otoscopy).')

p = doc.add_paragraph()
p.add_run('Kết quả: Đúng 90.44%, F1 = 0.9059. Điểm xuất phát tốt, nhưng vẫn nhầm nhiều giữa COM/Myringo với Normal.')

doc.add_paragraph()

p = doc.add_paragraph()
run = p.add_run('Giai đoạn 2: Thử gộp đặc trưng đơn giản (B, C)')
run.bold = True

p = doc.add_paragraph()
p.add_run('Em thử lấy đặc trưng từ stage 2, 3, 4 rồi gộp lại bằng hai cách:')

p = doc.add_paragraph()
p.add_run('Model B: ')
run = p.add_run('Concat')
run.bold = True
p.add_run(' (nối 3 vector thành 1)')
doc.add_paragraph('F1 = 0.8686 (giảm 2.73 điểm so với A)', style='List Bullet')
doc.add_paragraph('Chạy chậm hơn gấp 4 lần (33.73 ms)', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Model C: ')
run = p.add_run('Weighted')
run.bold = True
p.add_run(' (cộng có trọng số)')
doc.add_paragraph('F1 = 0.8684 (giảm 2.75 điểm)', style='List Bullet')
doc.add_paragraph('Chạy chậm 37.59 ms', style='List Bullet')

p = doc.add_paragraph()
run = p.add_run('→ THẤT BẠI')
run.bold = True
run.underline = True
p.add_run('. Gộp đơn giản không giúp gì mà còn làm giảm.')

p = doc.add_paragraph()
p.add_run('Lý do: ').bold = True
p.add_run('Khi GAP sớm (san phẳng 14×14 thành 1 số), mất hết thông tin vị trí. Stage 3 có độ phân giải 14×14 với chi tiết quan trọng, nhưng GAP làm "xẹp" thành 1 vector → không biết đâu là đâu nữa.')

doc.add_paragraph()

p = doc.add_paragraph()
run = p.add_run('Giai đoạn 3: SGA-Fusion (D - em đề xuất)')
run.bold = True

p = doc.add_paragraph()
p.add_run('Vấn đề B/C là mất vị trí. Em giữ lại bản đồ 14×14 của stage 3, dùng stage 4 (hiểu toàn cảnh) "hỏi" stage 3 "chỗ nào quan trọng".')

p = doc.add_paragraph()
p.add_run('Kết quả:')
doc.add_paragraph('Đúng 94.22% (+3.78 điểm)', style='List Bullet')
doc.add_paragraph('F1 = 0.9430 (+3.71 điểm)', style='List Bullet')
doc.add_paragraph('Chạy 10.33 ms (chỉ chậm thêm 2.54 ms so với A)', style='List Bullet')

p = doc.add_paragraph()
run = p.add_run('→ THÀNH CÔNG')
run.bold = True
p.add_run('. Giảm rõ nhầm lẫn COM/Myringo với Normal.')

doc.add_paragraph()

p = doc.add_paragraph()
run = p.add_run('Giai đoạn 4: Thêm nhánh uncertainty (E)')
run.bold = True

p = doc.add_paragraph()
p.add_run('Em thêm nhánh ResNet-18 chạy song song, dùng "cổng bất định" gộp dự đoán từ 2 nhánh. Thêm JS divergence đo độ khác biệt giữa hai nhánh.')

p = doc.add_paragraph()
p.add_run('Kết quả:')
doc.add_paragraph('Đúng 96.67% (+6.23 điểm)', style='List Bullet')
doc.add_paragraph('F1 = 0.9669 (+6.10 điểm) - cao nhất', style='List Bullet')
doc.add_paragraph('Myringo F1 = 0.9333 (tốt nhất)', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Đánh đổi: ').bold = True
p.add_run('Tham số tăng lên 39.53M (so với 28M của D) vì thêm nhánh ResNet-18.')

doc.add_paragraph()

# Bảng
p = doc.add_paragraph()
run = p.add_run('Bảng 6.1: So sánh 5 models theo từng giai đoạn')
run.bold = True

table = doc.add_table(rows=6, cols=7)
table.style = 'Light Grid Accent 1'
hdr = table.rows[0].cells
hdr[0].text = 'Giai đoạn'
hdr[1].text = 'Model'
hdr[2].text = 'Params'
hdr[3].text = 'Val F1'
hdr[4].text = 'Test đúng'
hdr[5].text = 'F1'
hdr[6].text = 'Tốc độ'

row = table.rows[1].cells
row[0].text = '1 Baseline'
row[1].text = 'A'
row[2].text = '27,82M'
row[3].text = '0,9353'
row[4].text = '90,44%'
row[5].text = '0,9059'
row[6].text = '7,79 ms'

row = table.rows[2].cells
row[0].text = '2 Gộp'
row[1].text = 'B Concat'
row[2].text = '28,01M'
row[3].text = '0,9235'
row[4].text = '86,44%'
row[5].text = '0,8686'
row[6].text = '33,73 ms'

row = table.rows[3].cells
row[0].text = '2 Gộp'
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

doc.add_paragraph()

# 6.3 - Giảm technical terms
doc.add_heading('6.3. Các chỉ số y tế (D và E)', 1)

p = doc.add_paragraph()
p.add_run('Ngoài accuracy và F1, em báo thêm các chỉ số y tế:')

p = doc.add_paragraph()
run = p.add_run('Bảng 6.2: Chỉ số y tế (D và E so với A)')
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
p.add_run('MCC, Kappa: đo độ chính xác loại bỏ yếu tố đoán may. ROC-AUC: đo khả năng phân biệt lớp. E đạt ROC-AUC 0.9909 (gần hoàn hảo).')

doc.add_paragraph()

# 6.4 - Dễ hiểu hơn
doc.add_heading('6.4. Model D nhầm ở đâu?', 1)

p = doc.add_paragraph()
run = p.add_run('Bảng 6.3: Ma trận nhầm lẫn Model D')
run.bold = True

table = doc.add_table(rows=6, cols=6)
table.style = 'Light Grid Accent 1'
hdr = table.rows[0].cells
hdr[0].text = 'Thực tế \\ Dự đoán'
hdr[1].text = 'AOM'
hdr[2].text = 'Cer'
hdr[3].text = 'COM'
hdr[4].text = 'Myr'
hdr[5].text = 'Nor'

for i, (name, data) in enumerate([
    ('AOM', [90, 0, 0, 0, 0]),
    ('Cerumen', [0, 88, 2, 0, 0]),
    ('COM', [0, 0, 84, 0, 6]),
    ('Myringo', [0, 0, 0, 78, 12]),
    ('Normal', [0, 0, 0, 6, 84])
]):
    row = table.rows[i+1].cells
    row[0].text = name
    for j, val in enumerate(data):
        row[j+1].text = str(val)

p = doc.add_paragraph()
p.add_run('Nhận xét:')
doc.add_paragraph('AOM: 90/90 đúng (100%) - lớp dễ vì đặc trưng rõ (đỏ, phồng)', style='List Bullet')
doc.add_paragraph('Myringo: 78/90 (nhầm 12 vào Normal) - khó nhất', style='List Bullet')
doc.add_paragraph('Normal: 84/90 (nhầm 6 vào Myringo) - nhầm qua lại', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Lý do: ').bold = True
p.add_run('COM/Myringo/Normal đều có màng nhĩ "sáng", không viêm cấp rõ. Myringo có các mảng trắng (vôi hóa) nhỏ, dễ bỏ sót. E cải thiện bằng cách thêm nhánh ResNet bắt góc khác.')

doc.add_paragraph()

# 6.5 - Dễ hiểu
doc.add_heading('6.5. Test ngoài (Figshare Chile)', 1)

p = doc.add_paragraph()
p.add_run('Để xem model có "học vẹt" không, em test trên bộ Figshare Chile (160 ảnh test, 40/lớp, 4 lớp - bỏ AOM). Bộ này từ Chile, máy và người khác Kaggle.')

p = doc.add_paragraph()
run = p.add_run('Bảng 6.4: Kết quả test ngoài')
run.bold = True

table = doc.add_table(rows=6, cols=4)
table.style = 'Light Grid Accent 1'
hdr = table.rows[0].cells
hdr[0].text = 'Model'
hdr[1].text = 'Nội bộ F1'
hdr[2].text = 'Chile F1'
hdr[3].text = 'Giảm'

for i, (model, internal, external, drop) in enumerate([
    ('A', '0,8823', '0,8375', '4,48 điểm'),
    ('B', '0,8357', '0,7813', '5,44 điểm'),
    ('C', '0,8355', '0,7875', '4,80 điểm'),
    ('D', '0,9287', '0,9070', '2,17 điểm'),
    ('E', '0,9586', '0,8870', '7,16 điểm')
]):
    row = table.rows[i+1].cells
    row[0].text = model
    row[1].text = internal
    row[2].text = external
    row[3].text = drop

p = doc.add_paragraph()
p.add_run('Lưu ý: "Nội bộ F1" = bỏ AOM ở test Kaggle để so với Chile (chỉ có 4 lớp).')

p = doc.add_paragraph()
p.add_run('Điểm mấu chốt:')
doc.add_paragraph('D giảm ít nhất (2.17 điểm) → học tổng quát nhất', style='List Bullet')
doc.add_paragraph('E giảm nhiều (7.16 điểm) → có thể học vẹt test nội bộ', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Lý do D tốt: ').bold = True
p.add_run('Attention map 14×14 giúp model tập trung vào vùng quan trọng (màng nhĩ), không phụ thuộc quá nhiều đặc trưng riêng của Kaggle. E dùng 2 nhánh nên học "quá khớp" test nội bộ.')

doc.add_paragraph()

# 6.6
doc.add_heading('6.6. Lưu ý về so sánh với paper gốc', 1)

p = doc.add_paragraph()
run = p.add_run('Em KHÔNG so với paper ConvNeXt gốc.')
run.bold = True

p = doc.add_paragraph()
p.add_run('Lý do: Paper gốc test trên ImageNet (1000 lớp general), em test trên otoscopy (5 lớp medical). Hai task hoàn toàn khác nhau, so không có nghĩa. Paper gốc cũng không có bộ ảnh tai.')

doc.add_paragraph()

# 6.7 - Viết tự nhiên
doc.add_heading('6.7. Tóm tắt', 1)

p = doc.add_paragraph()
p.add_run('Quá trình em làm:')

p = doc.add_paragraph()
p.add_run('Giai đoạn 1 (A): ').bold = True
p.add_run('Baseline 0.9059 F1')

p = doc.add_paragraph()
p.add_run('Giai đoạn 2 (B/C): ').bold = True
p.add_run('Thử gộp đơn giản → ')
run = p.add_run('thất bại')
run.bold = True
p.add_run(' (giảm xuống ~0.87)')

p = doc.add_paragraph()
p.add_run('Giai đoạn 3 (D): ').bold = True
p.add_run('SGA-Fusion → ')
run = p.add_run('thành công')
run.bold = True
p.add_run(' (+3.71 điểm, 10.33ms)')

p = doc.add_paragraph()
p.add_run('Giai đoạn 4 (E): ').bold = True
p.add_run('Uncertainty → ')
run = p.add_run('cao nhất')
run.bold = True
p.add_run(' (0.9669 F1) nhưng trade-off')

doc.add_paragraph()
doc.add_paragraph('─' * 60)

p = doc.add_paragraph()
run = p.add_run('Kết luận:')
run.bold = True
doc.add_paragraph('✓ Em đã thử 4 giai đoạn rõ ràng', style='List Bullet')
doc.add_paragraph('✓ D là đóng góp chính: cân bằng tốt giữa F1 (0.9430) và tốc độ (10.33ms)', style='List Bullet')
doc.add_paragraph('✓ D tổng quát tốt nhất (giảm 2.17 điểm Figshare)', style='List Bullet')
doc.add_paragraph('✓ E cao nhất nội bộ nhưng có thể học vẹt', style='List Bullet')
doc.add_paragraph('✓ B/C chứng tỏ gộp đơn giản không đủ', style='List Bullet')

doc.save(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau6_draft.docx')
print('Đã tạo xong Cau6_draft v2 - ngôn ngữ tự nhiên, 160 ảnh Figshare Chile đúng')

