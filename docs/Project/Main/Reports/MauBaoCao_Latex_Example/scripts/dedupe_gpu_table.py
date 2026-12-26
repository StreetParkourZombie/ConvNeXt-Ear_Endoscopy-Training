from pathlib import Path

file = Path(r"d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test\chuong3.tex")
text = file.read_text(encoding="utf-8")

lead = "Bảng~\\ref{tab:chiphigpu} ghi phép đo chi phí riêng có cả SASRec."
count = text.count(lead)
if count > 1:
    # Keep first GPU table block only. Cut from the second lead up to the next section/subsection or the stable result paragraph.
    second = text.find(lead, text.find(lead) + 1)
    stop_candidates = [
        text.find("\\subsection{Tác động kinh doanh", second),
        text.find("Kết quả đã chạy gồm bốn nhóm.", second),
    ]
    stop = min([p for p in stop_candidates if p > second], default=-1)
    if stop > second:
        text = text[:second] + text[stop:]

text = text.strip() + "\n"
file.write_text(text, encoding="utf-8")
print("BEFORE=" + str(count))
print("AFTER=" + str(text.count(lead)))
print("LABEL_COUNT=" + str(text.count("\\label{tab:chiphigpu}")))
print("LINES=" + str(len(text.splitlines())))

