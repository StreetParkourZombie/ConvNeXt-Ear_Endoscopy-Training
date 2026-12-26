from pathlib import Path

FILE = Path(
    r"d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test\chuong3.tex"
)
text = FILE.read_text(encoding="utf-8")

old = "Bảng~\\ref{tab:kqxephangnemenyi} tóm tắt hạng trung bình của bốn mô hình trong từng cách chia và kết luận kiểm định hậu định. Khoảng cách tới nghĩa là 0,0663 hạng trung bình. Random khác có nghĩa với ba mô hình còn lại ở cả ba cách chia; ALS và ItemKNN không khác có nghĩa, dù ngôi đầu đổi chỗ giữa hai mô hình này."
new = old + " SASRec không nằm trong bảng này vì tập người dùng được tính điểm của nó khác với bốn mô hình kia; đưa SASRec vào cùng phép thử sẽ tạo ra cặp so sánh không chung mẫu."
if old in text:
    text = text.replace(old, new)
    print("LEAD_NEMENYI=1")
else:
    print("LEAD_NEMENYI=0")

anchor = "Bảng~\\ref{tab:kqxephangnemenyi} tóm tắt"
full_block = r"""Bảng~\ref{tab:kqdaydu} mở rộng bảng chất lượng sang cả đối chuẩn mô hình chuỗi. Ba cột điểm theo thứ tự ngẫu nhiên, theo thời gian và để lại tương tác cuối; ký hiệu t/g/c được dùng để giữ bảng vừa trang. SASRec + CE được giữ như đối chuẩn SOTA, không phải mô hình thắng.

\begin{table}[htpb]
\centering
\caption{Kết quả chất lượng đầy đủ của năm mô hình trên ba cách chia}
\label{tab:kqdaydu}
\renewcommand{\arraystretch}{1.15}
\setlength{\tabcolsep}{3pt}
{\fontsize{10}{12}\selectfont
\begin{tabularx}{\textwidth}{|>{\raggedright\arraybackslash}p{2.4cm}|X|X|X|X|}
\hline
\textbf{Mô hình} & \textbf{NDCG t/g/c} & \textbf{MRR t/g/c} & \textbf{Coverage t/g/c} & \textbf{Diversity t/g/c} \\
\hline
ItemKNN & 0,2679 / 0,1409 / 0,0461 & 0,4604 / 0,2644 / 0,0330 & 0,036 / 0,016 / 0,028 & 0,788 / 0,792 / 0,789 \\
\hline
ALS & 0,2581 / 0,1332 / 0,0469 & 0,4342 / 0,2491 / 0,0328 & 0,042 / 0,058 / 0,047 & 0,744 / 0,735 / 0,747 \\
\hline
SASRec + CE & 0,1570 / 0,1596 / 0,0904 & 0,2979 / 0,3041 / 0,0672 & 0,102 / 0,073 / 0,089 & 0,719 / 0,756 / 0,722 \\
\hline
MostPopular & 0,0852 / 0,0455 / 0,0183 & 0,1751 / 0,0964 / 0,0123 & 0,0002 / 0,0003 / 0,0002 & 0,765 / 0,788 / 0,765 \\
\hline
Random & 0,0003 / 0,0009 / 0,0001 & 0,0009 / 0,0023 / 0,0001 & --- & 0,841 / 0,830 / 0,840 \\
\hline
\end{tabularx}
}
\end{table}

\FloatBarrier

"""
if anchor in text and "tab:kqdaydu" not in text:
    text = text.replace(anchor, full_block + anchor, 1)
    print("FULL_TABLE=1")
else:
    print("FULL_TABLE=0")

