# Kế hoạch hoàn thành Phụ lục: bản Test trước, bản chính sau

## Mục tiêu

Hoàn thành phần PHỤ LỤC trong MauBaoCao_Latex_Test/phuluc.tex. Giữ khung PHỤ LỤC với các mục A–D của Base nhưng lược bỏ mục không dùng, điền nội dung thật bằng số liệu đã chốt và ảnh minh chứng có sẵn. Không đụng MauBaoCao_Latex_Base. Chỉ sao chép sang MauBaoCao_Latex_Main sau khi bản Test đạt tiêu chí nghiệm thu và có xác nhận của user.

Riêng Phụ lục A phải đúng yêu cầu của Base: ảnh chụp trang của năm tài liệu liên quan nhất, mỗi tài liệu ba phần gồm trang đầu, phần phương pháp hoặc thuật toán chính, và trang kết luận. Bốn ảnh Zotero trong Chương 2 là minh chứng công cụ, không phải Phụ lục A.

Báo cáo tham khảo `MAIVANTRONGNGHIA_MIT26206.pdf` có năm trang phụ lục, bốn mục A–D, bảng và hình đánh số riêng bằng `PL`. Plan này lấy cách tổ chức đó nhưng điều chỉnh cho đề tài hiện tại: phần kết quả chính đã nằm ở Chương 3, phụ lục chỉ giữ minh chứng và bảng bổ sung nền cho kết quả, không dán lại toàn bộ bảng Chương 3.

## Đường dẫn làm việc

