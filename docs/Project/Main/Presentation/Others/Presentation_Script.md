
# Script thuyết trình — Đề tài 6: Cải tiến ConvNeXt-Tiny bằng hợp nhất đặc trưng đa tỉ lệ cho phân loại ảnh nội soi tai

# Dựa theo bộ slide: slides_thuyet_trinh_de_tai6_self-adjustion.pptx (42 slide).

# Quy ước: đọc theo từng slide; đoạn trong ngoặc vuông là gợi ý thao tác/trọng âm, không đọc thành tiếng.

## Slide 1 — Trang bìa

Thưa thầy/cô và các bạn, em xin trình bày đề tài 6: “Cải tiến ConvNeXt-Tiny bằng hợp nhất đặc trưng đa tỉ lệ cho phân loại ảnh nội soi tai”. Em là Trần Khôi Nguyên - MIT26004, giảng viên hướng dẫn là PGS.TS Nguyễn Thanh Bình. Học phần là IT252DLNA – Học sâu và ứng dụng.

## Slide 2 — Cấu trúc bài thuyết trình

Bài trình bày gồm 5 phần. Thứ nhất là giới thiệu động cơ, mục tiêu và giới hạn. Thứ hai là cơ sở lý thuyết về ConvNeXt và các phép tích chập. Thứ ba là phương pháp với pipeline 5 bước và các mô hình A đến E. Thứ tư là hiện thực kết quả trên dữ liệu nội bộ và bộ ảnh khác nguồn. Cuối cùng là kết luận, tài liệu tham khảo và thảo luận.

## Slide 3 — Chương 1: Giới thiệu đề tài

Em xin bắt đầu vào chương 1, phần giới thiệu đề tài.

## Slide 4 — 1.1 Động cơ và bối cảnh nghiên cứu

Về bối cảnh lâm sàng, chẩn đoán bệnh tai hiện nay gặp khó khăn vì thiếu chuyên khoa ở tuyến vùng sâu, dễ chẩn đoán muộn hoặc sai lệch. Các bệnh phổ biến gồm viêm tai giữa cấp tính, viêm tai giữa mạn tính, nút ráy tai và xơ màng nhĩ. Hướng tiếp cận của em là dùng học sâu để phân tích ảnh nội soi tai tự động. Tuy nhiên, hệ thống này chỉ nên là công cụ sàng lọc, không thay thế bác sĩ. Hai khó khăn lớn là dữ liệu nhỏ, mất cân bằng dễ gây overfitting, và rò rỉ dữ liệu do ảnh trùng giữa train/test làm sai lệch kết quả.

## Slide 5 — 1.2 Mục tiêu và nội dung đề tài

Nội dung nghiên cứu gồm tiền xử lý dữ liệu, thiết kế và cải tiến mô hình, huấn luyện và đánh giá kết quả. Mục tiêu là đạt độ chính xác cao, cân bằng chỉ số giữa các lớp, chống rò rỉ dữ liệu giữa train/test, đồng thời kiểm chứng khả năng tổng quát hoá trên một dataset khác.

## Slide 6 — 1.3 Giới hạn đề tài

Đề tài dùng một dataset nội bộ Kaggle Otoscopic với 3000 ảnh, 5 lớp, và một dataset mở rộng Chile với 880 ảnh, 4 lớp. Phạm vi kỹ thuật là so sánh 5 mô hình nội bộ A, B, C, D, E. Đề tài chỉ làm phân loại ảnh, không làm phát hiện hay phân vùng. Ngoài phạm vi là phân tích yếu tố lâm sàng, di truyền, phác đồ điều trị và chẩn đoán thời gian thực trên thiết bị y tế.

## Slide 7 — Chương 2: Cơ sở lý thuyết

Tiếp theo là chương 2, cơ sở lý thuyết.

## Slide 8 — 2.1 ConvNeXt — vì sao vẫn dùng mạng tích chập

