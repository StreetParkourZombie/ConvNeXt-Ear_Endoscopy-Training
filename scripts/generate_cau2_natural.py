"""
Viết lại Câu 2 với style tự nhiên như câu 1
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def add_paragraph(doc, text, style='Normal', bold=False, indent_left=0):
    p = doc.add_paragraph(text, style=style)
    if bold and p.runs:
        p.runs[0].bold = True
    if indent_left > 0:
        p.paragraph_format.left_indent = Inches(indent_left)
    return p

def add_table_styled(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Light Grid Accent 1'
    
    hdr_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        hdr_cells[i].text = header
        for paragraph in hdr_cells[i].paragraphs:
            for run in paragraph.runs:
                run.bold = True
                run.font.size = Pt(10)
        shading_elm = OxmlElement('w:shd')
        shading_elm.set(qn('w:fill'), 'D9E2F3')
        hdr_cells[i]._element.get_or_add_tcPr().append(shading_elm)
    
    for row_data in rows:
        row_cells = table.add_row().cells
        for i, cell_data in enumerate(row_data):
            row_cells[i].text = str(cell_data)
            for paragraph in row_cells[i].paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(9)
    
    return table

def generate_cau2_natural():
    doc = Document()
    
    # Title
    doc.add_heading('Câu 2: Các đóng góp của phương pháp đề xuất', 1)
    
    # Tổng quan
    doc.add_heading('Tổng quan về các phương pháp thử nghiệm', 2)
    
    add_paragraph(doc, 
        'Trong đề tài này, em thử nghiệm 5 phương pháp khác nhau để phân loại ảnh nội soi tai 5 lớp bệnh. '
        'Các phương pháp được đánh số từ A đến E:')
    
    doc.add_paragraph()
    add_paragraph(doc, '• Phương pháp A: Mô hình cơ sở sử dụng ConvNeXt-Tiny, huấn luyện từ đầu không dùng trọng số có sẵn', indent_left=0.3)
    add_paragraph(doc, '• Phương pháp B: Ghép nối đặc trưng từ nhiều giai đoạn', indent_left=0.3)
    add_paragraph(doc, '• Phương pháp C: Tính tổng có trọng số của đặc trưng', indent_left=0.3)
    add_paragraph(doc, '• Phương pháp D: Hợp nhất có hướng dẫn không gian (đây là phương pháp chính em đề xuất)', indent_left=0.3)
    add_paragraph(doc, '• Phương pháp E: Hợp nhất dựa trên độ bất định', indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Phương pháp D là phương pháp chính em đề xuất. Ý tưởng là sử dụng cơ chế "hỏi-đáp" giữa hai giai đoạn '
        'của ConvNeXt: giai đoạn 4 (hiểu ngữ cảnh toàn bộ ảnh) sẽ "hỏi" giai đoạn 3 (giữ thông tin vị trí chi tiết) '
        'để tìm vùng có tổn thương. Cách làm này giúp mô hình nhận diện tốt hơn các tổn thương nhỏ trên màng nhĩ.')
    
    doc.add_paragraph()
    
    # Các công trình đã làm trước đây
    doc.add_heading('Các nghiên cứu đã làm trước đây', 2)
    
    add_paragraph(doc,
        'Trước khi bắt đầu, em tìm hiểu các nghiên cứu gần đây về việc kết hợp đặc trưng từ nhiều giai đoạn của mạng nơ-ron. '
        'Nhiều nghiên cứu cho thấy rằng thay vì chỉ dùng đặc trưng từ giai đoạn cuối, việc kết hợp đặc trưng từ nhiều '
        'giai đoạn có thể cải thiện kết quả phân loại ảnh y khoa. Dưới đây em tổng hợp các nghiên cứu có liên quan.')
    
    doc.add_paragraph()
    
    # Table 1
    doc.add_heading('Bảng 1: Các nghiên cứu về cơ chế hỏi-đáp và hợp nhất nhiều nhánh', 3)
    
    headers1 = ['Nghiên cứu', 'Năm', 'Cách làm', 'Dữ liệu thử nghiệm', 'Kết quả', 'Khác biệt so với phương pháp em đề xuất']
    rows1 = [
        ['CTRL-F', '2024', 
         'Dùng 2 nhánh transformer, trong đó CLS token (toàn cục) hỏi các patch tokens (cục bộ) ở nhiều tỉ lệ',
         'Hoa Oxford (102 lớp), Chim (CUB-200), Cây trồng (PlantVillage)',
         'Độ chính xác 84.01% (Oxford)',
         'Họ dùng 2 nhánh transformer phức tạp, nhiều lớp hỏi-đáp hai chiều, có pretrained. Em chỉ dùng 1 mạng CNN, 1 lớp hỏi một chiều, train từ đầu'],
        
        ['H-ConvNeXt-Swin', '2026',
         'Kết hợp ConvNeXt và Swin Transformer, dùng cơ chế hỏi-đáp 4 đầu tại kích thước 14×14',
         'Ảnh MRI khối u não (4 loại, 7,023 ảnh)',
         'Độ chính xác 95.37%',
         'Họ dùng 2 mạng riêng biệt đã train sẵn trên ImageNet, ghép nhiều giai đoạn. Em chỉ dùng 1 mạng train từ đầu, chỉ ghép 2 giai đoạn'],
        
        ['UAGF', '2026',
         'Dùng 3 mạng khác nhau, tính độ bất định (entropy, xác suất cao nhất, chênh lệch top-2) để quyết định tin mạng nào',
         'Tổn thương da ISIC2018, ISIC2019',
         'Độ chính xác 95.39% (ISIC2018)',
         'Họ dùng 3 mạng có pretrained, có nhiều module phức tạp (SE, z-score, XGBoost). Em chỉ dùng 2 mạng train từ đầu, đơn giản hơn, có thêm JS divergence'],
        
        ['Panicker ADAF', '2026',
         'Dùng 2 mạng (ResNet-50 + ConvNeXt-Base), cơ chế chú ý kép để gán trọng số, có autoencoder nén dữ liệu',
         'Tế bào cổ tử cung Pap smear',
         'F1-score 99.66% (SIPaKMeD)',
         'Họ dùng pretrained, có autoencoder nén. Em không dùng autoencoder, thay bằng cổng độ bất định'],
        
        ['DBCANet', '2026',
         'Hai nhánh cho ảnh tai: EfficientNet-B4 + Swin Transformer, cơ chế hỏi-đáp hai chiều, focal loss xử lý mất cân bằng lớp',
         'Ảnh nội soi tai 5 lớp (5,216 ảnh)',
         'Độ chính xác 94.05±0.28%, macro-F1 92.99±0.27%',
         'Họ dùng pretrained, hỏi-đáp hai chiều, cùng dữ liệu tai. Em train từ đầu, cổng độ bất định một chiều']
    ]
    
    add_table_styled(doc, headers1, rows1)
    
    doc.add_paragraph()
    
    # Giải thích nhóm 1
    doc.add_heading('Nhóm nghiên cứu dùng cơ chế hỏi-đáp (liên quan Phương pháp D)', 3)
    
    add_paragraph(doc,
        'CTRL-F (2024) và H-ConvNeXt-Swin (2026) chứng minh rằng cơ chế "hỏi-đáp" giữa các tỉ lệ khác nhau giúp '
        'mô hình nhận diện tốt hơn. CTRL-F cho CLS token (đại diện toàn bộ ảnh) đi "hỏi" các patch tokens '
        '(từng vùng nhỏ) xem vùng nào quan trọng. H-ConvNeXt-Swin kết hợp hai loại mạng khác nhau, dùng cơ chế '
        'hỏi-đáp với 4 đầu tại kích thước 14×14, cải thiện thêm 1.53% so với chỉ dùng ConvNeXt.')
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Lý do em rút gọn từ các nghiên cứu này: Cả CTRL-F và H-ConvNeXt-Swin đều dùng kiến trúc phức tạp '
        'với 2 nhánh hoặc 2 mạng, cần pretrained và có nhiều tham số. Em đơn giản hóa bằng cách chỉ dùng 1 mạng '
        'ConvNeXt-Tiny train từ đầu, với 1 lớp hỏi-đáp từ giai đoạn 4 (ngữ cảnh) sang giai đoạn 3 (vị trí chi tiết). '
        'Thay vì dùng CLS token, em dùng vector trung bình toàn cục của ảnh làm câu hỏi. Thêm vào đó, em bổ sung '
        'một "cổng" (gate) khởi tạo bằng 0 để mô hình tự học tỷ lệ giữa ngữ cảnh và vị trí.')
    
    doc.add_paragraph()
    
    # Giải thích nhóm 2
    doc.add_heading('Nhóm nghiên cứu dùng độ bất định và nhiều nhánh (liên quan Phương pháp E)', 3)
    
    add_paragraph(doc,
        'UAGF (2026), Panicker ADAF (2026), và DBCANet (2026) chứng minh việc kết hợp nhiều mạng với cơ chế '
        'tự động điều chỉnh theo độ tin cậy cho kết quả tốt. UAGF dùng 3 mạng khác nhau và tính các chỉ số '
        'độ bất định (entropy - độ hỗn loạn, xác suất cao nhất, chênh lệch giữa 2 dự đoán cao nhất) để quyết định '
        'nên tin mạng nào hơn. Panicker ADAF dùng 2 mạng với cơ chế chú ý kép và autoencoder để nén dữ liệu. '
        'DBCANet áp dụng trực tiếp trên ảnh tai (cùng lĩnh vực với em), dùng hai nhánh với cơ chế hỏi-đáp hai chiều '
        'và focal loss để xử lý tình trạng các lớp bệnh có số lượng ảnh chênh lệch nhau.')
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Lý do Phương pháp E của em thích nghi từ UAGF: Em giữ ý tưởng dùng độ bất định nhưng đơn giản hóa thành '
        '2 mạng (ConvNeXt-Tiny + ResNet-18) train từ đầu thay vì 3 mạng có sẵn. Em bỏ các phần phức tạp như SE module, '
        'z-score standardization, và XGBoost. Điểm mới em thêm vào là JS divergence (Jensen-Shannon divergence) - '
        'một cách đo "bất đồng" giữa hai mạng: nếu hai mạng dự đoán khác nhau quá nhiều thì độ tin cậy giảm. '
        'So với DBCANet cùng làm về tai, Phương pháp E của em khác ở chỗ dùng cổng độ bất định thay vì hỏi-đáp hai chiều, '
        'và train từ đầu thay vì dùng trọng số có sẵn.')
    
    doc.add_paragraph()
    doc.add_page_break()
    
    # Table 2
    doc.add_heading('Bảng 2: Các nghiên cứu về ghép nối và tính tổng có trọng số (tham khảo cho Phương pháp B và C)', 3)
    
    headers2 = ['Nghiên cứu', 'Năm', 'Cách làm', 'Dữ liệu thử nghiệm', 'Kết quả', 'Khác biệt so với B và C']
    rows2 = [
        ['AMFF-Net', '2026',
         'ConvNeXtV2-B với module căn chỉnh đặc trưng và tính trọng số tự động điều chỉnh theo từng ảnh, có ECA channel attention',
         'Kvasir-v2 (đường tiêu hóa), HAM10000 (da), ChestXray14 (phổi)',
         'Độ chính xác 96.72%, F1 96.47% (+2.01% so với baseline)',
         'Họ tính trọng số riêng cho từng ảnh. Phương pháp C của em chỉ có 3 số cố định cho toàn bộ dữ liệu - không tự động điều chỉnh'],
        
        ['ConvNeXt-SAMC', '2026',
         'ConvNeXt-Tiny với module SAMC (Spatial Adaptive Multi-scale Convolution) lắp sẵn trong các giai đoạn của mạng',
         'OCT-C8 võng mạc (8 lớp)',
         'Độ chính xác 98.39%, macro-F1 0.9839',
         'Họ sửa bên trong mạng (thêm dilated convolution). B và C của em chỉ ghép sau khi tính trung bình, không sửa mạng'],
        
        ['Electronics 2021', '2021',
         'Ghép nhiều tỉ lệ với module attention để tính trọng số tự động cho từng khối đặc trưng',
         'APTOS 2019 bệnh võng mạc tiểu đường',
         'Độ chính xác 85.32%, kappa 77.26%, AUC 0.97',
         'Họ dùng attention module gán trọng số. Phương pháp B của em chỉ ghép đơn thuần, C có trọng số cố định không có attention']
    ]
    
    add_table_styled(doc, headers2, rows2)
    
    doc.add_paragraph()
    
    # Giải thích B/C
    doc.add_heading('Vai trò của Phương pháp B và C', 3)
    
    add_paragraph(doc,
        'AMFF-Net (2026), ConvNeXt-SAMC (2026), và Electronics (2021) chứng minh rằng ghép nhiều tỉ lệ với cơ chế '
        'tự động điều chỉnh cho kết quả tốt trên ảnh y khoa. AMFF-Net cải thiện thêm 2.01% nhờ trọng số tự động điều chỉnh '
        'theo từng ảnh - trọng số thay đổi tùy vào nội dung ảnh cụ thể. ConvNeXt-SAMC đạt 98.39% độ chính xác nhờ '
        'thêm convolution nhiều tỉ lệ ngay bên trong mạng. Electronics 2021 dùng attention module để gán trọng số '
        'tự động cho từng khối đặc trưng.')
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Tuy nhiên, em cần làm rõ rằng Phương pháp B và C KHÔNG phải là đóng góp của đề tài, mà chỉ là các thử nghiệm '
        'kiểm soát để so sánh:')
    
    doc.add_paragraph()
    add_paragraph(doc, 
        '• Phương pháp B: Lấy đặc trưng từ giai đoạn 2, 3, 4 → tính trung bình toàn cục mỗi giai đoạn → chuẩn hóa → '
        'chiếu về 128 chiều → ghép nối thành vector 384 chiều → đưa vào lớp phân loại. Đây là cách ghép đơn giản, '
        'không có tính trọng số, không tự động điều chỉnh.', 
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Phương pháp C: Giống B nhưng thay vì ghép nối, em dùng tổng có trọng số với 3 số được học trên toàn bộ '
        'dữ liệu: khởi tạo 3 số bằng 0, sau đó qua softmax để có tổng bằng 1, rồi nhân với 3 vector đặc trưng. '
        'Điểm quan trọng: 3 số này KHÔNG thay đổi theo từng ảnh - chúng là giá trị cố định cho mọi ảnh, khác với '
        'AMFF-Net tính trọng số riêng cho từng ảnh. Trọng số cuối cùng học được là [0.318, 0.333, 0.350] - gần như bằng nhau, '
        'chứng tỏ không có giai đoạn nào nổi trội.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Hạn chế chung của B và C: Cả hai đều tính trung bình toàn cục sớm ở mỗi giai đoạn, làm mất hoàn toàn '
        'thông tin về vị trí. Ví dụ, một tổn thương nhỏ Myringosclerosis (vôi hóa màng nhĩ, chỉ 1-2mm) nằm ở góc trên '
        'phải của màng nhĩ - khi tính trung bình toàn cục, vị trí này bị "trộn" với toàn bộ màng nhĩ, mô hình không '
        'còn biết tổn thương nằm ở đâu. Kết quả là với ngưỡng MAD=1, B và C tốt hơn A một chút (B: 0.9079, '
        'C: 0.9122 so với A: 0.9059), nhưng vẫn chưa đủ hiệu quả để nhận diện tổn thương nhỏ. Chính hạn chế này '
        'dẫn đến Phương pháp D của em - giữ nguyên kích thước 14×14 ở giai đoạn 3 và dùng cơ chế hỏi-đáp '
        'thay vì tính trung bình sớm.')
    
    doc.add_paragraph()
    doc.add_page_break()
    
    # Đóng góp
    doc.add_heading('Đóng góp của đề tài', 2)
    
    doc.add_heading('Phương pháp D - Phương pháp chính em đề xuất', 3)
    
    add_paragraph(doc,
        'Sau khi tìm hiểu các nghiên cứu trên, em nhận thấy cơ chế hỏi-đáp giữa các tỉ lệ đã được chứng minh hiệu quả '
        '(CTRL-F, H-ConvNeXt-Swin), nhưng các phương pháp đó hoặc dùng 2 nhánh/mạng, hoặc cần trọng số có sẵn, '
        'hoặc áp dụng cho lĩnh vực khác (MRI, ảnh tự nhiên). Chưa có nghiên cứu nào thử cấu hình đơn giản: 1 mạng '
        'ConvNeXt-Tiny train từ đầu, 1 lớp hỏi-đáp từ giai đoạn 4 sang giai đoạn 3, có cổng tự động điều chỉnh, '
        'trên ảnh nội soi tai với cách chia dữ liệu sạch (chia theo cụm ảnh để tránh rò rỉ dữ liệu).')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Đóng góp của Phương pháp D:')
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Về kiến trúc: Rút gọn có kiểm soát cơ chế hỏi-đáp từ CTRL-F 2024, đơn giản hóa thành 1 mạng, '
        '1 vector hỏi từ trung bình toàn cục, 196 vị trí trả lời từ bản đồ 14×14, cổng khởi tạo 0',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Áp dụng vào lĩnh vực: Áp dụng vào phân loại ảnh tai 5 lớp bệnh màng nhĩ với cách chia dữ liệu sạch '
        '(chia theo cụm ảnh để chống rò rỉ dữ liệu từ các phép biến đổi xoay/lật)',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Kiểm tra độ tổng quát: Dùng thêm bộ dữ liệu Figshare từ Chile với nhiều ngưỡng MAD (1-6) để kiểm tra '
        'mô hình có hoạt động tốt trên dữ liệu khác không',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Trực quan hóa: Bản đồ chú ý 14×14 để xem mô hình đang chú ý vào vùng nào (lưu ý: đây chỉ là công cụ '
        'để xem, không phải bằng chứng định vị chính xác vì bộ dữ liệu không có vị trí chuẩn của tổn thương)',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Hiệu quả: 28.0 triệu tham số (chỉ tăng 0.7% so với baseline), thời gian xử lý 10.33ms mỗi ảnh, '
        'nhẹ hơn các phương pháp dùng hai mạng',
        indent_left=0.3)
    
    doc.add_paragraph()
    
    doc.add_heading('Phương pháp E - Phương pháp bổ sung', 3)
    
    add_paragraph(doc,
        'Cổng độ bất định đã được UAGF 2026 chứng minh hiệu quả với 3 mạng có pretrained, nhưng cấu hình đó phức tạp '
        'và cần tài nguyên lớn. Panicker ADAF và DBCANet cũng chứng minh hai nhánh cho kết quả tốt, nhưng dùng chú ý '
        'thay vì độ bất định. Chưa có nghiên cứu nào thử: 2 mạng train từ đầu, cổng độ bất định đơn giản không có '
        'SE/XGBoost, có thêm tín hiệu JS divergence, trên ảnh tai với cách chia dữ liệu sạch.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Đóng góp của Phương pháp E:')
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Về kiến trúc: Thích nghi cổng độ bất định từ UAGF 2026, đơn giản hóa thành 2 mạng (ConvNeXt-Tiny + ResNet-18) '
        'train từ đầu, bỏ SE/z-score/XGBoost',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Điểm mới: Thêm JS divergence - một cách đo "bất đồng" giữa hai mạng (không có trong nghiên cứu UAGF gốc)',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Lĩnh vực: Áp dụng ảnh tai với cùng cách chia dữ liệu như Phương pháp D',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Kiểm tra: Dùng Figshare MAD 1-6 để kiểm tra độ tổng quát',
        indent_left=0.3)
    
    doc.add_paragraph()
    
    # Lưu ý
    doc.add_heading('Lưu ý quan trọng', 3)
    
    add_paragraph(doc,
        'Em xin làm rõ: Phương pháp B và C KHÔNG phải là đóng góp của đề tài. Chúng chỉ là các thử nghiệm kiểm soát '
        'để chứng minh "tính trung bình sớm + ghép nối/tính tổng đơn giản chưa đủ hiệu quả", từ đó dẫn đến sự cần thiết '
        'của Phương pháp D.')
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Phương pháp chính em đề xuất là Phương pháp D, áp dụng có kiểm soát cơ chế hỏi-đáp từ các nghiên cứu đã có '
        '(CTRL-F 2024), không phải kiến trúc mới hoàn toàn. Đóng góp nằm ở việc đơn giản hóa, áp dụng vào lĩnh vực '
        'ảnh tai, và xây dựng cách đánh giá sạch với kiểm tra độ tổng quát trên dữ liệu ngoài.')
    
    # Save
    output_path = r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau2_natural.docx'
    doc.save(output_path)
    print(f'Đã tạo: {output_path}')
    return output_path

if __name__ == '__main__':
    generate_cau2_natural()

