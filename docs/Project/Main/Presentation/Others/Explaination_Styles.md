
Trong project Deep Learning của bạn, cả 4 mô hình A, B, C, D đều sử dụng **ConvNeXt-Tiny làm Backbone** để trích xuất đặc trưng từ ảnh nội soi tai.

Điểm khác biệt quan trọng nhất không nằm ở Backbone, mà nằm ở **cách các mô hình sử dụng đặc trưng (Feature Maps) được trích xuất từ các Stage của ConvNeXt để đưa ra dự đoán**.

- **Model A:** Chỉ sử dụng đặc trưng ở Stage 4.
- **Model B:** Kết hợp đặc trưng Stage 2, 3, 4 bằng cách nối (Concatenation).
- **Model C:** Kết hợp Stage 2, 3, 4 bằng trọng số có thể học (Learnable Weighted Fusion).
- **Model D:** Sử dụng Cross-Attention để Stage 4 truy vấn thông tin không gian từ Stage 3, sau đó kết hợp bằng Residual Gate.

Hãy hình dung: cả 4 mô hình đều nhìn cùng một bức ảnh, nhưng cách chúng tổng hợp thông tin để chẩn đoán khác nhau.

# 1. Nhìn tổng thể sự khác biệt

| Mô hình     | Đặc trưng sử dụng | Phương pháp kết hợp | Ý tưởng                                                   |
| ------------- | ---------------------- | ------------------------ | ------------------------------------------------------------ |
| A – Baseline | Stage 4                | Không fusion            | Chỉ dùng đặc trưng sâu                                 |
| B – Concat   | Stage 2, 3, 4          | Concatenation            | Ghép tất cả thông tin                                    |
| C – Weighted | Stage 2, 3, 4          | Weighted Sum             | Học mức độ quan trọng                                   |
| D – SGA      | Stage 3, 4             | Cross-Attention + Gate   | Dùng ngữ nghĩa sâu để truy vấn thông tin không gian |

Lưu ý: Theo file kiến trúc bạn cung cấp, Model D hiện sử dụng Stage 3 làm Key/Value và Stage 4 làm Query. Không nên nhầm với phiên bản SGA trước đó có thể sử dụng cả Stage 2 và Stage 3.

---

# 2. Model A – ConvNeXt Baseline

(Mô hình đối chứng)

Model A là mô hình cơ sở, chưa sử dụng Multi-Scale Feature Fusion.

Luồng xử lý:

**Ảnh nội soi tai**

224 × 224 × 3

**ConvNeXt-Tiny Backbone**

Stem → Stage 1 → Stage 2 → Stage 3 → Stage 4

**Stage 4: 7 × 7 × 768**

**Global Average Pooling (GAP)**

7 × 7 × 768 → 768

**Dropout (0.2)**

**Classifier: 768 → 4**

(Dự đoán 4 lớp)

**Ý tưởng của A:**

ConvNeXt đi qua 4 Stage. Càng về Stage sâu, đặc trưng càng có tính ngữ nghĩa cao.

Ví dụ:

- Stage 1: Các đặc trưng cơ bản như cạnh, màu sắc, đường viền.
- Stage 2: Các cấu trúc và chi tiết phức tạp hơn.
- Stage 3: Các mẫu đặc trưng có tính trừu tượng cao hơn.
- Stage 4: Đặc trưng ngữ nghĩa sâu, hỗ trợ nhận biết loại tổn thương.

A chỉ lấy Stage 4 để phân loại.

**Hạn chế:** Khi chỉ sử dụng Stage 4, mô hình có thể bỏ lỡ một số thông tin chi tiết nhỏ đã bị giảm độ phân giải trong quá trình trích xuất đặc trưng.

Ví dụ: Một tổn thương nhỏ trên màng nhĩ có thể chứa những dấu hiệu quan trọng nhưng khó giữ lại đầy đủ ở Stage 4.

---

# 3. Model B – Multi-Scale Concat Fusion

(Kết hợp nhiều tầng đặc trưng)

Model B khắc phục hạn chế của A bằng cách lấy đặc trưng từ 3 Stage:

- Stage 2: Thông tin chi tiết.
- Stage 3: Thông tin trung gian.
- Stage 4: Thông tin ngữ nghĩa sâu.

**Điểm quan trọng:** Trước khi ghép, các đặc trưng phải được đưa về cùng kích thước vector.

