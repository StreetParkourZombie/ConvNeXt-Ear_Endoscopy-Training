# Kế hoạch viết lại Chương 2: bản Test trước, bản chính sau

## Mục tiêu

Viết lại **Chương 2** trong `MauBaoCao_Latex_Test`. Bám sát cấu trúc và nhãn của `MauBaoCao_Latex_Base/chuong2.tex`. Tăng mức trình bày theo cách báo cáo tham khảo và slide: có dẫn dắt trước bảng/hình, có đoạn giải thích ngắn sau mỗi kết quả, có tự đánh giá và nêu hạn chế. Giữ số liệu đã kiểm chứng của đề tài. Không chép nội dung Chương 3, Kết luận hay Phụ lục vào Chương 2.

Không viết vào `MauBaoCao_Latex_Main`. Không đụng `MauBaoCao_Latex_Base`. Không sửa Chương 1, Chương 3, Kết luận, Tóm tắt, Phụ lục trong đợt này. Không dùng web. Không tạo số liệu, tổ chức, ảnh màn hình hoặc trích dẫn mới.

## Trạng thái xuất phát

- `MauBaoCao_Latex_Test/chuong2.tex` đã có thân chương hoàn chỉnh, không còn chỗ trống kiểu hướng dẫn. Đây là đợt **viết lại và chuẩn hóa**, không phải điền chỗ trống.
- Các đối tượng hiện có cần giữ nhãn và thứ tự: `tab:thong_tin_dn` (mục 2.1.1), `tab:w5h2` (mục 2.1.2), `fig:mendeley`, `fig:zotero_tag`, `fig:zotero_metadata`, `fig:zotero_ieee` (mục 2.2.2), `tab:danh_gia_xep_hang`, `fig:minh_chung_xep_hang` (mục 2.3.1), `tab:synthesis_matrix` (mục 2.3.2), `subsec:research_gap` (mục 2.3.3), `sec:tong_ket_c2` (mục 2.4).
- Các nhãn Chương 2 được dùng lại ở chương khác. Đã rà soát các tệp `.tex` trong `Research_Methods`:
  - `chuong3.tex` dùng `subsec:research_gap` ở các dòng 28, 134, 557 và `subsec:problem_statement` ở các dòng 138; `chuong3.tex` của Base/Main dùng hai nhãn này ở các dòng 100, 119, 123.
  - `tomtat.tex` dùng `subsec:problem_statement` ở dòng 11 trong Base, Main và Test.
  - Trong Test, Chapter 2 tự trích nội bộ các nhãn: `sec:bai_toan_dn`, `sec:cong_cu_tai_lieu`, `sec:synthesis` ở dòng 11; `tab:thong_tin_dn` ở dòng 19; `tab:w5h2` ở dòng 60; bốn ảnh công cụ ở các dòng 130, 139, 148, 157; `tab:danh_gia_xep_hang` ở dòng 172; `tab:synthesis_matrix` ở dòng 231; `subsec:minh_chung_cong_cu` ở dòng 293.
- Bản Test hiện tại compile được. Trạng thái gần nhất đã xác nhận: `EXIT=0`, `Output written on main.xdv (56 pages, 1088396 bytes)`, `DIFF=0`.
- Kế hoạch này thay thế bản cũ. Bản cũ còn ghi nhánh `docs/chapter2-test-first`, `5f9fc6b`, kết quả `40 pages / 709120 bytes` và nhận định “Test còn chỗ trống”; các dữ liệu đó đã lỗi thời.

## Nguồn đối chiếu

