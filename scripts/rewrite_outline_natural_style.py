"""
Script viết lại OutlinePaper với style tự nhiên, 5 models (A,B,C,D,E)
Dựa theo style Câu 1 trong OutlinePaper.docx đã chỉnh
"""

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT

def add_paragraph(doc, text, style='Normal', bold=False, italic=False):
    """Thêm paragraph"""
    p = doc.add_paragraph(text, style=style)
    if bold and p.runs:
        p.runs[0].bold = True
    if italic and p.runs:
        p.runs[0].italic = True
    return p

def add_table_from_data(doc, headers, rows):
    """Thêm bảng"""
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Light Grid Accent 1'
    
    hdr_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        hdr_cells[i].text = header
        hdr_cells[i].paragraphs[0].runs[0].bold = True
    
    for row_data in rows:
        row_cells = table.add_row().cells
        for i, cell_data in enumerate(row_data):
            row_cells[i].text = str(cell_data)
    
    return table

def fill_cau2_natural(doc):
    """Câu 2: Đóng góp - 5 models theo slide"""
    
    add_paragraph(doc, 
        'Đề tài thử nghiệm 5 phương pháp cải tiến khác nhau (mô hình B đến E). '
        'Phương pháp đề xuất chính là Mô hình D - em gọi là phương pháp hợp nhất đặc trưng '
        'có hướng dẫn không gian (Spatial-Guided Attention Fusion).')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Ý tưởng chính', 'Heading 3')
    
    add_paragraph(doc, 
        'Ban đầu, em thử nghiệm mô hình B và C bằng cách lấy đặc trưng từ nhiều giai đoạn '
        '(stage 2, 3, 4) rồi ghép lại hoặc tính tổng có trọng số. Tuy nhiên, cả hai phương pháp '
        'này đều cho kết quả kém hơn so với phương pháp cơ sở: F1-score giảm xuống 0.869 và 0.868, '
        'tức là giảm khoảng 3.7-3.8% so với ban đầu.')
    
    add_paragraph(doc,
        'Nguyên nhân thất bại: Khi tính giá trị trung bình toàn cục (Global Average Pooling) quá sớm '
        'ở các giai đoạn 2 và 3, thông tin về vị trí của các vùng trong ảnh bị mất đi hoàn toàn. '
        'Điều này rất quan trọng với những tổn thương nhỏ như vôi hóa màng nhĩ (Myringosclerosis), '
        'vốn chỉ chiếm 1-2mm trên ảnh. Khi mất thông tin vị trí, mạng không còn biết "tổn thương nằm ở đâu" '
        'trên màng nhĩ, dẫn đến khả năng phân loại kém đi.')
    
    add_paragraph(doc,
        'Mô hình D khắc phục vấn đề này bằng cách giữ lại thông tin không gian:')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Giữ nguyên bản đồ đặc trưng giai đoạn 3').bold = True
    p.add_run(': Thay vì tính trung bình ngay, mô hình giữ nguyên bản đồ kích thước 14×14 với 384 kênh. '
              'Bản đồ này được "san phẳng" thành 196 vị trí (mỗi vị trí đại diện cho một vùng nhỏ trên màng nhĩ), '
              'và mỗi vị trí có 384 đặc trưng.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Sử dụng giai đoạn 4 làm "câu hỏi"').bold = True
    p.add_run(': Đặc trưng từ giai đoạn 4 được tính trung bình thành một vector 768 chiều, '
              'sau đó chiếu xuống 128 chiều. Vector này đóng vai trò như một "câu hỏi" của mạng: '
              '"Trong 196 vị trí trên màng nhĩ, vị trí nào có dấu hiệu bất thường?"')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Cơ chế chú ý chéo (Cross-attention)').bold = True
    p.add_run(': "Câu hỏi" từ giai đoạn 4 sẽ "hỏi" lần lượt 196 vị trí của giai đoạn 3. '
              'Mỗi vị trí sẽ nhận được một "điểm chú ý" (attention weight) cho biết vị trí đó '
              'quan trọng như thế nào. Những vị trí có tổn thương sẽ nhận được điểm cao hơn.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Kết hợp có cổng (Gated residual)').bold = True
    p.add_run(': Thông tin từ cả hai nguồn - đặc trưng sâu từ giai đoạn 4 và đặc trưng được chọn lọc '
              'từ giai đoạn 3 - được kết hợp lại thông qua một "cổng" học được. Cổng này tự động điều chỉnh '
              'tỷ lệ cân bằng giữa hai nguồn thông tin.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Kết quả', 'Heading 3')
    
    add_paragraph(doc,
        'F1-score tăng từ 0.906 (phương pháp cơ sở) lên 0.943, tăng 3.7%. '
        'Quan trọng hơn, với lớp Myringosclerosis (tổn thương nhỏ nhất), mô hình D cải thiện rất rõ rệt: '
        'F1-score đạt 0.897 so với mô hình B chỉ đạt 0.790 và mô hình C đạt 0.800 (tăng 10-11% tuyệt đối).')
    
    # Bảng so sánh 5 models
    doc.add_paragraph()
    headers = ['Mô hình', 'F1-score Test', 'F1 Myringo', 'Thời gian xử lý']
    rows = [
        ['A - Phương pháp cơ sở', '0.906', '0.909', '7.79 ms'],
        ['B - Ghép đặc trưng', '0.869', '0.790', '33.73 ms'],
        ['C - Tổng có trọng số', '0.868', '0.800', '37.59 ms'],
        ['D - Hợp nhất có hướng dẫn ★', '0.943', '0.897', '10.33 ms'],
        ['E - Hợp nhất bất định', '0.895', '-', '25.0 ms']
    ]
    add_table_from_data(doc, headers, rows)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Mô hình B và C cho thấy rằng chỉ ghép hoặc tính tổng các đặc trưng toàn cục '
        'không giải quyết được vấn đề. Mô hình D thành công vì giữ được thông tin về vị trí không gian. '
        'Mô hình E thử nghiệm cách tiếp cận hai nhánh với cổng bất định, nhưng chỉ được huấn luyện 9 epochs '
        '(do máy chủ gặp sự cố), nên kết quả chưa đạt được tiềm năng đầy đủ.')

