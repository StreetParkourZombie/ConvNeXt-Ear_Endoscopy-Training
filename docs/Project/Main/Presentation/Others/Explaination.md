# Giải thích D/E theo phong cách Explaination_Styles

Tài liệu này giải thích hai mô hình cải tiến theo đúng code hiện có:

- **Mô hình D trong slide** = SGA-Fusion, code `src/models/attention_fusion.py`.
- **Mô hình E trong slide** = Uncertainty Fusion, code nội bộ `src/models/model_g.py`.

Cách trình bày giữ phong cách của `Explaination_Styles.md`: nêu bối cảnh, luồng xử lý, giải thích trực quan, ưu điểm, hạn chế, ví dụ và kết luận dễ nhớ. Không thêm cơ chế mới, không gọi là phát minh.

---

# 1. Nhìn tổng thể sự khác biệt

Hai mô hình đều giải quyết câu hỏi: **làm thế nào để dùng thông tin tốt hơn là chỉ lấy đặc trưng cuối rồi GAP?**

| Mô hình        | Thông tin dùng                                   | Cách kết hợp                   | Ý tưởng chính                                         |
| ---------------- | -------------------------------------------------- | --------------------------------- | --------------------------------------------------------- |
| D – SGA         | Stage 3 và Stage 4 trong cùng một ConvNeXt-Tiny | Cross-Attention + Residual Gate   | Dùng ngữ nghĩa sâu để hỏi lại bản đồ chi tiết |
| E – Uncertainty | ConvNeXt-Tiny semantic + ResNet-18 texture         | Gate theo entropy/max/margin + JS | Chọn nhánh đáng tin hơn cho từng ảnh               |

Điểm khác biệt lớn nhất:

- **D thiếu thông tin vị trí do GAP sớm** → giữ bản đồ Stage 3 làm Key/Value.
- **E không biết nhánh nào đáng tin** → dùng độ bất định của từng nhánh để tạo trọng số.

---

# 2. Model D – Spatial-Guided Cross-Attention Fusion

(Kết hợp ngữ nghĩa sâu với thông tin không gian)

Model D vẫn dùng **một ConvNeXt-Tiny làm backbone**. Khác với việc chỉ lấy Stage 4 rồi GAP như mô hình A, D dùng thêm Stage 3 để giữ thông tin vị trí.

**Luồng xử lý:**

**Ảnh nội soi tai**

224 × 224 × 3

**ConvNeXt-Tiny Backbone**

Stem → Stage 1 → Stage 2 → Stage 3 → Stage 4

**Stage 4: 7 × 7 × 768**

GAP → LayerNorm → Linear 768 → 128

**Query: 1 × 128**

**Stage 3: 14 × 14 × 384**

Conv1 × 1 → BatchNorm → flatten 196 token

**Key, Value: 196 × 128**

**Cross-Attention: 4 head**

Mỗi head có `head_dim = 32`

**Attended feature: 128 chiều**

**Residual Gate**

`F = Q + sigmoid(gate) × attended`

**Classifier**

LayerNorm → Dropout 0.2 → Linear 128 → 5

(Dự đoán 5 lớp bệnh)

**Ý tưởng của D:**

Hãy hình dung Stage 4 là một bác sĩ nhìn tổng thể: “ảnh này nghi bệnh gì?”. Stage 3 là bản đồ chi tiết gồm 196 ô nhỏ. Cross-Attention cho phép bác sĩ hỏi từng ô: “vùng nào có bằng chứng cho nhận định đó?”

Query không phải token CLS học được, mà là vector GAP của Stage 4. Key và Value là 196 vị trí của Stage 3 sau khi chiếu xuống 128 chiều. Mô hình tính điểm tương đồng giữa Query và từng Key, dùng softmax thành trọng số attention, rồi tổng hợp Value.

**Ví dụ dễ hiểu:**

