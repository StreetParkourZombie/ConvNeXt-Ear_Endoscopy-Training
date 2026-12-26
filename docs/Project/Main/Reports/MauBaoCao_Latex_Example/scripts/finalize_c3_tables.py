from pathlib import Path

root = Path(r"d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test")
tex = root / "chuong3.tex"
text = tex.read_text(encoding="utf-8")

dup = " SASRec không nằm trong bảng này vì tập người dùng được tính điểm của nó khác với bốn mô hình kia; đưa SASRec vào cùng phép thử sẽ tạo ra cặp so sánh không chung mẫu."
while dup + dup in text:
    text = text.replace(dup + dup, dup)

if "tab:chiphigpu" not in text:
    anchor = "\\FloatBarrier\n\nSản phẩm đầu ra gồm"
    gpu_block = r"""Bảng~\ref{tab:chiphigpu} ghi phép đo chi phí riêng có cả SASRec. Đây là benchmark riêng trên cùng RTX 4050 Laptop 6 GB, nên các dòng trong bảng này so được với nhau nhưng không so trực tiếp với bảng thời gian CPU ở trên.

\begin{table}[htpb]
\centering
\caption{Chi phí riêng của năm mô hình trên RTX 4050 Laptop 6 GB}
\label{tab:chiphigpu}
\renewcommand{\arraystretch}{1.15}
\setlength{\tabcolsep}{3pt}
{\fontsize{9}{11}\selectfont
\begin{tabularx}{\textwidth}{|>{\raggedright\arraybackslash}p{2.4cm}|>{\centering\arraybackslash}p{1.8cm}|>{\centering\arraybackslash}p{1.8cm}|>{\centering\arraybackslash}p{1.9cm}|X|}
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
    if anchor in text:
        text = text.replace(anchor, gpu_block + anchor, 1)

tex.write_text(text, encoding="utf-8")
print("DUP_COUNT=" + str(text.count(dup)))
print("GPU_TABLE=" + str("tab:chiphigpu" in text))
print("LINES=" + str(len(text.splitlines())))