anchor2 = "Bảng~\\ref{tab:kqchiph} ghi tổng thời gian"
paired_block = r"""Bảng~\ref{tab:capboisanh} trích mười cặp kiểm định đại diện từ phụ lục slide. Các cặp có SASRec chỉ dùng khi hai mô hình cùng chung số người dùng đánh giá; cặp ALS và ItemKNN ở cách để lại tương tác cuối có CI chứa 0, nên không được đọc là khác biệt có nghĩa.

\begin{table}[htpb]
\centering
\caption{Mười cặp kiểm định đại diện có đối chuẩn SOTA}
\label{tab:capboisanh}
\renewcommand{\arraystretch}{1.1}
\setlength{\tabcolsep}{2.5pt}
{\fontsize{9}{11}\selectfont
\begin{tabularx}{\textwidth}{|>{\raggedright\arraybackslash}p{3.2cm}|>{\centering\arraybackslash}p{1.5cm}|>{\centering\arraybackslash}p{1.8cm}|X|>{\centering\arraybackslash}p{1.2cm}|}
\hline
\textbf{Cặp} & \textbf{n} & \textbf{p} & \textbf{Khoảng 95\%} & \textbf{r} \\
\hline
random: ALS -- Pop & 158.626 & < 1e-300 & 0,1718 ... 0,1740 & 0,696 \\
\hline
random: ALS -- Random & 158.626 & < 1e-300 & 0,2567 ... 0,2589 & 0,999 \\
\hline
random: ALS -- KNN & 158.626 & 2,84e-60 & -0,0109 ... -0,0089 & -0,030 \\
\hline
random: SASRec -- ALS & 158.472 & < 1e-300 & -0,1025 ... -0,1001 & -0,374 \\
\hline
random: SASRec -- Random & 158.472 & < 1e-300 & 0,1558 ... 0,1575 & 0,996 \\
\hline
temporal: ALS -- Pop & 6.214 & 1,12e-297 & 0,0833 ... 0,0924 & 0,646 \\
\hline
temporal: ALS -- KNN & 6.214 & 0,00301 & -0,0118 ... -0,0036 & -0,016 \\
\hline
LOO: ALS -- Pop & 95.977 & < 1e-300 & 0,0276 ... 0,0297 & 0,531 \\
\hline
LOO: ALS -- KNN & 95.977 & 0,153 & -0,0003 ... 0,0018 & 0,005 \\
\hline
LOO: SASRec -- ALS & 95.938 & < 1e-300 & 0,0420 ... 0,0450 & 0,400 \\
\hline
\end{tabularx}
}
\end{table}

\FloatBarrier

"""
if anchor2 in text and "tab:capboisanh" not in text:
    text = text.replace(anchor2, paired_block + anchor2, 1)
    print("PAIRED_TABLE=1")
else:
    print("PAIRED_TABLE=0")

anchor3 = "\\FloatBarrier\n\nSản phẩm đầu ra gồm"
gpu_block = r"""Bảng~\ref{tab:chiphigpu} ghi phép đo chi phí riêng có cả SASRec. Đây là benchmark riêng trên cùng RTX 4050 Laptop 6 GB, nên các dòng trong bảng này so được với nhau nhưng không so trực tiếp với bảng thời gian CPU ở trên.

\begin{table}[htpb]
\centering
\caption{Chi phí riêng của năm mô hình trên RTX 4050 Laptop 6 GB}
\label{tab:chiphigpu}
\renewcommand{\arraystretch}{1.15}
\setlength{\tabcolsep}{3pt}
{\fontsize{10}{12}\selectfont
\begin{tabularx}{\textwidth}{|>{\raggedright\arraybackslash}p{2.7cm}|>{\centering\arraybackslash}p{2.0cm}|>{\centering\arraybackslash}p{2.0cm}|>{\centering\arraybackslash}p{2.1cm}|X|}
\hline
\textbf{Mô hình} & \textbf{Tổng 3 split (s)} & \textbf{RAM max (MB)} & \textbf{VRAM max (MiB)} & \textbf{Đọc / ghi đĩa (MB)} \\
\hline
MostPopular & 0,91 & 2.878,88 & 2.111,30 & 0,00 / 0,02 \\
\hline
Random & 441,11 & 2.287,23 & 2.110,90 & 2.259,58 / 467,68 \\
\hline
ALS & 382,73 & 2.297,17 & 2.481,19 & 214,28 / 497,87 \\
\hline
ItemKNN & 1.204,83 & 10.543,03 & 2.176,82 & 3.042,71 / 1.800,45 \\
\hline
SASRec + CE & 1.269,70 & 10.722,14 & 2.119,20 & 823,06 / 1.377,34 \\
\hline
\end{tabularx}
}
\end{table}

\FloatBarrier

"""
if anchor3 in text and "tab:chiphigpu" not in text:
    text = text.replace(anchor3, gpu_block + anchor3, 1)
    print("GPU_TABLE=1")
else:
    print("GPU_TABLE=0")

FILE.write_text(text, encoding="utf-8")
print("LINES=" + str(len(text.splitlines())))