- Cấu trúc bắt buộc: `docs/Project/Main/report/Research_Methods/MauBaoCao_Latex_Base/chuong2.tex`.
- Quy ước viết: `docs/Project/Main/Rules/Research Methods/report_writing_conventions.md`.
- Văn phong trình bày kết quả: `docs/Project/Main/report/Research_Methods/References/MAIVANTRONGNGHIA_MIT26206.pdf`, Chương 2 (trang 8–20 của tài liệu) và phần kết quả/kết luận. Học cách đặt đoạn dẫn trước bảng, đoạn giải thích sau bảng, bảng tự đánh giá và đoạn hạn chế; không chép nội dung triều cường hay thông số của tài liệu đó.
- Slide: `docs/Project/Main/Presentation/Slides/PPNCKH_DeCuong_15slides_Self-Adjustion.pptx`, phần phụ lục, dùng để tham khảo cách tách ý và trình bày chi tiết. Nhiều số trong slide đã lỗi thời, chỉ dùng làm tham chiếu cách diễn đạt.
- Kế hoạch và dữ liệu nền: `docs/Project/Plans`, `docs/Project/Main/MetErrors`, `docs/Project/Plans/Research/00_QUICKSTART.md`, `01_De_tai_va_Ke_hoach.md`, `02_Nguon_du_lieu_va_URL.md`, `03_Tai_lieu_tham_khao.md`, `04_Ma_tran_tong_quan_5_cot.md`, `05_Ke_hoach_thuc_nghiem.md`, `05B_Ma_tran_tieu_chi_thiet_ke.md`, `05C_Baseline_3_tang_DSRM.md`, `06_Du_phong_va_phuong_an_B.md`, `07_Gap_3_phan_Known_CriticalGap_Proposed.md`, `08_Tao_tac_SLI_va_giao_thuc_audit.md`, thư mục `Implementation`, và `Others/TEMP.md`.

## Cấu trúc bắt buộc

Giữ nguyên tiêu đề chương, thứ tự mục và nhãn sau:

```tex
\chapter{Xác lập nền tảng và ứng dụng công cụ}
\label{ch:chuong2}

\section*{Giới thiệu chương}
\section{Phân tích bài toán tại doanh nghiệp}
\label{sec:bai_toan_dn}
\subsection{Tổng quan doanh nghiệp khảo sát}
\label{subsec:tong_quan_dn}
\subsection{Xác định vấn đề theo khung W5H2}
\label{subsec:w5h2}
\subsection{Phát biểu vấn đề nghiên cứu (Problem Statement)}
\label{subsec:problem_statement}
\section{Ứng dụng công cụ quản lý tài liệu (Mendeley/Zotero)}
\label{sec:cong_cu_tai_lieu}
\subsection{Giới thiệu công cụ và lý do lựa chọn}
\label{subsec:gioi_thieu_cong_cu}
\subsection{Minh chứng sử dụng công cụ (ảnh màn hình)}
\label{subsec:minh_chung_cong_cu}
\section{Ma trận tổng hợp tài liệu (Synthesis Matrix)}
\label{sec:synthesis}
\subsection{Tiêu chí chọn lọc và đánh giá độ tin cậy, xếp hạng bài báo}
\label{subsec:tieu_chi_chon_bai}
\subsection{Ma trận tổng hợp 5 bài báo}
\label{subsec:ma_tran}
\subsection{Phân tích khoảng trống nghiên cứu (Research Gap)}
\label{subsec:research_gap}
\section{Tổng kết chương 2}
\label{sec:tong_ket_c2}
```

Giữ `\section*` mở đầu. Không thêm mục con mới. Không đổi tên mục. Không đổi nhãn. Không thêm bảng/hình mới vào Chương 2. Không xóa bảng/hình hiện có.

## Khóa liên kết chéo và trích dẫn

