# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

# Heading
doc.add_heading('CÂU 5: BỘ DATASET THỰC NGHIỆM', 0)

# 5.1 Dataset gốc
doc.add_heading('5.1. Dataset gốc và xử lý trùng lặp', 1)
p = doc.add_paragraph()
p.add_run('Em sử dụng bộ Kaggle Otoscopic Image Dataset với 5 lớp bệnh lý tai giữa. Trước tiên, em kiểm tra trùng lặp hoàn toàn bằng MD5 hash (phát hiện 100% file giống hệt nhau từng byte).')

doc.add_paragraph()

# Tên Bảng 1
p = doc.add_paragraph()
run = p.add_run('Bảng 5.1: Tổng quan dataset gốc và xử lý trùng lặp')
run.bold = True

# Bảng 1: Dataset gốc
table = doc.add_table(rows=4, cols=3)
table.style = 'Light Grid Accent 1'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Hạng mục'
hdr_cells[1].text = 'Số lượng'
hdr_cells[2].text = 'Ghi chú'

row = table.rows[1].cells
row[0].text = 'Ảnh ban đầu'
row[1].text = '3,000'
row[2].text = '5 lớp × 600 ảnh'

row = table.rows[2].cells
row[0].text = 'Trùng tuyệt đối (MD5)'
row[1].text = '78'
row[2].text = 'Loại bỏ'

row = table.rows[3].cells
row[0].text = 'Ảnh duy nhất'
row[1].text = '2,922'
row[2].text = 'Đưa vào bước tiếp theo'

doc.add_paragraph()

# 5.2 Phát hiện gần trùng
doc.add_heading('5.2. Phát hiện gần trùng và gom cụm', 1)
p = doc.add_paragraph()
p.add_run('Vấn đề: ').bold = True
p.add_run('Cùng bệnh nhân thường được quay nhiều frame liên tiếp. Nếu chia ngẫu nhiên, các frame cùng người sẽ rơi vào cả train và test → mô hình "học thuộc" → kết quả test không thật.')

p = doc.add_paragraph()
p.add_run('Giải pháp: ').bold = True
p.add_run('Dùng Mean Absolute Difference (MAD) để phát hiện ảnh gần giống nhau, rồi gom thành cụm.')

p = doc.add_paragraph()
p.add_run('MAD(I₁, I₂) = (1/N) Σ|I₁(x,y) - I₂(x,y)|')
p.alignment = WD_ALIGN_PARAGRAPH.CENTER

p = doc.add_paragraph()
p.add_run('Với N = 64×64 = 4,096 pixel (thumbnail grayscale), MAD ∈ [0, 255].')

doc.add_paragraph()

# Tên Bảng 2
p = doc.add_paragraph()
run = p.add_run('Bảng 5.2: Thông số MAD clustering và gom cụm')
run.bold = True

# Bảng 2: Thông số MAD clustering
table = doc.add_table(rows=5, cols=2)
table.style = 'Light Grid Accent 1'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Thông số'
hdr_cells[1].text = 'Giá trị/Lý do'

row = table.rows[1].cells
row[0].text = 'Ngưỡng MAD'
row[1].text = '< 1.0 (rất nghiêm ngặt)'

row = table.rows[2].cells
row[0].text = 'Lý do chọn ngưỡng 1.0'
row[1].text = 'Chỉ gom ảnh thực sự gần giống (cùng cảnh, lệch nhẹ góc)\nTránh gom nhầm ảnh khác cảnh\nPhù hợp slide đã trình bày với thầy'

row = table.rows[3].cells
row[0].text = 'Biến thể dihedral'
row[1].text = 'Xét xoay 90°/180°/270° + lật ngang (6 biến thể/ảnh)'

row = table.rows[4].cells
row[0].text = 'Thuật toán gom cụm'
row[1].text = 'Union-Find'

p = doc.add_paragraph()
p.add_run('Kết quả: ').bold = True
p.add_run('486 cụm độc lập').bold = True
p.add_run(' từ 2,922 ảnh unique.')

doc.add_paragraph()

# 5.3 Group-aware split
doc.add_heading('5.3. Phân chia dữ liệu theo nhóm', 1)
p = doc.add_paragraph()
p.add_run('Nguyên tắc: ').bold = True
p.add_run('Toàn bộ ảnh trong cùng cụm phải thuộc cùng một split (train/val/test). Nếu tách ra nhiều split → vẫn bị rò rỉ dữ liệu.')

p = doc.add_paragraph()
p.add_run('Quy trình:')
doc.add_paragraph('Gom cụm theo từng lớp bệnh', style='List Number')
doc.add_paragraph('Shuffle ngẫu nhiên (seed = 42)', style='List Number')
doc.add_paragraph('Phân phối cụm sao cho tỷ lệ ảnh xấp xỉ 70/15/15', style='List Number')
doc.add_paragraph('Kiểm tra anti-leakage: quét 5,892 cặp gần trùng → không có cặp nào lọt xuyên split', style='List Number')