- Test: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test`
- Main: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Main`
- Base: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Base`
- File cần sửa: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test\phuluc.tex`
- Thư mục ảnh: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test\figures`
- Quy tắc trình bày: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\Rules\Research Methods\report_writing_conventions.md`
- Kết quả Chương 3 làm nguồn chốt: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test\chuong3.tex`
- Slide phụ lục A1–A4: `d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\Presentation\Slides\PPNCKH_DeCuong_15slides_Self-Adjustion.pptx`, nguồn sinh `d:\Master Exers\Big Data\Recomendation_System\scripts\generate_slides.py`

## Nguyên tắc cố định

1. `Test -> verify -> Main`. Không đi tắt. Không commit khi chưa có yêu cầu.
2. Giữ lệnh mở đầu của Base: `% !TEX root = main.tex`, `\chapter*{PHỤ LỤC}`, `\phantomsection`, `\addcontentsline{toc}{chapter}{PHỤ LỤC}`. Không đổi tiêu đề chương.
3. Giữ bốn mục A–D nhưng bỏ cụm `(nếu có)` trong tiêu đề. Xóa toàn bộ câu `Nội dung của phần này (nếu có).` và lời nhắc kỹ thuật ở đầu tệp. Không để lời hướng dẫn của người soạn vào thân báo cáo.
4. Đánh số bảng/hình trong phụ lục bằng tiền tố `PL`, như báo cáo tham khảo: `Bảng PL1`, `Bảng PL2`, `Hình PL1`... Cài đặt bằng cách đặt lại bộ đếm `table` và `figure` đầu phụ lục rồi `\renewcommand{\thetable}{PL\arabic{table}}`, `\renewcommand{\thefigure}{PL\arabic{figure}}`; dùng nhãn riêng `tab:pl_...`, `fig:pl_...`. Không dùng lại nhãn Chương 3.
5. Mọi bảng/hình phải có câu dẫn ngay trước, caption đúng nội dung và `\FloatBarrier` ngay sau. Không để float mồ côi.
6. Mỗi bảng phải tự đứng được: câu dẫn giải thích ký hiệu, điều kiện và số dòng. Ô bảng chỉ dùng tên riêng/chuẩn đã chốt (`MostPopular`, `Random`, `ALS`, `ItemKNN`, `SASRec + CE`, `NDCG@10`, `MRR`, `Coverage`, `Novelty@10`, `Diversity@10`, `CPU`, `GPU`, `VRAM`, `RAM max`, `seed 42`, `local[4]`, `R/T/LOO`).
7. Không dùng số stale: `0,2584`, `0,1364`, `0,0474`, `158.688`, `6.219`, `96.003`, `0,0163`, `0,0188`, `0,0067`, `3+ seed`, `9 bài CORE A*/A`, `14 bài`, `Không dùng GPU`, `Bộ nhớ chưa đo` nói chung. Slide A2 có dấu `*` ở `158.692`, `6219`, `96003` và ghi `Nemenyi chưa chạy`; không chép các giá trị đó vào báo cáo.
8. Giữ giới hạn thật: `seed 42`, `local[4]`, `1 seed`. SASRec + CE chạy GPU, tập đánh giá khác; phép đo chi phí riêng tách khỏi kết quả chất lượng; `serendipity@10` định nghĩa hẹp đã đo, định nghĩa đầy đủ chưa đo; Nemenyi đã chạy với `CD = 0,0663`.
9. Không viết `trong repo`, `file`, `script`, `artifact`, `Quick Copy`, `dán vào Notepad`, đường dẫn JSON/log, tên định danh nội bộ. Không nhắc bản mềm đã dùng để chụp ảnh. Nói bằng nội dung nhìn thấy của ảnh, tên phép đo, điều kiện đo và con số.
10. Không tự tạo số mới. Khi slide và Chương 3 khác nhau, dùng Chương 3. Khi cần số chi tiết chỉ có ở slide, lấy đúng số đó nhưng ghi rõ điều kiện trong câu dẫn; nếu số không khớp tài liệu đã chốt thì bỏ.
11. Với Phụ lục A, ảnh minh chứng là ảnh chụp trang của bản nhà xuất bản: lấy ba trang của mỗi bài rồi lưu vào thư mục ảnh của bản Test. Không dùng ảnh Zotero, không dùng chart kết quả làm minh chứng nguồn, không dựng ảnh giả. Với các mục khác, ảnh chỉ lấy ảnh có sẵn hoặc chart sinh từ số đã kiểm; chart thì gọi là `chart`, không gọi là ảnh chụp.
12. `main.tex` đã nạp `graphicx`, `tabularx`, `longtable`, `placeins`, `booktabs`, `pdflscape`. Không nạp gói mới nếu không cần; không dùng `[H]`.

## Trạng thái xuất phát

- `MauBaoCao_Latex_Test/phuluc.tex` và bản Base đều còn khung 35 dòng, bốn tiêu đề A–D kèm `(nếu có)`, ba cụm placeholder và một câu mô tả chung chung ở mục A. Chưa có ảnh, bảng hay `\ref{}` nào.
- Bốn ảnh Zotero (`zotero_library_tags.png`, `zotero_02_tag_filter.png`, `zotero_03_metadata.png`, `zotero_04_ieee_export.png`) đã dùng trong Chương 2 để minh chứng công cụ. Không đưa vào Phụ lục A.
- Có bốn ảnh chụp giới hạn trong `Presentation/Slides/figures/limitation/`, mỗi ảnh cho một bài. Đây mới là dạng ảnh chụp trang tài liệu nhưng chưa đủ năm bài và chưa đủ ba phần mỗi bài.
- Slide có nhắc mười bốn thumbnail trang đầu trong phụ lục, nhưng khi kiểm các thư mục báo cáo không thấy file thumbnail. Không giả định đã có.
- PDF bản nhà xuất bản của mười bốn bài nằm trong `docs/References/Papers/`. Có thể lấy trang từ các PDF này làm ảnh minh chứng cho Phụ lục A.
- `kq_sli_split.png`, `kq_ndcg.png`, `kq_thienlech.png` là chart kết quả, chỉ dùng cho Phụ lục D.
- Slide phụ lục có bốn bảng: A1 chất lượng đầy đủ gồm Hit, Novelty, Diversity; A2 hai mươi cặp kiểm định; A3 tham số và chi phí; A4 mười ba tài liệu. Chương 3 đã dùng một số số từ A1–A3 nhưng chưa có Hit, Novelty và bảng thời gian chi tiết theo từng cách chia.
- Báo cáo tham khảo có Kết luận đến trang 40, Tài liệu tham khảo từ trang 41, Phụ lục từ trang 44 đến 48. Bản Test hiện có Kết luận trang 35–36. Chưa kiểm tra số trang sau khi thêm phụ lục.

## Cấu trúc phụ lục đề xuất

Thứ tự:

1. Khung chương `\chapter*{PHỤ LỤC}` và bộ đếm `PL`.
2. `Phụ lục A: Minh chứng nguồn tài liệu` — đúng yêu cầu Base: ảnh chụp trang của năm tài liệu liên quan nhất, mỗi tài liệu ba phần gồm trang đầu, phần phương pháp hoặc thuật toán chính, và trang kết luận. Dùng `Hình PL1` đến `Hình PL5`, mỗi hình là một tài liệu gồm ba ô ảnh ghép; không dùng ảnh Zotero.
3. `Phụ lục B: Mã nguồn chương trình` — giữ nhưng không dán danh sách file dài. Viết một đoạn ngắn theo nhịp báo cáo tham khảo: nêu rằng mã nguồn nằm trong một kho công khai, đính kèm link repo, rồi tóm tắt các nhóm thành phần chính bằng một câu; không dựng bảng `Bảng PL1` nữa. Có thể thêm một đoạn mã rút gọn rất ngắn nếu thật sự cần, nhưng không vượt quá mười dòng.
4. `Phụ lục C: Phiếu khảo sát và dữ liệu khảo sát` — giữ nhưng viết hai câu: đề tài dùng dữ liệu công khai và tài liệu đã công bố, không dùng phiếu khảo sát; vì vậy không có bảng khảo sát. Nối với bảng mục tiêu và nguồn dữ liệu đã nêu ở các chương trước.
5. `Phụ lục D: Dữ liệu và kết quả bổ sung` — mục chính, gồm:
   - `Hình PL6`: chart `kq_ndcg.png` hoặc `kq_sli_split.png`.
   - `Bảng PL2`: chất lượng mở rộng với Hit@10, Novelty@10, Diversity@10 theo R/T/LOO cho năm mô hình, lấy từ slide A1.
   - `Bảng PL3`: hai mươi cặp kiểm định Wilcoxon, lấy từ slide A2 nhưng bỏ các dấu `*` không rõ nguồn và giữ đúng số còn lại.
   - `Bảng PL4`: tham số và thời gian theo từng cách chia, lấy từ slide A3, kèm câu chú thích phép đo chi phí riêng trên GPU không so với bảng thời gian CPU.
   - `Hình PL7`: chart `kq_thienlech.png` nếu kiểm tra được nội dung và nguồn số; nếu không, bỏ hình này.

Không thêm phụ lục E. Không đưa bảng SLI, bảng Nemenyi hay bảng chi phí GPU đã có trong Chương 3 vào lại nguyên vẹn; chỉ nêu `Bảng~\\ref{...}` tương ứng trong câu dẫn nếu cần đối chiếu.

## Yêu cầu nội dung từng mục

| Mục | Nội dung bắt buộc | Giới hạn |
|---|---|---|
| Khung chương | Giữ `\chapter*{PHỤ LỤC}`, mục lục, bộ đếm `PL`. | Không đổi `main.tex`, không thêm gói. |
| Phụ lục A | Một đoạn dẫn ngắn nối với năm tài liệu tiêu biểu đã dùng ở Chương 1 và Chương 2. `Hình PL1` đến `Hình PL5`: mỗi hình cho một tài liệu, gồm ba phần theo đúng Base. Caption nêu rõ nội dung nhìn thấy là trang đầu, phần phương pháp hoặc thuật toán chính, và trang kết luận. | Không dùng ảnh Zotero, không viết `Quick Copy`, `dán vào Notepad`, `trong repo`. Không tự gán số trang khi chưa mở PDF để kiểm. |
| Phụ lục B | Một đoạn ngắn nêu link kho công khai `https://github.com/StreetParkourZombie/Recommendation_System.git` và tóm tắt nhóm thành phần chính: xử lý dữ liệu, sinh ba cách chia, kiểm toán rò rỉ, huấn luyện và đánh giá mô hình, kiểm định và trực quan. Không bảng năm dòng, không danh sách file, không tên lệnh nội bộ. | Dùng link repo như thông tin công bố, không viết `trong repo`, `file`, `script`, `artifact`. Không dùng `pipeline`; dùng `quy trình xử lý`. |
| Phụ lục C | Hai câu. Không dùng phiếu khảo sát vì đề tài dùng dữ liệu công khai và tài liệu công bố. Không có bảng khảo sát. | Không viết `(nếu có)`, không placeholder. |
| Phụ lục D | Mỗi float có câu dẫn riêng. Phần chất lượng giải thích R/T/LOO trước bảng. Phần kiểm định nêu Wilcoxon hai phía, CI 95% và cỡ hiệu ứng r; nêu rõ dòng `ALS -- KNN` ở LOO có CI chứa 0. Phần tham số nêu `seed 42`, `local[4]`, ngưỡng rating 4,0, tối thiểu năm tương tác huấn luyện và `tuning budget = 0` cho SASRec + CE. | Không dùng số stale. Không gộp chất lượng và chi phí. Không gọi SASRec + CE là mô hình thắng. |