- Danh sách nhãn Chương 2 phải giữ nguyên cả ở dạng định nghĩa và dạng trích dẫn: `ch:chuong2`, `sec:bai_toan_dn`, `subsec:tong_quan_dn`, `subsec:w5h2`, `subsec:problem_statement`, `sec:cong_cu_tai_lieu`, `subsec:gioi_thieu_cong_cu`, `subsec:minh_chung_cong_cu`, `sec:synthesis`, `subsec:tieu_chi_chon_bai`, `subsec:ma_tran`, `subsec:research_gap`, `sec:tong_ket_c2`, `tab:thong_tin_dn`, `tab:w5h2`, `fig:mendeley`, `fig:zotero_tag`, `fig:zotero_metadata`, `fig:zotero_ieee`, `tab:danh_gia_xep_hang`, `fig:minh_chung_xep_hang`, `tab:synthesis_matrix`.
- Không dùng lại nhãn Chương 2 cho đối tượng khác. Không dời nhãn sang bảng/hình/mục khác. Không xóa `ef{}` cũ trong Chương 3 hay `tomtat.tex`. Không sửa chương khác để “bù” liên kết mất.
- Mọi câu dẫn cũ phải tiếp tục trỏ đúng đối tượng sau khi viết lại. Giữ nguyên cụm dẫn liên quan đến `subsec:problem_statement` và `subsec:research_gap`, vì Chương 3 và Tóm tắt dùng hai nhãn này để nối nội dung.
- Không đổi số thứ tự mục trong văn xuôi nếu làm vậy làm lệch diễn giải các `ef{}` hiện có. `subsec:problem_statement` phải vẫn là Phát biểu vấn đề nghiên cứu; `subsec:research_gap` phải vẫn là Research Gap. Nội dung ở hai mục này có thể làm rõ nhưng không đổi vai trò.
- Không đổi thứ tự trích dẫn trong danh mục tài liệu. Giữ vị trí dòng [5] của `harper2015movielens` trong `tab:danh_gia_xep_hang` và `tab:synthesis_matrix`. Cấm xóa, chèn hoặc sắp xếp lại mục `\cite` khi đang viết lại hai bảng này.
- Giữ bộ `10` bài nghiên cứu + `1` tài liệu dữ liệu. Giữ caption hai bảng nói rõ mười bài cộng một tài liệu dữ liệu. Không đổi thành năm bài dù báo cáo tham khảo dùng năm bài.
- Sau mỗi lần sửa, chạy tìm kiếm toàn bộ `.tex` trong `MauBaoCao_Latex_Test` cho từng nhãn ở danh sách trên. Kết quả phải có đúng định nghĩa trong `chuong2.tex` và mọi `ef{}` ngoài Chương 2 vẫn giải đúng.
- Compile Test và kiểm tra log không có `There were undefined references`, `Reference ... undefined`, `Multiply defined label`, hoặc dòng `??` trong phần cross-reference. Mở PDF kiểm tra các liên kết từ Chương 3 và Tóm tắt vẫn tới mục 2.1.3 và 2.3.3.

## Yêu cầu nội dung theo từng mục

### Giới thiệu chương

- 1 đoạn, khoảng 5–7 câu.
- Nối Chương 1 sang Chương 2: khung phương pháp luận được áp dụng vào bài toán thực tế, sau đó mới xác lập khoảng trống từ tài liệu.
- Nêu ba trụ của chương: phân tích bài toán, quản lý tài liệu, tổng hợp tài liệu. Không nêu kết quả thực nghiệm chi tiết của Chương 3.

### 2.1.1 Tổng quan doanh nghiệp khảo sát

- Giữ `tab:thong_tin_dn`. Không bịa tên công ty, ngành, quy mô hay liên hệ.
- Nếu thông tin tổ chức không có nguồn kiểm chứng, diễn đạt ở mức “bối cảnh khảo sát” hoặc “tổ chức khảo sát” và nói rõ phạm vi dữ liệu công khai được dùng.
- Dẫn vào bảng bằng 1 câu preceding trực tiếp. Sau bảng, 1 đoạn giải thích bảng đang mô tả bối cảnh dữ liệu, không phải kết quả mô hình.
- Có thể nêu dataset theo giá trị đã kiểm chứng: `25.000.095` tương tác, `162.541` người dùng, `59.047` item, mốc thời gian `1995-01-09` đến `2019-11-21`. Đây là dữ liệu nền, không phải “doanh nghiệp” tự đặt tên.

### 2.1.2 Xác định vấn đề theo khung W5H2