doc.add_paragraph()

# Tên Bảng 3
p = doc.add_paragraph()
run = p.add_run('Bảng 5.3: Kết quả phân chia dữ liệu (Group-Aware Split)')
run.bold = True

# Bảng 3: Kết quả split
table = doc.add_table(rows=4, cols=4)
table.style = 'Light Grid Accent 1'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Split'
hdr_cells[1].text = 'Số ảnh'
hdr_cells[2].text = 'Mỗi lớp'
hdr_cells[3].text = 'Ghi chú'

row = table.rows[1].cells
row[0].text = 'Train'
row[1].text = '2,100'
row[2].text = '420'
row[3].text = 'Sau khi oversampling'

row = table.rows[2].cells
row[0].text = 'Val'
row[1].text = '450'
row[2].text = '90'
row[3].text = 'Cân bằng tự nhiên'

row = table.rows[3].cells
row[0].text = 'Test'
row[1].text = '450'
row[2].text = '90'
row[3].text = 'Cân bằng tự nhiên'

doc.add_paragraph()

# 5.4 Cân bằng train
doc.add_heading('5.4. Cân bằng dữ liệu train', 1)
p = doc.add_paragraph()
p.add_run('Vấn đề: ').bold = True
p.add_run('Sau split, số ảnh mỗi lớp trong train không bằng nhau → mô hình thiên lệch lớp đa số.')

p = doc.add_paragraph()
p.add_run('Giải pháp: ').bold = True
p.add_run('Oversampling (lấy mẫu lặp) lớp thiểu số → 420 ảnh/lớp.')

p = doc.add_paragraph()
p.add_run('Lý do chọn oversampling:')
doc.add_paragraph('Giữ nguyên toàn bộ dữ liệu, không mất thông tin', style='List Bullet')
doc.add_paragraph('Class weight gây bất ổn với dataset nhỏ', style='List Bullet')
doc.add_paragraph('420 ảnh/lớp đủ lớn để học tốt mà không lặp quá nhiều', style='List Bullet')

doc.add_paragraph()

# 5.5 Augmentation
doc.add_heading('5.5. Tăng cường dữ liệu (chỉ khi train)', 1)

# Tên Bảng 4
p = doc.add_paragraph()
run = p.add_run('Bảng 5.4: Chi tiết data augmentation khi huấn luyện')
run.bold = True

# Bảng 4: Augmentation
table = doc.add_table(rows=6, cols=2)
table.style = 'Light Grid Accent 1'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Loại'
hdr_cells[1].text = 'Chi tiết'

row = table.rows[1].cells
row[0].text = 'Spatial'
row[1].text = 'RandomCrop 224×224\nHorizontalFlip (p=0.5)\nRotation ±15°'

row = table.rows[2].cells
row[0].text = 'Color'
row[1].text = 'ColorJitter (brightness, contrast, saturation)'

row = table.rows[3].cells
row[0].text = 'Regularization'
row[1].text = 'Label smoothing 0.1'

row = table.rows[4].cells
row[0].text = 'KHÔNG dùng'
row[1].text = 'VerticalFlip'

row = table.rows[5].cells
row[0].text = 'Lý do KHÔNG VFlip'
row[1].text = 'Giải phẫu màng nhĩ có hướng trên-dưới (malleus, umbo, light reflex ở vị trí cố định)\nLật dọc tạo ảnh không hợp lý về y học'

p = doc.add_paragraph()
p.add_run('Val/Test: chỉ dùng resize 256×256 → center crop 224×224 → normalize.')

doc.add_paragraph()

# 5.6 External validation
doc.add_heading('5.6. External Validation', 1)
p = doc.add_paragraph()
p.add_run('Ngoài Kaggle, em dùng bộ Figshare Chile Otoscopic Images (160 ảnh, 4 lớp) để kiểm tra khả năng tổng quát hóa. Lý do quan trọng: đảm bảo mô hình hoạt động tốt trên dữ liệu từ nguồn khác (thiết bị, điều kiện chụp, dân số khác).')

p = doc.add_paragraph()
p.add_run('Bộ Chile được xử lý qua cùng pipeline MAD với ngưỡng từ 1-6 để so sánh.')

doc.add_paragraph()

# Tóm tắt
doc.add_paragraph('─' * 60)
p = doc.add_paragraph()
run = p.add_run('Tóm lại:')
run.bold = True
doc.add_paragraph('✓ Không có rò rỉ dữ liệu (zero-leakage audit passed)', style='List Bullet')
doc.add_paragraph('✓ Cân bằng lớp bệnh (420/class)', style='List Bullet')
doc.add_paragraph('✓ Tăng cường phù hợp giải phẫu (không VFlip)', style='List Bullet')
doc.add_paragraph('✓ External validation đánh giá tổng quát hóa', style='List Bullet')

doc.save(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau5_draft.docx')
print('Đã tạo xong Cau5_draft với 4 table captions')