## Số liệu phụ lục được phép dùng

### Chất lượng mở rộng — `Bảng PL2`

Order cột: `Mô hình | NDCG R/T/LOO | MRR R/T/LOO | Hit R/T/LOO | Coverage R/T/LOO | Novelty R/T/LOO | Diversity R/T/LOO`.

Hàng đã kiểm từ slide A1 và Chương 3:

- ItemKNN: NDCG `0,2679 / 0,1409 / 0,0461`; MRR `0,4604 / 0,2644 / 0,0330`; Hit `0,7255 / 0,4817 / 0,0898`; Coverage `0,036 / 0,016 / 0,028`; Novelty `9,23 / 9,45 / 9,29`; Diversity `0,788 / 0,792 / 0,789`.
- ALS: NDCG `0,2581 / 0,1332 / 0,0469`; MRR `0,4342 / 0,2491 / 0,0328`; Hit `0,7465 / 0,4911 / 0,0942`; Coverage `0,042 / 0,058 / 0,047`; Novelty `9,96 / 10,84 / 10,10`; Diversity `0,744 / 0,735 / 0,747`.
- SASRec + CE: NDCG `0,1570 / 0,1596 / 0,0904`; MRR `0,2979 / 0,3041 / 0,0672`; Hit `0,6244 / 0,5787 / 0,1674`; Coverage `0,102 / 0,073 / 0,089`; Novelty `10,89 / 12,05 / 10,93`; Diversity `0,719 / 0,756 / 0,722`.
- MostPopular: NDCG `0,0852 / 0,0455 / 0,0183`; MRR `0,1751 / 0,0964 / 0,0123`; Hit `0,4546 / 0,2425 / 0,0384`; Coverage `0,0002 / 0,0003 / 0,0002`; Novelty `8,49 / 8,42 / 8,49`; Diversity `0,765 / 0,788 / 0,765`.
- Random: NDCG `0,0003 / 0,0009 / 0,0001`; MRR `0,0009 / 0,0023 / 0,0001`; Hit và Coverage ghi `---`; Novelty `20,92 / 20,18 / 21,08`; Diversity `0,841 / 0,830 / 0,840`.