Trong kiến trúc của bạn:

| Stage   | Đầu vào      | Sau GAP + LayerNorm + Projection |
| ------- | --------------- | -------------------------------- |
| Stage 2 | 28 × 28 × 192 | 128                              |
| Stage 3 | 14 × 14 × 384 | 128                              |
| Stage 4 | 7 × 7 × 768   | 128                              |

Sau đó thực hiện Concatenation:

\\[ F\_{concat}=[F_2;F_3;F_4] \\]\\[ F\_{concat}\in \mathbb{R}^{384} \\]

Luồng xử lý:

ConvNeXt-Tiny Backbone

**Stage 2**

192 → 128

**Stage 3**

384 → 128

**Stage 4**

768 → 128

**Concatenation**

# 128 + 128 + 128 = 384

Dropout (0.2)

Classifier: 384 → 4

**Concatenation là gì?**

Hãy tưởng tượng có 3 chuyên gia:

- Chuyên gia 1 cung cấp 128 thông tin về chi tiết.
- Chuyên gia 2 cung cấp 128 thông tin về cấu trúc.
- Chuyên gia 3 cung cấp 128 thông tin về ngữ nghĩa.

Model B ghép toàn bộ 384 thông tin lại và đưa cho bộ phân loại quyết định.

**Ưu điểm:**

- Không bỏ qua các Stage được chọn.
- Giữ lại thông tin từ nhiều cấp độ đặc trưng.
- Cách kết hợp đơn giản, dễ triển khai.

**Hạn chế:**

- Các Stage được ghép với vai trò ngang nhau về mặt cấu trúc.
- Không tự học một cơ chế trọng số rõ ràng để quyết định Stage nào quan trọng hơn.
- Vector đầu ra có 384 chiều, lớn hơn Model C.

Lưu ý: Điều này không có nghĩa Classifier không thể tự học cách tận dụng thông tin từ từng Stage. Nó vẫn có thể học điều đó thông qua các trọng số của lớp Linear.

---

# 4. Model C – Multi-Scale Weighted Fusion

(Fusion có trọng số học được)

Model C có cùng mục tiêu với B: kết hợp Stage 2, 3 và 4.

Tuy nhiên, thay vì nối 3 vector lại, C sử dụng **trọng số có thể học được (Learnable Weights)** để quyết định mức độ đóng góp của mỗi Stage.

Giả sử:

\\[ F_2,F_3,F_4\in\mathbb{R}^{128} \\]

Mô hình có 3 tham số trọng số:

\\[ w_2,w_3,w_4 \\]

Đưa qua Softmax để đảm bảo tổng trọng số bằng 1:

\\[ \alpha_i=\frac{e^{w_i}}{\sum_j e^{w_j}} \\]

Sau đó tính tổng có trọng số:

\\[ F\_{fused}=\alpha_2F_2+\alpha_3F_3+\alpha_4F_4 \\]

**Ví dụ minh họa trọng số (không phải kết quả huấn luyện thực tế)**

Stage 2 – Chi tiết

## 20%

Stage 3 – Trung gian

## 30%

Stage 4 – Ngữ nghĩa sâu

## 50%

Tổng trọng số = 100%. Các giá trị trên chỉ nhằm minh họa cơ chế.

Trong ví dụ trên, mô hình học được rằng Stage 4 đóng góp nhiều nhất, Stage 3 đóng góp ít hơn và Stage 2 đóng góp ít nhất.

Điểm khác biệt:

- B: Ghép cả 3 vector thành vector 384 chiều.
- C: Trộn 3 vector thành một vector 128 chiều theo trọng số.

**Ưu điểm:**

- Có khả năng học mức độ đóng góp của từng Stage.
- Kích thước vector sau Fusion nhỏ hơn B.
- Có thể phân tích trọng số để hiểu mô hình ưu tiên cấp độ đặc trưng nào.

**Hạn chế:**

- Trọng số của mỗi Stage là trọng số chung, không nhất thiết thay đổi theo từng ảnh.
- Không trực tiếp tìm kiếm vị trí không gian cụ thể của tổn thương.
- Khi GAP được áp dụng, thông tin vị trí trong feature map đã bị nén.

Đây là điểm quan trọng để hiểu tại sao bạn tiếp tục thử nghiệm Model D.

---

# 5. Model D – Spatial-Guided Cross-Attention Fusion (SGA)

