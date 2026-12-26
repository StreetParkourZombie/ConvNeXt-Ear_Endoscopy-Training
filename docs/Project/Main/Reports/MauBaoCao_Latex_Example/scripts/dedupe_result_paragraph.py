from pathlib import Path

file = Path(r"d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test\chuong3.tex")
lines = file.read_text(encoding="utf-8").splitlines()

# Remove the second duplicated "Kết quả đã chạy gồm bốn nhóm." paragraph.
indices = [i for i, line in enumerate(lines) if line.startswith("Kết quả đã chạy gồm bốn nhóm.")]
if len(indices) > 1:
    start = indices[1]
    stop = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("Bốn nhóm số này trả lời")), None)
    if stop is not None:
        del lines[start:stop]

file.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("RESULT_DUP=" + str(sum(1 for line in lines if line.startswith("Kết quả đã chạy gồm bốn nhóm."))))
print("LINES=" + str(len(lines)))