Câu dẫn phải nhắc: mỗi cách chia dùng tập người dùng đủ điều kiện riêng; không so chéo ba cột như phép thử ghép cặp; SASRec + CE có tập đánh giá khác nên chỉ làm tham chiếu.

### Cặp kiểm định — `Bảng PL3`

Lấy mười cặp đã chốt trong Chương 3 làm phần chính, sau đó thêm mười cặp còn lại của slide A2 chỉ khi kiểm tra được số và điều kiện mẫu. Nếu thêm, giữ nguyên giá trị: `random: KNN -- Pop` n `158.692`; `random: SASRec -- Pop` n `158.472`; `random: SASRec -- KNN` n `158.472`; `temporal: ALS -- Random` n `6.214`; `temporal: KNN -- Pop` n `6219`; `LOO: ALS -- Random` n `95.977`; `LOO: KNN -- Pop` n `96003`; `LOO: SASRec -- Pop`, `LOO: SASRec -- Random`, `LOO: SASRec -- KNN` n `95.938`. Vì ba giá trị có dấu `*` không khớp cách nhóm mẫu đã chốt, plan ưu tiên chỉ giữ mười cặp Chương 3; không đưa dòng có `*` vào bản cuối nếu không giải thích được nguồn mẫu.

### Tham số và thời gian — `Bảng PL4`

Hàng từ slide A3, đã kiểm trùng Chương 3:

- Random: `seed 42`; chọn đều từ catalog; FULL `162.541` người; thời gian `48,1 / 17,1 / 34,2` giây.
- MostPopular: xếp theo số lượt chấm; FULL `162.541` người; `10,5 / 2,5 / 3,8` giây.
- ItemKNN: `100` hàng xóm, cosine; FULL `162.541` người; `203,1 / 88,0 / 172,3` giây.
- ALS: `rank 16`, `maxIter 8`, `alpha 10`, `reg 0,05`; FULL `162.541` người; `103,7 / 65,9 / 91,6` giây.
- SASRec + CE: `maxlen 50`, một block, một head, `lr 0,001`; FULL `162.541` người; `2056,0 / 1042,0 / 1795,5` giây trên GPU.

