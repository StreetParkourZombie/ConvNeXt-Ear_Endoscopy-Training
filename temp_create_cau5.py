# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt

doc = Document()

# Heading
doc.add_heading('CÂU 5: BỘ DATASET THỰC NGHIỆM', 0)

# 5.1
doc.add_heading('5.1. Dataset gốc và xử lý trùng lặp', 1)
p = doc.add_paragraph()
p.add_run('Em sử dụng bộ Kaggle Otoscopic Image Dataset làm nguồn dữ liệu chính cho thực nghiệm. Bộ dataset này gồm 5 lớp bệnh lý tai giữa (Acute Otitis Media, Cerumen Impaction, Chronic Otitis Media, Myringosclerosis, Normal), mỗi lớp có 600 ảnh nội soi, tổng cộng 3,000 ảnh ban đầu.')

p = doc.add_paragraph()
p.add_run('Trước tiên, em kiểm tra trùng lặp hoàn toàn bằng mã băm MD5. Lý do em dùng MD5 là vì nó phát hiện chính xác 100% các file giống hệt nhau từng byte. Kết quả phát hiện 78 ảnh trùng tuyệt đối, sau khi loại bỏ còn lại 2,922 ảnh duy nhất.')

# 5.2
doc.add_heading('5.2. Phát hiện gần trùng và gom cụm', 1)
p = doc.add_paragraph()
p.add_run('Vấn đề lớn nhất trong dataset nội soi tai là cùng một bệnh nhân thường được quay nhiều frame liên tiếp. Nếu chia ngẫu nhiên theo từng ảnh, các frame của cùng bệnh nhân sẽ rơi vào cả train và test, mô hình sẽ "học thuộc" bệnh nhân đó và điểm test bị thổi phồng. Đây là lỗi data leakage nghiêm trọng trong đồ án y khoa.')

p = doc.add_paragraph()
p.add_run('Để giải quyết, em áp dụng phương pháp phát hiện ảnh gần trùng bằng Mean Absolute Difference (MAD). Điểm mấu chốt của MAD là so sánh độ tương đồng thị giác giữa hai ảnh sau khi chuyển về thumbnail 64×64 grayscale. Công thức MAD là trung bình giá trị tuyệt đối hiệu hai thumbnail:')

p = doc.add_paragraph('MAD(I₁, I₂) = (1/N) Σ|I₁(x,y) - I₂(x,y)|', style='Normal')

p = doc.add_paragraph()
p.add_run('trong đó N = 64×64 = 4,096 pixel, giá trị MAD nằm trong khoảng [0, 255].')

