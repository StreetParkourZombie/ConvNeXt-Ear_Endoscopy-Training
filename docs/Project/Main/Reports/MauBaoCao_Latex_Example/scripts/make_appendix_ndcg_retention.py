"""Build a compact chart of NDCG@10 retention from Random to LOO.

Source values are the verified NDCG@10 figures already used in Chapter 3.
Retention = LOO / Random for each model. This is a derived visualization only;
no new experiment is claimed.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(r"d:\Master Exers\Big Data\Recomendation_System")
DEST = (
    ROOT
    / "docs"
    / "Project"
    / "Main"
    / "report"
    / "Research_Methods"
    / "MauBaoCao_Latex_Test"
    / "figures"
    / "appendix_ndcg_retention.png"
)

MODELS = ["MostPopular", "Random", "ALS", "ItemKNN", "SASRec + CE"]
RANDOM = [0.0852, 0.0003, 0.2581, 0.2679, 0.1570]
LOO = [0.0183, 0.0001, 0.0469, 0.0461, 0.0904]
RETENTION = [loo / ran * 100 for ran, loo in zip(RANDOM, LOO)]

fig, ax = plt.subplots(figsize=(8.4, 4.2), dpi=200)
bars = ax.bar(MODELS, RETENTION, color=["#BAB0AC", "#BAB0AC", "#4C78A8", "#4C78A8", "#F58518"])
ax.set_ylabel("Tỷ lệ giữ lại NDCG@10 từ Random sang LOO (%)")
ax.set_ylim(0, 100)
ax.grid(axis="y", alpha=0.25)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
for bar, value in zip(bars, RETENTION):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        value + 2,
        f"{value:.1f}".replace(".", ","),
        ha="center",
        va="bottom",
        fontsize=9,
    )
fig.subplots_adjust(bottom=0.24)
DEST.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(DEST, bbox_inches="tight")
print(f"SAVED={DEST}")
print(f"RETENTION={[round(v, 4) for v in RETENTION]}")
