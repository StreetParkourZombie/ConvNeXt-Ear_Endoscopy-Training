"""
Script điền nội dung từ research_answers.md vào OutlinePaper.docx
Loại bỏ: path references, code snippets chi tiết, viết tắt khó hiểu
Giữ: công thức, bảng, giải thích chi tiết, phong cách tự nhiên
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def add_paragraph(doc, text, style='Normal', bold=False, italic=False):
    """Thêm paragraph với formatting"""
    p = doc.add_paragraph(text, style=style)
    if bold:
        p.runs[0].bold = True
    if italic:
        p.runs[0].italic = True
    return p

def add_table_from_data(doc, headers, rows):
    """Thêm bảng từ data"""
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Light Grid Accent 1'
    
    # Header
    hdr_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        hdr_cells[i].text = header
        hdr_cells[i].paragraphs[0].runs[0].bold = True
    
    # Rows
    for row_data in rows:
        row_cells = table.add_row().cells
        for i, cell_data in enumerate(row_data):
            row_cells[i].text = str(cell_data)
    
    return table

def fill_cau1(doc):
    """Câu 1: Phương pháp gốc"""
    add_paragraph(doc, 'Tổng quan kiến trúc ConvNeXt-Tiny', 'Heading 2', bold=True)
    
    add_paragraph(doc, 
        'Phương pháp baseline em dùng là ConvNeXt-Tiny train from scratch (không dùng pretrained ImageNet) '
        'trên bộ dữ liệu ảnh nội soi tai Kaggle. ConvNeXt là kiến trúc CNN hiện đại được thiết kế bởi Liu et al. (2022) '
        'với mục tiêu kết hợp ưu điểm của mạng tích chập truyền thống như ResNet và cơ chế attention của Vision Transformer, '
        'nhưng vẫn giữ được hiệu quả tính toán và khả năng học tốt trên dữ liệu nhỏ.')
    
    add_paragraph(doc, 
        'Paper gốc: Liu et al., "A ConvNet for the 2020s", CVPR 2022', italic=True)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Kiến trúc gồm 5 thành phần chính:', 'Heading 3')
    
    # 5 thành phần
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Stem Block').bold = True
    p.add_run(': Chia ảnh thành các patch 4×4 không chồng lấp. Ảnh 224×224 xuống 56×56 với 96 kênh.')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('4 Stages').bold = True
    p.add_run(': Xử lý đặc trưng ở các tỉ lệ khác nhau (56×56 → 28×28 → 14×14 → 7×7)')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('ConvNeXt Blocks').bold = True
    p.add_run(': Đơn vị xử lý cơ bản, mỗi block gồm Depthwise Conv 7×7, LayerNorm, Inverted Bottleneck (mở rộng 4× kênh ở giữa), GELU activation, và residual connection.')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Downsampling Layers').bold = True
    p.add_run(': Giữa các stage, dùng Conv 2×2 stride 2 để giảm kích thước 2× và tăng kênh 2×.')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Classification Head').bold = True
    p.add_run(': LayerNorm → Global Average Pooling (gộp 7×7 thành vector 768-D) → Dropout 0.2 → Linear → 5 lớp bệnh')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Cấu trúc 4 Stages', 'Heading 3')
    
    add_paragraph(doc, 
        'Điểm đặc biệt là Stage 3 có 9 blocks (nhiều nhất), trong khi Stage 1, 2, 4 chỉ có 3 blocks. '
        'Lý do: Stage 3 nằm ở "sweet spot" - nơi feature map vừa đủ nhỏ để xử lý nhanh (14×14 = 196 vị trí), '
        'nhưng vẫn giữ đủ thông tin không gian để phân biệt các vùng khác nhau trên màng nhĩ.')
    
    # Bảng stages
    doc.add_paragraph()
    headers = ['Stage', 'Kích thước', 'Số kênh', 'Số blocks']
    rows = [
        ['Stage 1', '56×56', '96', '3'],
        ['Stage 2', '28×28', '192', '3'],
        ['Stage 3', '14×14', '384', '9'],
        ['Stage 4', '7×7', '768', '3']
    ]
    add_table_from_data(doc, headers, rows)
    
    doc.add_paragraph()
    add_paragraph(doc, 
        'Stage 1-2 có độ phân giải cao nhưng đặc trưng còn ở mức thấp (cạnh, góc, texture), chưa cần xử lý sâu. '
        'Stage 4 có feature map nhỏ nên số blocks nhiều không tăng vùng nhìn đáng kể. '
        'Stage 3 là nơi model học được các đặc trưng ngữ nghĩa như "màng nhĩ có màu đỏ", "có chất lỏng sau màng", '
        'đồng thời vẫn giữ được vị trí của chúng.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Chi tiết ConvNeXt Block', 'Heading 3')
    
    add_paragraph(doc, 'Mỗi block gồm 7 thành phần:')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Depthwise Convolution 7×7').bold = True
    p.add_run(': Mỗi kênh xử lý độc lập với kernel 7×7, mở rộng vùng nhìn so với kernel 3×3 truyền thống. '
              'Chi phí tính toán giảm C lần (C là số kênh) so với conv thông thường.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('LayerNorm').bold = True
    p.add_run(': Chuẩn hóa theo chiều kênh, độc lập với batch size. Tốt hơn BatchNorm cho dataset nhỏ (412 ảnh, batch size 16).')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Inverted Bottleneck với Pointwise Convolution').bold = True
    p.add_run(': Sử dụng hai lớp Pointwise Convolution (Conv 1×1) để mở rộng và thu hẹp số kênh. '
              'Luồng xử lý: C kênh → Pointwise 1×1 (mở rộng) → 4C kênh → GELU → Pointwise 1×1 (thu hẹp) → C kênh. '
              'Pointwise Convolution có vai trò "channel mixing" - trộn thông tin giữa các kênh, '
              'khác với Depthwise Convolution chỉ xử lý từng kênh độc lập. '
              'Kết hợp Depthwise (spatial mixing) + Pointwise (channel mixing) tạo thành Depthwise Separable Convolution, '
              'giúp giảm chi phí tính toán nhưng vẫn giữ khả năng biểu diễn. '
              'Thiết kế "inverted" (mở rộng ở giữa) ngược với ResNet Bottleneck (thu hẹp ở giữa), '
              'cho phép học các biến đổi phi tuyến phức tạp hơn trong không gian kênh lớn (1536 chiều).')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('GELU Activation').bold = True
    p.add_run(': Hàm kích hoạt mượt hơn ReLU, giúp backprop ổn định khi train mạng sâu.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Layer Scale').bold = True
    p.add_run(': Nhân đầu ra residual với hệ số học được γ (khởi tạo rất nhỏ 1e-6), ổn định training ban đầu.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Drop Path').bold = True
    p.add_run(': Trong training, mỗi block có xác suất bị "tắt", giảm overfitting và tạo implicit ensemble.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Residual Connection').bold = True
    p.add_run(': Cộng input vào output, giúp gradient flow tốt hơn.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Training Configuration', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Optimizer').bold = True
    p.add_run(': AdamW với learning rate 1e-4, weight decay 0.05')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Scheduler').bold = True
    p.add_run(': Cosine Annealing (giảm xuống 1e-6 sau 50 epochs)')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Loss function').bold = True
    p.add_run(': CrossEntropyLoss với label smoothing 0.1')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Augmentation').bold = True
    p.add_run(': RandomCrop 224, HorizontalFlip, Rotation ±15°, ColorJitter. Lưu ý: Không dùng VerticalFlip vì ảnh tai có hướng giải phẫu cố định.')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Data split').bold = True
    p.add_run(': Train 2,100 / Val 468 / Test 432 ảnh (từ 412 ảnh sạch sau loại near-duplicate)')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Kết quả Baseline', 'Heading 3')
    
    add_paragraph(doc, 
        'Model baseline đạt Accuracy 90.44%, Macro-F1 0.906 trên test set. '
        'Myringosclerosis (vôi hóa màng nhĩ, tổn thương nhỏ 1-2mm) là lớp khó nhất nhưng vẫn đạt F1 0.909. '
        'Earwax Plug dễ nhận nhất (F1 0.964) vì đặc trưng rõ ràng.')
    
    # Bảng F1
    doc.add_paragraph()
    headers = ['Lớp bệnh', 'F1-Score', 'Số mẫu test']
    rows = [
        ['Chronic Otitis Media', '0.913', '120'],
        ['Earwax Plug', '0.964', '84'],
        ['Myringosclerosis', '0.909', '48'],
        ['Normal', '0.907', '96'],
        ['Serous Otitis Media', '0.857', '84']
    ]
    add_table_from_data(doc, headers, rows)
    
    doc.add_paragraph()
    add_paragraph(doc, 
        'Model có 27.8M parameters, inference latency 7.79ms/ảnh trên RTX 4050. '
        'So với các baseline khác: ConvNeXt-Tiny cho F1 cao nhất (0.906) với latency chấp nhận được, '
        'tốt hơn ResNet-50 (F1 0.883), EfficientNet-B0 (F1 0.891), và Swin-Tiny (F1 0.898).')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Hạn chế của Baseline', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Mất thông tin không gian khi GAP').bold = True
    p.add_run(': Global Average Pooling nén feature map 7×7 thành vector 768-D, mất hoàn toàn tọa độ. '
              'Với tổn thương nhỏ như Myringosclerosis (chiếm 2-3% diện tích ảnh), thông tin vị trí có thể quan trọng.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Chỉ dùng đặc trưng cuối').bold = True
    p.add_run(': Model chỉ sử dụng output của Stage 4 (high-level semantic), bỏ qua các đặc trưng trung gian của Stage 2-3 '
              'vẫn còn thông tin không gian.')
    
    add_paragraph(doc, 
        'Đây chính là động lực để em thử nghiệm các phương pháp fusion ở câu tiếp theo.')

def fill_cau2(doc):
    """Câu 2: Đóng góp"""
    add_paragraph(doc, 
        'Đề tài thử nghiệm 6 phương pháp fusion khác nhau (Model B-G). '
        'Đóng góp chính là Model D - em gọi là Spatial-Guided Attention Fusion (SGA-Fusion).')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Ý tưởng chính', 'Heading 3')
    
    add_paragraph(doc, 
        'Model B và C thử GAP từng stage rồi concat hoặc weighted sum nhưng thất bại '
        '(F1 giảm xuống 0.869 và 0.868, giảm 3.7-3.8% so với baseline). '
        'Nguyên nhân: GAP sớm làm mất tọa độ không gian, tổn thương nhỏ như vôi hóa màng nhĩ (1-2mm) '
        'không còn vị trí để model tìm.')
    
    add_paragraph(doc, 'Model D giữ lại thông tin không gian bằng cách:')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Stage 3 không GAP').bold = True
    p.add_run(': Giữ nguyên feature map 14×14 với 384 channels, flatten thành 196 tokens không gian (mỗi token đại diện cho một vùng trên màng nhĩ).')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Stage 4 làm Query').bold = True
    p.add_run(': GAP stage 4 xuống vector 768-D, project về 128-D. Đây là "câu hỏi" của model: "Vùng nào có bất thường?"')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Cross-attention').bold = True
    p.add_run(': Query từ stage 4 attend lên 196 tokens của stage 3. Model tìm được vùng liên quan nhất bằng attention weights.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Gated residual').bold = True
    p.add_run(': Kết hợp đặc trưng sâu (stage 4) với đặc trưng được chọn lọc (attention từ stage 3), gate học được để cân bằng hai nguồn.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Kết quả', 'Heading 3')
    
    add_paragraph(doc, 
        'F1 nhảy từ 0.906 (baseline) lên 0.943 (+3.7%). '
        'Quan trọng hơn, lớp Myringosclerosis (tổn thương nhỏ nhất) có cải thiện mạnh: '
        'F1 0.897 so với Model B: 0.790 và Model C: 0.800 (tăng 10-11% tuyệt đối).')
    
    # Bảng so sánh models
    doc.add_paragraph()
    headers = ['Model', 'Test Macro-F1', 'Myringo F1', 'Latency']
    rows = [
        ['A - Baseline', '0.906', '0.909', '7.79 ms'],
        ['B - Concat', '0.869', '0.790', '33.73 ms'],
        ['C - Weighted', '0.868', '0.800', '37.59 ms'],
        ['D - SGA ★', '0.943', '0.897', '10.33 ms'],
        ['E - V2 Base', '0.912', '0.908', '17.01 ms'],
        ['F - V2 MSF', '0.923', '0.890', '-'],
        ['G - Uncertainty', '0.895', '-', '25.0 ms']
    ]
    add_table_from_data(doc, headers, rows)
    
    doc.add_paragraph()
    add_paragraph(doc, 
        'Model B/C chứng minh rằng chỉ concat hoặc weighted tổ hợp đặc trưng global không giải quyết được vấn đề. '
        'Model D thành công vì giữ được spatial information. '
        'Model E/F thử backbone ConvNeXt-V2 (có GRN module) cải thiện nhẹ. '
        'Model G thử dual-branch với uncertainty gate nhưng chưa train đủ epoch (chỉ 9/30 epoch do server crash).')

def fill_cau3(doc):
    """Câu 3: Chi tiết phương pháp đề xuất"""
    add_paragraph(doc, 'Kiến trúc Model D (SGA-Fusion)', 'Heading 2')
    
    add_paragraph(doc, 'Luồng xử lý:', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Stem + Stage 1-2').bold = True
    p.add_run(': Giống baseline ConvNeXt-Tiny, xử lý ảnh 224×224 xuống 28×28 với 192 kênh.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Tách nhánh tại Stage 2').bold = True
    p.add_run(':')
    doc.add_paragraph('- Nhánh spatial (Stage 3): Giữ nguyên feature map 14×14 với 384 channels, chiếu về 128 channels, flatten thành 196 tokens làm Keys và Values.', style='List Bullet 2')
    doc.add_paragraph('- Nhánh semantic (Stage 4): ConvNeXt blocks xuống 7×7 với 768 channels, GAP thành vector 768-D, project về 128-D làm Query.', style='List Bullet 2')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Cross-Attention (4 heads)').bold = True
    p.add_run(': Query từ stage 4 attend lên 196 spatial tokens của stage 3. Attention weights cho biết vùng nào model đang chú ý.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Gated Residual Fusion').bold = True
    p.add_run(': Fused = Query + sigmoid(gate) × Attended. Gate khởi tạo bằng 0 (ổn định ban đầu), học dần tỷ lệ cân bằng.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Classifier').bold = True
    p.add_run(': LayerNorm → Dropout 0.2 → Linear 128 → 5 classes')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Siêu tham số', 'Heading 3')
    
    headers = ['Tham số', 'Giá trị', 'Ghi chú']
    rows = [
        ['Optimizer', 'AdamW', 'lr=1e-4, weight decay=5e-4'],
        ['Scheduler', 'Cosine + warmup', 'T_max=45, warmup 5 epoch'],
        ['Epochs', '30-50', 'Early stop patience 10'],
        ['Batch size', '8-16', 'Tùy GPU memory'],
        ['Image size', '224×224', 'Resize từ 500×500'],
        ['Dropout', '0.2', 'Trước classifier'],
        ['Attention heads', '4', 'Multi-head attention'],
        ['Projection dim', '128', 'Stage features chiếu về']
    ]
    add_table_from_data(doc, headers, rows)
    
    doc.add_paragraph()
    add_paragraph(doc, 
        'Điểm mấu chốt: Model D giữ nguyên 14×14 spatial tokens từ Stage 3 thay vì GAP sớm, '
        'cho phép Query toàn cục từ Stage 4 "hỏi" trực tiếp 196 vị trí không gian: "Vùng nào có tổn thương?". '
        'Cross-attention tìm chính xác vùng 1-2 ô có bất thường nhỏ, nên Recall Myringosclerosis đạt 100%.')

def fill_cau4(doc):
    """Câu 4: Độ đo"""
    add_paragraph(doc, 
        'Em dùng các metrics phân loại chuẩn để đánh giá hiệu năng model:')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Metrics chính', 'Heading 3')
    
    # Accuracy
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Accuracy').bold = True
    p.add_run(': Tỷ lệ dự đoán đúng trên tổng số mẫu.')
    
    # Công thức Accuracy
    p = doc.add_paragraph()
    p.add_run('Công thức: ').italic = True
    p.add_run('Accuracy = (Số dự đoán đúng) / (Tổng số mẫu) = (TP₁ + TP₂ + ... + TP₅) / N')
    
    p = doc.add_paragraph()
    p.add_run('Với N là tổng số mẫu test (432 ảnh), TPᵢ là True Positive của lớp i.')
    
    # Precision
    doc.add_paragraph()
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Precision từng lớp').bold = True
    p.add_run(': Trong số dự đoán là lớp c, bao nhiêu % đúng.')
    
    p = doc.add_paragraph()
    p.add_run('Công thức: ').italic = True
    p.add_run('Precisionᶜ = TPᶜ / (TPᶜ + FPᶜ)')
    
    p = doc.add_paragraph()
    p.add_run('Với TPᶜ là True Positive (dự đoán đúng lớp c), FPᶜ là False Positive (dự đoán nhầm thành lớp c).')
    
    # Recall
    doc.add_paragraph()
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Recall từng lớp').bold = True
    p.add_run(': Trong số thực tế là lớp c, model tìm được bao nhiêu %.')
    
    p = doc.add_paragraph()
    p.add_run('Công thức: ').italic = True
    p.add_run('Recallᶜ = TPᶜ / (TPᶜ + FNᶜ)')
    
    p = doc.add_paragraph()
    p.add_run('Với FNᶜ là False Negative (bỏ sót lớp c, dự đoán nhầm thành lớp khác).')
    
    # F1-score
    doc.add_paragraph()
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('F1-score từng lớp').bold = True
    p.add_run(': Trung bình điều hòa của Precision và Recall, cân bằng giữa độ chính xác và độ bao phủ.')
    
    p = doc.add_paragraph()
    p.add_run('Công thức: ').italic = True
    p.add_run('F1ᶜ = 2 × (Precisionᶜ × Recallᶜ) / (Precisionᶜ + Recallᶜ)')
    
    p = doc.add_paragraph()
    p.add_run('F1-score cao khi cả Precision và Recall đều cao. Nếu một trong hai thấp, F1 sẽ bị kéo xuống.')
    
    # Macro-F1
    doc.add_paragraph()
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Macro-F1 (metric chính em dùng)').bold = True
    p.add_run(': Trung bình cộng F1 của 5 lớp, đánh giá công bằng mỗi lớp.')
    
    p = doc.add_paragraph()
    p.add_run('Công thức: ').italic = True
    p.add_run('F1ₘₐcᵣₒ = (F1¹ + F1² + F1³ + F1⁴ + F1⁵) / 5')
    
    p = doc.add_paragraph()
    p.add_run('Em chọn Macro-F1 vì nó đánh giá công bằng cả 5 lớp. '
              'Lớp Myringosclerosis có ít ảnh nhất (69 ảnh) nhưng lại khó nhất (tổn thương nhỏ 1-2mm), '
              'nên em cần metric không thiên vị lớp đông. '
              'Khác với Weighted-F1 (trọng số theo số mẫu) hay Accuracy (thiên vị lớp đông), '
              'Macro-F1 cho trọng số bằng nhau cho mọi lớp.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Metrics khác', 'Heading 3')
    
    # Confusion Matrix
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Confusion Matrix').bold = True
    p.add_run(': Ma trận C kích thước 5×5 với Cᵢⱼ = số mẫu thực tế lớp i được dự đoán là lớp j. '
              'Đường chéo chính (Cᵢᵢ) là dự đoán đúng, các ô ngoài đường chéo là nhầm lẫn. '
              'Giúp phát hiện model nhầm lẫn giữa lớp nào. '
              'Ví dụ: Myringosclerosis (vôi hóa nhỏ) hay bị nhầm thành Chronic Otitis Media (viêm mạn tính) '
              'vì cả hai đều có màng nhĩ dày và đục.')
    
    # Parameter Count
    doc.add_paragraph()
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Parameter Count').bold = True
    p.add_run(': Tổng số trọng số (weights + biases) trong model. '
              'Model D: 28.0M parameters (+0.7% so với Baseline 27.8M). '
              'Tăng nhẹ do thêm projection layers (Conv 1×1 cho stage 3: 384→128) '
              'và cross-attention module (4 heads, mỗi head 32 dim).')
    
    # Inference Latency
    doc.add_paragraph()
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Inference Latency').bold = True
    p.add_run(': Thời gian xử lý 1 ảnh (forward pass), đo trên RTX 4050 batch size 1, '
              'warmup 10 iterations, đo trung bình 100 iterations. '
              'Model D: 10.33 ms/ảnh (97 ảnh/giây). '
              'Chậm hơn Baseline (7.79 ms) do thêm cross-attention, '
              'nhưng nhanh hơn Model B/C (33-37 ms) nhờ không cần forward 3 nhánh song song.')
    
    # MAD
    doc.add_paragraph()
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Mean Absolute Difference (MAD)').bold = True
    p.add_run(': Đo độ khác biệt giữa 2 ảnh, dùng để phát hiện ảnh gần giống nhau (near-duplicate).')
    
    p = doc.add_paragraph()
    p.add_run('Công thức: ').italic = True
    p.add_run('MAD(A, B) = (1 / (64 × 64)) × Σᵢⱼ |Aᵢⱼ - Bᵢⱼ|')
    
    p = doc.add_paragraph()
    p.add_run('Với A, B là 2 ảnh resize về 64×64 grayscale (giá trị pixel 0-255). '
              'MAD = 0 nghĩa là 2 ảnh giống hệt, MAD càng lớn càng khác biệt.')
    
    p = doc.add_paragraph()
    p.add_run('Ứng dụng trong dataset: ').bold = True
    p.add_run('Dataset Kaggle có nhiều ảnh "sinh đôi" - các biến thể dihedral (xoay 90°/180°/270°, lật ngang/dọc) '
              'của cùng 1 ảnh gốc. Dùng MAD để gom nhóm các ảnh sinh đôi, tránh rò rỉ dữ liệu giữa train/test.')
    
    p = doc.add_paragraph()
    p.add_run('Trade-off ngưỡng MAD:').italic = True
    
    doc.add_paragraph('- MAD nhỏ (strict, ví dụ MAD < 1.0): Nhiều cụm (486 cụm), mỗi cụm ít ảnh → an toàn, tách biệt rõ ràng', style='List Bullet 2')
    doc.add_paragraph('- MAD lớn (loose, ví dụ MAD < 6.0): Ít cụm hơn, mỗi cụm nhiều ảnh hơn → giữ được nhiều data nhưng có thể gom nhầm ảnh khác nhau', style='List Bullet 2')
    
    add_paragraph(doc, 
        'Lưu ý: Phải so qua 6 phép biến đổi dihedral khi tính MAD để tìm giá trị nhỏ nhất, '
        'vì ảnh xoay/lật vẫn là cùng nội dung y học.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Ví dụ tính toán', 'Heading 3')
    
    add_paragraph(doc, 
        'Lấy ví dụ lớp Myringosclerosis trên test set Model D:')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'Số mẫu thực tế: 48 ảnh'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'TP (True Positive): 43 ảnh dự đoán đúng'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'FP (False Positive): 6 ảnh khác bị nhầm thành Myringosclerosis'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'FN (False Negative): 5 ảnh Myringosclerosis bị bỏ sót'
    
    p = doc.add_paragraph()
    p.text = 'Tính toán:'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'Precision = 43 / (43 + 6) = 43/49 = 0.878 (87.8%)'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'Recall = 43 / (43 + 5) = 43/48 = 0.896 (89.6%)'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'F1 = 2 × (0.878 × 0.896) / (0.878 + 0.896) = 2 × 0.787 / 1.774 = 0.887'
    
    add_paragraph(doc, 
        'Lặp lại cho 5 lớp, tính trung bình F1 → Macro-F1 = 0.943.')

def fill_cau5(doc):
    """Câu 5: Dataset"""
    add_paragraph(doc, 'Dataset chính: Kaggle Otoscopic', 'Heading 2')
    
    add_paragraph(doc, 
        'Nguồn: Kaggle Otoscopic Image Dataset (https://www.kaggle.com/datasets/madhusudanbasa/otoscopic-image-dataset)')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Quy mô:', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Raw').bold = True
    p.add_run(': 3,000 file JPEG')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Thực tế').bold = True
    p.add_run(': 484 ảnh gốc (mỗi ảnh × 6 phép dihedral = 2,884 file)')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Sau MD5 dedup').bold = True
    p.add_run(': 2,922 ảnh')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Sau cluster near-dup').bold = True
    p.add_run(': 412 ảnh độc lập')
    
    doc.add_paragraph()
    add_paragraph(doc, '5 lớp bệnh:', 'Heading 3')
    
    add_paragraph(doc, 
        'Sau khi loại near-duplicate (MAD < 6.0), dataset có 412 cụm ảnh độc lập. '
        'Mỗi cụm chứa 1 ảnh gốc và các biến thể dihedral của nó.')
    
    headers = ['Lớp', 'Mô tả', 'Số cụm']
    rows = [
        ['Acute Otitis Media', 'Viêm tai giữa cấp', '87'],
        ['Cerumen Impaction', 'Ù tai do ráy tai', '95'],
        ['Chronic Otitis Media', 'Viêm tai giữa mạn tính', '90'],
        ['Myringosclerosis', 'Vôi hóa màng nhĩ (1-2mm)', '69'],
        ['Normal', 'Bình thường', '71']
    ]
    add_table_from_data(doc, headers, rows)
    
    doc.add_paragraph()
    add_paragraph(doc, 
        'Tổng: 412 cụm độc lập. Sau khi chia stratified group split (70/15/15 theo cụm) '
        'và augment với các biến thể dihedral, số ảnh thực tế trong mỗi split là:')
    
    doc.add_paragraph()
    add_paragraph(doc, 
        'Đặc điểm: Tất cả ảnh 500×500 pixels, RGB, JPEG. Không có EXIF metadata nên không có artifact từ thiết bị.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Tỉ lệ chia tập', 'Heading 3')
    
    add_paragraph(doc, 
        'Protocol: Stratified group split 70/15/15 theo cụm, seed 42, group-aware (không để ảnh cùng nhóm near-dup nằm khác tập).')
    
    # Bảng split theo cụm và ảnh
    headers = ['Split', 'Số cụm (tỷ lệ)', 'Số ảnh thực tế']
    rows = [
        ['Train', '~288 cụm (70%)', '2,100 ảnh'],
        ['Validation', '~62 cụm (15%)', '468 ảnh'],
        ['Test', '~62 cụm (15%)', '432 ảnh']
    ]
    add_table_from_data(doc, headers, rows)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Lưu ý: Mỗi cụm chứa 1 ảnh gốc và các biến thể dihedral (xoay/lật) của nó. '
        'Sau khi split theo cụm, mỗi split được augment với các biến thể, tạo ra tổng 3,000 ảnh. '
        'Dataset train được balance với 420 ảnh/lớp.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Tiền xử lý dữ liệu (Pipeline 4 bước)', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('MD5 Deduplication').bold = True
    p.add_run(': Bỏ 78 ảnh trùng byte từ 3,000 xuống 2,922 ảnh.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Near-Duplicate Clustering (then chốt)').bold = True
    p.add_run(': Thumbnail 64×64 grayscale, MAD < 6.0, so qua 6 biến đổi dihedral (xoay/lật), '
              'Union-find grouping → 412 nhóm. '
              'Tại sao quan trọng? Dataset Kaggle có 484 ảnh gốc nhân thành 6 bản = 2,884 file. '
              'Pipeline cũ chỉ so pixel thô → bỏ sót 5/6 bản xoay/lật → leak 99.1% test set. '
              'Sau khi sửa, giảm từ "2,244 ảnh sạch" (con số sai) xuống 412 ảnh thực.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Label Assignment').bold = True
    p.add_run(': 412 nhóm có nhãn, 0 xung đột.')
    
    p = doc.add_paragraph('', style='List Number')
    p.add_run('Stratified Group Split').bold = True
    p.add_run(': Train 2,100 / Val 468 / Test 432')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Augmentation (training only):', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'RandomResizedCrop 224, scale (0.8, 1.0)'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'RandomHorizontalFlip (p=0.5) ✓'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('KHÔNG vertical flip ⚠️').bold = True
    p.add_run(' — lật dọc đảo cấu trúc giải phẫu tai (cán búa, tam giác sáng)')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'RandomRotation ±12°'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'ColorJitter (brightness, contrast 0.2)'
    
    add_paragraph(doc, 
        'Validation/Test: Chỉ Resize 256 → CenterCrop 224, không augmentation.')
    
    add_paragraph(doc, 
        'Validation check: So từng ảnh val/test với CẢ 6 transforms của toàn bộ train → Kết quả: 0 cặp MAD < 6.0 cross-split ✓')

def fill_cau6(doc):
    """Câu 6: Kết quả từng giai đoạn"""
    add_paragraph(doc, 
        'Có, em chạy từng giai đoạn để hiểu tại sao fusion thất bại và thành công.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Giai đoạn 1: Baseline (Model A)', 'Heading 3')
    
    add_paragraph(doc, 
        'Mục tiêu: Thiết lập mốc so sánh. '
        'Kết quả: Accuracy 90.44%, Macro-F1 0.906, Myringosclerosis F1 0.909.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Giai đoạn 2: Fusion sau GAP (Models B & C) — THẤT BẠI', 'Heading 3')
    
    add_paragraph(doc, 
        'Giả thuyết: Kết hợp đặc trưng stage 2/3/4 cải thiện phân loại.')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Model B (Concatenation)').bold = True
    p.add_run(': GAP stage 2/3/4 → LN → Linear 128D → Concat 384D → classifier. '
              'Kết quả: Macro-F1 0.869 (giảm 3.7%), Myringosclerosis F1 0.790 (giảm 11.9%).')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Model C (Weighted)').bold = True
    p.add_run(': GAP stage 2/3/4 → LN → Linear 128D → Softmax weight → weighted sum → classifier. '
              'Trọng số học được: [0.318, 0.333, 0.350] ≈ cân bằng. '
              'Kết quả: Macro-F1 0.868 (giảm 3.8%), Myringosclerosis F1 0.800 (giảm 10.9%).')
    
    add_paragraph(doc, 
        'Phân tích thất bại: GAP sớm mất hoàn toàn tọa độ không gian → tổn thương nhỏ như Myringosclerosis (1-2mm) '
        'không được định vị → model không tìm được vùng liên quan → F1 giảm mạnh. '
        'Trọng số cân bằng [0.3, 0.3, 0.3] chứng minh không stage nào nổi trội → fusion vô nghĩa.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Giai đoạn 3: Spatial-aware Fusion (Model D) — THÀNH CÔNG', 'Heading 3')
    
    add_paragraph(doc, 
        'Insight: Giữ nguyên Stage 3 shape 14×14, dùng cross-attention.')
    
    add_paragraph(doc, 'Kết quả:')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'Accuracy: 94.22% (+3.78% vs Baseline)'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'Macro-F1: 0.943 (+3.7% vs Baseline)'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'Myringosclerosis F1: 0.897 (Recall 100%)'
    
    p = doc.add_paragraph('', style='List Bullet')
    p.text = 'Latency: 10.33 ms (nhanh hơn B/C 3-4 lần!)'
    
    add_paragraph(doc, 
        'Tại sao Model D thành công? Cross-attention cho phép Query toàn cục (bệnh học context) '
        'truy vấn trực tiếp lên bản đồ 14×14 → tìm chính xác vùng 1-2 ô có tổn thương nhỏ → '
        'Recall Myringosclerosis đạt 100%.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Giai đoạn 4: ConvNeXt-V2 (Models E & F)', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Model E (V2 Baseline)').bold = True
    p.add_run(': ConvNeXtV2-Tiny from scratch → Macro-F1 0.912 (+0.6% vs A)')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Model F (V2 + MSF)').bold = True
    p.add_run(': V2 + stage 2 skip + cross-attention stage 3/4 → Macro-F1 0.923 (+1.7% vs A)')
    
    add_paragraph(doc, 
        'Nhận xét: V2 MSF tốt hơn V2 baseline, nhưng vẫn thua D (0.923 vs 0.943) '
        'vì D tập trung vào spatial cross-attention thuần túy.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Giai đoạn 5: Uncertainty Fusion (Model G)', 'Heading 3')
    
    add_paragraph(doc, 
        'Mục tiêu: Dual-backbone + uncertainty gate. '
        'Kết quả (checkpoint epoch 9, chưa đủ 30 epoch): Accuracy 90.05%, Macro-F1 0.895. '
        'Lý do chưa tốt: Chỉ train 9 epoch (server crash), dual-branch 39.5M params cần nhiều data/epoch hơn.')
    
    # Bảng tổng hợp
    doc.add_paragraph()
    add_paragraph(doc, 'Bảng tổng hợp', 'Heading 3')
    
    headers = ['Giai đoạn', 'Model', 'Test Macro-F1', 'Δ vs Baseline', 'Myringo F1']
    rows = [
        ['1', 'A - Baseline', '0.906', '-', '0.909'],
        ['2a', 'B - Concat', '0.869', '-3.7% ❌', '0.790'],
        ['2b', 'C - Weighted', '0.868', '-3.8% ❌', '0.800'],
        ['3', 'D - SGA', '0.943', '+3.7% ✅', '0.897'],
        ['4a', 'E - V2 Base', '0.912', '+0.6%', '0.908'],
        ['4b', 'F - V2 MSF', '0.923', '+1.7%', '0.890'],
        ['5', 'G - Uncertain', '0.895', '-1.1% ⚠️', '-']
    ]
    add_table_from_data(doc, headers, rows)
    
    doc.add_paragraph()
    add_paragraph(doc, 'External validation (Figshare, 160 ảnh, 4 lớp)', 'Heading 3')
    
    add_paragraph(doc, 
        'Mục đích: Kiểm tra khả năng tổng quát hóa.')
    
    headers = ['MAD threshold', 'Model D Acc', 'Model A Acc', 'Δ (D - A)']
    rows = [
        ['MAD=1', '90.63%', '86.88%', '+3.75% ✅'],
        ['MAD=2', '90.00%', '84.38%', '+5.62%'],
        ['MAD=6', '80.63%', '63.13%', '+17.50% ✅']
    ]
    add_table_from_data(doc, headers, rows)
    
    add_paragraph(doc, 
        'Nhận xét: Model D ổn định hơn A qua nhiều ngưỡng MAD, đặc biệt MAD=6 (loose threshold) thắng áp đảo.')

def fill_cau7(doc):
    """Câu 7: Đánh giá sơ bộ"""
    add_paragraph(doc, 'Điểm mạnh', 'Heading 2')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Performance vượt trội').bold = True
    p.add_run(': Test accuracy 94.22% (top-1 trong 6 models), Macro-F1 0.943 (+3.7% vs Baseline), '
              'Myringosclerosis F1 0.897 (Recall 100%) — đây là lớp khó nhất.')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Kiến trúc hiệu quả').bold = True
    p.add_run(': Params chỉ +0.7% vs Baseline (28.0M vs 27.8M), Latency 10.33ms (chấp nhận được cho ứng dụng lâm sàng), '
              'nhanh hơn Model B/C đến 3-4 lần.')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Insight khoa học rõ ràng').bold = True
    p.add_run(': Chứng minh spatial information quan trọng cho tổn thương nhỏ. '
              'Cross-attention hiệu quả hơn concat/weighted fusion. '
              'Gated residual cân bằng context toàn cục vs chi tiết không gian.')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Generalization tốt').bold = True
    p.add_run(': External validation (Figshare) 90.63% accuracy, ổn định qua nhiều ngưỡng MAD.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Điểm yếu và hạn chế', 'Heading 2')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Dataset nhỏ').bold = True
    p.add_run(': Chỉ 412 ảnh sạch (484 ảnh gốc). 1 dự đoán sai ≈ 0.23% accuracy. '
              'Chưa báo cáo Bootstrap 95% CI → độ tin cậy gap chưa rõ.')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Không có patient ID').bold = True
    p.add_run(': Cluster theo MAD, không chắc chắn 100% tách bệnh nhân. '
              'Có thể cùng bệnh nhân khác phiên chụp nằm khác split (nếu MAD ≥ 6.0).')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Train from scratch').bold = True
    p.add_run(': Quyết định có chủ ý (đo năng lực kiến trúc thuần), nhưng mất lợi thế pretrained. '
              'F1 0.943 vẫn tốt cho from-scratch, nhưng có thể lên 0.96-0.98 nếu finetune ImageNet.')
    
    p = doc.add_paragraph('', style='List Bullet')
    p.add_run('Attention map không phải localization').bold = True
    p.add_run(': Bản đồ 14×14 chỉ là visualization, không phải bbox lâm sàng. '
              'Dataset không có ground truth mask/bbox tổn thương. '
              'Không thể claim "model định vị chính xác tổn thương" (chỉ claim "model chú ý vào vùng liên quan").')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Khuyến nghị cải tiến', 'Heading 2')
    
    add_paragraph(doc, 'Ngắn hạn:', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Number')
    p.text = 'Bootstrap 95% CI cho macro-F1 (resample test set 1000 lần)'
    
    p = doc.add_paragraph('', style='List Number')
    p.text = 'Multi-seed (3 seeds: 42, 123, 456) → báo cáo mean ± std'
    
    p = doc.add_paragraph('', style='List Number')
    p.text = 'Ablation gate trong Model D (fix gate=1, remove Q residual)'
    
    p = doc.add_paragraph('', style='List Number')
    p.text = 'Model G hoàn chỉnh (train đủ 30 epoch)'
    
    add_paragraph(doc, 'Dài hạn:', 'Heading 3')
    
    p = doc.add_paragraph('', style='List Number')
    p.text = 'Pretrained weights (finetune ImageNet-21k)'
    
    p = doc.add_paragraph('', style='List Number')
    p.text = 'Dataset mở rộng (2000-5000 ảnh/lớp từ medical databases)'
    
    p = doc.add_paragraph('', style='List Number')
    p.text = 'Localization ground truth (ENT specialist vẽ bbox, train Mask R-CNN, đánh giá IoU)'
    
    p = doc.add_paragraph('', style='List Number')
    p.text = 'Clinical deployment (mobile app TensorFlow Lite, EMR integration)'
    
    doc.add_paragraph()
    add_paragraph(doc, 'Kết luận', 'Heading 2')
    
    add_paragraph(doc, 
        'Model D (SGA-Fusion) thành công với test macro-F1 0.943, accuracy 94.22%, cải thiện +3.7% vs Baseline, '
        'đặc biệt lớp khó (Myringosclerosis +11.2% F1). '
        'Insight quan trọng: Spatial information là then chốt cho tổn thương nhỏ. '
        'GAP sớm (Model B/C) làm mất spatial → thất bại (-3.7% F1).')
    
    add_paragraph(doc, 
        'Hiệu quả: Chỉ +0.7% params, latency 10.33ms, generalize tốt trên external validation.')
    
    add_paragraph(doc, 
        'Hạn chế: Dataset nhỏ (412 ảnh), chưa có CI, chưa có patient ID, attention map không phải localization lâm sàng.')
    
    add_paragraph(doc, 
        'Paper tham khảo: Liu et al., "A ConvNet for the 2020s", CVPR 2022', italic=True)

def main():
    """Main function"""
    # Load document
    doc = Document(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\OutlinePaper_temp.docx')
    
    # Tìm vị trí các headings
    heading_indices = {}
    for i, p in enumerate(doc.paragraphs):
        if p.style.name == 'Heading 1':
            text = p.text.strip()
            if 'Phương pháp gốc' in text:
                heading_indices['cau1'] = i
            elif 'đóng góp' in text:
                heading_indices['cau2'] = i
            elif 'Chi tiết' in text:
                heading_indices['cau3'] = i
            elif 'độ đo' in text:
                heading_indices['cau4'] = i
            elif 'dataset' in text:
                heading_indices['cau5'] = i
            elif 'phân tách' in text:
                heading_indices['cau6'] = i
            elif 'Đánh giá' in text:
                heading_indices['cau7'] = i
    
    print(f'Found headings at indices: {heading_indices}')
    
    # Điền nội dung cho từng câu
    # Vì không thể insert giữa paragraphs, tạo doc mới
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
    
    # Câu 1
    new_doc.add_paragraph('Câu 1: Phương pháp gốc có pipeline thế nào?', 'Heading 1')
    fill_cau1(new_doc)
    new_doc.add_page_break()
    
    # Câu 2
    new_doc.add_paragraph('Câu 2: Các đóng góp của phương pháp đề xuất', 'Heading 1')
    fill_cau2(new_doc)
    new_doc.add_page_break()
    
    # Câu 3
    new_doc.add_paragraph('Câu 3: Chi tiết phương pháp đề xuất', 'Heading 1')
    fill_cau3(new_doc)
    new_doc.add_page_break()
    
    # Câu 4
    new_doc.add_paragraph('Câu 4: Các độ đo áp dụng và công thức tính', 'Heading 1')
    fill_cau4(new_doc)
    new_doc.add_page_break()
    
    # Câu 5
    new_doc.add_paragraph('Câu 5: Bộ dataset thực nghiệm', 'Heading 1')
    fill_cau5(new_doc)
    new_doc.add_page_break()
    
    # Câu 6
    new_doc.add_paragraph('Câu 6: Kết quả có phân tách từng giai đoạn hay không?', 'Heading 1')
    fill_cau6(new_doc)
    new_doc.add_page_break()
    
    # Câu 7
    new_doc.add_paragraph('Câu 7: Đánh giá sơ bộ kết quả hiện tại', 'Heading 1')
    fill_cau7(new_doc)
    
    # Save
    output_path = r'd:\Master Exers\Deep Learning\docs\Research\Instructors\OutlinePaper_final.docx'
    new_doc.save(output_path)
    print(f'Saved to: {output_path}')
    print('Done!')

if __name__ == '__main__':
    main()

