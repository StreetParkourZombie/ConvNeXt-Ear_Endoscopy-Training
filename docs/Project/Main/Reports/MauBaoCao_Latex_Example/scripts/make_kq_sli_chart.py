import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(r"d:\Master Exers\Big Data\Recomendation_System")
SOURCE = ROOT / "docs" / "Project" / "Main" / "Presentation" / "Slides" / "audit_report.json"
DEST = (
    ROOT
    / "docs"
    / "Project"
    / "Main"
    / "report"
    / "Research_Methods"
    / "MauBaoCao_Latex_Test"
    / "figures"
    / "kq_sli_split.png"
)

data = json.loads(SOURCE.read_text(encoding="utf-8"))
splits = data["splits"]
labels = ["Ngẫu nhiên\n80/20", "Theo thời\ngian", "Để lại tương\ntác cuối"]
global_sli = [row["sli_global_pct"] for row in splits]
relative_sli = [row["sli_user_pct"] for row in splits]
eval_users = [row["eval_users"] for row in splits]

x = [i - 0.18 for i in range(len(labels))]
x_right = [i + 0.18 for i in range(len(labels))]
x_center = list(range(len(labels)))
fig, ax = plt.subplots(figsize=(8.2, 4.2), dpi=200)
bars_global = ax.bar(x, global_sli, 0.36, label="Toàn cục", color="#9BD37B")
bars_relative = ax.bar(
    x_right, relative_sli, 0.36, label="Tương đối theo người dùng", color="#F58518"
)
ax.set_ylabel("Tỷ lệ rò rỉ trong tập đánh giá (%)")
ax.set_ylim(0, 105)
ax.set_xticks(x_center)
ax.set_xticklabels(labels, fontsize=9)
ax.legend(loc="upper center", ncol=2, fontsize=9)
ax.grid(axis="y", alpha=0.25)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

for bars in (bars_global, bars_relative):
    for bar in bars:
        value = float(bar.get_height())
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + 1.5,
            f"{value:.2f}".replace(".", ","),
            ha="center",
            va="bottom",
            fontsize=8,
        )

ax2 = ax.twinx()
ax2.plot(
    x_center,
    eval_users,
    marker="o",
    color="#B22222",
    linewidth=1.6,
    label="Số người dùng được tính điểm",
)
ax2.set_ylabel("Số người dùng", color="#B22222")
ax2.tick_params(axis="y", labelcolor="#B22222")
ax2.set_ylim(0, max(eval_users) * 1.25)
ax2.spines["top"].set_visible(False)
for i, value in enumerate(eval_users):
    ax2.text(
        i,
        value + max(eval_users) * 0.04,
        f"{value:,}".replace(",", "."),
        ha="center",
        va="bottom",
        color="#B22222",
        fontsize=8,
    )

handles1, labels1 = ax.get_legend_handles_labels()
handles2, labels2 = ax2.get_legend_handles_labels()
ax.legend(handles1 + handles2, labels1 + labels2, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=3, fontsize=8)
fig.subplots_adjust(top=0.80)
DEST.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(DEST, bbox_inches="tight")
print(f"SAVED={DEST}")
print(f"VALUES_GLOBAL={global_sli}")
print(f"VALUES_RELATIVE={relative_sli}")
print(f"EVAL_USERS={eval_users}")
