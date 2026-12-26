from pathlib import Path

file = Path(r"d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test\chuong3.tex")
lines = file.read_text(encoding="utf-8").splitlines()

idx = [i for i, line in enumerate(lines) if line.startswith("Kết quả đã chạy gồm bốn nhóm.")]
if len(idx) > 1:
    # Keep the longer paragraph with the protocol sentence; remove the shorter later duplicate.
    keep = max(idx, key=lambda i: len(lines[i]))
    drop = [i for i in idx if i != keep]
    for i in sorted(drop, reverse=True):
        del lines[i]

file.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("RESULT_LINES=" + str(sum(1 for line in lines if line.startswith("Kết quả đã chạy gồm bốn nhóm."))))
print("LINES=" + str(len(lines)))

