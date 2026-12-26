from pathlib import Path

file = Path(r"d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test\chuong3.tex")
text = file.read_text(encoding="utf-8")

old = r"""\begin{tabularx}{\textwidth}{|>{\raggedright\arraybackslash}p{4.1cm}|>{\centering\arraybackslash}p{2.4cm}|>{\centering\arraybackslash}p{2.6cm}|>{\raggedright\arraybackslash}p{3.2cm}|}
\hline
\textbf{Cách chia} & \textbf{SLI tương đối} & \textbf{NDCG@10 của ALS} & \textbf{Số người dùng được tính điểm} \\
\hline
Ngẫu nhiên 80/20 & 98,9158\% & 0,2581 & 158.626 \\
\hline
Theo thời gian toàn cục & 0\% & 0,1332 & 6.214 \\
\hline
Để lại tương tác mới nhất & 0\% & 0,0469 & 95.977 \\
\hline
\end{tabularx}"""

new = r"""\begin{tabularx}{\textwidth}{|>{\raggedright\arraybackslash}p{4.1cm}|>{\centering\arraybackslash}p{2.6cm}|>{\centering\arraybackslash}p{2.8cm}|>{\raggedright\arraybackslash}p{4.3cm}|}
\hline
\textbf{Cách chia} & \textbf{SLI tương đối} & \textbf{NDCG@10 của ALS} & \textbf{Số người dùng được tính điểm} \\
\hline
Ngẫu nhiên 80/20 & 98,9158\% & 0,2581 & 158.626 \\
\hline
Theo thời gian toàn cục & 0\% & 0,1332 & 6.214 \\
\hline
Để lại tương tác mới nhất & 0\% & 0,0469 & 95.977 \\
\hline
\end{tabularx}"""

if old in text:
    text = text.replace(old, new)
    print("TABLE37=1")
else:
    print("TABLE37=0")

old2 = "ItemKNN & 499,7 & Đắt nhất trong bốn mô hình cơ sở \\\\"
if old2 in text and "SASRec + CE & 1.269,70 & Chạy riêng" not in text:
    text = text.replace(old2, old2 + "\n\\hline\n" + "SASRec + CE & 1.269,70 & Chạy riêng trên RTX 4050 Laptop 6 GB; không so trực tiếp \\\\")
    print("TABLE11_SASREC=1")
else:
    print("TABLE11_SASREC=0")

text = text.replace("Bảng~\\\\ref{tab:kqchiph}", "Bảng~\\ref{tab:kqchiph}")
text = text.replace("\\\\caption{Tổng thời gian chạy ba cách chia của năm mô hình}", "\\caption{Tổng thời gian chạy ba cách chia của năm mô hình}")

file.write_text(text, encoding="utf-8")
print("LINES=" + str(len(text.splitlines())))