CNN cũ như ResNet nhìn tốt chi tiết nhưng chỉ thấy vùng nhỏ quanh mỗi điểm. ViT nhìn được cả ảnh nhưng chia ảnh thành ô cố định, dễ mất chi tiết nhỏ và tốn tài nguyên. ConvNeXt năm 2022 lấy ý tưởng hay của ViT để cải tiến CNN. Cấu trúc tổng quan là ảnh được chia ô 4×4, đi qua 4 stage, gom lại bằng GAP rồi đưa vào lớp phân loại. Đề tài dùng ConvNeXt-Tiny làm xương sống vì đây là bản gọn nhất.

## Slide 9 — 2.2 Bên trong một khối ConvNeXt

Trong một khối ConvNeXt, depthwise convolution dùng kernel 7×7 giúp mỗi kênh nhìn vùng rộng hơn. Pointwise convolution 1×1 trộn thông tin giữa các kênh, mở rộng rồi nén lại. LayerNorm và GELU giúp huấn luyện ổn định. Layer Scale nhân đầu ra với hệ số nhỏ tự học để khối mới không làm xáo trộn mạng lúc đầu. Drop Path thỉnh thoảng bỏ qua cả một khối trong lúc huấn luyện.

## Slide 10 — 2.3 Depthwise và Pointwise Convolution

Conv thường vừa nhìn vùng, vừa trộn kênh nên chi phí lớn. Depthwise chỉ lấy đặc trưng không gian riêng cho từng kênh, rẻ hơn nhiều. Pointwise dùng 1×1 để trộn các kênh. Cộng lại vẫn cho kết quả như conv thường nhưng chi phí thấp hơn. Nhờ đó ConvNeXt dùng kernel 7×7, nhìn 49 điểm thay vì 9 điểm của kernel 3×3.

## Slide 11 — Chương 3: Phương pháp thực hiện

Chương 3 trình bày phương pháp thực hiện.

## Slide 12 — 3.1 Yêu cầu bài toán

Đầu vào là ảnh nội soi tai thuộc một trong 5 lớp bệnh lý. Đầu ra là nhãn lớp và độ chính xác. Các ràng buộc gồm train từ đầu, không dùng trọng số có sẵn để so sánh công bằng; khoảng 28 triệu tham số; seed cố định để chạy lại ra cùng kết quả.

## Slide 13 — 3.2 Pipeline tổng thể

Pipeline gồm 5 bước: dữ liệu thô, tiền xử lý, chia tập train/validation/test, tăng dữ liệu, rồi train và đánh giá.

## Slide 14 — 3.2.1 Dữ liệu thô

Bộ dữ liệu Kaggle có 3000 file ảnh, chia thành 5 lớp, mỗi lớp 600 ảnh. Các lớp gồm AOM, Cerumen, COM, Myringosclerosis và Normal. Ảnh khác nhau về ánh sáng, góc chụp, có sợi bông hoặc mủ, nên mô hình dễ nhầm. Đặc biệt, các bản cùng nguồn là ảnh sinh đôi; nếu chia ngẫu nhiên theo file, bản này có thể ở train và bản kia ở test, gây rò rỉ.

## Slide 15 — 3.2.2 Tiền xử lý dữ liệu

Em kiểm tra ảnh hư bằng PIL; cả 3 tập đều có 0 ảnh hư. Nhãn được đọc trực tiếp từ tên thư mục, không gán tay. Ảnh được chuyển xám và thu nhỏ 64×64 chỉ để so sánh độ giống nhau, không đưa vào mô hình. MD5 tìm ảnh giống hệt nhau. MAD là khoảng cách nhỏ nhất giữa một ảnh và các bản xoay/lật của ảnh khác. Union-Find gộp ảnh cùng nhóm thành cụm. Với MAD bằng 1, ta có 486 cụm. Chọn ngưỡng nhỏ giúp tránh gộp nhầm ảnh của bệnh nhân khác; đổi lại vẫn sót vài cặp biến thể.