(Fusion bằng Attention)

Model D khác biệt đáng kể so với A, B và C.

Thay vì chỉ kết hợp vector đặc trưng, D sử dụng cơ chế **Cross-Attention** để Stage 4 truy vấn thông tin không gian từ Stage 3.

Ý tưởng:

- Stage 4 đóng vai trò Query (Q).
- Stage 3 đóng vai trò Key (K) và Value (V).
- Cross-Attention xác định những vị trí thông tin ở Stage 3 phù hợp với ngữ nghĩa mà Stage 4 đang tìm kiếm.

### Bước 1: Tạo Query từ Stage 4

Stage 4 có kích thước:

\\[ 7\times7\times768 \\]

Áp dụng GAP và Projection:

\\[ Q\in\mathbb{R}^{128} \\]

Có thể hiểu Stage 4 như một chuyên gia đã có nhận định tổng quan về loại tổn thương cần tìm.

### Bước 2: Tạo Key và Value từ Stage 3

Stage 3 có kích thước:

\\[ 14\times14\times384 \\]

Trong kiến trúc được mô tả trong file, Stage 3 được chuyển thành 196 token, mỗi token có 128 chiều:

\\[ K,V\in\mathbb{R}^{196\times128} \\]

Điều này có nghĩa mô hình vẫn giữ được thông tin tại từng vị trí trong bản đồ đặc trưng 14 × 14, thay vì GAP toàn bộ Stage 3 thành một vector duy nhất.

### Bước 3: Cross-Attention

Công thức tổng quát:

\\[ Attention(Q,K,V)= Softmax\left(\frac{QK^T}{\sqrt{d_k}}\right)V \\]

Giải thích đơn giản:

1. Query: Mô hình đang tìm kiếm thông tin gì?
2. Key: Mỗi vị trí ở Stage 3 có đặc điểm gì?
3. Tính độ tương đồng giữa Query và từng Key.
4. Softmax chuyển các điểm tương đồng thành trọng số Attention.
5. Dùng các trọng số đó tổng hợp Value.

Vì Query có 1 token và Stage 3 có 196 token, attention có thể đánh giá mức độ liên quan của 196 vị trí đối với Query.

### Bước 4: Residual Gate

Sau Attention, Model D sử dụng Residual Gate:

\\[ \alpha=\sigma(a) \\]

Trong đó \\(\sigma\\) là hàm Sigmoid.

\\[ F\_{fused}=Q+\alpha M \\]

- \\(Q\\): Đặc trưng ngữ nghĩa gốc từ Stage 4.
- \\(M\\): Thông tin được tổng hợp qua Cross-Attention.
- \\(\alpha\\): Hệ số điều chỉnh lượng thông tin Attention được bổ sung.

Ví dụ:

- Nếu \\(\alpha=0.1\\): chỉ bổ sung một lượng nhỏ thông tin Attention.
- Nếu \\(\alpha=0.8\\): bổ sung nhiều thông tin Attention hơn.

Nhờ vậy, mô hình có thể điều chỉnh mức độ sử dụng thông tin bổ sung thay vì bắt buộc sử dụng toàn bộ.

Lưu ý: Theo code, đây là một scalar gate được học, không phải attention map theo từng vị trí.

**Ưu điểm:**

- Có thể khai thác thông tin không gian ở Stage 3.
- Cho phép Stage 4 truy vấn thông tin liên quan từ Stage 3.
- Residual Gate giúp điều chỉnh mức độ bổ sung thông tin.
- Có tiềm năng hỗ trợ nhận diện các tổn thương nhỏ cần thông tin vị trí.

**Hạn chế:**

- Kiến trúc phức tạp hơn B và C.
- Tốn thêm phép tính Attention.
- Query chỉ có một token sau GAP nên không thể hiện nhiều truy vấn không gian độc lập.
- Attention không đồng nghĩa với việc mô hình chắc chắn xác định đúng vùng tổn thương.

---

# 6. So sánh trực tiếp B, C và D

Đây là phần quan trọng nhất nếu bạn cần trình bày lý do thiết kế các mô hình trong báo cáo nghiên cứu.