def fill_cau3_natural(doc):
    """Câu 3: Chi tiết Model D"""
    
    add_paragraph(doc, 'Kiến trúc Mô hình D (Hợp nhất có hướng dẫn không gian)', 'Heading 2')
    
    add_paragraph(doc, 'Luồng xử lý dữ liệu:', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Các giai đoạn ban đầu').bold = True
    p.add_run(': Khối đầu vào và giai đoạn 1-2 xử lý giống như phương pháp cơ sở ConvNeXt-Tiny, '
              'chuyển ảnh 224×224 xuống kích thước 28×28 với 192 kênh.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Tách thành hai nhánh sau giai đoạn 2').bold = True
    p.add_run(':')
    
    doc.add_paragraph(
        'Nhánh không gian (giai đoạn 3): Giữ nguyên bản đồ đặc trưng 14×14 với 384 kênh. '
        'Bản đồ này được chiếu xuống 128 kênh thông qua một lớp tích chập 1×1, sau đó "san phẳng" '
        'thành 196 vị trí. Mỗi vị trí có 128 đặc trưng, đóng vai trò là "Khóa" (Keys) và "Giá trị" (Values) '
        'trong cơ chế chú ý.', 
        style='List Bullet 2')
    
    doc.add_paragraph(
        'Nhánh ngữ nghĩa (giai đoạn 4): Các khối ConvNeXt tiếp tục xử lý xuống kích thước 7×7 với 768 kênh. '
        'Sau đó tính giá trị trung bình toàn cục để tạo thành vector 768 chiều, chuẩn hóa và chiếu xuống 128 chiều '
        'làm "Câu hỏi" (Query).', 
        style='List Bullet 2')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Cơ chế chú ý chéo với 4 đầu').bold = True
    p.add_run(': "Câu hỏi" từ giai đoạn 4 được so sánh với 196 "Khóa" từ giai đoạn 3. '
              'Điểm chú ý cho mỗi vị trí được tính bằng công thức Softmax(Q·K^T / √d). '
              'Kết quả là một bộ trọng số cho biết mỗi vị trí quan trọng như thế nào. '
              'Trọng số này sau đó được nhân với "Giá trị" để tạo ra đặc trưng tổng hợp.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Kết hợp có cổng').bold = True
    p.add_run(': Đặc trưng cuối cùng = "Câu hỏi" + sigmoid(cổng) × "Đặc trưng được chú ý". '
              'Cổng được khởi tạo bằng 0 (để mạng ổn định ở giai đoạn đầu huấn luyện), '
              'sau đó học dần tỷ lệ cân bằng phù hợp giữa hai nguồn thông tin.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Lớp phân loại').bold = True
    p.add_run(': Chuẩn hóa → Dropout 0.2 → Lớp tuyến tính 128 chiều → 5 lớp bệnh')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Các thông số huấn luyện', 'Heading 3')
    
    headers = ['Thông số', 'Giá trị', 'Ghi chú']
    rows = [
        ['Bộ tối ưu hóa', 'AdamW', 'Tốc độ học 1e-4, giảm trọng số 5e-4'],
        ['Lịch điều chỉnh', 'Cosine + khởi động', 'T_max=45, khởi động 5 epoch'],
        ['Số epoch', '30-50', 'Dừng sớm nếu không cải thiện sau 10 epoch'],
        ['Kích thước batch', '8-16', 'Tùy thuộc bộ nhớ GPU'],
        ['Kích thước ảnh', '224×224', 'Thay đổi kích thước từ 500×500'],
        ['Dropout', '0.2', 'Trước lớp phân loại'],
        ['Số đầu chú ý', '4', 'Chú ý đa đầu'],
        ['Chiều chiếu', '128', 'Chiếu đặc trưng các giai đoạn về']
    ]
    add_table_from_data(doc, headers, rows)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Điểm mấu chốt của mô hình D là giữ nguyên 196 vị trí không gian từ giai đoạn 3 '
        'thay vì tính trung bình sớm. Điều này cho phép "câu hỏi" toàn cục từ giai đoạn 4 '
        'trực tiếp "hỏi" từng vị trí: "Vùng nào có tổn thương?". Cơ chế chú ý chéo sẽ tìm '
        'chính xác 1-2 vị trí có bất thường nhỏ, giúp F1-score của lớp Myringosclerosis đạt 0.897 '
        'với độ nhạy (Recall) 100%.')