## Slide 16 — 3.2.3 Chia tập Train/Validation/Test

Các cụm ảnh từ bước tiền xử lý được dùng để chia tập. Chia theo cụm, không theo từng file, nên các bản xoay/lật của cùng ảnh luôn nằm chung một tập. Tỉ lệ là 70/15/15 với seed 42. Kết quả có 486 cụm Kaggle, cụm lớn nhất 12 ảnh, 0 cụm trộn 2 lớp, và số ảnh train/val/test là 2100/450/450.

## Slide 17 — 3.2.4 Data Augmentation

Tập train tăng lên 10000 ảnh, tương đương 2000 ảnh mỗi lớp. Các phép tăng gồm cắt ngẫu nhiên, xoay nhỏ ±12 độ, lật ngang, đổi độ sáng, tương phản và bão hoà. Mục đích là giúp mô hình không nhớ đúng khung cố định, nhận ra bệnh dù góc chụp hoặc ánh sáng thay đổi. Val và test giữ nguyên 450 ảnh mỗi tập.

## Slide 18 — 3.2.5 Huấn luyện

Tất cả mô hình train từ đầu, pretrained bằng false. Ảnh được resize từ 256 xuống 224. Batch size 8, seed 42, tối đa 30 epoch. Tối ưu dùng AdamW với learning rate 0,0001. Lịch học gồm warmup 5 epoch rồi cosine. Dừng sớm patience 10. Mô hình tốt nhất được chọn theo macro-F1 cao nhất trên validation, không theo accuracy. Cả 5 mô hình dùng cùng seed và cùng cách chia tập.

## Slide 19 — 3.2.6 Đánh giá

Đánh giá gồm test nội bộ Kaggle 450 ảnh, 5 lớp, và test mở rộng Chile 160 ảnh, 4 lớp. Thang đo chính là macro-F1, tức trung bình F1 của từng lớp. F1 từng lớp giúp thấy lớp nào còn yếu, ví dụ Myringosclerosis. Ma trận nhầm cho biết mô hình nhầm lớp nào sang lớp nào. Accuracy chỉ là tham khảo vì các lớp không đều.

## Slide 20 — 3.3 Mô hình A — Baseline ConvNeXt-Tiny

Mô hình A chỉ lấy tầng cuối stage 4, rồi GAP gộp toàn bản đồ thành vector 768 chiều và đưa vào bộ phân lớp. Nhược điểm là thông tin vị trí bị mất ở bước gộp. A đóng vai trò mốc so sánh; mọi cải tiến được đối chiếu lại với A.

## Slide 21 — 3.3 Mô hình B — Concat-Fusion

Mô hình B lấy đặc trưng ở stage 2, 3, 4, GAP từng tầng rồi nối các vector lại. Cách này giữ được chi tiết nông lẫn ngữ cảnh sâu, nhưng vẫn làm mất bản đồ vị trí riêng của từng tầng. Kết quả thực nghiệm cho thấy B thua A, nên B được xem là ablation kiểm soát, không phải cải tiến chính.

## Slide 22 — 3.3 Mô hình C — Weighted-Fusion

Mô hình C thay phép nối bằng tổ hợp có trọng số. Mô hình tự học tầng nào quan trọng hơn. Tuy nhiên trọng số là 3 scalar cố định toàn cục, không phụ thuộc từng mẫu. Trọng số gần đều cho thấy 3 tầng đóng góp tương đương, chưa khai thác được khác biệt. Vì vậy C cũng là ablation kiểm soát.

## Slide 23 — 3.3 Mô hình D — SGA-Fusion

Mô hình D là cải tiến chính. D dùng cross-attention để stage 4, mang ngữ nghĩa sâu, truy vấn thông tin không gian từ stage 3, mang đặc trưng chi tiết. Sau đó kết hợp bằng residual gate. Nhờ vậy, đặc trưng sâu được bổ sung chi tiết không gian thay vì chỉ dùng GAP. D dùng một backbone ConvNeXt-Tiny, một chiều stage 4 sang stage 3, query lấy từ GAP, key/value là 196 token 14×14, 4 head, gate khởi tạo bằng 0 và có attention map 14×14 để trực quan hoá.