Nếu tổn thương nhỏ nằm ở một vùng của màng nhĩ, Stage 4 có thể biết “ảnh nghi xơ màng nhĩ” nhưng không giữ rõ vị trí. Stage 3 vẫn có bản đồ 14 × 14. Attention giúp mô hình chọn các vị trí liên quan trên bản đồ đó để bổ sung cho quyết định.

**Residual Gate là gì?**

Gate trong D là **một số học được**, khởi tạo bằng 0. Công thức:

\\[ F\\_{fused}=Q+\\alpha M \\]

Trong đó:

- \\(Q\\): đặc trưng ngữ nghĩa từ Stage 4.
- \\(M\\): thông tin tổng hợp từ Stage 3 qua attention.
- \\(\\alpha=\\sigma(a)\\): hệ số nằm trong [0, 1].

Nếu \\(\\alpha\\) nhỏ, mô hình chỉ bổ sung ít thông tin chi tiết. Nếu \\(\\alpha\\) lớn, mô hình tin nhiều hơn vào vùng được attention chọn.

**Ưu điểm:**

- Vẫn giữ một backbone ConvNeXt-Tiny, không thêm Swin hay backbone thứ hai.
- Không GAP toàn bộ Stage 3, nên giữ được 196 vị trí.
- Có attention map 14 × 14 để quan sát vùng mô hình chú ý.
- Gate cho phép điều chỉnh mức độ dùng thông tin bổ sung.

**Hạn chế:**

- Query chỉ có 1 token sau GAP, nên không có nhiều truy vấn không gian độc lập.
- Chỉ có một lớp attention, một chiều Stage 4 → Stage 3.
- Attention map không phải bằng chứng y khoa; chưa có mask/bbox do bác sĩ khoanh để đánh giá định vị.

**Cách nói an toàn:**

> Model D là rút gọn có kiểm soát của deep-query/shallow-key cross-attention trên một ConvNeXt-Tiny, từ scratch, có scalar gate. Không gọi là phát minh attention và không nói hybrid ConvNeXt+Swin.

---

# 3. Model E – Uncertainty-Aware Fusion

(Kết hợp hai nhánh bằng độ bất định)

Model E không chỉ dùng ConvNeXt. Mô hình có **hai chuyên gia**:

- **ConvNeXt-Tiny** đọc đặc trưng semantic, tức ý nghĩa bệnh tổng quát.
- **ResNet-18** đọc đặc trưng texture, tức kết cấu, màu sắc, vùng tổn thương.

Hai nhánh đều huấn luyện từ đầu, không dùng trọng số pretrained.

**Luồng xử lý:**

**Ảnh nội soi tai**

224 × 224 × 3

**Nhánh semantic**

ConvNeXt-Tiny → feature 7 × 7 × 768

**Nhánh texture**

ResNet-18 → feature 7 × 7 × 512

**BranchProjector của mỗi nhánh**

GAP → LayerNorm → Linear → LayerNorm → Linear

**Vector mỗi nhánh: 256 chiều**

**Head phụ mỗi nhánh**

Linear → logits 5 lớp → xác suất

**Độ bất định mỗi nhánh**

Entropy · Max probability · Top-2 margin

**JS disagreement**

Đo mức khác nhau giữa hai phân bố xác suất

**Gate MLP**

518 → 128 → 2

**Softmax**

`w_sem`, `w_tex`

**Fusion**

`fused = LayerNorm(w_sem·f_sem + w_tex·f_tex)`

**Classifier cuối**

LayerNorm → Dropout 0.2 → Linear 256 → 5

(Dự đoán 5 lớp bệnh)

**Ý tưởng của E:**

Hai nhánh có thể nhìn cùng một ảnh theo hai cách. Có ảnh ConvNeXt-Tiny rõ hơn; có ảnh ResNet-18 chắc hơn. Vì vậy mô hình không nối cố định hay lấy trung bình 50/50, mà học cách gán trọng số cho từng ảnh.

**Ba số đo bất định của mỗi nhánh:**

Mỗi nhánh đưa ra 5 xác suất cho 5 lớp. Ba con số dưới đây tóm tắt mức chắc/chưa chắc của nhánh đó trước khi đưa vào gate.

