from pathlib import Path

file = Path(r"d:\Master Exers\Big Data\Recomendation_System\docs\Project\Main\report\Research_Methods\MauBaoCao_Latex_Test\chuong3.tex")
lines = file.read_text(encoding="utf-8").splitlines()
for i, line in enumerate(lines):
    if "trên Spark''" in line and "nền tảng xử lý dữ liệu lớn của đề tài" in line:
        lines[i] = line.replace(
            "Cụm ``trên Spark'' là nền tảng xử lý dữ liệu lớn của đề tài.",
            "Cụm ``trên Spark'' nêu nền tảng xử lý dữ liệu lớn.",
        )
        print("FIXED_LINE=" + str(i + 1))
file.write_text("\n".join(lines) + "\n", encoding="utf-8")