## Slide 24 — 3.3 Mô hình E — Uncertainty Fusion

Mô hình E dùng hai backbone từ đầu: ConvNeXt-Tiny lấy đặc trưng semantic và ResNet-18 lấy đặc trưng texture. Mỗi nhánh tự dựng head, temperature và uncertainty gồm entropy, max probability và top-2 margin. JS disagreement đo mức bất đồng giữa hai phân bố. Gate dùng các thông tin này để quyết định mức đóng góp của từng nhánh. Mục đích là kiểm tra fusion theo độ bất định có tăng độ tin cậy hay không. E được trình bày là thích nghi có trích dẫn, không phải phát minh gate.

## Slide 25 — Chương 4: Hiện thực và kết quả

Tiếp theo là chương 4, hiện thực và kết quả.

## Slide 26 — 4.1 Yêu cầu hệ thống và tập dữ liệu thực nghiệm

Hệ thống dùng 32GB RAM, 16 CPU, PyTorch cu128, timm 1.0.30 và Python 3.11. Dữ liệu nội bộ là Kaggle Otoscopic, 5 lớp, 3000 ảnh. Bộ ảnh khác nguồn là Chile, 4 lớp, gồm 160 ảnh test và 720 ảnh train-validation. Split nội bộ dùng MAD bằng 1, seed 42, train 2100, val 450, test 450. Tập train sau tăng cường có 10000 ảnh.

## Slide 27 — 4.2 Kết quả (1a) — So sánh A–E trên test nội bộ

Trên test nội bộ, E có accuracy cao nhất là 96,67%; D có macro-F1 cao nhất trong 4 mô hình ban đầu là 0,943; E có val F1 tốt nhất là 0,9845. Các mô hình dùng cùng seed, cùng split theo cụm và cùng cách đo nên so sánh công bằng. Myringo F1 là F1 riêng của lớp Myringosclerosis, lớp khó nhất và dễ nhầm với Normal. Bảng số liệu cho thấy A đạt macro-F1 0,906, B 0,869, C 0,868, D 0,943 và E 0,967.

## Slide 28 — 4.2 Kết quả (1b) — Ma trận nhầm của A–E

Bảng này dùng cùng test nội bộ 450 ảnh, MAD bằng 1. Hàng là lớp thật, cột là lớp dự đoán; mỗi hàng có 90 ảnh, số trên đường chéo là dự đoán đúng. A nhầm 21 ảnh COM sang Normal, 10 ảnh Myringo sang Normal. B và C nhầm nhiều hơn ở Myringo và Normal. D cải thiện rõ rệt, nhưng vẫn nhầm 12 ảnh Myringo sang Normal. E có ma trận tốt nhất, chỉ nhầm 3 ảnh COM sang Normal và 6 ảnh Myringo sang Normal.

## Slide 29 — 4.2 Kết quả (1c) — Chú ý theo lớp: Acute Otitis Media

Với lớp viêm tai giữa cấp tính, A tập trung cục bộ ở góc trên bên trái thuộc thành ống tai sung huyết nhưng bỏ sót trung tâm màng nhĩ. B trải dài theo dải cong phía trên và rìa dưới, bắt được vùng viêm nhưng còn lệch ra thành ống tai. C tạo vòng cung bám sát niêm mạc đỏ ở nửa trên, vẫn chưa nổi bật tâm màng nhĩ. D phủ mảng lớn ở góc trên và nửa trái nhưng lan ra rìa, thiếu sắc nét tại tâm. E suy giảm và phân tán về bên trái, chưa khoanh vùng tổn thương đặc trưng.

## Slide 30 — 4.2 Kết quả (1d) — Chú ý theo lớp: Cerumen Impaction