| Thành phần      | Ý nghĩa dễ hiểu                                                      | Cách nhìn nhanh |
| --------------- | -------------------------------------------------------------------- | --------------- |
| Entropy         | Xác suất dàn đều qua nhiều lớp thì mô hình bối rối hơn               | Các câu trả lời bị xẻo đều |
| Max probability | Xác suất lớp cao nhất càng thấp thì mô hình càng không chắc          | Câu trả lời được chọn yếu hay mạnh |
| Top-2 margin    | Lớp nhất và lớp nhì cách nhau càng gần thì càng dễ nhầm              | Quán quân có bỏ xa á quân không |

**Ví dụ dễ hiểu:**

- Phân bố `[0.70, 0.20, 0.05, 0.03, 0.02]`: max probability cao, top-2 margin lớn, entropy thấp. Mô hình khá chắc lớp đầu.
- Phân bố `[0.28, 0.27, 0.20, 0.15, 0.10]`: max probability thấp hơn, top-2 margin nhỏ, entropy cao hơn. Mô hình phân vân giữa lớp đầu và lớp nhì.

**Lưu ý:** Ba số này là số đo ở mức ảnh. Chúng giúp gate nghiêng về nhánh đáng tin hơn; chúng không phải heatmap và không chứng minh vị trí bệnh.

**JS disagreement là gì?**

JS disagreement đo mức khác nhau giữa phân bố của ConvNeXt và ResNet. Nếu hai nhánh dự đoán rất khác nhau, tín hiệu đó được dùng để điều chỉnh trọng số.

**Cấu hình hiện tại của JS:**

Code dùng mặc định:

```python
js_mode = "js_as_modulator"
lambda_js = 0.25
```

Nghĩa là JS không được nối thẳng vào gate. Gate MLP nhận 518 chiều:

\\[ 256 + 256 + 3 + 3 = 518 \\]

Gồm:

- `f_sem`: 256 chiều.
- `f_tex`: 256 chiều.
- `u_sem`: 3 giá trị bất định.
- `u_tex`: 3 giá trị bất định.

Sau khi gate cho ra trọng số, JS chỉnh lại:

\\[ w = w(1+0.25\\cdot JS) \\]

Rồi chuẩn hoá để tổng trọng số bằng 1.

**Hai chế độ khác:**

| `js_mode`         | Cách dùng JS                                    | Input gate |
| ------------------- | ------------------------------------------------- | ---------: |
| `js_as_modulator` | Nhân trọng số sau gate với `1 + 0.25 × JS` |        518 |
| `js_as_feature`   | Nối JS vào input gate để MLP học trực tiếp |        519 |
| `none`            | Bỏ JS khỏi quyết định trọng số             |        518 |

Ba chế độ này **không tự đổi trong lúc train**. `js_mode` cố định lúc khởi tạo model. Checkpoint hiện tại dùng mặc định `js_as_modulator`. Muốn so sánh ba chế độ thì phải train riêng từng cấu hình.

**Ví dụ dễ hiểu:**

Một ảnh có màng nhĩ sáng, vùng xơ rõ. ConvNeXt cho xác suất lớp Myringosclerosis cao, entropy thấp. ResNet cũng đồng ý. Gate sẽ nghiêng về semantic nếu tín hiệu semantic sạch hơn.

Một ảnh khác bị mờ, hai nhánh dự đoán khác nhau. JS lớn hơn, trọng số bị chỉnh theo hệ số cố định \\(1+0.25JS\\). Điều này không tự động tạo hệ số mới; `lambda_js=0.25` là hệ số cố định.

**Ưu điểm:**

- Không cố định tỷ lệ 50/50 giữa hai nhánh.
- Dùng entropy, max probability, top-2 margin để đánh giá độ chắc chắn.
- Có JS disagreement để phản ánh bất đồng giữa hai nhánh.
- Gate tạo trọng số riêng cho từng ảnh.

**Hạn chế:**

