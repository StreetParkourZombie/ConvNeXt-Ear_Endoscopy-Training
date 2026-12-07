# -*- coding: utf-8 -*-
"""Generate detailed UNet-style architecture figures for models A-G.

Outputs PNG/SVG to logs/figures. Run from project root:
  .venv\Scripts\python.exe scripts/generate_architecture_figures.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "logs" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#1A365D"
BLUE = "#4F81BD"
LIGHT_BLUE = "#9EC5E8"
TEAL = "#17A2B8"
GREEN = "#4F9D69"
PURPLE = "#7C3AED"
RED = "#DC2626"
AMBER = "#F59E0B"
GRAY = "#64748B"
WHITE = "#FFFFFF"


def block3d(ax, x, y, w=1.0, h=1.4, d=0.18, color=BLUE, label="", fontsize=8.5):
    """Draw a UNet-style 3D block."""
    top = "#BBD7F0"
    side = "#2F5D8A"
    ax.add_patch(Rectangle((x, y), w, h, facecolor=color, edgecolor=NAVY,
                           linewidth=1.0, zorder=3))
    ax.add_patch(Polygon([(x, y + h), (x + d, y + h + d),
                          (x + w + d, y + h + d), (x + w, y + h)],
                         closed=True, facecolor=top, edgecolor=NAVY,
                         linewidth=0.8, zorder=2))
    ax.add_patch(Polygon([(x + w, y), (x + w + d, y + d),
                          (x + w + d, y + h + d), (x + w, y + h)],
                         closed=True, facecolor=side, edgecolor=NAVY,
                         linewidth=0.8, zorder=2))
    if label:
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
                fontsize=fontsize, color=WHITE, zorder=4, linespacing=1.2)


def small_block(ax, x, y, text, color=PURPLE, w=1.15, h=0.65):
    block3d(ax, x, y, w=w, h=h, d=0.12, color=color, label=text, fontsize=8)


def arrow(ax, x1, y1, x2, y2, color=NAVY, dashed=False, lw=1.4,
          style="-|>", rad=0.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2),
                                 arrowstyle=style, mutation_scale=11,
                                 linewidth=lw, linestyle="--" if dashed else "-",
                                 color=color, connectionstyle=f"arc3,rad={rad}",
                                 zorder=5))


def text(ax, x, y, s, color=GRAY, fontsize=8.5, ha="center"):
    ax.text(x, y, s, ha=ha, va="center", fontsize=fontsize, color=color)


def base_figure(title, subtitle, figsize=(13, 5.4)):
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0.2, 5.3)
    ax.axis("off")
    ax.set_title(title, fontsize=15, color=NAVY, fontweight="bold", loc="left", pad=8)
    if subtitle:
        ax.text(0.02, 5.02, subtitle, fontsize=9.5, color=GRAY, va="top")
    return fig, ax


def draw_backbone(ax, v2=False, y=3.0, x0=0.5, gap=1.5, color=BLUE):
    stem_label = "Stem\n4×4 s4\n96"
    stages = [
        ("Stem\n4×4 s4\n96", "56²·96"),
        ("Stage 1\n3 blocks", "56²·96"),
        ("Stage 2\n3 blocks", "28²·192"),
        ("Stage 3\n9 blocks", "14²·384"),
        ("Stage 4\n3 blocks", "7²·768"),
    ]
    blocks = []
    for i, (label, _) in enumerate(stages):
        bx = x0 + i * gap
        block3d(ax, bx, y, w=0.9, h=1.35, color=color, label=label)
        blocks.append((bx, y))
        if i > 0:
            arrow(ax, blocks[i - 1][0] + 0.92, y + 0.67, bx - 0.04, y + 0.67)
    if v2:
        for i in range(5):
            text(ax, x0 + i * gap + 0.45, y - 0.25, "GRN" if i else "LN", color=PURPLE, fontsize=7)
    else:
        for i in range(5):
            text(ax, x0 + i * gap + 0.45, y - 0.25, "LS/DP" if i else "LN", color=TEAL, fontsize=7)
    return blocks


def save(fig, name):
    png = OUT_DIR / f"{name}.png"
    svg = OUT_DIR / f"{name}.svg"
    fig.savefig(png, dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(svg, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("Saved:", png, svg)


def draw_a():
    fig, ax = base_figure("Model A — ConvNeXt-Tiny Baseline",
                          "Stem + 4 stages → GAP → classifier. From scratch.")
    draw_backbone(ax, v2=False, y=2.6, x0=0.7, gap=2.15)
    block3d(ax, 10.9, 2.6, color=TEAL, label="GAP\n768-D")
    arrow(ax, 9.35, 3.27, 10.9, 3.27)
    block3d(ax, 12.0, 2.6, color=GREEN, label="Head\nLinear\n5 lớp")
    arrow(ax, 11.85, 3.27, 12.0, 3.27)
    text(ax, 6.2, 1.0, "Chỉ dùng đặc trưng sâu cuối — mất vị trí chi tiết sau GAP", RED)
    save(fig, "architecture_a_baseline")


def draw_b():
    fig, ax = base_figure("Model B — ConvNeXt-Tiny Concat Fusion",
                          "GAP stage 2/3/4 → LN + Linear 128D → concat 384D → classifier.")
    blocks = draw_backbone(ax, v2=False, y=2.8, x0=0.5, gap=1.55)
    for idx, bx in enumerate((blocks[2][0], blocks[3][0], blocks[4][0]), start=2):
        ax.scatter([bx + 0.95], [3.47], s=15, color=AMBER, zorder=6)
        arrow(ax, bx + 0.95, 3.47, 8.1, 3.9 if idx == 2 else (3.4 if idx == 3 else 2.9),
              color=GRAY, dashed=True)
    small_block(ax, 8.2, 3.5, "P2\n128D", color=BLUE)
    small_block(ax, 8.2, 2.9, "P3\n128D", color=TEAL)
    small_block(ax, 8.2, 2.3, "P4\n128D", color=GREEN)
    block3d(ax, 10.1, 2.7, color=PURPLE, label="Concat\n384D")
    arrow(ax, 9.35, 3.8, 10.1, 3.3)
    arrow(ax, 9.35, 3.2, 10.1, 3.2)
    arrow(ax, 9.35, 2.6, 10.1, 3.1)
    block3d(ax, 11.7, 2.7, color=GREEN, label="Head\n5 lớp")
    arrow(ax, 11.1, 3.4, 11.7, 3.4)
    text(ax, 6.3, 1.0, "Fusion sau GAP: giữ đa tầng nhưng vẫn mất bản đồ không gian", RED)
    save(fig, "architecture_b_concat")


def draw_c():
    fig, ax = base_figure("Model C — ConvNeXt-Tiny Weighted Fusion",
                          "GAP stage 2/3/4 → LN + Linear 128D → softmax weights → weighted sum.")
    blocks = draw_backbone(ax, v2=False, y=2.8, x0=0.5, gap=1.55)
    for idx, bx in enumerate((blocks[2][0], blocks[3][0], blocks[4][0]), start=2):
        arrow(ax, bx + 0.95, 3.47, 8.0, 3.9 if idx == 2 else (3.4 if idx == 3 else 2.9),
              color=GRAY, dashed=True)
    small_block(ax, 8.1, 3.5, "P2\n128D", color=BLUE)
    small_block(ax, 8.1, 2.9, "P3\n128D", color=TEAL)
    small_block(ax, 8.1, 2.3, "P4\n128D", color=GREEN)
    block3d(ax, 9.9, 2.8, color=PURPLE, label="Softmax\nw₂,w₃,w₄")
    arrow(ax, 9.25, 3.8, 9.9, 3.4)
    arrow(ax, 9.25, 3.2, 9.9, 3.2)
    arrow(ax, 9.25, 2.6, 9.9, 3.0)
    block3d(ax, 11.2, 2.8, color=GREEN, label="Σ wᵢhᵢ\nHead\n5 lớp")
    arrow(ax, 10.9, 3.5, 11.2, 3.5)
    text(ax, 6.2, 1.0, "Trọng số học được; trọng số gần đều → các tầng đóng góp tương đương", RED)
    save(fig, "architecture_c_weighted")


def draw_d():
    fig, ax = base_figure("Model D — ConvNeXt-Tiny SGA-Fusion",
                          "Stage 3 → K,V spatial; Stage 4 → Query; cross-attention + gated residual.")
    blocks = draw_backbone(ax, v2=False, y=2.6, x0=0.4, gap=1.55)
    small_block(ax, 7.8, 3.5, "K,V\n196×128", color=TEAL)
    small_block(ax, 7.8, 2.3, "Q\n1×128", color=PURPLE)
    arrow(ax, blocks[3][0] + 0.95, 3.27, 7.8, 3.8, color=GRAY, dashed=True)
    arrow(ax, blocks[4][0] + 0.95, 3.27, 7.8, 2.6, color=GRAY, dashed=True)
    block3d(ax, 9.4, 2.9, color=PURPLE, label="Cross-Attn\nQKᵀ/√d\n→ V")
    arrow(ax, 8.95, 3.8, 9.4, 3.5)
    arrow(ax, 8.95, 2.6, 9.4, 3.1)
    block3d(ax, 11.0, 2.9, color=GREEN, label="Gate\nQ+σ(g)·A")
    arrow(ax, 10.4, 3.6, 11.0, 3.6)
    block3d(ax, 12.2, 2.9, color=BLUE, label="Head\n5 lớp")
    arrow(ax, 12.0, 3.6, 12.2, 3.6)
    text(ax, 6.3, 1.0, "Giữ bản đồ 14×14 của stage 3 → attending vùng tổn thương nhỏ", GREEN)
    save(fig, "architecture_d_sga")


def draw_e():
    fig, ax = base_figure("Model E — ConvNeXt-V2-Tiny Baseline",
                          "Backbone V2 dùng GRN thay LayerScale; GAP → classifier. From scratch.")
    draw_backbone(ax, v2=True, y=2.6, x0=0.7, gap=2.15, color=TEAL)
    block3d(ax, 10.9, 2.6, color=GREEN, label="GAP\n768-D")
    arrow(ax, 9.35, 3.27, 10.9, 3.27)
    block3d(ax, 12.0, 2.6, color=BLUE, label="Head\n5 lớp")
    arrow(ax, 11.85, 3.27, 12.0, 3.27)
    small_block(ax, 10.6, 4.2, "GRN\nchannel competition", color=PURPLE, w=2.0)
    arrow(ax, 11.6, 4.2, 11.6, 4.0, color=PURPLE, dashed=True)
    text(ax, 6.2, 1.0, "Khác V1: GRN tăng cạnh tranh kênh; không dùng pretrained", RED)
    save(fig, "architecture_e_v2_baseline")


def draw_f():
    fig, ax = base_figure("Model F — ConvNeXt-V2 MSF",
                          "V2 + stage-2 skip + stage-3 K/V + stage-4 Q/f4 + learned gate/alpha.")
    blocks = draw_backbone(ax, v2=True, y=2.5, x0=0.3, gap=1.35, color=TEAL)
    small_block(ax, 7.0, 3.8, "f₂\n128D", color=BLUE, w=1.05, h=0.6)
    small_block(ax, 7.0, 2.6, "K,V\n196×128", color=TEAL, w=1.15, h=0.65)
    small_block(ax, 7.0, 1.5, "Q / f₄\n128D", color=PURPLE, w=1.15, h=0.65)
    arrow(ax, blocks[2][0] + 0.92, 3.17, 7.0, 4.1, color=GRAY, dashed=True)
    arrow(ax, blocks[3][0] + 0.92, 3.17, 7.0, 2.9, color=GRAY, dashed=True)
    arrow(ax, blocks[4][0] + 0.92, 3.17, 7.0, 1.8, color=GRAY, dashed=True)
    block3d(ax, 8.6, 2.6, color=PURPLE, label="Cross-Attn\nA = softmax(QKᵀ)·V")
    arrow(ax, 8.15, 2.9, 8.6, 3.1)
    arrow(ax, 8.15, 1.8, 8.6, 2.8)
    block3d(ax, 10.1, 2.6, color=GREEN, label="Gate\nu = Q+σ(g)·A")
    arrow(ax, 9.6, 3.3, 10.1, 3.3)
    block3d(ax, 11.6, 2.6, color=AMBER, label="MSF\nz=LN(u+α·m)\nm=LN(f₂+f₄)")
    arrow(ax, 11.1, 3.3, 11.6, 3.3)
    arrow(ax, 7.5, 4.1, 12.0, 3.4, color=GRAY, dashed=True)
    block3d(ax, 13.0, 2.6, color=BLUE, label="Head\n5 lớp", w=0.75)
    arrow(ax, 12.6, 3.3, 13.0, 3.3)
    text(ax, 6.5, 0.8, "f₂ giữ chi tiết nhỏ; f₄ giữ ngữ nghĩa; alpha tự học mức trộn", GREEN)
    save(fig, "architecture_f_v2_msf")



def draw_g():
    """Model G: dual semantic/texture branches with uncertainty-aware gate."""
    fig, ax = base_figure(
        "Model G — ConvNeXt-Tiny + ResNet-18 Uncertainty Fusion",
        "GAP → LN+Linear+LN+Linear → branch uncertainty → JS-modulated 2-way gate → classifier. From scratch.",
        figsize=(14, 5.8),
    )
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0.2, 5.3)

    block3d(ax, 0.25, 3.15, w=0.75, h=1.25, color=GRAY,
            label="Input\n224²×3", fontsize=8)

    # Semantic track.
    block3d(ax, 1.35, 4.05, w=1.35, h=0.75, color=BLUE,
            label="ConvNeXt-Tiny\n7²×768", fontsize=8)
    block3d(ax, 3.15, 4.05, w=1.65, h=0.75, color=TEAL,
            label="GAP→LN→Linear\nLN→Linear 256D", fontsize=7.6)
    small_block(ax, 5.25, 4.05, "p_sem\nhead", color=BLUE, w=1.25, h=0.55)
    small_block(ax, 6.85, 4.05, "u_sem\n[H,max,margin]", color=PURPLE, w=1.5, h=0.55)

    # Texture track.
    block3d(ax, 1.35, 2.65, w=1.35, h=0.75, color=LIGHT_BLUE,
            label="ResNet-18\n7²×512", fontsize=8)
    block3d(ax, 3.15, 2.65, w=1.65, h=0.75, color=GREEN,
            label="GAP→LN→Linear\nLN→Linear 256D", fontsize=7.6)
    small_block(ax, 5.25, 2.65, "p_tex\nhead", color=GREEN, w=1.25, h=0.55)
    small_block(ax, 6.85, 2.65, "u_tex\n[H,max,margin]", color=PURPLE, w=1.5, h=0.55)

    # Input fan-out.
    arrow(ax, 1.0, 3.78, 1.35, 4.42)
    arrow(ax, 1.0, 3.48, 1.35, 3.02)
    arrow(ax, 2.7, 4.42, 3.15, 4.42)
    arrow(ax, 4.8, 4.42, 5.25, 4.32)
    arrow(ax, 6.5, 4.32, 6.85, 4.32)
    arrow(ax, 2.7, 3.02, 3.15, 3.02)
    arrow(ax, 4.8, 3.02, 5.25, 2.92)
    arrow(ax, 6.5, 2.92, 6.85, 2.92)

    # JS disagreement branch; kept below to avoid overlap with feature tracks.
    small_block(ax, 6.85, 1.45, "JS(p_sem,p_tex)\ndisagreement", color=AMBER, w=1.5, h=0.7)
    arrow(ax, 6.5, 4.05, 6.85, 1.85, color=GRAY, dashed=True)
    arrow(ax, 6.5, 2.65, 7.1, 2.15, color=GRAY, dashed=True)

    # Gate receives features, uncertainty and JS scalar.
    block3d(ax, 8.75, 3.05, w=1.45, h=1.3, color=PURPLE,
            label="Gate MLP\n518→128→2\nsoftmax weights", fontsize=7.8)
    arrow(ax, 4.8, 4.8, 8.75, 4.32, color=GRAY, dashed=True)
    arrow(ax, 4.8, 2.65, 8.75, 3.08, color=GRAY, dashed=True)
    arrow(ax, 8.35, 4.42, 8.75, 4.0)
    arrow(ax, 8.35, 3.02, 8.75, 3.4)
    arrow(ax, 8.35, 1.8, 8.75, 3.2, color=AMBER, dashed=True)

    # Weighted fusion and final head.
    block3d(ax, 10.55, 3.05, w=1.25, h=1.3, color=GREEN,
            label="wSem·fSem\n+wTex·fTex\nLayerNorm", fontsize=7.8)
    arrow(ax, 10.2, 3.7, 10.55, 3.7)
    small_block(ax, 12.05, 3.05, "Head\n5 lớp", color=BLUE, w=0.8, h=1.3)
    arrow(ax, 11.8, 3.7, 12.05, 3.7)

    text(ax, 6.7, 0.55,
         "Gate là thích nghi có trích dẫn từ UAGF; JS modulator là trục cải tiến. Không SE/XGBoost/cross-attention/pretrained.",
         RED, fontsize=8)
    save(fig, "architecture_g_uncertainty_fusion")


def main():
    draw_a()
    draw_b()
    draw_c()
    draw_d()
    draw_e()
    draw_f()
    draw_g()
    print("Done architecture figures.")


if __name__ == "__main__":
    main()