Với nút ráy tai, A trượt xuống rìa dưới ống tai và viền ảnh, bỏ sót khối ráy tai trung tâm. B tập trung thành dải chéo ngay trên bề mặt khối ráy tai nhưng còn lem sang góc tối. C định vị sắc nét và gọn nhất trên thân khối ráy tai, dù vẫn nhiễu nhẹ ở góc trên bên trái. D bám tốt vào ráy tai trung tâm nhưng dàn xuống rìa dưới và bên phải. E mất tập trung vào khối ráy tai, kích hoạt mạnh ở góc rìa tối ngoài ống tai.

## Slide 31 — 4.2 Kết quả (1e) — Chú ý theo lớp: Chronic Otitis Media

Với viêm tai giữa mạn tính, A phân tán thành nhiều cụm nhỏ và lệch xuống góc dưới bên trái. B tập trung thành dải dọc ở nửa phải, thuộc thành ống tai, thay vì tổn thương màng nhĩ bên trái. C chỉ chú ý rìa phải và rìa dưới, bỏ qua mảng tổn thương nửa trên bên trái. D dàn rộng sang nửa phải với hai dải dọc song song, chỉ chạm nhẹ rìa tổn thương. E khoanh vùng chính xác và gọn nhất vào tổn thương màu trắng nửa trên bên trái, dù vẫn có phần rìa mờ lan ra.

## Slide 32 — 4.2 Kết quả (1f) — Chú ý theo lớp: Myringosclerosis

Với xơ màng nhĩ, A trượt ra góc rìa tối và bỏ sót mảng xơ hoá trắng đục. B tập trung mạnh ở rìa dưới màng nhĩ và rải rác hai bên, chưa bao phủ trọng tâm nửa trên bên phải. C định vị gọn vào phần trên của mảng xơ hoá bên phải nhưng bỏ sót phần lan tỏa nửa dưới. D phân mảnh thành các đốm nhỏ, chạm nhẹ vùng xơ hoá nhưng thiếu bao quát liền mạch. E mất tập trung vào trung tâm màng nhĩ và kích hoạt mạnh ở rìa tối góc trên trái cùng mép phải.

## Slide 33 — 4.2 Kết quả (1g) — Chú ý theo lớp: Normal

Với ảnh bình thường, A trượt xuống rìa dưới và vùng tối ngoài, bỏ sót màng nhĩ sáng và cán xương búa trung tâm. B phân tán ra góc rìa tối bên trái và viền ngoài, thay vì tập trung vào mốc giải phẫu. C chỉ chạy dọc vòng nhĩ, bỏ trống trung tâm và nón sáng. D bám một phần vào cán xương búa nửa trái nhưng vẫn tràn ra rìa tối. E phân mảnh thành đốm nhỏ dọc rìa dưới và viền ngoài, thiếu bao quát đồng đều bề mặt màng nhĩ.

## Slide 34 — 4.2 Kết quả (2) — Kiểm chứng trên bộ ảnh khác (Chile)

Trên bộ ảnh Chile, em so sánh cùng 4 lớp, bỏ AOM ở test nội bộ để đảm bảo cùng điều kiện. D đạt 0,929 nội bộ và 0,907 trên Chile, giảm 2,17 điểm; E giảm nhiều hơn, từ 0,959 xuống 0,887, tức 7,13 điểm. Phần giảm còn lại do khác máy chụp và nguồn bệnh viện. D vẫn là mô hình có macro-F1 cao nhất trên bộ ảnh khác ở MAD bằng 1.

## Slide 35 — 4.2 Kết quả (3a) — Test nội bộ theo ngưỡng MAD