- Không có cross-attention native. Grad-CAM nếu dùng là saliency giải thích sau.
- Gate/uncertainty là thông tin mức ảnh, không phải bản đồ không gian.
- `lambda_js=0.25` không được học; nó là hệ số cố định.
- Chưa có ablation `js_as_feature` / `none` đầy đủ.
- Ý tưởng có prior art từ UAGF, Panicker và DBCANet. Đây là thích nghi có trích dẫn, không phải phát minh gate.

**Cách nói an toàn:**

> Model E là thích nghi có trích dẫn: dùng đúng hai nhánh ConvNeXt-Tiny + ResNet-18 từ scratch, bỏ SE/XGBoost/autoencoder, thêm JS disagreement, group split và external Figshare. Không gọi là kiến trúc mới hay localization y khoa.

---

# 4. So sánh trực tiếp D và E

| Tiêu chí               | D – SGA                                         | E – Uncertainty                            |
| ------------------------ | ------------------------------------------------ | ------------------------------------------- |
| Backbone                 | 1 ConvNeXt-Tiny                                  | ConvNeXt-Tiny + ResNet-18                   |
| Câu hỏi nghiên cứu   | Giữ vị trí để khai thác tổn thương nhỏ | Chọn nhánh đáng tin hơn cho từng ảnh |
| Thông tin dùng         | Query sâu + 196 token Stage 3                   | 2 vector 256D + 6 uncertainty + JS          |
| Cơ chế fusion          | Cross-Attention + Residual Gate                  | Gate MLP + softmax weights                  |
| Giải thích             | Attention map 14 × 14                           | Gate weights, entropy, max, margin, JS      |
| JS                       | Không có                                       | Có, mặc định `js_as_modulator`        |
| Output cuối             | Linear 128 → 5                                  | Linear 256 → 5                             |
| Không được hiểu là | Hybrid ConvNeXt+Swin                             | Phát minh gate hay định vị bệnh        |

---

# 5. Ví dụ thực tế

Giả sử ảnh nội soi có tổn thương nhỏ trên màng nhĩ.

- **D:** Stage 4 biết ảnh nghi bệnh, Stage 3 giữ bản đồ 14 × 14. Attention chọn các vị trí liên quan rồi cộng vào Query theo gate.
- **E:** ConvNeXt đọc ngữ nghĩa, ResNet đọc texture. Nếu ConvNeXt tự tin và JS thấp, trọng số semantic lớn hơn. Nếu hai nhánh bất đồng, JS điều chỉnh trọng số theo hệ số cố định.

Điều cần nhớ:

- D **không trực tiếp khoanh vùng tổn thương**.
- E **không chứng minh vùng bệnh bằng gate**.
- Cả hai chỉ giúp giải thích hành vi mô hình.

---

# 6. Kết luận dễ nhớ để bảo vệ

Bạn có thể trình bày như sau:

- **Model D – SGA Fusion:** Vẫn dùng một ConvNeXt-Tiny. Stage 4 tạo Query ngữ nghĩa, Stage 3 tạo Key/Value không gian 196 token. Cross-Attention chọn thông tin vị trí liên quan, rồi Residual Gate quyết định mức bổ sung. Đây là rút gọn có kiểm soát của cơ chế deep-query/shallow-key.
- **Model E – Uncertainty Fusion:** Dùng hai nhánh ConvNeXt-Tiny và ResNet-18 từ scratch. Mỗi nhánh tự đo entropy, max probability và top-2 margin; JS đo bất đồng giữa hai nhánh. Gate MLP sinh trọng số riêng cho từng ảnh. Đây là thích nghi có trích dẫn từ UAGF/Panicker/DBCANet.

**Quan điểm nghiên cứu:** D và E không phải “kiến trúc mới”. Chúng là hai chiến lược bổ sung thông tin: D bổ sung **vị trí** trong cùng một backbone; E bổ sung **độ tin cậy** giữa hai backbone. Đây là cơ sở để so sánh không chỉ về độ chính xác mà còn về cách mô hình sử dụng thông tin.