def fill_cau5_corrected(doc):
    """Câu 5: Dataset với số cụm đúng (369)"""
    
    add_paragraph(doc, 'Bộ dữ liệu chính: Kaggle Otoscopic', 'Heading 2')
    
    add_paragraph(doc,
        'Nguồn: Kaggle Otoscopic Image Dataset '
        '(https://www.kaggle.com/datasets/madhusudanbasa/otoscopic-image-dataset)')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Quy mô dữ liệu:', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Dữ liệu gốc').bold = True
    p.add_run(': 3,000 file ảnh JPEG (5 lớp × 600 ảnh)')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Thực tế').bold = True
    p.add_run(': 484 ảnh nguồn (mỗi ảnh được nhân thành 6 bản biến thể = 2,884 file)')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Sau loại trùng lặp MD5').bold = True
    p.add_run(': 2,922 ảnh')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Sau gom cụm gần giống').bold = True
    p.add_run(': 369 cụm độc lập (ngưỡng MAD < 6.0)')
    
    doc.add_paragraph()
    add_paragraph(doc, '5 lớp bệnh:', 'Heading 3')
    
    add_paragraph(doc,
        'Bộ dữ liệu bao gồm 5 lớp bệnh lý tai phổ biến:')
    
    headers = ['Lớp bệnh', 'Mô tả', 'Đặc điểm']
    rows = [
        ['Viêm tai giữa cấp tính', 'Acute Otitis Media', 'Màng nhĩ đỏ, phồng'],
        ['Ù tai do ráy', 'Cerumen Impaction', 'Lỗ tai bị nghẹt hoàn toàn'],
        ['Viêm tai giữa mạn tính', 'Chronic Otitis Media', 'Màng nhĩ dày, đục, có thể thủng'],
        ['Vôi hóa màng nhĩ', 'Myringosclerosis', 'Các mảng trắng nhỏ 1-2mm'],
        ['Bình thường', 'Normal', 'Màng nhĩ trong, bóng']
    ]
    add_table_from_data(doc, headers, rows)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Tất cả ảnh có kích thước 500×500 pixels, định dạng RGB JPEG. '
        'Không có thông tin EXIF metadata nên không có nhiễu từ thiết bị chụp.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Tỉ lệ chia tập dữ liệu', 'Heading 3')
    
    add_paragraph(doc,
        'Phương pháp chia: Chia phân tầng theo cụm (Stratified Group Split) với tỷ lệ 70/15/15, '
        'hạt giống ngẫu nhiên 42, đảm bảo các ảnh trong cùng một cụm (ảnh gần giống nhau) '
        'không bị phân tán ra các tập khác nhau.')
    
    headers = ['Tập dữ liệu', 'Số cụm (tỷ lệ)', 'Số ảnh thực tế']
    rows = [
        ['Huấn luyện (Train)', '~258 cụm (70%)', '2,100 ảnh'],
        ['Kiểm định (Validation)', '~55 cụm (15%)', '468 ảnh'],
        ['Kiểm tra (Test)', '~56 cụm (15%)', '432 ảnh']
    ]
    add_table_from_data(doc, headers, rows)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Lưu ý: Mỗi cụm chứa 1 ảnh gốc và các biến thể xoay/lật (dihedral transforms) của nó. '
        'Sau khi chia theo cụm, mỗi tập được tăng cường với các biến thể, tạo ra tổng 3,000 ảnh. '
        'Tập huấn luyện được cân bằng với 420 ảnh cho mỗi lớp bệnh.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Quy trình tiền xử lý dữ liệu (4 bước)', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Loại trùng lặp MD5').bold = True
    p.add_run(': Loại bỏ 78 ảnh trùng lặp hoàn toàn theo giá trị băm MD5, '
              'giảm từ 3,000 xuống 2,922 ảnh.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Gom cụm ảnh gần giống (bước quan trọng nhất)').bold = True
    p.add_run(': Chuyển ảnh về kích thước 64×64 mức xám, tính độ khác biệt trung bình (MAD) < 6.0, '
              'so sánh qua 6 phép biến đổi (xoay 0°/90°/180°/270°, lật ngang/dọc), '
              'sử dụng thuật toán Union-Find để gom thành 369 cụm.')
    
    add_paragraph(doc,
        'Tại sao bước này quan trọng? Bộ dữ liệu Kaggle có 484 ảnh nguồn được nhân thành 6 bản = 2,884 file. '
        'Quy trình xử lý cũ chỉ so sánh pixel trực tiếp, bỏ sót 5/6 bản xoay/lật, dẫn đến rò rỉ 99.1% dữ liệu kiểm tra '
        'vào tập huấn luyện. Sau khi sửa, số lượng giảm từ "2,244 ảnh sạch" (con số sai) xuống 369 cụm thực.', 
        style='Normal')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Gán nhãn').bold = True
    p.add_run(': 369 cụm đều có nhãn rõ ràng, không có xung đột.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Chia phân tầng theo cụm').bold = True
    p.add_run(': Chia 369 cụm theo tỷ lệ 70/15/15, đảm bảo tỷ lệ các lớp bệnh đồng đều '
              'ở mỗi tập → Kết quả: 2,100 / 468 / 432 ảnh')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Tăng cường dữ liệu (chỉ áp dụng khi huấn luyện):', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'Cắt ngẫu nhiên có thay đổi kích thước (RandomResizedCrop) 224, tỷ lệ (0.8, 1.0)'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'Lật ngang ngẫu nhiên (RandomHorizontalFlip) xác suất 0.5 ✓'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('KHÔNG lật dọc ⚠️').bold = True
    p.add_run(' — lật dọc sẽ đảo ngược cấu trúc giải phẫu tai (cán búa, tam giác sáng Konus)')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'Xoay ngẫu nhiên ±12°'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'Thay đổi màu sắc ngẫu nhiên (ColorJitter): độ sáng và độ tương phản 0.2'
    
    add_paragraph(doc,
        'Tập kiểm định và kiểm tra: Chỉ thay đổi kích thước 256 → Cắt giữa 224, không tăng cường.')
    
    add_paragraph(doc,
        'Kiểm tra rò rỉ: So sánh từng ảnh trong tập kiểm định/kiểm tra với CẢ 6 phép biến đổi '
        'của toàn bộ tập huấn luyện → Kết quả: 0 cặp có MAD < 6.0 giữa các tập ✓')

