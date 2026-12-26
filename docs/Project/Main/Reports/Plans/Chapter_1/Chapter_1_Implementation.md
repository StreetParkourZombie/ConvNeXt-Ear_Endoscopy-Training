# Kế hoạch biên tập Chương 1 — Giới thiệu đề tài

## 1. Mục tiêu

Viết Chương 1 theo đúng cấu trúc `Report_Structure.md`, đồng thời bám sát nội dung và cách đặt vấn đề trong slide thuyết trình của đề tài. Mạch trình bày: bối cảnh và động cơ → mục tiêu/nội dung → phạm vi dữ liệu, kỹ thuật và giới hạn → cấu trúc báo cáo. Không đưa nhật ký audit, chi tiết huấn luyện hay kết quả dài vào chương mở đầu.

## 2. Nguồn và nguyên tắc đối chiếu

- `docs/Project/About/Report_Structure.md`: tên và thứ tự bốn mục Chương 1.
- Slide 4–6: nội dung cốt lõi cho 1.1–1.3; slide là căn cứ ý tưởng, nhưng số liệu/tên bộ dữ liệu phải kiểm tra với tài liệu project hiện hành trước khi đưa vào báo cáo.
- Tài liệu `docs/Project/Main/`: nguồn xác minh hiện trạng, nhất là `Dataset_Selection.md`, `System_Context.md`, `Planning.md`, `Drawbacks.md` và các artifact đánh giá.
- Tài liệu Big Data người dùng đã cung cấp: tham khảo kỷ luật trình bày claim, evidence, limitation; không lấy sự kiện hoặc số liệu của project Big Data làm nội dung Deep Learning.

Nếu slide và tài liệu hiện hành khác nhau, giữ ý định trình bày của slide nhưng cập nhật sự kiện theo nguồn project mới hơn, đồng thời không âm thầm giữ con số cũ.

## 3. Outline nội dung

### 1.1 Giới thiệu đề tài

Bám slide 4, triển khai theo ba nhịp:
1. Bối cảnh: ảnh nội soi tai hỗ trợ quan sát màng nhĩ/ống tai; nhu cầu phân loại nhất quán và vai trò hỗ trợ sàng lọc.
2. Khó khăn: hình ảnh thay đổi theo ánh sáng, góc chụp, che khuất; dữ liệu có thể hạn chế/mất cân bằng; ảnh trùng hoặc ảnh biến thể cùng nguồn có thể làm đánh giá sai nếu chia tập không phù hợp.
3. Hướng tiếp cận: dùng học sâu để phân loại ảnh, khảo sát ConvNeXt-Tiny và hợp nhất đặc trưng đa tỉ lệ. Nêu đây là hướng nghiên cứu cần kiểm chứng; không kết luận trước là chính xác hơn.

Không viết khẳng định thiếu bác sĩ/chẩn đoán muộn như dữ kiện phổ quát nếu không có nguồn y tế được dẫn. Có thể trình bày như động cơ được nêu trong slide, với ngôn ngữ thận trọng. Nêu hệ thống là công cụ nghiên cứu/hỗ trợ, không thay bác sĩ.

### 1.2 Mục tiêu và nội dung đề tài

Bám slide 5, tách rõ mục tiêu khỏi hoạt động:
- Mục tiêu tổng quát: xây dựng và đánh giá cách tiếp cận phân loại ảnh nội soi tai dựa trên ConvNeXt-Tiny, khảo sát hợp nhất đặc trưng đa tỉ lệ.
- Mục tiêu cụ thể: chuẩn bị dữ liệu; thiết kế/đối chiếu mô hình; huấn luyện và đánh giá; giảm nguy cơ rò rỉ giữa train/test; khảo sát khả năng tổng quát hóa trên dữ liệu khác.
- Nội dung thực hiện: tiền xử lý và chia tập; xây dựng/cải tiến mô hình; huấn luyện; đánh giá và phân tích.