Câu dẫn nêu rõ đây là bảng tham số và thời gian theo từng cách chia, không phải bảng chi phí riêng; bốn dòng đầu dùng Spark CPU, dòng cuối dùng GPU và không so trực tiếp. Không chép cột `tác vụ fit/score/eval` từ slide vì dễ gây hiểu nhầm về throughput.

### Ảnh cho Phụ lục A

Năm tài liệu liên quan nhất lấy từ danh sách trích dẫn chốt ở `03_Tai_lieu_tham_khao.md`: Ji (data leakage), Daniil (popularity bias và chiến lược đánh giá), Gusak (thời điểm chia tập), Parajuli (độ hiệu lực của đánh giá ngoại tuyến), Chen (khảo sát thiên lệch). Harper là tài liệu mô tả bộ dữ liệu, giữ riêng và không tính vào năm tài liệu nghiên cứu.

Với mỗi tài liệu, lấy đúng ba phần từ PDF bản nhà xuất bản:

1. Trang đầu, có tiêu đề, tác giả, ấn phẩm và DOI.
2. Trang chứa định nghĩa, công thức hoặc thuật toán chính liên quan trực tiếp đến rò rỉ, chia tập hoặc thiên lệch.
3. Trang kết luận hoặc phần thảo luận cuối.

Lưu ảnh vào thư mục ảnh của bản Test với tên `appendix_<stt>_<ten_ngan>_<phan>.png`, ví dụ `appendix_01_ji_first.png`, `appendix_01_ji_method.png`, `appendix_01_ji_conclusion.png`. Ghép ba ảnh của một tài liệu thành `Hình PL1` đến `Hình PL5`; mỗi caption nêu tên ngắn tài liệu và ba phần nhìn thấy. Phải mở từng PDF để xác định đúng số trang trước khi ghi số trang vào caption; nếu không chắc thì không ghi số trang.

Không dùng bốn ảnh Zotero, không dùng bốn ảnh `limitation/` có sẵn thay cho bộ mười lăm ảnh này, trừ khi đã kiểm chúng đúng ba phần của một trong năm tài liệu.

### Ảnh cho Phụ lục D

- `Hình PL6`: `kq_sli_split.png`; caption nêu ba cách chia, hai định nghĩa rò rỉ và số người dùng được đánh giá.
- `Hình PL7`: `kq_ndcg.png` hoặc `kq_thienlech.png`; chọn sau khi mở ảnh và đối chiếu nội dung với số liệu Chương 3. Nếu không đối chiếu được thì bỏ hình này.

Không đánh số lại `Hình PL3`, `Hình PL4` như bản nháp cũ; thứ tự hiện tại là PL1–PL5 cho Phụ lục A, sau đó PL6–PL7 cho Phụ lục D.

## Kiểu bảng và chống lỗi

- `Bảng PL2` có bảy cột và sáu dòng, dữ liệu dài. Dùng `\footnotesize`, `\setlength{\tabcolsep}{2.5pt}`, cột đầu `p{2.2cm}`, các cột số dùng `X` hoặc `p{}` phù hợp; nếu vượt quá một trang thì chuyển sang `longtable` như quy tắc Mục 3. Không để cột cuối rỗng.
- `Bảng PL3` có năm cột; nếu giữ mười cặp thì dùng `table` + `tabularx`. Nếu mở rộng hai mươi cặp thì dùng `longtable`, lặp tiêu đề bằng `\endhead`, không bọc trong `table`.
- `Bảng PL4` có bốn cột, dùng `table` + `tabularx` được. Cột thời gian phải ghi rõ đơn vị giây và thứ tự R/T/LOO.
- Sau mỗi `\end{table}` hoặc `\end{longtable}` có `\FloatBarrier`.
- Kiểm tra PDF bằng công cụ trích văn bản: các caption bảng/hình `PL` phải đứng trước dữ liệu hoặc ngay dưới ảnh, ảnh không che số, thứ tự `Hình PL1`–`Hình PL7` và `Bảng PL2`–`Bảng PL4` đúng như câu dẫn. Phụ lục B không có `Bảng PL1`.

## Trạng thái và lỗi cần tránh