- Giữ `tab:w5h2`. W5H2 gồm bảy câu hỏi: What, Who, Where, When, Why, How, How much/How many theo cách hiện có trong bảng; không rút thành sáu.
- Trước bảng: 1 câu nói khung dùng để khóa phạm vi bài toán trước khi chọn mô hình.
- Sau bảng: 1 đoạn giải thích từng nhóm câu hỏi. Làm rõ “Why” trả lời vì sao split sai gây rò rỉ, còn “How much” nối với chỉ số đánh giá. Không dùng số liệu cũ của slide ở mục này.
- Dùng `MostPopular`, `Random`, `ALS`, `ItemKNN`, `SASRec + CE` đúng tên; không Việt hóa tên mô hình.

### 2.1.3 Phát biểu vấn đề nghiên cứu

- 2–3 đoạn ngắn.
- Đoạn 1: nối W5H2 với câu hỏi nghiên cứu: đánh giá đúng trong thiết lập xếp hạng khi tách dữ liệu theo thời gian/LOO, tránh kết quả bị đẩy bởi tương tác phổ biến hoặc rò rỉ.
- Đoạn 2: nêu chuỗi dữ liệu – thông tin – tri thức – trí tuệ (DIKW) và SLI/giao thức audit như khung kiểm chứng, không viết dạng chỉ dẫn nội bộ.
- Đoạn 3: nêu đầu ra của chương là khoảng trống nghiên cứu, để Chương 3 triển khai; không chép phần giải pháp hay kết luận.

### 2.2.1 Giới thiệu công cụ và lý do lựa chọn

- 2 đoạn.
- Đoạn 1: Mendeley dùng để tìm và đọc tài liệu; Zotero dùng để lưu trữ, gắn tag, chuẩn metadata và xuất trích dẫn IEEE.
- Đoạn 2: lý do chọn: một nguồn danh mục duy nhất, có tag theo chủ đề, có metadata kiểm chứng được, xuất trích dẫn nhất quán. Không viết đường dẫn tệp, tên script hay thao tác nội bộ.
- Giữ danh mục `10` bài báo + `1` bộ dữ liệu theo quy ước của đề tài; không đổi thành `14 bài` hay `16 tài liệu` của tài liệu tham khảo.

### 2.2.2 Minh chứng sử dụng công cụ

- Giữ bốn ảnh: `fig:mendeley`, `fig:zotero_tag`, `fig:zotero_metadata`, `fig:zotero_ieee`, đúng thứ tự hiện có.
- Mỗi ảnh có 1 câu dẫn trước ảnh và 1–2 câu giải thích sau ảnh. Dùng cấu trúc lặp lại cho bốn ảnh; không viết bốn đoạn kiểu khác nhau.
- Nội dung giải thích tập trung vào vai trò quản lý: tìm nguồn, phân nhóm bằng tag, kiểm tra metadata, xuất IEEE. Không mô tả thao tác click chuột hay tên file máy tính.
- Kiểm tra ảnh có tồn tại trong `MauBaoCao_Latex_Test/figures`, `\ref{}` trỏ đúng nhãn, `\FloatBarrier` sau mỗi nhóm ảnh theo quy ước.

### 2.3.1 Tiêu chí chọn lọc và đánh giá độ tin cậy, xếp hạng bài báo

- Giữ `tab:danh_gia_xep_hang` và `fig:minh_chung_xep_hang`.
- Trước bảng: 1 đoạn nêu tiêu chí chọn lọc và xếp hạng. Với RecSys '20 giữ `CORE2020 B; CORE2023 xếp A`. Không tự nâng lên `CORE A` nói chung.
- Sau bảng: 1 đoạn đọc bảng theo nhóm xếp hạng, kèm ví dụ minh chứng bằng hình. Không đưa ra con số mới ngoài bảng.
- Hình dùng làm minh chứng trực quan cho bảng; không coi hình là kết quả thực nghiệm của đề tài.

### 2.3.2 Ma trận tổng hợp 5 bài báo

