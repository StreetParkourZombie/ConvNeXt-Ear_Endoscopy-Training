# -*- coding: utf-8 -*-
from docx import Document

doc = Document(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau5_draft.docx')

# Tìm và sửa tất cả nơi có "±15°" thành "±12°"
count = 0
for para in doc.paragraphs:
    if '±15°' in para.text or '15°' in para.text:
        for run in para.runs:
            if '±15°' in run.text:
                run.text = run.text.replace('±15°', '±12°')
                count += 1
            elif '15°' in run.text and 'xoay' in para.text.lower():
                run.text = run.text.replace('15°', '12°')
                count += 1

# Sửa trong bảng
for table in doc.tables:
    for row in table.rows:
        for cell in row.cells:
            if '±15°' in cell.text or '15°' in cell.text:
                for para in cell.paragraphs:
                    for run in para.runs:
                        if '±15°' in run.text:
                            run.text = run.text.replace('±15°', '±12°')
                            count += 1
                        elif '15°' in run.text:
                            run.text = run.text.replace('15°', '12°')
                            count += 1

doc.save(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau5_draft.docx')
print(f'Đã sửa {count} chỗ: ±15° → ±12° (đúng với code thực tế)')

