from pathlib import Path

file = Path(r"d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test\chuong3.tex")
lines = file.read_text(encoding="utf-8").splitlines()

# Remove duplicate first result paragraph that contains literal \n markers.
idx = [i for i, line in enumerate(lines) if line.startswith("Kết quả đã chạy gồm bốn nhóm. Các số dưới đây") and "\\n" in line]
if idx:
    del lines[idx[0]]

# Normalize remaining literal newlines in the result paragraph.
for i, line in enumerate(lines):
    if line.startswith("Kết quả đã chạy gồm bốn nhóm.") and "\\n" in line:
        lines[i] = line.replace("\\n\\n", "\n\n").replace("\\n", "\n")

file.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("RESULT_LINES=" + str(sum(1 for line in lines if line.startswith("Kết quả đã chạy gồm bốn nhóm."))))
print("LITERAL_N=" + str(sum(1 for line in lines if line.startswith("Kết quả đã chạy gồm bốn nhóm.") and "\\n" in line)))