- Giữ `tab:synthesis_matrix`, đúng năm bài. Không thêm bài thứ sáu.
- Trước bảng: 1 câu nói ma trận dùng năm chiều của đề tài; các ô trong bảng ghi tên phương pháp chuẩn, không ghi thuật ngữ tự đặt.
- Sau bảng: 1 đoạn gộp theo nhóm phương pháp. Dùng `1 seed`, `seed 42`, `local[4]` khi nói cấu hình thử nghiệm của đề tài. Không dùng `3+ seed`.
- Bảng này là tổng hợp tài liệu. Không chèn bảng kết quả NDCG, thời gian chạy hay kiểm định vào đây.

### 2.3.3 Phân tích khoảng trống nghiên cứu

- Giữ `subsec:research_gap`.
- Viết 2–3 đoạn, cấu trúc Known – Critical Gap – Proposed theo các kế hoạch nghiên cứu hiện có.
- Known: gì đã có trong năm bài. Critical Gap: thiết lập đánh giá chưa xử lý đúng rò rỉ theo thời gian/LOO và thiếu đối chiếu có kiểm soát giữa các baseline. Proposed: hướng của đề tài ở mức nguyên tắc, không đi vào kiến trúc/tham số của Chương 3.
- Dùng thẳng các tên chuẩn: `MostPopular`, `Random`, `ALS`, `ItemKNN`, `SASRec + CE`; `R/T/LOO`, `CD`, `kiểm định hậu kiểm Nemenyi`, `khác biệt có ý nghĩa thống kê`.
- Không viết “serendipity chưa đo” nói chung. Nếu nhắc, nói đúng phạm vi: định nghĩa hẹp của `serendipity@10` đã đo; định nghĩa đầy đủ theo bài giảng với mô hình nguyên thuỷ chưa đo.

### 2.4 Tổng kết chương 2

- Giữ `sec:tong_ket_c2`, viết lại đoạn tóm tắt cuối chương.
- 1 đoạn, 5–7 câu, đi theo thứ tự mục 2.1 → 2.2 → 2.3.
- Câu cuối dẫn sang Chương 3. Không nhắc lại bảng số liệu chi tiết.
- Chuẩn hóa cụm từ cũ: `Nemenyi post-hoc` → `kiểm định hậu kiểm Nemenyi`; `model nguyên thuỷ` → `mô hình nguyên thuỷ`; `dấu vết bộ nhớ liên tục` → không dùng, vì đề tài có hồ sơ chi phí gồm wall/RAM/VRAM/I/O nhưng không có bản ghi bộ nhớ liên tục.

## Số liệu được phép dùng khi cần minh chứng

Chỉ dùng các giá trị đã kiểm chứng sau; không thay bằng số của slide hay báo cáo tham khảo:

- Dataset: `25.000.095`, `162.541`, `59.047`, `1995-01-09` đến `2019-11-21`.
- SLI tương đối: Random `98,9158%`; temporal/LOO `0%`; LOO toàn cục `99,9988%`.
- ALS NDCG@10: `0,2581 / 0,1332 / 0,0469`.
- Tập người dùng đánh giá: `158.626 / 6.214 / 95.977`.
- Tỷ lệ mẫu: `25,5 / 1,65 / 15,4`; ngưỡng `1,2`.
- Nemenyi: `CD = 0,0663`; Random khác ba nhóm còn lại; ba nhóm còn lại không khác biệt có ý nghĩa thống kê.
- Thời gian CPU: `15,3 / 111,1 / 286,7 / 499,7` giây; SASRec + CE `1.269,70` giây trên RTX 4050 Laptop 6 GB; hai tập người dùng khác nhau, không đặt cạnh nhau như cùng một bảng so sánh.
- Cấu hình: `seed 42`, `local[4]`, `1 seed`.

Các số này chỉ đưa vào Chương 2 khi cần giải thích W5H2, Problem Statement hoặc Research Gap. Phần lớn số liệu thuộc Chương 3; không biến Chương 2 thành chương kết quả.

## Cấm số liệu và cách diễn đạt cũ

