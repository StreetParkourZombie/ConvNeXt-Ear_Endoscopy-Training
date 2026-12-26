"""
Generate Câu 2 với 2 bảng tham khảo theo Plan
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
    """Tạo bảng với style đẹp"""
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Light Grid Accent 1'
    
    # Header row
    hdr_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        hdr_cells[i].text = header
        for paragraph in hdr_cells[i].paragraphs:
            for run in paragraph.runs:
                run.bold = True
                run.font.size = Pt(10)
        # Màu nền header
        shading_elm = OxmlElement('w:shd')
        shading_elm.set(qn('w:fill'), 'D9E2F3')
        hdr_cells[i]._element.get_or_add_tcPr().append(shading_elm)
    
    # Data rows
    for row_data in rows:
        row_cells = table.add_row().cells
        for i, cell_data in enumerate(row_data):
            row_cells[i].text = str(cell_data)
            for paragraph in row_cells[i].paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(9)
    
    return table

def generate_cau2():
    doc = Document()
    
    # Title
    title = doc.add_heading('Câu 2: Các đóng góp của phương pháp đề xuất', 1)
    
    # Tổng quan
    doc.add_heading('Tổng quan', 2)
    add_paragraph(doc, 
        'Đề tài thử nghiệm 5 phương pháp cải tiến khác nhau để giải quyết bài toán phân loại '
        'ảnh nội soi tai 5 lớp bệnh. Các phương pháp được ký hiệu từ A đến E, trong đó:')
    
    add_paragraph(doc, '• Model A: Phương pháp cơ sở (baseline) sử dụng ConvNeXt-Tiny train from scratch', indent_left=0.3)
    add_paragraph(doc, '• Model B: Hợp nhất bằng ghép nối (Concat Fusion)', indent_left=0.3)
    add_paragraph(doc, '• Model C: Hợp nhất có trọng số (Weighted Fusion)', indent_left=0.3)
    add_paragraph(doc, '• Model D: Hợp nhất có hướng dẫn không gian (Spatial-Guided Attention Fusion) - Phương pháp đề xuất chính', indent_left=0.3)
    add_paragraph(doc, '• Model E: Hợp nhất dựa trên độ bất định (Uncertainty-Guided Fusion)', indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Phương pháp đề xuất chính là Model D, áp dụng cơ chế cross-attention để hợp nhất '
        'đặc trưng từ hai giai đoạn khác nhau của ConvNeXt-Tiny, giúp cải thiện khả năng '
        'nhận diện các tổn thương nhỏ trên màng nhĩ.')
    
    # Bối cảnh và công trình liên quan
    doc.add_heading('Bối cảnh và Các công trình liên quan', 2)
    
    add_paragraph(doc,
        'Trong những năm gần đây, nhiều nghiên cứu đã chứng minh rằng việc kết hợp đặc trưng '
        'từ nhiều giai đoạn khác nhau của mạng nơ-ron tích chập có thể cải thiện đáng kể hiệu năng '
        'phân loại ảnh y khoa. Các phương pháp này thường được gọi là "hợp nhất đặc trưng đa tỉ lệ" '
        '(multi-scale feature fusion). Dưới đây em tổng hợp các công trình tiêu biểu có liên quan '
        'đến phương pháp đề xuất.')
    
    doc.add_paragraph()
    
    # Table 1: Papers chính cho D và E
    doc.add_heading('Bảng 1: Các công trình liên quan - Phương pháp hợp nhất đa tỉ lệ', 3)
    
    headers1 = ['Bài báo', 'Năm', 'Phương pháp', 'Dataset', 'Hiệu năng', 'Khác biệt với project']
    rows1 = [
        ['CTRL-F', '2024', 
         'Deep-query shallow-key cross-attention, 2 branch transformer với MFCA module, query CLS token hỏi small/large patches',
         'Oxford-102 Flowers, CUB-200, PlantVillage',
         '84.01% acc (Oxford-102)',
         '2 branch transformer với nhiều lớp attention hai chiều, pretrained; Model D: 1 backbone CNN, 1 lớp attention một chiều, from scratch'],
        
        ['H-ConvNeXt-Swin', '2026',
         'ConvNeXt-Tiny + Swin-Tiny hybrid, MHCA 4 head tại 14×14, parallel fusion nhiều stage',
         'MRI brain tumor (4 lớp, 7,023 ảnh)',
         '95.37% acc, 95.36% precision/F1',
         '2 backbones pretrained ImageNet-22K, fusion song song nhiều stage; Model D: 1 backbone from scratch, chỉ fusion stage 3+4'],
        
        ['UAGF', '2026',
         '3 backbones (ConvNeXt-Base, Swin-Tiny, EfficientNet-B3), uncertainty gate: entropy, max probability, top-2 margin từ temperature-scaled predictions',
         'ISIC2018 skin lesion, ISIC2019',
         '95.39% acc, 94.50% F1 (ISIC2018)',
         '3 pretrained + SE + z-score + XGBoost/Optuna; Model E: 2 from scratch (ConvNeXt-Tiny + ResNet-18), không SE/XGBoost, có JS disagreement'],
        
        ['Panicker ADAF', '2026',
         'Dual backbone (ResNet-50 + ConvNeXt-Base), Dual Attention Fusion input-conditioned, Hierarchical Autoencoder nén latent',
         'Pap smear cytology (SIPaKMeD, Herlev)',
         'F1 99.66% (SIPaKMeD), 99.45% (Herlev)',
         'Pretrained + autoencoder; Model E: không autoencoder, dùng uncertainty gate thay dual attention'],
        
        ['DBCANet', '2026',
         'Dual-branch otoscopy: EfficientNet-B4 + Swin-T, bidirectional cross-attention, class-weighted focal loss',
         'Otoscopy 5 lớp (5,216 ảnh, patient-level split)',
         '94.05±0.28% acc, 92.99±0.27% macro-F1',
         'Pretrained, cross-attention hai chiều, cùng domain otoscopy; Model E: from scratch, uncertainty gate một chiều']
    ]
    
    add_table_styled(doc, headers1, rows1)
    
    doc.add_paragraph()
    
    # Mô tả nhóm 1: Cross-attention
    doc.add_heading('Nhóm 1: Cross-Scale Attention (liên quan Model D)', 3)
    
    add_paragraph(doc,
        'CTRL-F (2024) và H-ConvNeXt-Swin (2026) chứng minh rằng cơ chế cross-attention giữa các tỉ lệ '
        'khác nhau có thể cải thiện đáng kể khả năng nhận diện đặc trưng. CTRL-F sử dụng hai nhánh '
        'transformer, trong đó CLS token (toàn cục) đóng vai trò query để "hỏi" các patch tokens '
        '(cục bộ) ở nhiều tỉ lệ khác nhau thông qua module MFCA (Multi-level Feature Cross-Attention). '
        'H-ConvNeXt-Swin kết hợp hai backbone ConvNeXt và Swin Transformer, sử dụng multi-head '
        'cross-attention với 4 head tại độ phân giải 14×14, cải thiện +1.53% accuracy so với '
        'ConvNeXt đơn lẻ trên dữ liệu MRI.')
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Lý do Model D rút gọn từ các phương pháp này: Cả CTRL-F và H-ConvNeXt-Swin đều sử dụng '
        'kiến trúc phức tạp với 2 branch hoặc 2 backbones, yêu cầu pretrained weights và có số lượng '
        'tham số lớn. Model D đơn giản hóa thiết kế bằng cách chỉ dùng 1 backbone ConvNeXt-Tiny '
        'train from scratch, với 1 lớp cross-attention một chiều từ stage 4 (context toàn cục) '
        'sang stage 3 (spatial 14×14). Query là 1 vector GAP ảnh-level thay vì CLS token hoặc '
        'parallel fusion. Thêm vào đó, em bổ sung gate scalar khởi tạo bằng 0 để cho phép model '
        'tự học tỷ lệ giữa context và spatial attention.')
    
    doc.add_paragraph()
    
    # Mô tả nhóm 2: Uncertainty
    doc.add_heading('Nhóm 2: Uncertainty/Dual-Branch Fusion (liên quan Model E)', 3)
    
    add_paragraph(doc,
        'UAGF (2026), Panicker ADAF (2026), và DBCANet (2026) chứng minh hiệu quả của việc kết hợp '
        'nhiều backbone với cơ chế fusion thích ứng dựa trên độ tin cậy. UAGF sử dụng 3 backbones '
        'khác nhau và tính các chỉ số uncertainty (entropy, maximum probability, top-2 margin) từ '
        'predictions đã được điều chỉnh bởi temperature, sau đó đưa vào MLP gate để tính trọng số '
        'cho mỗi backbone. Panicker ADAF dùng 2 backbones với Dual Attention Fusion và autoencoder '
        'để nén latent representation. DBCANet áp dụng dual-branch trực tiếp trên dữ liệu otoscopy '
        '(cùng domain với project), sử dụng bidirectional cross-attention và class-weighted focal loss '
        'để xử lý class imbalance.')
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Lý do Model E thích nghi từ UAGF: Em giữ ý tưởng uncertainty gate nhưng đơn giản hóa thành '
        '2 backbones (ConvNeXt-Tiny + ResNet-18) train from scratch thay vì 3 pretrained backbones. '
        'Loại bỏ các thành phần phức tạp như SE module, z-score standardization, và XGBoost/Optuna '
        'meta-classifier. Phần mở rộng của project là thêm JS divergence (Jensen-Shannon divergence) '
        'như một tín hiệu disagreement giữa hai nhánh - đây là điểm khác biệt so với UAGF paper gốc. '
        'So với DBCANet cùng domain otoscopy, Model E khác ở chỗ dùng uncertainty gate thay vì '
        'bidirectional cross-attention, và train from scratch thay vì pretrained.')
    
    doc.add_paragraph()
    doc.add_page_break()
    
    # Table 2: Papers cho B/C context
    doc.add_heading('Bảng 2: Prior Art cho Concat/Weighted Fusion (Models B/C - Baseline Ablation)', 3)
    
    headers2 = ['Bài báo', 'Năm', 'Phương pháp', 'Dataset', 'Hiệu năng', 'Khác biệt với B/C']
    rows2 = [
        ['AMFF-Net', '2026',
         'ConvNeXtV2-B + Feature Alignment (FA) + Adaptive Multi-Layer Feature Fusion (AMFF) + ECA; input-dependent scalar weight cho mỗi stage',
         'Kvasir-v2 (gastrointestinal), HAM10000, ChestXray14',
         '96.72% acc, 96.47% F1 (+2.01pp acc vs V2-B baseline)',
         'AMFF tính 1 scalar weight phụ thuộc input cho mỗi stage; Model C: 3 scalar toàn cục cố định softmax(self.fusion_weights) - KHÔNG input-dependent'],
        
        ['ConvNeXt-SAMC', '2026',
         'ConvNeXt-Tiny + Spatial Adaptive Multi-scale Convolution (SAMC) bên trong backbone stages; parallel dilated depthwise conv + fusion',
         'OCT-C8 retinal (8 lớp)',
         '98.39% acc, 0.9839 macro-F1; ECE calibration',
         'SAMC sửa backbone bên trong (dilated conv ở mỗi stage); B/C: chỉ fuse sau GAP, không đụng backbone'],
        
        ['Electronics 2021', '2021',
         'Multi-scale feature fusion + adaptive weighting attention module; per-block weights từ GAP + attention',
         'APTOS 2019 diabetic retinopathy',
         '85.32% acc, 77.26% kappa, 0.97 AUC',
         'Attention module gán weight theo feature block; Model B: concat đơn thuần; Model C: global scalar không có attention']
    ]
    
    add_table_styled(doc, headers2, rows2)
    
    doc.add_paragraph()
    
    # Mô tả nhóm 3: B/C
    doc.add_heading('Nhóm 3: Concat/Weighted Fusion - Vai trò Models B và C', 3)
    
    add_paragraph(doc,
        'AMFF-Net (2026), ConvNeXt-SAMC (2026), và Electronics (2021) đã chứng minh adaptive '
        'multi-scale fusion hiệu quả cho medical imaging. AMFF-Net đạt cải thiện +2.01% accuracy '
        'trên Kvasir-v2 nhờ input-dependent weighting - trọng số của mỗi stage được tính dựa vào '
        'nội dung ảnh cụ thể. ConvNeXt-SAMC đạt 98.39% accuracy trên OCT nhờ spatial adaptive '
        'convolution ngay bên trong backbone. Electronics 2021 sử dụng attention module để gán '
        'trọng số adaptive cho từng feature block.')
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Tuy nhiên, Models B và C trong project này KHÔNG phải là đóng góp, mà là baseline ablation '
        'để kiểm soát:')
    
    add_paragraph(doc, 
        '• Model B (Concat Fusion): Lấy đặc trưng từ stage 2, 3, 4 → Global Average Pooling → '
        'LayerNorm → Linear chiếu về 128 chiều mỗi stage → ghép nối thành vector 384 chiều → classifier. '
        'Đây là phương pháp concat tĩnh, không có weighting, không adaptive.', 
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Model C (Weighted Fusion): Tương tự Model B nhưng thay vì concat, em dùng weighted sum với '
        '3 scalar toàn cục được học trên toàn bộ dataset: nn.Parameter(torch.zeros(3)) → softmax → '
        'tổng có trọng số. Lưu ý quan trọng: 3 scalar này KHÔNG phụ thuộc input - chúng là giá trị '
        'cố định cho mọi ảnh, không giống AMFF-Net tính weight theo từng ảnh. Trọng số học được là '
        '[0.318, 0.333, 0.350] ≈ gần như cân bằng, chứng tỏ không có stage nào nổi trội.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Hạn chế chung của B và C: Cả hai đều tính Global Average Pooling sớm ở mỗi stage, làm mất '
        'hoàn toàn thông tin không gian (spatial information). Điều này dẫn đến việc model không thể '
        'định vị được các tổn thương nhỏ như Myringosclerosis (vôi hóa màng nhĩ, kích thước 1-2mm). '
        'Kết quả thực nghiệm cho thấy Models B và C tốt hơn baseline A với ngưỡng MAD=1 (B: 0.9079, '
        'C: 0.9122 so với A: 0.9059), nhưng vẫn chưa đủ hiệu quả. Chính hạn chế này dẫn đến việc '
        'em phát triển Model D - giữ nguyên spatial resolution 14×14 ở stage 3 và sử dụng '
        'cross-attention thay vì GAP sớm.')
    
    doc.add_paragraph()
    doc.add_page_break()
    
    # Khoảng trống và đóng góp
    doc.add_heading('Khoảng trống và Đóng góp của Project', 2)
    
    doc.add_heading('Model D (SGA-Fusion) - Phương pháp đề xuất chính', 3)
    
    add_paragraph(doc,
        'Dựa trên phân tích các công trình liên quan, em nhận thấy cross-attention đã được chứng minh '
        'hiệu quả (CTRL-F, H-ConvNeXt-Swin), nhưng các phương pháp đó hoặc dùng 2 branch/backbones, '
        'hoặc yêu cầu pretrained weights, hoặc áp dụng cho domain khác (MRI, natural images). Chưa có '
        'công trình nào áp dụng cấu hình đơn giản: 1 backbone ConvNeXt-Tiny from scratch, 1 lớp '
        'attention một chiều từ stage 4 sang stage 3, với gate adaptive, trên dữ liệu otoscopy '
        'và protocol sạch (group-aware split chống data leakage).')
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Đóng góp của Model D (SGA-Fusion):')
    
    add_paragraph(doc,
        '• Kiến trúc: Rút gọn có kiểm soát cơ chế cross-attention từ CTRL-F 2024, đơn giản hóa thành '
        '1 backbone, 1 query GAP ảnh-level, 196 tokens spatial 14×14, gate scalar khởi tạo 0',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Domain application: Áp dụng vào otoscopy 5 lớp bệnh màng nhĩ với protocol sạch (group-aware split '
        'theo cụm ảnh để chống data leakage từ dihedral transforms)',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• External validation: Figshare Chile dataset với nhiều ngưỡng MAD (1-6) để kiểm tra '
        'khả năng tổng quát hóa',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Interpretability: Attention map 14×14 để visualization vùng model chú ý (lưu ý: đây là '
        'công cụ trực quan hóa, không phải bằng chứng định vị lâm sàng vì dataset không có ground truth bbox)',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Efficiency: 28.0M parameters (+0.7% vs baseline), latency 10.33ms, nhẹ hơn các phương pháp '
        'dual-backbone',
        indent_left=0.3)
    
    doc.add_paragraph()
    
    doc.add_heading('Model E (Uncertainty Fusion)', 3)
    
    add_paragraph(doc,
        'Uncertainty gate đã được UAGF 2026 chứng minh hiệu quả với 3 backbones pretrained, nhưng '
        'cấu hình đó phức tạp và yêu cầu tài nguyên lớn. Panicker ADAF và DBCANet cũng chứng minh '
        'dual-branch fusion tốt, nhưng sử dụng attention thay vì uncertainty. Chưa có công trình nào '
        'áp dụng: 2 backbones from scratch, uncertainty gate đơn giản không có SE/XGBoost, có '
        'JS disagreement signal, trên otoscopy với protocol sạch.')
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Đóng góp của Model E:')
    
    add_paragraph(doc,
        '• Kiến trúc: Thích nghi uncertainty gate từ UAGF 2026, đơn giản hóa thành 2 backbones '
        '(ConvNeXt-Tiny + ResNet-18) from scratch, loại bỏ SE/z-score/XGBoost',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Mở rộng: Thêm JS divergence như tín hiệu disagreement giữa hai nhánh (không có trong UAGF paper)',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Domain: Áp dụng otoscopy với cùng protocol như Model D',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Validation: External validation Figshare MAD 1-6',
        indent_left=0.3)
    
    doc.add_paragraph()
    
    # Disclaimer
    doc.add_heading('Lưu ý về cách trình bày', 3)
    
    add_paragraph(doc,
        'Em xin lưu ý rằng Models B và C KHÔNG được trình bày là đóng góp trong báo cáo này. Chúng '
        'đóng vai trò baseline ablation kiểm soát để chứng minh "GAP sớm + concat/weighted tĩnh '
        'chưa đủ hiệu quả", từ đó dẫn đến sự cần thiết của Model D. Phương pháp đề xuất chính là '
        'Model D (SGA-Fusion), áp dụng có kiểm soát cơ chế cross-attention từ các công trình đã có '
        '(CTRL-F 2024), không phải kiến trúc mới hoàn toàn. Đóng góp nằm ở việc đơn giản hóa, '
        'áp dụng vào domain otoscopy, và xây dựng protocol đánh giá sạch với external validation.')
    
    # Save
    output_path = r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau2_detailed.docx'
    doc.save(output_path)
    print(f'Đã tạo: {output_path}')
    return output_path

if __name__ == '__main__':
    generate_cau2()