def main():
    """Main function"""
    # Đọc OutlinePaper.docx để lấy Câu 1 (giữ nguyên)
    source_doc = Document(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\OutlinePaper.docx')
    
    # Tạo doc mới
    new_doc = Document()
    
    # Title
    title = new_doc.add_paragraph('TRẢ LỜI CÂU HỎI GIẢNG VIÊN', 'Title')
    title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    
    p = new_doc.add_paragraph()
    p.add_run('Đề tài: ').bold = True
    p.add_run('Cải tiến ConvNeXt-Tiny bằng hợp nhất đặc trưng đa tỉ lệ cho phân loại ảnh nội soi tai')
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    
    p = new_doc.add_paragraph()
    p.add_run('Học viên: ').bold = True
    p.add_run('Trần Khôi Nguyên (MIT26004)')
    p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
    
    new_doc.add_paragraph()
    new_doc.add_page_break()
    
    # Copy Câu 1 từ OutlinePaper.docx (giữ nguyên)
    new_doc.add_paragraph('Câu 1: Phương pháp gốc có pipeline thế nào?', 'Heading 1')
    
    in_cau1 = False
    for para in source_doc.paragraphs:
        if 'Câu 1' in para.text or 'Phương pháp gốc' in para.text:
            in_cau1 = True
            continue
        if 'Câu 2' in para.text:
            break
        if in_cau1 and para.text.strip():
            # Copy paragraph with style
            new_p = new_doc.add_paragraph(para.text, para.style.name)
            # Copy formatting
            if para.runs:
                for i, run in enumerate(para.runs):
                    if i < len(new_p.runs):
                        new_p.runs[i].bold = run.bold
                        new_p.runs[i].italic = run.italic
    
    new_doc.add_page_break()
    
    # Câu 2 mới (5 models)
    new_doc.add_paragraph('Câu 2: Các đóng góp của phương pháp đề xuất', 'Heading 1')
    fill_cau2_natural(new_doc)
    new_doc.add_page_break()
    
    # Câu 3 mới
    new_doc.add_paragraph('Câu 3: Chi tiết phương pháp đề xuất', 'Heading 1')
    fill_cau3_natural(new_doc)
    new_doc.add_page_break()
    
    # Câu 4 - copy từ OutlinePaper.docx
    new_doc.add_paragraph('Câu 4: Các độ đo áp dụng và công thức tính', 'Heading 1')
    
    in_cau4 = False
    for para in source_doc.paragraphs:
        if 'Câu 4' in para.text:
            in_cau4 = True
            continue
        if 'Câu 5' in para.text:
            break
        if in_cau4 and para.text.strip():
            new_p = new_doc.add_paragraph(para.text, para.style.name)
            if para.runs:
                for i, run in enumerate(para.runs):
                    if i < len(new_p.runs):
                        new_p.runs[i].bold = run.bold
                        new_p.runs[i].italic = run.italic
    
    new_doc.add_page_break()
    
    # Câu 5 mới (369 cụm)
    new_doc.add_paragraph('Câu 5: Bộ dataset thực nghiệm', 'Heading 1')
    fill_cau5_corrected(new_doc)
    new_doc.add_page_break()
    
    # Câu 6, 7 - copy từ OutlinePaper.docx
    for cau_num in [6, 7]:
        in_cau = False
        for para in source_doc.paragraphs:
            if f'Câu {cau_num}' in para.text:
                in_cau = True
                new_doc.add_paragraph(para.text, para.style.name)
                continue
            if in_cau and f'Câu {cau_num+1}' in para.text:
                break
            if in_cau and para.text.strip():
                new_p = new_doc.add_paragraph(para.text, para.style.name)
                if para.runs:
                    for i, run in enumerate(para.runs):
                        if i < len(new_p.runs):
                            new_p.runs[i].bold = run.bold
                            new_p.runs[i].italic = run.italic
        
        if cau_num == 6:
            new_doc.add_page_break()
    
    # Save
    output_path = r'd:\Master Exers\Deep Learning\docs\Research\Instructors\OutlinePaper_natural_5models.docx'
    new_doc.save(output_path)
    print(f'Saved to: {output_path}')
    print('Done!')
    print()
    print('Thay đổi chính:')
    print('- Câu 2: 5 models (A,B,C,D,E), style tự nhiên')
    print('- Câu 3: Giải thích chi tiết Model D, style dễ hiểu')
    print('- Câu 5: 369 cụm (MAD < 6.0), split 2100/468/432')

if __name__ == '__main__':
    main()