Không dùng: `0,2584`, `0,1364`, `0,0474`, `158.688`, `6.219`, `96.003`, `0,0163`, `0,0188`, `0,0067`, `3+ seed`, `Không dùng GPU`, `Bộ nhớ chưa đo` nói chung, `0,2556`, `0,0467`, `96,1%`, `3 seed`, `2 baseline`, `30k`, `14 bài`, `16 tài liệu`.

Không viết cú pháp LaTeX thô trong văn xuôi. Không dùng từ nội bộ như `trong repo`, `file`, `script`, `artifact`, `đường dẫn`, tên thư mục. Không dịch tên mô hình, metric, phần cứng. Giữ `CPU`, `GPU`, `VRAM`, `NDCG`, `LOO`, `Random`, `MostPopular`, `ALS`, `ItemKNN`, `SASRec + CE`, `Mendeley`, `Zotero`, `IEEE`.

## Quy ước trình bày

- Mỗi bảng/hình có câu dẫn ngay trước float. Mỗi bảng/hình có ít nhất một đoạn giải thích ngắn sau float.
- Đặt `\FloatBarrier` sau mỗi float hoặc nhóm float theo quy ước hiện có.
- Mọi `\ref{}` phải có nhãn tương ứng. Kiểm tra thứ tự xuất hiện của bảng/hình trong PDF sau khi compile.
- Bảng dài dùng `longtable`; không ép bảng dài vào `table` thông thường.
- Giữ dấu thập phân bằng dấu phẩy theo văn phong hiện có của báo cáo.
- Không thay đổi tiêu đề, nhãn, thứ tự float. Không thêm float mới.

## Quy trình thực hiện

1. Mở `MauBaoCao_Latex_Test/chuong2.tex`. Chỉnh sửa văn xuôi trong khung cấu trúc đã khóa ở trên.
2. Giữ nguyên phần preamble, label và định nghĩa float. Chỉ sửa nội dung nằm giữa các lệnh đã có.
3. Rà soát từng mục theo danh mục “Yêu cầu nội dung”. Ưu tiên sửa các cụm từ lỗi thời ở cuối mục 2.4 trước.
4. Rà soát số liệu theo danh mục “Số liệu được phép” và “Cấm số liệu”. Xóa số slide nếu còn sót.
5. Rà soát phần “Khóa liên kết chéo và trích dẫn”. Đối chiếu danh sách định nghĩa nhãn và danh sách `ef{}` trước và sau sửa; không được mất nhãn nào.
6. Kiểm tra cross-reference và thứ tự float bằng bản compile Test.
7. Compile từng lần một, không chạy song song hai `latexmk`. Nếu lỗi bookmark/aux, xóa tệp phụ rồi compile lại tuần tự.
8. Chỉ sao chép sang `MauBaoCao_Latex_Main` sau khi người dùng xác nhận.

## Tiêu chí nghiệm thu

- Chương 2 Test có đầy đủ mục và nhãn như Base. Không mục nào bị đổi tên hay mất nhãn.
- Bốn ảnh công cụ, ba bảng Chương 2 và một hình minh chứng vẫn hiện đúng, không trùng với float Chương 3 hay Phụ lục.
- Mỗi float có dẫn trước và giải thích sau; PDF không có float bị đẩy qua trang sai hoặc mất thứ tự.
- Không còn cụm từ cấm, số liệu lỗi thời, tên mô hình bị Việt hóa, hay cách nói nội bộ.
- Không còn `huongdan` hoặc đoạn hướng dẫn soạn nháp nào trong thân chương.
- Mọi nhãn Chương 2 còn tồn tại. Mọi `ef{}` trong `chuong3.tex`, `tomtat.tex` và các chương khác vẫn trỏ tới đúng mục/bảng/hình cũ.
- Log compile không có undefined reference, multiply defined label, hoặc mục cross-reference dạng `??`.
- Compile Test: `EXIT=0`, có dòng `Output written on main.xdv`, `git diff --check` trả `DIFF=0`.
- Không thay đổi `MauBaoCao_Latex_Base`, `MauBaoCao_Latex_Main`, các chương ngoài Chương 2. Không commit.