p = doc.add_paragraph()
p.add_run('Em chọn ngưỡng MAD < 1.0 (rất nghiêm ngặt) để gom cụm. Lý do chọn ngưỡng này là:')
doc.add_paragraph('Ngưỡng 1.0 đảm bảo chỉ gom các ảnh thực sự gần giống nhau (cùng cảnh, lệch nhẹ góc chụp)', style='List Bullet')
doc.add_paragraph('Tránh gom nhầm các ảnh khác cảnh vào cùng cụm', style='List Bullet')
doc.add_paragraph('Phù hợp với slide em đã trình bày với thầy trước đó', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Thêm vào đó, em xét luôn các biến thể dihedral (xoay 90°/180°/270° và lật ngang) của mỗi ảnh, vì cùng bệnh nhân có thể được chụp ở nhiều góc độ khác nhau. Hai ảnh được coi là gần trùng nếu MAD giữa bất kỳ cặp biến thể nào < 1.0.')

p = doc.add_paragraph()
run = p.add_run('Sau đó em dùng thuật toán Union-Find để gom các ảnh gần trùng về cùng cụm. Kết quả cuối cùng: ')
run2 = p.add_run('486 cụm độc lập')
run2.bold = True
p.add_run(' từ 2,922 ảnh unique.')

# 5.3
doc.add_heading('5.3. Phân chia dữ liệu theo nhóm (Group-Aware Split)', 1)
p = doc.add_paragraph()
p.add_run('Nguyên tắc quan trọng nhất khi chia split là: toàn bộ ảnh trong cùng một cụm phải thuộc cùng một split (train, val, hoặc test). Lý do là nếu tách ảnh cùng cụm ra nhiều split, mô hình vẫn bị data leakage qua các biến thể dihedral.')

p = doc.add_paragraph()
p.add_run('Em áp dụng stratified group split với tỷ lệ 70% train / 15% val / 15% test, đảm bảo cân bằng 5 lớp bệnh trong mỗi split. Quy trình cụ thể:')

doc.add_paragraph('Gom các cụm theo từng lớp bệnh', style='List Number')
doc.add_paragraph('Shuffle ngẫu nhiên các cụm (seed = 42 cho tái tạo)', style='List Number')
doc.add_paragraph('Phân phối cụm vào train/val/test sao cho tỷ lệ số ảnh xấp xỉ 70/15/15', style='List Number')

p = doc.add_paragraph()
p.add_run('Kết quả phân chia:')
doc.add_paragraph('Tập Train: 2,100 ảnh (trước khi cân bằng)', style='List Bullet')
doc.add_paragraph('Tập Val: 450 ảnh (90 ảnh/lớp)', style='List Bullet')
doc.add_paragraph('Tập Test: 450 ảnh (90 ảnh/lớp)', style='List Bullet')

p = doc.add_paragraph()
p.add_run('Sau khi chia split, em kiểm tra lại anti-leakage audit: quét toàn bộ 5,892 cặp ảnh gần trùng và xác nhận không có cặp nào bị lọt xuyên giữa các split. Điều này đảm bảo tính hợp lệ của kết quả test.')

# 5.4
doc.add_heading('5.4. Cân bằng dữ liệu huấn luyện', 1)
p = doc.add_paragraph()
p.add_run('Sau split, số ảnh mỗi lớp trong tập train không cân bằng hoàn toàn. Vấn đề này làm mô hình thiên lệch về lớp đa số. Em áp dụng oversampling (lấy mẫu lặp lại) cho các lớp thiểu số để đạt 420 ảnh/lớp, tổng 2,100 ảnh trong training set cuối cùng.')

p = doc.add_paragraph()
p.add_run('Lý do em chọn oversampling thay vì undersampling hoặc class weight:')
doc.add_paragraph('Oversampling giữ nguyên toàn bộ dữ liệu, không mất thông tin', style='List Bullet')
doc.add_paragraph('Class weight có thể gây bất ổn trong quá trình train với dataset nhỏ', style='List Bullet')
doc.add_paragraph('420 ảnh/lớp vừa đủ lớn để mô hình học tốt mà không quá nhiều lặp lại', style='List Bullet')

# 5.5
doc.add_heading('5.5. Data Augmentation (chỉ áp dụng khi train)', 1)
p = doc.add_paragraph()
p.add_run('Để tăng tính đa dạng và khả năng tổng quát hóa, em áp dụng augmentation ngẫu nhiên trong quá trình huấn luyện:')

p = doc.add_paragraph()
run = p.add_run('Spatial augmentation:')
run.bold = True
doc.add_paragraph('RandomCrop 224×224 (từ ảnh resize 256×256)', style='List Bullet')
doc.add_paragraph('HorizontalFlip với xác suất 0.5', style='List Bullet')
doc.add_paragraph('Rotation ngẫu nhiên trong khoảng ±15°', style='List Bullet')

p = doc.add_paragraph()
run = p.add_run('Color augmentation:')
run.bold = True
doc.add_paragraph('ColorJitter điều chỉnh brightness, contrast, saturation', style='List Bullet')

p = doc.add_paragraph()
run = p.add_run('Regularization:')
run.bold = True
doc.add_paragraph('Label smoothing 0.1', style='List Bullet')

p = doc.add_paragraph()
run = p.add_run('Điểm quan trọng: em KHÔNG dùng VerticalFlip. ')
p.add_run('Lý do là giải phẫu màng nhĩ có hướng trên-dưới rõ ràng (malleus, umbo, light reflex ở vị trí cố định), lật dọc sẽ tạo ra ảnh không hợp lý về mặt y học.')

p = doc.add_paragraph()
p.add_run('Val và test set chỉ dùng preprocessing cơ bản (resize 256×256, center crop 224×224, normalize), không có augmentation.')

# 5.6
doc.add_heading('5.6. External Validation', 1)
p = doc.add_paragraph()
p.add_run('Ngoài Kaggle dataset, em sử dụng bộ Figshare Chile Otoscopic Images (160 ảnh, 4 lớp) làm external validation set để kiểm tra khả năng tổng quát hóa của mô hình. External validation rất quan trọng trong y tế vì đảm bảo mô hình hoạt động tốt trên dữ liệu từ nguồn khác (thiết bị khác, điều kiện chụp khác, dân số khác).')

p = doc.add_paragraph()
p.add_run('Bộ Chile dataset được xử lý qua cùng pipeline MAD clustering với các ngưỡng từ 1 đến 6 để so sánh hiệu năng mô hình qua các mức độ strict khác nhau.')

# Summary
doc.add_paragraph('─' * 60)
p = doc.add_paragraph()
p.add_run('Tóm lại, quy trình xử lý dataset của em đảm bảo:')
doc.add_paragraph('✓ Không có data leakage (zero-leakage audit passed)', style='List Bullet')
doc.add_paragraph('✓ Cân bằng lớp bệnh trong train set (420/class)', style='List Bullet')
doc.add_paragraph('✓ Augmentation phù hợp với đặc thù giải phẫu tai', style='List Bullet')
doc.add_paragraph('✓ External validation đánh giá khả năng tổng quát hóa', style='List Bullet')

doc.save(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau5_draft.docx')
print('Đã tạo xong Cau5_draft.docx')

