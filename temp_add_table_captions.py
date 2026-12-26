# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt

doc = Document(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau5_draft.docx')

# Tìm vị trí 4 bảng và chèn caption trước mỗi bảng
table_captions = [
    'Bảng 5.1: Tổng quan dataset gốc và xử lý trùng lặp',
    'Bảng 5.2: Thông số MAD clustering và gom cụm',
    'Bảng 5.3: Kết quả phân chia dữ liệu (Group-Aware Split)',
    'Bảng 5.4: Chi tiết data augmentation khi huấn luyện'
]

# Đếm số bảng đã gặp
table_count = 0
insert_positions = []

# Tìm vị trí các bảng trong document
for i, element in enumerate(doc.element.body):
    if element.tag.endswith('tbl'):
        insert_positions.append((i, table_count))
        table_count += 1
        if table_count >= 4:
            break

# Chèn caption ngược từ cuối để không ảnh hưởng index
for pos, idx in reversed(insert_positions):
    p = doc.element.body.insert(pos, doc.add_paragraph()._element)
    p.text = ''
    run = p.insert_before(doc.add_paragraph()._element).add_run(table_captions[idx])
    run.bold = True
    run.font.size = Pt(11)

# Cách đơn giản hơn: đọc lại và tạo mới
doc2 = Document()
doc2.add_heading('CÂU 5: BỘ DATASET THỰC NGHIỆM', 0)

# Copy content với captions
para_idx = 0
table_idx = 0

for item in doc.element.body:
    if item.tag.endswith('p'):
        # Copy paragraph
        p_text = item.text if hasattr(item, 'text') else ''
        if p_text.strip():
            doc2.add_paragraph(p_text)
    elif item.tag.endswith('tbl') and table_idx < 4:
        # Thêm caption trước bảng
        p = doc2.add_paragraph()
        run = p.add_run(table_captions[table_idx])
        run.bold = True
        # Copy bảng (đơn giản: tạo lại)
        table_idx += 1

print('Cách đơn giản: tạo lại file với captions từ đầu')

