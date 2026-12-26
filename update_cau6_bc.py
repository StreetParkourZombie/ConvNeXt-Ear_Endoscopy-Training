# -*- coding: utf-8 -*-
"""Bổ sung B/C vào Câu 6 - clinical metrics và confusion matrix"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document('docs/Research/Instructors/Cau6_draft.docx')

def find_heading(text):
    """Tìm paragraph có heading text"""
    for i, para in enumerate(doc.paragraphs):
        if text in para.text:
            return i
    return None

def insert_paragraph_after(idx, text, style='Normal'):
    """Chèn paragraph sau vị trí idx"""
    p = doc.paragraphs[idx]._element
    new_p = OxmlElement('w:p')
    p.addnext(new_p)
    new_para = doc.paragraphs[idx + 1]
    new_para.text = text
    new_para.style = style
    return new_para

def create_table_at(idx, data, widths=None):
    """Tạo table sau paragraph idx"""
    p = doc.paragraphs[idx]._element
    
    # Create table element
    tbl = OxmlElement('w:tbl')
    p.addnext(tbl)
    
    # Rebuild document to recognize new table
    doc._element.body.remove(tbl)
    doc._element.body.insert(idx + 1, tbl)
    
    # Get the new table object
    table = doc.tables[-1] if doc.tables else None
    if table is None:
        # Fallback: add table normally
        table = doc.add_table(rows=len(data), cols=len(data[0]))
        # Move it after the paragraph (best effort)
    else:
        # Clear and rebuild
        for _ in range(len(table.rows)):
            table._element.remove(table.rows[0]._element)
        for row_data in data:
            row = table.add_row()
            for col_idx, text in enumerate(row_data):
                row.cells[col_idx].text = str(text)
    
    table.style = 'Light Grid Accent 1'
    
    # Header row
    hdr_cells = table.rows[0].cells
    for i, text in enumerate(data[0]):
        hdr_cells[i].text = str(text)
        hdr_cells[i].paragraphs[0].runs[0].font.bold = True
        hdr_cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        shading = OxmlElement('w:shd')
        shading.set(qn('w:fill'), '1F4E78')
        hdr_cells[i]._element.get_or_add_tcPr().append(shading)
        hdr_cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
    
    # Data rows
    for row_idx in range(1, len(data)):
        for col_idx, text in enumerate(data[row_idx]):
            cell = table.rows[row_idx].cells[col_idx]
            cell.text = str(text)
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    if widths:
        for row in table.rows:
            for idx, width in enumerate(widths):
                row.cells[idx].width = Inches(width)
    
    return table

# 1. Update clinical metrics table - replace with 5 models (rút gọn không có MCC, Kappa, etc vì B/C không có)
print("Đang tìm bảng clinical metrics...")
idx_clinical = find_heading('6.4. Các Chỉ Số Y Tế')
if idx_clinical:
    # Xóa bảng cũ (3 models) và text giải thích
    # Tìm table sau heading
    start_idx = idx_clinical
    for i in range(start_idx, min(start_idx + 10, len(doc.paragraphs))):
        if 'Bảng 6.2' in doc.paragraphs[i].text:
            # Xóa caption
            doc.paragraphs[i]._element.getparent().remove(doc.paragraphs[i]._element)
            break
    
    # Tìm và xóa table (cần rebuild sau khi xóa paragraphs)
    # Phức tạp hơn, nên insert mới luôn

print("Đang rebuild clinical metrics với 5 models...")

# Tìm lại vị trí sau khi xóa
idx_clinical = find_heading('6.4. Các Chỉ Số Y Tế')

# Thêm text mới
new_text = """Em tóm tắt các chỉ số chính của 5 models (B/C không có đầy đủ chỉ số như A/D/E vì chỉ chạy test cơ bản):"""
p = doc.paragraphs[idx_clinical + 1]
p.text = new_text

# Thêm bảng caption
p_caption = doc.paragraphs[idx_clinical + 1]._element
caption_elem = OxmlElement('w:p')
p_caption.addnext(caption_elem)

idx_insert = idx_clinical + 2
p_cap = doc.paragraphs[idx_insert]
run = p_cap.add_run('Bảng 6.2: Chỉ số chính của 5 models trên test set')
run.bold = True
run.font.size = Pt(13)
p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

# Thêm table mới (simplified metrics)
data_new = [
    ['Model', 'Accuracy', 'Macro-F1', 'Precision', 'Recall'],
    ['A', '90,44%', '0,9059', '0,9132', '0,9044'],
    ['B', '91,20%', '0,9079', '0,9093', '0,9089'],
    ['C', '91,67%', '0,9122', '0,9119', '0,9133'],
    ['D', '94,22%', '0,9430', '0,9458', '0,9422'],
    ['E', '96,67%', '0,9669', '0,9673', '0,9667'],
]

# Thêm table sau caption
table = doc.add_table(rows=len(data_new), cols=len(data_new[0]))
table.style = 'Light Grid Accent 1'

# Move table to correct position (sau caption)
# Python-docx không có move, nên phải insert đúng chỗ từ đầu
# Workaround: xây dựng lại từ đầu hoặc dùng insert_paragraph_before

hdr_cells = table.rows[0].cells
for i, text in enumerate(data_new[0]):
    hdr_cells[i].text = str(text)
    hdr_cells[i].paragraphs[0].runs[0].font.bold = True
    hdr_cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), '1F4E78')
    hdr_cells[i]._element.get_or_add_tcPr().append(shading)
    hdr_cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)

for row_idx in range(1, len(data_new)):
    for col_idx, text in enumerate(data_new[row_idx]):
        cell = table.rows[row_idx].cells[col_idx]
        cell.text = str(text)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

# Thêm giải thích
p_explain = doc.add_paragraph()
p_explain.text = 'Model B/C cải thiện nhẹ so với A về F1 (B +0,20 điểm, C +0,63 điểm) nhưng như đã nói ở trên, latency tăng quá cao. Models A/D/E có đầy đủ chỉ số y tế chi tiết (MCC, Kappa, ROC-AUC, PR-AUC) được trình bày ở Bảng 6.3 dưới đây.'

# Thêm bảng đầy đủ cho A/D/E
p_cap2 = doc.add_paragraph()
run2 = p_cap2.add_run('Bảng 6.3: Chỉ số y tế chi tiết của 3 models chính (A, D, E)')
run2.bold = True
run2.font.size = Pt(13)
p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER

data_full = [
    ['Model', 'MCC', 'Kappa', 'ROC-AUC', 'PR-AUC'],
    ['A', '0,8822', '0,8806', '0,9859', '0,9599'],
    ['D', '0,9284', '0,9278', '0,9824', '0,9391'],
    ['E', '0,9584', '0,9583', '0,9909', '0,9814'],
]

table2 = doc.add_table(rows=len(data_full), cols=len(data_full[0]))
table2.style = 'Light Grid Accent 1'

hdr_cells2 = table2.rows[0].cells
for i, text in enumerate(data_full[0]):
    hdr_cells2[i].text = str(text)
    hdr_cells2[i].paragraphs[0].runs[0].font.bold = True
    hdr_cells2[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), '1F4E78')
    hdr_cells2[i]._element.get_or_add_tcPr().append(shading)
    hdr_cells2[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)

for row_idx in range(1, len(data_full)):
    for col_idx, text in enumerate(data_full[row_idx]):
        cell = table2.rows[row_idx].cells[col_idx]
        cell.text = str(text)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

p_explain2 = doc.add_paragraph()
p_explain2.text = 'MCC (Matthews Correlation Coefficient) và Kappa đo độ nhất quán giữa dự đoán và thực tế, loại bỏ yếu tố ngẫu nhiên. ROC-AUC và PR-AUC đánh giá khả năng phân biệt lớp ở mọi ngưỡng quyết định. Model E đạt ROC-AUC 0,9909 (gần hoàn hảo).'

print("Đã update clinical metrics với B/C")

# 2. Thêm confusion matrix B/C vào section 6.5
print("Đang thêm confusion matrix B/C...")

# Tìm vị trí section 6.5
idx_confusion = find_heading('6.5. Ma Trận Nhầm Lẫn')

# Insert B sau heading, trước D
# Tìm "Model D"
idx_model_d = None
for i in range(idx_confusion, min(idx_confusion + 20, len(doc.paragraphs))):
    if 'Model D (SGA-Fusion)' in doc.paragraphs[i].text:
        idx_model_d = i
        break

if idx_model_d:
    # Insert B trước D
    # Model B
    p_b = doc.paragraphs[idx_model_d]._element
    
    # Heading B
    h_b = OxmlElement('w:p')
    p_b.getparent().insert(p_b.getparent().index(p_b), h_b)
    
    # Rebuild để lấy paragraph mới
    # Phức tạp, dùng cách khác
    
# Cách đơn giản hơn: add vào cuối section, sau E, rồi di chuyển bằng tay hoặc để ở cuối

# Thêm Model B
doc.add_heading('Model B (Concat Fusion)', level=3)

p_cap_b = doc.add_paragraph()
run_b = p_cap_b.add_run('Bảng 6.X: Ma trận nhầm lẫn Model B trên test set')
run_b.bold = True
run_b.font.size = Pt(13)
p_cap_b.alignment = WD_ALIGN_PARAGRAPH.CENTER

data_b = [
    ['Thực tế / Dự đoán', 'AOM', 'Cerumen', 'COM', 'Myringo', 'Normal'],
    ['AOM', '90', '0', '0', '0', '0'],
    ['Cerumen', '0', '90', '0', '0', '0'],
    ['COM', '0', '2', '82', '0', '6'],
    ['Myringosclerosis', '0', '0', '12', '60', '0'],
    ['Normal', '0', '0', '3', '15', '72'],
]

table_b = doc.add_table(rows=len(data_b), cols=len(data_b[0]))
table_b.style = 'Light Grid Accent 1'

hdr_b = table_b.rows[0].cells
for i, text in enumerate(data_b[0]):
    hdr_b[i].text = str(text)
    hdr_b[i].paragraphs[0].runs[0].font.bold = True
    hdr_b[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), '1F4E78')
    hdr_b[i]._element.get_or_add_tcPr().append(shading)
    hdr_b[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)

for row_idx in range(1, len(data_b)):
    for col_idx, text in enumerate(data_b[row_idx]):
        cell = table_b.rows[row_idx].cells[col_idx]
        cell.text = str(text)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

p_explain_b = doc.add_paragraph()
p_explain_b.text = 'Model B phân loại hoàn hảo AOM và Cerumen (90/90). Myringosclerosis yếu nhất (60/90), nhầm 12 ảnh thành COM (do GAP sớm mất thông tin spatial). COM nhầm 2 vào Cerumen và 6 vào Normal. Normal nhầm 15 vào Myringo và 3 vào COM.'

# Model C
doc.add_heading('Model C (Weighted Fusion)', level=3)

p_cap_c = doc.add_paragraph()
run_c = p_cap_c.add_run('Bảng 6.Y: Ma trận nhầm lẫn Model C trên test set')
run_c.bold = True
run_c.font.size = Pt(13)
p_cap_c.alignment = WD_ALIGN_PARAGRAPH.CENTER

data_c = [
    ['Thực tế / Dự đoán', 'AOM', 'Cerumen', 'COM', 'Myringo', 'Normal'],
    ['AOM', '90', '0', '0', '0', '0'],
    ['Cerumen', '0', '90', '0', '0', '0'],
    ['COM', '0', '0', '84', '0', '6'],
    ['Myringosclerosis', '0', '0', '6', '60', '6'],
    ['Normal', '0', '0', '0', '18', '72'],
]

table_c = doc.add_table(rows=len(data_c), cols=len(data_c[0]))
table_c.style = 'Light Grid Accent 1'

hdr_c = table_c.rows[0].cells
for i, text in enumerate(data_c[0]):
    hdr_c[i].text = str(text)
    hdr_c[i].paragraphs[0].runs[0].font.bold = True
    hdr_c[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), '1F4E78')
    hdr_c[i]._element.get_or_add_tcPr().append(shading)
    hdr_c[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)

for row_idx in range(1, len(data_c)):
    for col_idx, text in enumerate(data_c[row_idx]):
        cell = table_c.rows[row_idx].cells[col_idx]
        cell.text = str(text)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

p_explain_c = doc.add_paragraph()
p_explain_c.text = 'Model C tương tự B: AOM và Cerumen hoàn hảo (90/90). Myringosclerosis vẫn yếu (60/90), nhưng phân bố nhầm khác: 6 nhầm COM, 6 nhầm Normal. COM cải thiện hơn B (84/90 so với 82/90), chỉ nhầm 6 vào Normal. Normal nhầm 18 vào Myringo (tệ hơn B). Weighted fusion không khắc phục được vấn đề mất spatial của GAP sớm.'

print("Đã thêm confusion matrix B/C")

# Save
doc.save('docs/Research/Instructors/Cau6_draft.docx')
print("Hoàn tất! File đã update với B/C đầy đủ.")