Bảng này cho thấy kết quả nội bộ thay đổi khi đổi ngưỡng MAD. Ở MAD bằng 1, A 0,906, B 0,869, C 0,868, D 0,943 và E 0,967. Ở MAD bằng 4, D đạt 1,000 nhưng có dấu hiệu overfitting do gom quá nhiều ảnh cùng nhóm. Không có ngưỡng nào thắng ở mọi mô hình, nên em giữ MAD bằng 1 vì ưu tiên audit rò rỉ dữ liệu.

## Slide 36 — 4.2 Kết quả (3b) — Test mở rộng theo ngưỡng MAD

Trên bộ mở rộng, D ở MAD bằng 1 đạt 90,63% accuracy và 0,907 macro-F1, cao nhất bảng. Ở MAD bằng 6, A tụt còn 63,13%, cho thấy ngưỡng lớn có thể gộp nhầm ảnh khác lớp. Đây là lý do tiếp tục chọn MAD bằng 1 làm ngưỡng chốt.

## Slide 37 — Chương 5: Kết luận

Cuối cùng là chương 5, kết luận.

## Slide 38 — 5.1 Kết quả đạt được

Kết quả đạt được gồm ba ý. Một là sửa dữ liệu: 99,1% ảnh test trước đây có biến thể, sau khi gộp theo nhóm còn 486 cụm và hạn chế rò rỉ. Hai là thử 5 mô hình: A baseline, B và C thử fusion, D là SGA-Fusion, E là uncertainty fusion. Ba là kiểm chứng trên cả test nội bộ Kaggle và bộ ảnh mở rộng Chile.

## Slide 39 — 5.2 Điểm mạnh và điểm yếu

Điểm mạnh là dữ liệu sạch hơn, ảnh cùng nguồn nằm chung tập, có thêm bộ ảnh khác nguồn, và D tốt nhưng vẫn gọn, hơn A chưa tới 1% trọng số. Điểm cần cải thiện là ảnh gốc còn ít nên đổi tập làm kết quả đổi khá nhiều; dataset Chile thiếu AOM nên chỉ so được 4 trên 5 lớp; và hiện có heatmap nhưng chưa có mask chuẩn y khoa để đo IoU hay Dice.

## Slide 40 — Tài liệu tham khảo (1) — Ma trận tổng hợp B/C

Slide này đối chiếu B và C với các bài có prior art. AMFF-Net dùng ConvNeXtV2-B, trọng số phụ thuộc input và ECA, trong khi B/C chỉ concat tĩnh hoặc 3 scalar toàn cục. Electronics 2021 có adaptive weighting theo feature block, còn C chỉ có softmax 3 chiều cố định. ConvNeXt-SAMC sửa bên trong backbone và mạnh hơn về calibration, trong khi B/C không đổi backbone. Vì vậy B/C được giữ làm ablation control, không được gọi là adaptive fusion hay đóng góp mới.

## Slide 41 — Tài liệu tham khảo (2) — Ma trận tổng hợp D/E

Slide này đối chiếu D và E. Với D, CTRL-F đã có deep query hỏi shallow K/V nhưng dùng 2 transformer encoder; H-ConvNeXt–Swin dùng 2 backbone pretrained trên MRI; FPT biến đổi toàn bộ pyramid cho detection. D khác ở chỗ dùng một ConvNeXt-Tiny từ đầu, một chiều stage 4 sang stage 3, gate scalar và protocol otoscopy có group split cùng Chile MAD. Với E, Panicker có dual backbone và autoencoder, UAGF có uncertainty gate với 3 backbone và XGBoost, DBCANet có hai nhánh cross-attention trên màng nhĩ. E khác ở chỗ dùng ConvNeXt-Tiny cộng ResNet-18 từ đầu, bỏ autoencoder và meta-classifier, thêm JS disagreement, group split và external test. Cách nói an toàn là D là rút gọn có kiểm soát, E là thích nghi có trích dẫn, không dùng từ first hay kiến trúc mới.

## Slide 42 — Cảm ơn và Q&A

Em xin cảm ơn thầy/cô và các bạn đã lắng nghe. Em sẵn sàng nhận câu hỏi và phản hồi.