- Không viết `Serendipity chưa đo` nói chung. Nếu nhắc, viết định nghĩa hẹp đã đo, định nghĩa đầy đủ chưa đo.
- Không dùng `NDCG t/g/c`, `t = trộn ngẫu nhiên`, `g = theo mốc thời gian`, `c = giữ lượt cuối` như slide. Dùng `R/T/LOO` và giải thích bằng Random / Temporal / Leave-One-Out.
- Không chép câu `Nemenyi chưa chạy` từ ghi chú slide A2. Nemenyi đã chạy.
- Không ghi `FULL 162.541 người` cho SASRec + CE như thể cùng tập đánh giá với bốn mô hình CPU. Nếu giữ cột này, phải thêm câu chú thích tập đánh giá khác.
- Không dùng `APS`, `EASE`, `H100`, `30k`, `2 baseline`, `3 seed` trong phụ lục.
- Không thêm bảng mới chỉ để đạt số trang. Phụ lục phục vụ kiểm chứng, không phải phần tô điểm.
- Không lặp câu dẫn kiểu `Bảng~\\ref{...} ghi ...` ngay sau một đoạn đã nói cùng nội dung.

## Quy trình thực hiện

1. Mở `MauBaoCao_Latex_Test/phuluc.tex`. Giữ dòng mở đầu và lệnh chương, xóa lời nhắc kỹ thuật đầu tệp.
2. Cài đặt bộ đếm `PL` cho bảng và hình ngay sau lệnh chương.
3. Việt hóa tiêu đề A–D: bỏ `(nếu có)`, giữ thứ tự A, B, C, D.
4. Chuẩn bị mười lăm ảnh chụp trang cho Phụ lục A theo đúng năm tài liệu và ba phần mỗi tài liệu; lưu vào thư mục ảnh của bản Test rồi viết mục A với `Hình PL1` đến `Hình PL5`.
5. Viết mục B thành một đoạn ngắn có link kho công khai; không tạo `Bảng PL1`.
6. Viết mục C hai câu, không float.
7. Viết mục D: câu dẫn tổng quát ngắn, `Hình PL6`, `Bảng PL2`, `Bảng PL3`, `Bảng PL4`, `Hình PL7` nếu đủ điều kiện. Mỗi float có câu dẫn và barrier riêng.
8. Rà soát cấm: placeholder, `(nếu có)`, số stale, `t/g/c`, `trong repo`, `file`, `script`, `artifact`, `Quick Copy`, `Nemenyi chưa chạy`, `Serendipity chưa đo`.
9. Kiểm tra `\\ref{}` có `\\label{}`; không dùng lại nhãn `fig:kqslisplit` hay `tab:kqdaydu` cho float phụ lục.
10. Biên dịch bản Test. Mở PDF kiểm tra thứ tự float, số `PL`, ảnh không che số, bảng không tràn cột.

## Kiểm tra sau khi viết

```powershell
Set-Location 'd:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test'
& 'C:\Users\PC\AppData\Local\Programs\MiKTeX\miktex\bin\x64\latexmk.exe' -xelatex -interaction=nonstopmode main.tex
Select-String -Path 'main.log' -Pattern '^! |Float too large|Overfull \\hbox|Overfull \\vbox|Underfull \\vbox|Output written on main.xdv' -Encoding UTF8
Select-String -Path 'main.toc' -Pattern 'PHỤ LỤC|Phụ lục A|Phụ lục B|Phụ lục C|Phụ lục D' -Encoding UTF8
Select-String -Path 'phuluc.aux' -Pattern '\?\?' -Encoding UTF8
git diff --check -- 'docs/Project/Main/report/Research_Methods/MauBaoCao_Latex_Test/phuluc.tex'
```

Tiêu chí nghiệm thu:

- `EXIT=0`, không có `^!`, `Float too large`, `Overfull/Underfull \vbox`, `??`.
- Không còn `(nếu có)`, `Nội dung của phần này`, lời nhắc kỹ thuật đầu tệp.
- Có đúng bốn mục A–D; mỗi float có nhãn `PL`, câu dẫn ngay trước và `\FloatBarrier` ngay sau.
- Bảng `PL2` có đúng năm dòng mô hình; bảng `PL3` có đúng số cặp đã kiểm; bảng `PL4` có đúng năm dòng cấu hình.
- Không có số stale, ký hiệu `t/g/c`, cụm `Nemenyi chưa chạy` hay `Serendipity chưa đo` nói chung.
- Phụ lục A có đúng `Hình PL1` đến `Hình PL5`, mỗi hình ghép ba phần của một tài liệu; không có ảnh Zotero hay ảnh chart kết quả trong mục A. Mười lăm ảnh chụp đọc được và caption mô tả đúng nội dung nhìn thấy.
- `git diff --check` trả `DIFF=0`.
- Chưa copy sang Main, chưa commit.
