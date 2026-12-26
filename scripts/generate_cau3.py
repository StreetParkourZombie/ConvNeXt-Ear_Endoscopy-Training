"""
Generate Câu 3 với style tự nhiên theo plan
"""

from docx import Document
from docx.shared import Pt, Inches

def add_paragraph(doc, text, style='Normal', bold=False, indent_left=0):
    p = doc.add_paragraph(text, style=style)
    if bold and p.runs:
        p.runs[0].bold = True
    if indent_left > 0:
        p.paragraph_format.left_indent = Inches(indent_left)
    return p

def generate_cau3():
    doc = Document()
    
    doc.add_heading('Câu 3: Chi tiết phương pháp đề xuất', 1)
    
    # Tổng quan
    doc.add_heading('Tổng quan kiến trúc Phương pháp D', 2)
    
    add_paragraph(doc,
        'Phương pháp D (Hợp nhất có hướng dẫn không gian - Spatial-Guided Attention Fusion) là phương pháp chính '
        'em đề xuất trong đề tài này. Phương pháp này vẫn sử dụng backbone ConvNeXt-Tiny như đã trình bày ở Câu 1, '
        'nhưng có điểm khác biệt quan trọng: thay vì tính trung bình toàn cục sớm ở tất cả các giai đoạn như baseline, '
        'em giữ nguyên thông tin về vị trí (spatial information) ở giai đoạn 3 với kích thước 14×14, sau đó sử dụng '
        'cơ chế "hỏi-đáp" giữa giai đoạn 4 (hiểu ngữ cảnh toàn bộ ảnh) và giai đoạn 3 (giữ thông tin vị trí chi tiết) '
        'để tìm vùng có tổn thương.')
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Ý tưởng chính: Giai đoạn 4 đại diện cho "kiến thức toàn cục" về ảnh (ví dụ: màng nhĩ có màu đỏ, có dịch, '
        'có vôi hóa...), trong khi giai đoạn 3 vẫn giữ được "bản đồ vị trí" 14×14. Thông qua cơ chế hỏi-đáp '
        '(cross-attention), kiến thức toàn cục sẽ "hỏi" bản đồ vị trí: "Vùng nào trên màng nhĩ có dấu hiệu bất thường?" '
        'Cách làm này giúp mô hình nhận diện tốt hơn các tổn thương nhỏ như Myringosclerosis (vôi hóa màng nhĩ) '
        'chỉ có kích thước 1-2mm.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Hình 1: Kiến trúc tổng quan Phương pháp D (các module cải tiến được đánh dấu màu khác)', style='Caption')
    add_paragraph(doc, '[Placeholder: Diagram tổng quan với màu phân biệt baseline vs cải tiến]')
    
    doc.add_paragraph()
    
    # Luồng xử lý
    doc.add_heading('Luồng xử lý từ đầu đến cuối', 2)
    
    add_paragraph(doc,
        'Khi một ảnh nội soi tai 224×224 được đưa vào mô hình, nó sẽ đi qua các bước sau:')
    
    doc.add_paragraph()
    add_paragraph(doc,
        '1. Khối đầu vào và Giai đoạn 1-2: Giống hệt baseline A đã trình bày ở Câu 1. Ảnh 224×224 được chia thành '
        'các vùng 4×4, qua Stem Block xuống 56×56 với 96 kênh, sau đó qua Stage 1 (3 khối ConvNeXt) và Stage 2 '
        '(3 khối ConvNeXt với downsampling) xuống 28×28 với 192 kênh.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '2. Tách nhánh tại Stage 2: Từ đây, em tách thành hai nhánh xử lý song song - một nhánh giữ thông tin vị trí '
        '(nhánh không gian), một nhánh nén thành ngữ cảnh toàn cục (nhánh ngữ cảnh).',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '3. Cơ chế hỏi-đáp: Nhánh ngữ cảnh sẽ "hỏi" nhánh không gian thông qua module cross-attention.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '4. Gộp có cổng: Kết quả từ cơ chế hỏi-đáp được gộp với ngữ cảnh toàn cục thông qua một "cổng" tự động điều chỉnh.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '5. Phân loại: Vector cuối cùng được đưa vào lớp phân loại để dự đoán 1 trong 5 lớp bệnh.',
        indent_left=0.3)
    
    doc.add_paragraph()
    doc.add_page_break()
    
    # Chi tiết từng thành phần
    doc.add_heading('Chi tiết từng thành phần', 2)
    
    # A. Nhánh không gian
    doc.add_heading('A. Nhánh không gian - Stage 3 (Spatial Branch)', 3)
    
    add_paragraph(doc,
        'Nhánh này chịu trách nhiệm giữ nguyên thông tin về vị trí trên màng nhĩ.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Đầu vào:')
    add_paragraph(doc,
        'Đặc trưng từ 3 khối ConvNeXt ở giai đoạn 3, có kích thước 14×14 với 384 kênh. Kích thước này đủ nhỏ để '
        'xử lý nhanh (chỉ còn 196 vị trí), nhưng đủ lớn để có thể định vị được các tổn thương nhỏ 1-2mm.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Xử lý - Chiếu về không gian chung:')
    add_paragraph(doc,
        'Em sử dụng tích chập 1×1 (Pointwise Convolution như đã giải thích ở Câu 1) để giảm số kênh từ 384 xuống 128. '
        'Lý do dùng 1×1: kernel này chỉ trộn thông tin giữa các kênh (channel mixing) mà không làm thay đổi kích thước '
        'không gian 14×14. Sau tích chập có thêm BatchNorm để chuẩn hóa.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Lý do chiếu về 128 chiều: Để cùng chiều với nhánh ngữ cảnh (cũng 128 chiều), như vậy cơ chế hỏi-đáp mới '
        'hoạt động được. Nếu hai nhánh khác chiều thì không so sánh được.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Đầu ra:')
    add_paragraph(doc,
        'Đặc trưng 14×14×128 được "làm phẳng" (flatten) thành 196 token (mỗi token 128 chiều). Mỗi token đại diện '
        'cho một vùng nhỏ trên ảnh gốc (khoảng 16×16 pixel). 196 token này đóng vai trò là Keys và Values trong cơ chế '
        'hỏi-đáp - chúng là "kho câu trả lời" mà nhánh ngữ cảnh sẽ đến "hỏi".',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Hình 2: Nhánh không gian - Chiếu 1×1 giữ nguyên spatial 14×14', style='Caption')
    add_paragraph(doc, '[Placeholder: Diagram Stage 3: 14×14×384 → Conv1×1 → 14×14×128 → flatten → 196 tokens]')
    
    doc.add_paragraph()
    
    # B. Nhánh ngữ cảnh
    doc.add_heading('B. Nhánh ngữ cảnh - Stage 4 (Context Branch)', 3)
    
    add_paragraph(doc,
        'Nhánh này chịu trách nhiệm hiểu ngữ cảnh toàn cục của ảnh.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Đầu vào:')
    add_paragraph(doc,
        'Đặc trưng từ 3 khối ConvNeXt ở giai đoạn 4, có kích thước 7×7 với 768 kênh. Đây là giai đoạn cuối của backbone, '
        'chứa các đặc trưng ngữ nghĩa cấp cao (semantic features) - mô hình đã hiểu được "ảnh này là màng nhĩ có dấu hiệu gì".',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Xử lý - Nén thành vector toàn cục:')
    
    add_paragraph(doc,
        '• Bước 1 - Global Average Pooling (GAP): Tính trung bình toàn cục theo không gian, giống như Hình 3 đã trình bày '
        'ở Câu 1. Từ 7×7×768 (49 vị trí × 768 kênh) nén thành 1×1×768 (1 vector 768 chiều).',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Lý do dùng GAP: Em muốn nén toàn bộ thông tin không gian thành một vector đại diện cho ngữ cảnh toàn bộ ảnh. '
        'Vector này sẽ chứa các thông tin bệnh học tổng quát như "màng nhĩ có màu đỏ", "có dịch phía sau", '
        '"có vùng đục trắng" - nhưng không còn biết các dấu hiệu này nằm ở đâu.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Bước 2 - LayerNorm: Chuẩn hóa vector 768 chiều để ổn định.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Bước 3 - Linear projection: Chiếu từ 768 chiều xuống 128 chiều.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Lý do chiếu về 128: Giống như nhánh không gian, để hai nhánh cùng chiều thì mới so sánh được trong cơ chế hỏi-đáp.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Đầu ra:')
    add_paragraph(doc,
        '1 vector 128 chiều đóng vai trò là Query trong cơ chế hỏi-đáp. Query này đại diện cho "câu hỏi từ ngữ cảnh toàn cục": '
        '"Dựa vào kiến thức tổng quan về ảnh này, em cần tìm vùng nào trên 196 vị trí có dấu hiệu bất thường?"',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Hình 3: Nhánh ngữ cảnh - GAP nén spatial thành vector toàn cục', style='Caption')
    add_paragraph(doc, '[Placeholder: Diagram Stage 4: 7×7×768 → GAP → 1×768 → LN → Linear → 1×128 Query]')
    
    doc.add_paragraph()
    doc.add_page_break()
    
    # C. Cross-Attention
    doc.add_heading('C. Module hỏi-đáp (Cross-Attention)', 3)
    
    add_paragraph(doc,
        'Đây là thành phần cốt lõi của Phương pháp D. Module này cho phép Query (câu hỏi từ ngữ cảnh) đi "hỏi" '
        '196 token không gian để tìm vùng quan trọng.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Kiến trúc - Multi-Head Attention với 4 đầu:')
    
    add_paragraph(doc,
        '• Query (Q): 1 vector 128 chiều từ nhánh ngữ cảnh',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Keys (K): 196 vectors, mỗi vector 128 chiều, từ nhánh không gian',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Values (V): 196 vectors, mỗi vector 128 chiều, từ nhánh không gian (giống Keys)',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Số đầu (heads): 4 đầu, mỗi đầu xử lý 32 chiều (128 chia 4 = 32)',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Cách hoạt động:')
    
    add_paragraph(doc,
        'Bước 1: Chia Q, K, V thành 4 đầu. Mỗi đầu sẽ xử lý 32 chiều của 128 chiều ban đầu. Lý do chia đầu: Mỗi đầu '
        'có thể học một "cách nhìn" khác nhau. Ví dụ đầu 1 chú ý vào màu sắc, đầu 2 chú ý vào kết cấu, đầu 3 chú ý '
        'vào hình dạng, đầu 4 chú ý vào vị trí.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Bước 2: Với mỗi đầu, tính điểm tương đồng (attention scores) giữa Query và 196 Keys bằng công thức: '
        'scores = Q × K^T / sqrt(32). Phép nhân Q×K^T cho biết Query "hợp" với Key nào nhất (giá trị càng lớn càng hợp). '
        'Chia cho sqrt(32) là kỹ thuật scaling để gradient ổn định khi training (kỹ thuật chuẩn trong Transformer).',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Bước 3: Đưa scores qua hàm softmax để có được trọng số attention từ 0 đến 1, tổng của 196 trọng số bằng 1. '
        'Trọng số này cho biết Query "quan tâm" đến từng vị trí bao nhiêu phần trăm.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Bước 4: Tính tổng có trọng số: attended = Σ(trọng số × Values). Kết quả là 1 vector 32 chiều tổng hợp thông tin '
        'từ 196 vị trí, trong đó các vị trí quan trọng được "nhấn mạnh" nhiều hơn.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Bước 5: Ghép nối (concat) kết quả từ 4 đầu: 4 vectors 32 chiều → 1 vector 128 chiều.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Bước 6: Đưa qua lớp Linear cuối (output projection) để xử lý thêm: 128→128.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Tại sao dùng 4 đầu?')
    add_paragraph(doc,
        'Đây là sự cân bằng giữa khả năng học nhiều pattern khác nhau (capacity) và hiệu quả tính toán (efficiency). '
        'Nếu dùng 1 đầu thì mô hình chỉ học một cách nhìn. Nếu dùng quá nhiều đầu (ví dụ 16) thì mỗi đầu chỉ có '
        '8 chiều, quá nhỏ để học pattern phức tạp. 4 đầu × 32 chiều/đầu là phù hợp.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Tại sao gọi là cross-attention chứ không phải self-attention?')
    add_paragraph(doc,
        'Cross-attention có nghĩa là Query đến từ một nơi (stage 4) còn Keys/Values đến từ nơi khác (stage 3). '
        'Đây là cơ chế "hỏi chéo" giữa hai nguồn khác nhau. Ngược lại, self-attention là cơ chế "tự hỏi" - '
        'Query, Keys, Values đều từ cùng một nguồn (ví dụ 196 vị trí tự hỏi nhau).',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Hình 4: Cơ chế hỏi-đáp Cross-Attention với 4 đầu', style='Caption')
    add_paragraph(doc, '[Placeholder: Diagram Q(1×128) × K(196×128) → scores → softmax → × V → attended]')
    
    doc.add_paragraph()
    
    # Attention Map
    doc.add_heading('D. Trực quan hóa bản đồ chú ý (Attention Map)', 3)
    
    add_paragraph(doc,
        'Để hiểu mô hình đang "nhìn" vào đâu, em trích xuất trọng số attention và trực quan hóa thành bản đồ nhiệt (heatmap).')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Cách tạo bản đồ:')
    
    add_paragraph(doc,
        '• Lấy trọng số attention [1, 196] từ bước softmax (trung bình của 4 đầu)',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Reshape lại thành [1, 14, 14] - trở về kích thước không gian ban đầu',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Phóng to lên kích thước ảnh gốc 224×224',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Overlay lên ảnh tai dưới dạng heatmap: vùng màu đỏ là mô hình chú ý nhiều, vùng xanh là chú ý ít',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Ví dụ: Với ảnh Myringosclerosis (vôi hóa màng nhĩ), bản đồ chú ý thường có màu đỏ tập trung ở 1-2 ô '
        'tại vùng có vôi hóa, chứng tỏ mô hình đã "nhìn" đúng chỗ.')
    
    doc.add_paragraph()
    add_paragraph(doc, '⚠️ Lưu ý quan trọng về bản đồ chú ý:')
    
    add_paragraph(doc,
        'Đây CHỈ là công cụ trực quan hóa để xem mô hình đang chú ý vào vùng nào, KHÔNG phải bằng chứng định vị chính xác tổn thương. '
        'Lý do:',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Bộ dữ liệu không có ground truth (vị trí chuẩn) của tổn thương - không có bác sĩ nào vẽ khung (bounding box) '
        'hoặc mask chỉ chính xác vôi hóa nằm ở đâu',
        indent_left=0.5)
    
    add_paragraph(doc,
        '• Bản đồ chú ý chỉ cho biết "mô hình nhìn vào đâu để đưa ra dự đoán", không phải "tổn thương nằm ở đâu"',
        indent_left=0.5)
    
    add_paragraph(doc,
        '• Không được claim "mô hình định vị chính xác tổn thương". Chỉ được nói "mô hình chú ý vào vùng liên quan"',
        indent_left=0.5)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Hình 5: Bản đồ chú ý 14×14 overlay lên ảnh tai (công cụ trực quan hóa)', style='Caption')
    add_paragraph(doc, '[Placeholder: Ảnh tai gốc + heatmap attention đỏ-xanh, có disclaimer]')
    
    doc.add_paragraph()
    doc.add_page_break()
    
    # E. Gated Fusion
    doc.add_heading('E. Gộp có cổng (Gated Residual Fusion)', 3)
    
    add_paragraph(doc,
        'Sau khi có vector từ cơ chế hỏi-đáp (attended), em cần gộp nó với Query ban đầu. Thay vì cộng trực tiếp, '
        'em sử dụng một "cổng" (gate) để mô hình tự học tỷ lệ cân bằng.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Thành phần:')
    
    add_paragraph(doc,
        '• Gate: 1 số thực duy nhất (scalar parameter), ký hiệu là g, khởi tạo bằng 0',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Activation: Đưa g qua hàm sigmoid để có giá trị trong khoảng [0, 1]',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Công thức gộp: fused = Query + sigmoid(g) × Attended',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Giải thích hoạt động:')
    
    add_paragraph(doc,
        '• Query là vector ngữ cảnh toàn cục từ stage 4 (128 chiều)',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Attended là vector sau khi hỏi-đáp từ stage 3 (128 chiều)',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• sigmoid(g) quyết định "tin" Attended bao nhiêu phần trăm. Nếu g = 0 thì sigmoid(0) ≈ 0.5 (cân bằng). '
        'Nếu g < 0 thì sigmoid < 0.5 (ưu tiên Query - ngữ cảnh). Nếu g > 0 thì sigmoid > 0.5 (ưu tiên Attended - không gian)',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Phép cộng Query đảm bảo residual connection - thông tin ngữ cảnh ban đầu luôn được giữ lại',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Tại sao khởi tạo gate bằng 0?')
    add_paragraph(doc,
        'Nếu khởi tạo bằng 0, sigmoid(0) ≈ 0.5, có nghĩa là ban đầu Query và Attended được coi là ngang nhau. '
        'Điều này giúp training ổn định - mô hình bắt đầu từ trạng thái cân bằng, sau đó tự học xem nên tin '
        'ngữ cảnh hay spatial hơn tùy vào dữ liệu.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Tại sao gọi là gated residual?')
    add_paragraph(doc,
        '• "Residual" vì có phép cộng Query (kết nối cộng đầu vào với đầu ra)',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• "Gated" vì có cổng sigmoid(g) điều chỉnh tỷ lệ',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Nếu gate→-∞ thì sigmoid→0, fused ≈ Query (chỉ dùng ngữ cảnh, giống baseline A)',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Nếu gate→+∞ thì sigmoid→1, fused ≈ Query + Attended (kết hợp đầy đủ)',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc, 'Hình 6: Cơ chế gộp có cổng', style='Caption')
    add_paragraph(doc, '[Placeholder: Diagram Query + sigmoid(g)×Attended với arrows và operations]')
    
    doc.add_paragraph()
    
    # F. Classifier
    doc.add_heading('F. Lớp phân loại (Classification Head)', 3)
    
    add_paragraph(doc,
        'Vector cuối cùng sau khi gộp (fused, 128 chiều) được đưa vào lớp phân loại.')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Các bước:')
    
    add_paragraph(doc,
        '• LayerNorm: Chuẩn hóa vector 128 chiều. Lý do: Ổn định distribution của embedding trước khi đưa vào layer cuối',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Dropout(0.2): Randomly tắt 20% giá trị trong training để chống overfitting',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Linear(128→5): Lớp kết nối đầy đủ chiếu về 5 chiều tương ứng 5 lớp bệnh',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Softmax (implicit trong loss function): Chuyển 5 số thực thành 5 xác suất, tổng bằng 1',
        indent_left=0.3)
    
    doc.add_paragraph()
    doc.add_page_break()
    
    # Thông số
    doc.add_heading('Thông số kiến trúc', 2)
    
    add_paragraph(doc,
        'Phương pháp D có tổng cộng 28.035.046 tham số (28,0 triệu tham số). So với baseline A có 27.822.853 tham số '
        '(27,8 triệu), phương pháp D tăng thêm 212.193 tham số (+0,7%). Phần tăng thêm này chủ yếu đến từ:')
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Module cross-attention (projection matrices cho Q, K, V, output)',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Lớp chiếu 1×1 ở stage 3 (384→128)',
        indent_left=0.3)
    
    add_paragraph(doc,
        '• Gate parameter (chỉ 1 số)',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Lưu ý: Em không ghi thời gian xử lý (latency) và hiệu năng (accuracy, F1-score) ở đây vì các số liệu đó '
        'sẽ được trình bày chi tiết ở Câu 6 (Kết quả).')
    
    doc.add_paragraph()
    
    # So sánh
    doc.add_heading('So sánh với baseline và các nghiên cứu liên quan', 2)
    
    doc.add_heading('So sánh với baseline A', 3)
    
    add_paragraph(doc,
        'Điểm khác biệt chính giữa Phương pháp D và baseline A nằm ở cách xử lý giai đoạn 3:')
    
    doc.add_paragraph()
    add_paragraph(doc, 'Hình 7: So sánh pipeline Model A vs Model D', style='Caption')
    add_paragraph(doc, '[Placeholder: Side-by-side comparison highlight GAP sớm vs giữ spatial]')
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Baseline A: Giai đoạn 3 → tính trung bình toàn cục (GAP) → mất hoàn toàn thông tin vị trí → chỉ còn vector 384 chiều. '
        'Tương tự, giai đoạn 4 cũng → GAP → vector 768 chiều. Hai vector này được ghép nối hoặc cộng lại, sau đó đưa vào classifier.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Phương pháp D: Giai đoạn 3 → GIỮ NGUYÊN 14×14 (196 vị trí) → chỉ giảm số kênh 384→128 → 196 tokens. '
        'Giai đoạn 4 → GAP → vector toàn cục → làm Query. Query này "hỏi" 196 tokens: "Vùng nào có bất thường?" '
        'Cơ chế hỏi-đáp tìm chính xác vùng 1-2 ô có tổn thương nhỏ.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Điểm mấu chốt: Giữ spatial 14×14 cho phép mô hình định vị được tổn thương nhỏ. Đây là lý do Phương pháp D '
        'cải thiện đáng kể Recall cho lớp Myringosclerosis (vôi hóa màng nhĩ 1-2mm) - sẽ trình bày chi tiết ở Câu 6.')
    
    doc.add_paragraph()
    
    doc.add_heading('So sánh với các nghiên cứu đã làm trước', 3)
    
    add_paragraph(doc,
        'Như đã trình bày ở Câu 2, cơ chế hỏi-đáp giữa các tỉ lệ đã được nghiên cứu trước đây:')
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• CTRL-F (2024): Sử dụng 2 nhánh transformer phức tạp, CLS token làm query, nhiều lớp attention hai chiều '
        '(query hỏi spatial, spatial cũng hỏi query), có pretrained weights.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• H-ConvNeXt-Swin (2026): Sử dụng 2 mạng riêng biệt (ConvNeXt + Swin Transformer) đã pretrained trên ImageNet, '
        'fusion song song ở nhiều giai đoạn với multi-head cross-attention 4 head tại 14×14.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        '• Phương pháp D của em: Rút gọn có kiểm soát - chỉ dùng 1 mạng ConvNeXt-Tiny train từ đầu, 1 lớp attention '
        'một chiều (chỉ query hỏi spatial, không có chiều ngược lại), không cần pretrained. Query là vector trung bình '
        'toàn cục ảnh-level thay vì CLS token. Đơn giản hơn nhưng vẫn hiệu quả cho bài toán phân loại ảnh tai.',
        indent_left=0.3)
    
    doc.add_paragraph()
    add_paragraph(doc,
        'Lý do em rút gọn: Mục tiêu của em là áp dụng vào lĩnh vực ảnh nội soi tai với bộ dữ liệu nhỏ (chỉ vài trăm ảnh sạch), '
        'nên cần kiến trúc đơn giản, train from scratch, ít tham số nhưng vẫn giữ được ý tưởng cốt lõi của cơ chế hỏi-đáp. '
        'Thực nghiệm cho thấy cấu hình đơn giản này đã đủ hiệu quả (sẽ trình bày ở Câu 6).')
    
    # Save
    output_path = r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau3_draft.docx'
    doc.save(output_path)
    print(f'Đã tạo: {output_path}')
    return output_path

if __name__ == '__main__':
    generate_cau3()

