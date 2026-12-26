# Kế hoạch hoàn thành Chương 3: bản Test trước, bản chính sau

## Mục tiêu

Hoàn thành **Chương 3** trong `MauBaoCao_Latex_Test`. Chỉ sao chép sang `MauBaoCao_Latex_Main` sau khi bản Test đạt tiêu chí nghiệm thu và có xác nhận của user. Không đụng `MauBaoCao_Latex_Base`. Không tự sáng tạo cấu trúc, không tự dời bảng/hình/công thức.

Kế hoạch này là bản cập nhật cho đợt mở rộng Chương 3. Chương 3 Test đã có thân; không ghi đè bằng bản trống.

## Đường dẫn làm việc

- Test: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test`
- Main: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Main`
- Base: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Base`
- Kế hoạch này: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\Plans\Chapter_3\Chapter_3_Implementation.md`
- Quy tắc trình bày: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\Rules\Research Methods\report_writing_conventions.md`

## Nguyên tắc cố định

1. `Test -> verify -> Main`. Không đi tắt.
2. Cấu trúc, thứ tự mục, nhãn, bảng, hình, công thức lấy nguyên từ Base `chuong3.tex`. Không thêm mục, không đổi tiêu đề, không dời float. Ngoại lệ đã chấp nhận ở đợt này: giữ nguyên mọi float cũ, được thêm float kết quả trong `3.5.1` trình bày theo nhịp báo cáo tham khảo và slide phụ lục; không dời bảng/hình/công thức cũ.
3. Cho phép tự tạo bảng hoặc chart từ số liệu đã kiểm trong artifact. Không bịa số; mỗi bảng/chart mới phải có câu dẫn ngay trước, caption đúng nội dung, `\FloatBarrier` ngay sau và nguồn số nằm trong đoạn giải thích.
3. Tiêu đề chính thức lấy nguyên từ slide 1: `Phân tích rò rỉ, thiên lệch phổ biến trong hệ thống gợi ý bằng kiểm toán chiến lược chia tập trên Spark`. Không thay bằng tên đề tài tự đặt.
4. Đoạn giới thiệu chương đi theo nhịp báo cáo tham khảo `MAIVANTRONGNGHIA_MIT26206.pdf`: một tình huống mở đầu, một câu cho mỗi mục 3.1 đến 3.5 bằng `\ref{}` của section, rồi bốn kết quả đạt được. Không nêu tên bảng, hình, số chi tiết.
5. Mọi bảng/hình/công thức phải có câu dẫn bằng `\ref{}` hoặc `\eqref{}` trước khi xuất hiện. Không để float mồ côi.
6. Giữ numbered citation IEEE. Giữ `\bibliographystyle{ieeetr}`. Mọi `\cite{}` phải có khóa trong `tailieuthamkhao.bib`. Không dùng ba khóa giả `vidu_tapchi`, `vidu_website`, `vidu_baocao`.
7. Độ dài Chương 3: mục tiêu `14–15` trang, sát mức trên của khoảng `10–15` vì chương chiếm 45% điểm và báo cáo tham khảo dài 19 trang (20–38). Đếm từ `main.toc`: trang bắt đầu Chương 3 đến trang bắt đầu phần tiếp theo. Không thêm đoạn chỉ để đạt số trang; mở rộng bằng phân tích thiết kế và kết quả đã đo.
8. Giữ các giá trị thật đã chốt. Không dùng số stale: `0,2584`, `0,1364`, `0,0474`, `158.688`, `6.219`, `96.003`, `0,0163`, `0,0188`, `0,0067`, `3+ seed`, `Không dùng GPU`, `Bộ nhớ chưa đo` nói chung.
9. Giới hạn thật: `seed 42`, `local[4]`, `1 seed`. SASRec+CE dùng GPU RTX 4050 Laptop 6 GB; bốn baseline chạy Spark CPU. Nemenyi đã chạy; `serendipity@10` đã đo theo định nghĩa hẹp, định nghĩa đầy đủ cần model nguyên thuỷ thì chưa đo. Không gộp phép đo chi phí riêng vào kết quả chất lượng.
10. Không viết cú pháp LaTeX vào câu văn: cấm `\textbackslash cite`, `\bibliographystyle{ieeetr}`, tên lệnh trong `\texttt{}` khi đang giải thích kết quả.
11. Không kể cấu trúc tệp dự án trong thân báo cáo: cấm `trong repo`, `thư mục figures`, `file`, `script`, `artifact`, `dán vào Notepad`, `Quick Copy`.
12. Câu thường trước, thuật ngữ sau. Mỗi viết tắt định nghĩa đúng một lần bằng `\tvt{}{}` tại lần dùng đầu trong toàn báo cáo.
13. Không dùng `pipeline`, `train`, `test`, `split`, `fit`, `transform`, `public data` khi đang diễn giải. Dùng `quy trình xử lý`, `tập huấn luyện`, `tập kiểm tra`, `cách chia tập`, `tính tham số`, `áp dụng sang`, `bộ dữ liệu công khai`.
14. Không dùng `canonical`. Không tự bịa nguồn. Slide cũ chỉ dùng để đối chiếu cách diễn đạt; khi slide mâu thuẫn artifact/log thì dùng artifact/log mới nhất.
15. `fig:thiet_ke_nc` là sơ đồ thiết kế, giữ dạng TikZ vì Base yêu cầu sơ đồ luồng. Không gọi sơ đồ này là ảnh chụp.
16. Ảnh kết quả được phép thêm trong `3.5.1` phải có nguồn ảnh minh họa có sẵn trong đề tài, có nhãn và caption mô tả nội dung nhìn thấy. Không dùng ảnh crop trang PDF, không gọi ảnh minh họa là ảnh chụp, không dán ảnh thô không có câu dẫn.

## Trạng thái xuất phát

- `Chapter_3_Implementation.md` hiện là bản cập nhật, không phải file trống.
- `MauBaoCao_Latex_Base/chuong3.tex`: khung chuẩn gồm mục `3.1` đến `3.6`, sáu bảng, một hình sơ đồ, hai công thức mẫu.
- `MauBaoCao_Latex_Test/chuong3.tex`: đã có thân, giữ 28 nhãn gốc và thêm `sec:gioi_thieu_c3`; có sáu bảng, một sơ đồ, hai công thức. Quét cuối không còn `huongdan`, placeholder hay khóa `vidu_*`.
- Đợt này mở rộng nội dung `3.3.1` và `3.5.1`; thêm trong `3.5.1` các bảng/chart kết quả đã chạy. Không đổi mục, không dời bảng/hình/công thức cũ.
- Báo cáo tham khảo có 16 bảng ở Chương 3, trong đó các bảng kết quả sơ bộ, thông số và chi phí nằm ngay trước kết quả dự kiến; slide phụ lục 1–3 có bảng kết quả đầy đủ, 20 cặp kiểm định, tham số và chi phí. Đợt này lấy cách trình bày trực quan bằng bảng/chart, không copy tên mô hình hay số của báo cáo đó.
- Không sửa Chương 1, Chương 2, Kết luận, Tóm tắt trong đợt này.

## Cấu trúc bắt buộc theo Base

Thứ tự không đổi:

1. `section* Giới thiệu chương` → xóa khối `huongdan`, viết thân.
2. `3.1 Tiêu đề và mục tiêu nghiên cứu`, label `sec:tieu_de_muc_tieu`.
   - `3.1.1 Xây dựng tiêu đề nghiên cứu`, label `subsec:tieu_de`. Không có float.
   - `3.1.2 Mục tiêu nghiên cứu`, label `subsec:muc_tieu`. Câu dẫn → `tab:muc_tieu` → `\FloatBarrier` → giải thích ngắn GO/SO.
3. `3.2 Câu hỏi nghiên cứu và kiểm tra FINER`, label `sec:rq_finer`.
   - `3.2.1 Câu hỏi nghiên cứu`, label `subsec:rq`. Câu dẫn → `tab:rq` → `\FloatBarrier` → giải thích MRQ/RQ.
   - `3.2.2 Kiểm tra tiêu chí FINER`, label `subsec:finer`. Câu dẫn → `tab:finer` → `\FloatBarrier` → giải thích năm tiêu chí.
4. `3.3 Phương pháp nghiên cứu dự kiến`, label `sec:phuong_phap_nc`.
   - `3.3.1 Loại hình nghiên cứu và thiết kế tổng thể`, label `subsec:thiet_ke`. Câu dẫn → `fig:thiet_ke_nc` → `\FloatBarrier` → giải thích biến và baseline.
   - `3.3.2 Quy trình thu thập dữ liệu`, label `subsec:thu_thap_du_lieu`. Không có float.
   - `3.3.3 Phương pháp phân tích và công nghệ sử dụng`, label `subsec:phan_tich_cong_nghe`. Công thức `eq:accuracy_vd` → công thức `eq:mape_vd` → `\FloatBarrier` → thân mục. Không xóa nhãn công thức.
5. `3.4 Kế hoạch thực hiện`, label `sec:ke_hoach`.
   - `3.4.1 Timeline`, label `subsec:timeline`. Câu dẫn → `tab:timeline` → `\FloatBarrier` → giải thích mốc.
   - `3.4.2 Quản lý rủi ro`, label `subsec:rui_ro`. Câu dẫn → `tab:rui_ro` → `\FloatBarrier` → giải thích phương án ứng phó.
6. `3.5 Kết quả dự kiến và ý nghĩa nghiên cứu`, label `sec:ket_qua_du_kien`.
   - `3.5.1 Kết quả kỹ thuật dự kiến`, label `subsec:kq_ky_thuat`. Câu dẫn → `tab:kq_du_kien` → `\FloatBarrier` → giải thích cơ sở khoa học.
   - `3.5.2 Tác động kinh doanh`, label `subsec:business_impact`. Không có float.
   - `3.5.3 Đóng góp khoa học và hướng mở rộng`, label `subsec:dong_gop_mo_rong`. Không có float.
7. `3.6 Tổng kết chương 3`, label `sec:tong_ket_c3`. Không có float.

Giữ nguyên mọi label sau: `ch:chuong3`, `sec:tieu_de_muc_tieu`, `subsec:tieu_de`, `subsec:muc_tieu`, `tab:muc_tieu`, `sec:rq_finer`, `subsec:rq`, `tab:rq`, `subsec:finer`, `tab:finer`, `sec:phuong_phap_nc`, `subsec:thiet_ke`, `fig:thiet_ke_nc`, `subsec:thu_thap_du_lieu`, `subsec:phan_tich_cong_nghe`, `eq:accuracy_vd`, `eq:mape_vd`, `sec:ke_hoach`, `subsec:timeline`, `tab:timeline`, `subsec:rui_ro`, `tab:rui_ro`, `sec:ket_qua_du_kien`, `subsec:kq_ky_thuat`, `tab:kq_du_kien`, `subsec:business_impact`, `subsec:dong_gop_mo_rong`, `sec:tong_ket_c3`.

## Yêu cầu nội dung từng mục

| Mục | Hướng dẫn Base yêu cầu | Phải ghi trong Test |
|---|---|---|
| Giới thiệu chương | 45% tổng điểm; nêu mục `3.1` đến `3.5`, mạch triển khai, bốn kết quả sau chương | Mở bằng tình huống đọc điểm sai do cách chia tập. Dùng đúng một câu cho mỗi mục `3.1`, `3.2`, `3.3`, `3.4`, `3.5`, gọi bằng `\ref{}` của section, không nêu tên bảng. Bốn kết quả: tiêu đề và GO/SO đo được; MRQ/RQ khớp SO; FINER có bằng chứng; đề cương triển khai được kèm kế hoạch và đầu ra. |
| `3.1.1` | Tiêu đề trả lời phương pháp/công nghệ gì, làm gì, cho ai/ở đâu; trình bày tiêu đề chính thức; phân tích thành phần; nối Research Gap; nêu ít nhất một tiêu đề thay thế và lý do không chọn | Tiêu đề chính thức, giữ nguyên slide 1: `Phân tích rò rỉ, thiên lệch phổ biến trong hệ thống gợi ý bằng kiểm toán chiến lược chia tập trên Spark`. Giải thích đủ ba thành phần (đối tượng đo, cách làm, nền tảng), nối `subsec:research_gap`. Tiêu đề thay thế dạng `So sánh hiệu quả mô hình gợi ý trên MovieLens 25M`; loại vì không phản ánh đảo thứ hạng, rò rỉ và thiên lệch. Không gắn SLI hay giao thức ba bước vào tiêu đề chính thức. |
| `3.1.2` | GO 1–2 câu, bắt đầu bằng động từ hành động; SO 3–5 mục tiêu, cụ thể, đo được, đóng góp trực tiếp cho GO | Dùng thứ tự slide: SO1 dữ liệu 20%, SO2 mô hình/SLI 40%, SO3 đối chuẩn 20%, SO4 ablation 20%. Gắn RQ: SO2 → RQ1/RQ2, SO3 → RQ1, SO4 → RQ2/RQ4. Bảng `tab:muc_tieu` có GO + bốn SO = 5 dòng, không thêm dòng. |
| `3.2.1` | Một MRQ, ba đến năm RQ; bảng liên kết câu hỏi – phương pháp – kết quả | MRQ + RQ1 đến RQ4 là cam kết; RQ5 cross-domain để ở hướng mở rộng, không đưa vào bảng. `tab:rq` có 5 dòng: MRQ + RQ1–RQ4. Mỗi dòng có phương pháp và đầu ra đo được. |
| `3.2.2` | Năm tiêu chí FINER, mỗi ô có bằng chứng cụ thể; Novel nối Research Gap; Relevant nối Problem Statement | `tab:finer` đúng 5 dòng F/I/N/E/R. F: dữ liệu và PoC đã có. I: trả lời "cách đo có đúng không". N: SLI, LOO `99,9988%` toàn cục so với `0%` tương đối. E: dữ liệu ẩn danh, license research-use, trích Harper & Konstan. R: giao thức dùng được cho tập dữ liệu có `timestamp`. |
| `3.3.1` | Loại hình nghiên cứu kèm lý do; sơ đồ luồng; biến độc lập/phụ thuộc/kiểm soát; đánh giá, kiểm chứng, baseline | Giữ `fig:thiet_ke_nc` là sơ đồ TikZ, giữ label và câu dẫn. Viết thành các đoạn riêng theo nhịp báo cáo tham khảo: (1) loại hình thực nghiệm định lượng theo DSRM kèm lý do; (2) giải thích sơ đồ năm chặng, không chỉ dẫn ảnh; (3) biến độc lập, phụ thuộc, kiểm soát; (4) cơ chế đánh giá, kiểm chứng và ba tầng baseline. Biến độc lập: chiến lược chia tập. Biến phụ thuộc: `NDCG@10`, đảo thứ hạng, thiên lệch, chi phí xử lý. Biến kiểm soát: `seed 42`, ngưỡng `rating >= 4.0`, K=10, `local[4]`. Mỗi biến phải nói rõ đo bằng chỉ số nào và giữ cố định ở điều kiện nào. |
| `3.3.2` | Nguồn, định dạng, thời gian; phương pháp thu thập; quy mô; làm sạch/chuẩn hóa/đặc trưng; xử lý sự cố | Ghi MovieLens ml-25m, sáu tệp, `ratings.csv` làm ma trận tương tác, `25.000.095` dòng, `162.541` người dùng, `59.047` phim, 1995-01-09 đến 2019-11-21. Quy trình: HDFS/Parquet → lọc `rating >= 4.0` → khóa mốc thời gian → sinh ba cách chia → kiểm SLI trước khi đọc điểm. Không dùng từ `pipeline`. |
| `3.3.3` | Thuật toán/mô hình, tham số, lý do; công nghệ; quy trình huấn luyện/thực hiện; kiến trúc hệ thống | Giữ công thức `eq:accuracy_vd`, `eq:mape_vd` nhưng đổi nội dung cho đúng đề tài: một công thức SLI tương đối, một công thức NDCG@10 hoặc tỷ lệ đảo thứ hạng. Mỗi công thức phải được `\eqref{}` ít nhất một lần. Xóa câu LSTM/TensorFlow/Keras mẫu và ba khóa `vidu_*`. Công nghệ: PySpark 4.2.0, HDFS, MapReduce Java, MongoDB, R, Streamlit; SASRec+CE trên GPU khi nhắc SOTA. |
| `3.4.1` | Ít nhất năm giai đoạn, thời gian cụ thể, hoạt động, đầu ra đo được, milestone | `tab:timeline` đúng 5 dòng G1–G5. Dùng mốc slide: G1 12/2026; G2 01/2027; G3 02/2027; G4 03/2027; G5 06/2027. G1/G2 chỉ ghi là kế hoạch; không ghi thêm 3 seed như đã chạy vì thực tế mới 1 seed. G2 ghi Wilcoxon/CI/Nemenyi như việc cần hoàn thiện trong báo cáo, nhưng phải khớp trạng thái hiện tại đã chạy Nemenyi — diễn đạt là "chuẩn hóa và trình bày kết quả". |
| `3.4.2` | Ít nhất năm rủi ro; xác suất, ảnh hưởng, phương án cụ thể | `tab:rui_ro` đúng 5 dòng. Dùng rủi ro có thật: một seed, `local[4]` không phải cụm, tập eval temporal co lại, SASRec khác tập đánh giá, thiếu ảnh minh chứng. Mỗi dòng có xác suất, mức ảnh hưởng, cách xử lý cụ thể. Không viết "sẽ xử lý sau". |
| `3.5.1` | Chỉ số kỹ thuật mục tiêu, baseline, cơ sở khoa học, sản phẩm đầu ra | Giữ `tab:kq_du_kien` đúng 3 dòng. Sau đoạn giải thích bảng này thêm các float kết quả, thứ tự: `tab:ketquachay`, `fig:kqslisplit`, `tab:kqxephangnemenyi`, `tab:kqchiph`. `tab:ketquachay`: 3 dòng × 4 cột theo thứ tự ngẫu nhiên, theo thời gian, để lại tương tác mới nhất; cột SLI tương đối, NDCG@10 ALS, số người dùng được tính điểm; số đã kiểm `98,9158%`/`0`/`0`, `0,2581`/`0,1332`/`0,0469`, `158.626`/`6.214`/`95.977`. `fig:kqslisplit`: tự tạo chart cột so sánh SLI toàn cục và SLI tương đối theo ba cách chia từ `audit_report.json`; caption nêu đúng hai định nghĩa. `tab:kqxephangnemenyi`: ba dòng ba cách chia, gồm hạng TB của bốn mô hình và kết luận cặp có nghĩa từ `nemenyi_posthoc.json`; giữ CD `0,0663` và ghi Random khác ba mô hình còn lại. `tab:kqketquadaydu`: năm dòng mô hình × ba cách chia cho NDCG/MRR/Hit/Coverage/Novelty/Diversity, lấy trực tiếp từ `comparison.json`, có SASRec+CE và ghi chú tập đánh giá khác. `tab:kqcapkiemdinh`: mười cặp Wilcoxon đại diện từ `paired_stats.json`, gồm SASRec, kèm n, p, CI 95%, hệ số r; giữ CD Nemenyi 0,0663. `tab:kqchiph`: năm dòng gồm SASRec; hai nhóm phải tách rõ: CPU `15,3`/`111,1`/`286,7`/`499,7` giây và benchmark riêng RTX 4050 có RAM/VRAM/I/O, không so chéo. `fig:kqndcg`: tự tạo chart nhóm NDCG@10 của năm mô hình theo ba cách chia từ `comparison.json`. Mỗi float có câu dẫn riêng ngay trước và `\\FloatBarrier` ngay sau. Cơ sở khoa học trích bằng khóa thật, không hứa số mới chưa đo. Giữ hai đoạn ''kết quả đã chạy'' và ''sản phẩm đầu ra'', xóa đoạn trùng lặp nếu có. |
| `3.5.2` | Lượng hóa bằng tiền hoặc phần trăm quy đổi được; ROI; tác động định tính | Không tự bịa VNĐ. Viết rõ giới hạn: phép đo chi phí riêng có wall/RAM/VRAM/I/O trên RTX 4050; chủ yếu là tiết kiệm thời gian kiểm toán và tránh chạy lại sai. `\tvt{ROI}{Return on Investment -- tỷ suất hoàn vốn}` định nghĩa đúng một lần; nói không có số liệu quy đổi tiền nên không đưa số ROI giả. |
| `3.5.3` | Đóng góp khoa học nối Research Gap; đóng góp thực tiễn; 2–3 hướng tương lai; tiềm năng công bố | Ba tạo tác: SLI (Concepts+Models), giao thức ba bước (Methods), quy trình tái lập (Instantiations). Nối `subsec:research_gap`. Hướng mở rộng: thêm seed, cross-domain, SOTA bổ sung. Công bố: RecSys/TOIS dạng đề cương, không khẳng định đã nộp. |
| `3.6` | Điểm lại tiêu đề/mục tiêu/câu hỏi; phương pháp/kế hoạch; kết quả/đóng góp; chuyển sang Kết luận | Đúng ba câu tóm tắt + một câu chuyển. Không nêu số chi tiết, không nêu tên bảng. |

## Ánh xạ nguồn

| Nguồn | Dùng cho Chương 3 |
|---|---|
| `MauBaoCao_Latex_Base/chuong3.tex` | Cấu trúc, tiêu đề mục, label, thứ tự float, yêu cầu từng `huongdan`. Không đổi thứ tự. |
| `MauBaoCao_Latex_Test/chuong3.tex` | File cần viết. Giữ label, xóa `huongdan`, thay `Nội dung của phần này.`. |
| `report_writing_conventions.md` | Ngôn ngữ, số liệu, float, chống raw syntax, chống lời lẽ nội bộ, độ dài chương. |
| `01_De_tai_va_Ke_hoach.md` | Bối cảnh, MovieLens 25M, W5H2, FINER/RQ, phần cứng, giới hạn seed. |
| `07_Gap_3_phan_Known_CriticalGap_Proposed.md` | Research Gap để nối ở `3.1.1`, `3.2.2`, `3.5.3`. |
| `08_Tao_tac_SLI_va_giao_thuc_audit.md` | Công thức SLI, ba ngưỡng, giao thức ba bước, bốn dạng tạo tác. |
| `03_Tai_lieu_tham_khao.md` | Khóa `\cite{}` thật và xếp hạng. Không dùng khóa mẫu. |
| `05_Ke_hoach_thuc_nghiem.md`, `05C_Baseline_3_tang_DSRM.md` | Baseline, protocol, trạng thái đo/chưa đo. |
| Báo cáo tham khảo `MAIVANTRONGNGHIA_MIT26206.pdf` | Nhịp giới thiệu chương, câu dẫn trước bảng, ô bảng tự đứng được, mỗi FINER có bằng chứng, rủi ro có hành động cụ thể, mục tiêu thận trọng, ROI có điều kiện đọc. Chương 3 tham khảo dài 19 trang (20–38), có ma trận truy vết SO–RQ–giả thuyết–phương pháp–sản phẩm và ba mức đầu ra; đợt này không thêm bảng/label nhưng mở rộng thân mục 3.3.1 và đoạn kết quả đã chạy của 3.5.1 theo nhịp đó. Không copy đề tài, số liệu hay tên mô hình của báo cáo đó. |
| Slide `PPNCKH_DeCuong_15slides_Self-Adjustion.extracted.txt` | Tên đề tài đúng slide 1 và cách diễn đạt GO/SO, RQ, FINER, năm giai đoạn, ROI, rủi ro. Không copy nguyên slide và không dùng số slide cũ khi mâu thuẫn artifact/log. |
| `reports/nemenyi_posthoc.json`, `reports/serendipity@10.json` | Trạng thái mới: Nemenyi đã chạy; `serendipity@10` hẹp đã đo. |

## Quy trình thực hiện

### Pha 0 — Khóa phạm vi

1. Xác nhận đang ở branch `docs/chapter2-test-first`.
2. Không mở/sửa bản Main và Base.
3. Ghi hash hiện tại của `MauBaoCao_Latex_Test/chuong3.tex` và `tailieuthamkhao.bib`.
4. Chỉ sửa `chuong3.tex`; `tailieuthamkhao.bib` chỉ sửa nếu có `\cite{}` mới thật sự cần.

### Pha 1 — Kiểm tra bibliography và nhãn

1. Mọi `\cite{}` phải có entry trong `tailieuthamkhao.bib`.
2. Xóa ba khóa giả `vidu_tapchi`, `vidu_website`, `vidu_baocao`.
3. Giữ `\bibliographystyle{ieeetr}`.
4. Giữ nguyên 28 nhãn liệt kê ở trên. Không đổi nhãn khi chỉ sửa câu chữ hoặc thứ tự float.

### Pha 2 — Viết thân Chương 3 trên Test

Viết theo đúng thứ tự Base:

1. Giới thiệu chương.
2. `3.1.1` tiêu đề; `3.1.2` GO/SO + `tab:muc_tieu`.
3. `3.2.1` MRQ/RQ + `tab:rq`; `3.2.2` FINER + `tab:finer`.
4. `3.3.1` thiết kế + `fig:thiet_ke_nc`; `3.3.2` thu thập dữ liệu; `3.3.3` phương pháp/công nghệ + hai công thức.
5. `3.4.1` timeline + `tab:timeline`; `3.4.2` rủi ro + `tab:rui_ro`.
6. `3.5.1` kết quả kỹ thuật + `tab:kq_du_kien`; `3.5.2` tác động; `3.5.3` đóng góp.
7. `3.6` tổng kết.

Mỗi table/figure: câu dẫn đứng ngay trước float, `\FloatBarrier` ngay sau float. Mỗi công thức: câu dẫn trước và `\eqref{}` trong thân. Không tự thêm caption, bảng, hình, mục con.

### Pha 3 — Dọn template

Trước compile cuối:

1. Xóa mọi khối `\begin{huongdan} ... \end{huongdan}` trong `chuong3.tex`.
2. Xóa mọi cụm `Nội dung của phần này.`, `[Học viên điền]`, `[Điền]`, `[Chỉ số cụ thể]`, `[Liên kết Research Gap...]`, `[Thấp/TB/Cao]`, `[Trích dẫn từ Chương 2]`.
3. Xóa câu mẫu `Học viên thay hai công thức...`.
4. Đổi caption `Sơ đồ thiết kế nghiên cứu tổng thể (học viên điều chỉnh theo đề tài)` thành `Sơ đồ thiết kế nghiên cứu tổng thể`.
5. Kiểm không còn `vidu_*`, không còn cú pháp thô `\textbackslash`, `\bibliographystyle`, `thư mục figures`, `trong repo`, `Quick Copy`, `Notepad`.

### Pha 4 — Kiểm tra Test

Kiểm tra văn bản:

```powershell
cd "d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test"
Select-String -Path chuong3.tex -Pattern 'Nội dung của phần này|Học viên điền|Chèn ảnh|\\begin\{huongdan\}|vidu_|\[Điền\]|\[Chỉ số cụ thể\]|textbackslash|bibliographystyle|trong repo|Quick Copy|Notepad'
Select-String -Path chuong3.tex -Pattern '0,2584|0,1364|0,0474|158\.688|6\.219|96\.003|0,0163|0,0188|0,0067|3 seed|Không dùng GPU|Bộ nhớ chưa đo|Nemenyi chưa chạy'
```

Kết quả phải rỗng, trừ `3 seed` nằm trong câu kế hoạch "thêm 3 seed" thì được phép nhưng phải ghi là kế hoạch, không phải kết quả.

Kiểm tra cấu trúc:

- Đúng sáu bảng: `tab:muc_tieu`, `tab:rq`, `tab:finer`, `tab:timeline`, `tab:rui_ro`, `tab:kq_du_kien`. Kiểm từng nhãn một, không được thiếu.
- Đúng một hình: `fig:thiet_ke_nc`.
- Đúng hai công thức: `eq:accuracy_vd`, `eq:mape_vd`.
- Mỗi nhãn có đúng một `\label{}`; mọi `\ref{}`/`\eqref{}` trỏ tới nhãn tồn tại.
- `tab:muc_tieu` 5 dòng; `tab:rq` 5 dòng; `tab:finer` 5 dòng; `tab:timeline` 5 dòng; `tab:rui_ro` 5 dòng; `tab:kq_du_kien` 3 dòng.
- `pdftotext -layout`: câu dẫn bảng nằm trước caption bảng cùng trang hoặc ngay trước trang bảng; không có bảng/hình mồ côi.
- Chương 3 dài `10–15` trang theo `main.toc`.

Compile:

```powershell
& "C:\Users\PC\AppData\Local\Programs\MiKTeX\miktex\bin\x64\latexmk.exe" -xelatex -interaction=nonstopmode main.tex
```

Kiểm log: không `!`, không `Float too large`, không `Overfull \vbox`, không `??` trong `chuong3.aux`.

### Pha 5 — Sao chép sang Main

Chỉ khi Pha 4 đạt và user xác nhận:

```powershell
Copy-Item "d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test\chuong3.tex" "d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Main\chuong3.tex" -Force
```

Không copy `main.tex`. Không copy Chương 1, Chương 2, Kết luận, Tóm tắt. Không đụng Base.

### Pha 6 — Kiểm tra Main

1. Compile Main bằng XeLaTeX.
2. `git diff --check`.
3. `git status --short`: chỉ `chuong3.tex` và artifact build được đổi trong đợt này.
4. Base nguyên vẹn. Không commit file tạm.

## Tiêu chí dừng

1. Plan này thay bản cũ trong `Chapter_3_Implementation.md`.
2. Chương 3 Test không còn `huongdan`, placeholder, khóa `vidu_*`, cú pháp thô và lời lẽ nội bộ.
3. Giữ nguyên cấu trúc Base và 28 nhãn cũ. Thêm các float kết quả trong `3.5.1`, tối thiểu gồm `tab:ketquachay`, `fig:kqslisplit`, `tab:kqxephangnemenyi`, `tab:kqketquadaydu`, `tab:kqcapkiemdinh`, `tab:kqchiph`, `fig:kqndcg`; không dời bảng/hình cũ. Mỗi float mới có nhãn riêng, câu dẫn và barrier.
4. Mỗi bảng/hình/công thức có câu dẫn; `pdftotext -layout` xác nhận không mồ côi.
5. Nội dung mỗi mục khớp bảng "Yêu cầu nội dung từng mục". Không tự thêm mục.
6. Chương 3 dài `14–15` trang theo mục tiêu mở rộng ở Nguyên tắc cố định; Test compile `EXIT=0`; log sạch; `aux??=0`.
7. Chỉ sang Main sau Test pass và có xác nhận.

Chưa làm trong đợt này: tạo chart SLI và NDCG, chèn bảng/chart kết quả vào `chuong3.tex`; sửa Chương 1/2; commit khi chưa được yêu cầu.