| Tiêu chí               | A – Baseline | B – Concat        | C – Weighted | D – SGA         |
| ------------------------ | ------------- | ------------------ | ------------- | ---------------- |
| Stage sử dụng          | 4             | 2, 3, 4            | 2, 3, 4       | 3, 4             |
| GAP                      | Có           | Có                | Có           | Có với Stage 4 |
| Giữ không gian Stage 3 | Không        | Không             | Không        | Có              |
| Fusion                   | Không        | Concatenate        | Weighted Sum  | Cross-Attention  |
| Learnable Fusion         | Không        | Không trực tiếp | Có           | Có              |
| Residual Gate            | Không        | Không             | Không        | Có              |
| Độ phức tạp          | Thấp         | Trung bình        | Trung bình   | Cao              |

## 7. Ví dụ thực tế: Nhận diện tổn thương nhỏ trên màng nhĩ

Giả sử có một bức ảnh nội soi tai chứa một tổn thương nhỏ.

Hãy xem cách 4 mô hình xử lý:

- **A:** Chỉ sử dụng đặc trưng sâu ở Stage 4 để đưa ra dự đoán. Các chi tiết nhỏ có thể không còn được biểu diễn đầy đủ.
- **B:** Lấy thông tin từ Stage 2, 3, 4 rồi ghép lại. Bộ phân loại tự học cách sử dụng các thông tin này.
- **C:** Cũng lấy thông tin từ 3 Stage nhưng học trọng số để điều chỉnh mức đóng góp của từng Stage.
- **D:** Dùng thông tin ngữ nghĩa ở Stage 4 làm Query để tìm kiếm thông tin liên quan trong 196 vị trí của Stage 3, sau đó bổ sung thông tin qua Residual Gate.

Điều cần nhớ là D không trực tiếp khoanh vùng tổn thương. Nó chỉ có cơ chế khai thác thông tin không gian tốt hơn so với việc GAP toàn bộ Stage 3.

## 8. Tại sao cần thử nghiệm cả B, C, D?

Bạn đang thực hiện một nghiên cứu về Multi-Scale Feature Fusion. Vì vậy, việc xây dựng các mô hình này giúp trả lời những câu hỏi nghiên cứu khác nhau:

| So sánh | Câu hỏi nghiên cứu                                                                                |
| -------- | ----------------------------------------------------------------------------------------------------- |
| A vs B   | Kết hợp đặc trưng nhiều Stage có tốt hơn chỉ sử dụng Stage 4 không?                      |
| B vs C   | Weighted Fusion có hiệu quả hơn Concatenation không?                                             |
| C vs D   | Khai thác thông tin không gian bằng Attention có tốt hơn kết hợp vector đặc trưng không? |
| A vs D   | Kiến trúc SGA có cải thiện khả năng phân loại so với Baseline không?                       |

**Một lưu ý quan trọng về tính công bằng của thí nghiệm:** Bạn cần giữ nguyên cách chia dữ liệu, preprocessing, seed, số epoch và các điều kiện huấn luyện giữa các mô hình. Đồng thời, nên ghi nhận số tham số và chi phí tính toán để đánh giá cả hiệu quả lẫn độ phức tạp.

---

## 9. Kết luận dễ nhớ để bảo vệ trước giảng viên

Bạn có thể trình bày như sau:

- **Model A – Baseline:** Sử dụng đặc trưng sâu nhất của ConvNeXt-Tiny để phân loại ảnh. Đây là mô hình đối chứng.
- **Model B – Concat Fusion:** Mở rộng từ Baseline bằng cách kết hợp đặc trưng ở nhiều cấp độ thông qua Concatenation.
- **Model C – Weighted Fusion:** Cải tiến cách kết hợp của B bằng cơ chế học trọng số, giúp mô hình tự điều chỉnh mức đóng góp của từng Stage.
- **Model D – SGA Fusion:** Tiếp tục khai thác thông tin không gian bằng Cross-Attention, cho phép đặc trưng ngữ nghĩa sâu truy vấn những vị trí liên quan ở đặc trưng trung gian.

**Quan điểm nghiên cứu:** B, C, D không đơn thuần là ba phiên bản phức tạp hơn của A. Chúng đại diện cho ba chiến lược kết hợp đặc trưng khác nhau: ghép đặc trưng, kết hợp có trọng số và kết hợp có Attention.

Đó chính là cơ sở để bạn đánh giá liệu việc kết hợp đa tỷ lệ có thực sự cải thiện khả năng nhận diện tổn thương trên ảnh nội soi tai hay không.