Thay lời hứa “độ chính xác cao”, “cân bằng chỉ số” bằng mục tiêu đánh giá/khảo sát; không viết như kết quả đã đạt. “Chống rò rỉ” diễn đạt thành “hạn chế nguy cơ rò rỉ” trừ khi có bằng chứng đảm bảo tuyệt đối.

### 1.3 Giới hạn đề tài

Bám slide 6, trình bày thành ba nhóm rõ ràng:

- **Phạm vi dữ liệu:** Kaggle Otoscopic là bộ dữ liệu chính; Figshare Ear Imagery là bộ dữ liệu mở rộng dùng để khảo sát trên nguồn ảnh khác. Để giữ Chương 1 khái quát, không nêu số lượng ảnh/lớp hoặc chi tiết lọc tại đây; chuyển sang chương phương pháp.
- **Phạm vi kỹ thuật:** phân loại ảnh; khảo sát/so sánh các cấu hình mô hình đã thực hiện. Slide ghi “A/B/C/D/E”; cần cập nhật theo phạm vi báo cáo thực tế (các model có artifact đủ và được chọn đưa vào báo cáo), không tự động đưa Model G hoặc nói đã so sánh đủ nếu chưa chốt.
- **Ngoài phạm vi:** phát hiện (detection), phân vùng (segmentation), phân tích yếu tố lâm sàng/di truyền/phác đồ điều trị, chẩn đoán thời gian thực trên thiết bị y tế. Attention map không được diễn giải thành định vị tổn thương nếu không có ground truth vị trí.

Nêu rõ bộ mở rộng khác nguồn chỉ hỗ trợ khảo sát khả năng khái quát hóa trong protocol hiện có; khác biệt số lớp/ánh xạ nhãn phải được mô tả ở chương phương pháp/kết quả. Không dùng “external clinical validation” hoặc “prospective validation” nếu không có thiết kế tương ứng.

### 1.4 Cấu trúc báo cáo

Giữ nguyên outline chính thức năm chương: Giới thiệu; Cơ sở lý thuyết; Phương pháp; Hiện thực kết quả; Kết luận. Mô tả ngắn nội dung từng chương. Ghi mismatch giữa outline năm chương và các file LaTeX Test hiện tại trong plan/kết quả kiểm tra, không biến thành đoạn cảnh báo dài trong nội dung chính.

## 4. Quy tắc biên tập

- Mỗi luận điểm có một vị trí chính; tránh lặp caveat.
- Ưu tiên đoạn ngắn, câu có chủ thể rõ; thuật ngữ tiếng Anh chỉ giữ khi cần và có giải nghĩa.
- Không trình bày số liệu kết quả, chi tiết MAD/checkpoint, kết luận ưu thế mô hình, claim novelty hoặc khẳng định sẵn sàng lâm sàng.
- Số lượng ảnh thô, ảnh sau lọc, cụm ảnh và ảnh test là các đơn vị khác nhau; gọi đúng tên và không gộp.
- Chỉ sửa plan và `MauBaoCao_Latex_Test/chuong1.tex`; giữ nguyên `main.tex`, chương khác, bibliography, Main/Base.

## 5. Quy trình và tiêu chí nghiệm thu

1. Đối chiếu slide 4–6 với nguồn hiện hành; ghi rõ thay đổi cần thiết, nhất là Kaggle/Figshare/Chile và số lớp/số ảnh.
2. Sửa plan và viết lại 1.1–1.3 theo dàn ý trên; giữ 1.4 khớp `Report_Structure.md`.
3. Rà tính nhất quán, độ gọn, tuyên bố vượt bằng chứng và thuật ngữ dữ liệu.
4. Compile Test bằng XeLaTeX; kiểm tra log và nội dung PDF.
5. Hoàn tất khi bốn mục có vai trò rõ, phần giới hạn phản ánh slide nhưng dùng dữ kiện hiện hành, không có số liệu mâu thuẫn, build thành công. Báo riêng warning template/chương khác; không sửa ngoài phạm vi.

