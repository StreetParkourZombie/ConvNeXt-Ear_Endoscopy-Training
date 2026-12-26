from pathlib import Path

file = Path(r"d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test\chuong3.tex")
lines = file.read_text(encoding="utf-8").splitlines()

# Repair paragraphs collapsed into one physical line by earlier scripts.
fixes = {
    "Kết quả đã chạy gồm bốn nhóm. Các số dưới đây": (
        "\\n\\nBốn nhóm số này trả lời",
        "\\n\nBốn nhóm số này trả lời",
    ),
    "Kết quả đã chạy gồm bốn nhóm. Thứ nhất": (
        "\\n\\n\\subsection{Tác động kinh doanh",
        "\\n\n\\subsection{Tác động kinh doanh",
    ),
}

for i, line in enumerate(lines):
    for prefix, (old, new) in fixes.items():
        if line.startswith(prefix) and old in line:
            lines[i] = line.replace(old, new)

file.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("FIXED_LINES=" + str(len(lines)))

