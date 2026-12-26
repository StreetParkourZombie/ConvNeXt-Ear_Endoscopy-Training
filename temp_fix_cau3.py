from docx import Document

doc = Document(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau3_draft.docx')

# Fix paragraph 14 - Luồng xử lý bước 2
para14 = doc.paragraphs[14]
print("OLD para 14:", para14.text[:100])
para14.text = '2. Backbone chạy tuần tự Stage 2→3→4: Ảnh tiếp tục đi qua Stage 2 (28×28×192 kênh), rồi Stage 3 (14×14×384 kênh), rồi Stage 4 (7×7×768 kênh) - tất cả chạy tuần tự trong backbone ConvNeXt như bình thường. Sau khi các stage này chạy xong, em lấy kết quả từ Stage 3 và Stage 4 ra để xử lý riêng: Stage 3 vẫn còn 14×14 nên em dùng làm "bản đồ vị trí", còn Stage 4 đã nhỏ 7×7 nên em nén thành "ngữ cảnh toàn cục".'

# Find and fix comparison paragraph (around 114-120)
for i, p in enumerate(doc.paragraphs):
    if 'Phương pháp D: Giai đoạn 3 →' in p.text:
        print(f"\nOLD para {i}:", p.text[:150])
        p.text = '• Phương pháp D: Sau khi đi qua các khối ConvNeXt của Stage 3, đặc trưng vẫn giữ nguyên kích thước 14×14 (196 vị trí) thay vì GAP ngay. Em chỉ giảm số kênh từ 384→128 để có 196 tokens. Stage 4 thì vẫn GAP như bình thường thành vector toàn cục, dùng làm Query. Query này "hỏi" 196 tokens: "Vùng nào có bất thường?" Cơ chế hỏi-đáp tìm chính xác vùng 1-2 ô có tổn thương nhỏ.'
        print(f"NEW para {i}:", p.text[:150])
        break

doc.save(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau3_draft.docx')
print("\n✓ Saved Cau3_draft.docx")

