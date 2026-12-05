from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

from pathlib import Path

import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs" / "Project" / "Main" / "Presentation" / "Slides" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#13294B"
BLUE = "#4F81BD"
BLUE_SIDE = "#2F5E91"
BLUE_TOP = "#7EA9D4"
TEAL = "#3C9E9E"
TEAL_SIDE = "#247575"
TEAL_TOP = "#7FC7C7"
GREEN = "#59A14F"
GREEN_SIDE = "#3B7733"
GREEN_TOP = "#94C98C"
PURPLE = "#8064A2"
PURPLE_SIDE = "#5E457C"
PURPLE_TOP = "#AD98C6"
DOWN = "#E68B2C"
GRAY = "#7A7A7A"
LIGHT = "#F7FAFD"
WHITE = "#FFFFFF"

PALETTE = {
    "blue": (BLUE, BLUE_SIDE, BLUE_TOP),
    "teal": (TEAL, TEAL_SIDE, TEAL_TOP),
    "green": (GREEN, GREEN_SIDE, GREEN_TOP),
    "purple": (PURPLE, PURPLE_SIDE, PURPLE_TOP),
}

Block = tuple[float, float, float, float]


def setup(title: str, subtitle: str):
    fig, ax = plt.subplots(figsize=(13.333333, 7.5), dpi=96)
    fig.patch.set_facecolor(WHITE)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.set_title(title, fontsize=17, color=NAVY, fontweight="bold", loc="left", pad=10)
    ax.text(0.03, 8.62, subtitle, fontsize=10.4, color=GRAY, va="top")
    return fig, ax


def block3d(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str = "",
    color: str = "blue",
    fontsize: float = 8.2,
    d: float = 0.14,
) -> Block:
    face, side, top = PALETTE[color]
    ax.add_patch(
        Polygon(
            [(x + w, y), (x + w + d, y + d), (x + w + d, y + h + d), (x + w, y + h)],
            closed=True,
            facecolor=side,
            edgecolor=NAVY,
            linewidth=0.85,
            zorder=2,
        )
    )
    ax.add_patch(
        Polygon(
            [(x, y + h), (x + d, y + h + d), (x + w + d, y + h + d), (x + w, y + h)],
            closed=True,
            facecolor=top,
            edgecolor=NAVY,
            linewidth=0.85,
            zorder=2,
        )
    )
    ax.add_patch(
        Rectangle(
            (x, y),
            w,
            h,
            facecolor=face,
            edgecolor=NAVY,
            linewidth=0.95,
            zorder=3,
        )
    )
    if label:
        ax.text(
            x + w / 2,
            y + h / 2,
            label,
            ha="center",
            va="center",
            fontsize=fontsize,
            color=WHITE,
            fontweight="bold",
            linespacing=1.0,
            zorder=5,
        )
    return (x, y, w, h)


def panel(ax, x: float, y: float, w: float, h: float) -> None:
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.08,rounding_size=0.14",
            facecolor=LIGHT,
            edgecolor=NAVY,
            linewidth=0.9,
            zorder=1,
        )
    )


def arrow(
    ax,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: str = NAVY,
    dashed: bool = False,
    lw: float = 1.6,
    rad: float = 0.0,
) -> None:
    patch = FancyArrowPatch(
        (x1, y1),
        (x2, y2),
        arrowstyle="-|>",
        mutation_scale=12,
        linewidth=lw,
        linestyle="--" if dashed else "-",
        color=color,
        connectionstyle=f"arc3,rad={rad}",
        zorder=6,
    )
    patch.set_path_effects(
        [
            pe.Stroke(linewidth=lw + 2.2, foreground=WHITE),
            pe.Stroke(linewidth=lw + 1.1, foreground=NAVY),
            pe.Normal(),
        ]
    )
    ax.add_patch(patch)


def mid_y(block: Block) -> float:
    _, y, _, h = block
    return y + h / 2


def edge_point(block: Block, side: str) -> tuple[float, float]:
    x, y, w, h = block
    if side == "left":
        return (x, y + h / 2)
    if side == "right":
        return (x + w, y + h / 2)
    if side == "top":
        return (x + w / 2, y + h)
    return (x + w / 2, y)


def connect(
    ax,
    source: Block,
    target: Block,
    color: str = NAVY,
    dashed: bool = False,
    lw: float = 1.6,
    rad: float = 0.0,
    from_side: str = "right",
    to_side: str = "left",
) -> None:
    x1, y1 = edge_point(source, from_side)
    x2, y2 = edge_point(target, to_side)
    arrow(ax, x1, y1, x2, y2, color=color, dashed=dashed, lw=lw, rad=rad)


def chain(
    ax,
    x: float,
    y: float,
    items: list[tuple[str, float, str, float]],
    gap: float = 0.38,
) -> list[Block]:
    blocks: list[Block] = []
    for label, width, color, height in items:
        blocks.append(block3d(ax, x, y, width, height, label, color=color))
        x += width + gap
    for source, target in zip(blocks, blocks[1:]):
        connect(ax, source, target)
    return blocks


def vertical_backbone(ax, v2: bool = False) -> dict[str, Block]:
    x = 0.55
    w = 1.95
    h = 0.72
    y0 = 7.45
    gap = 1.18
    specs = [
        ("input", "Input", "224×224×3", "blue"),
        ("stem", "Stem", "56×56×96", "teal"),
        ("s1", "Stage 1", "56×56×96", "blue"),
        ("s2", "Stage 2", "28×28×192", "blue"),
        ("s3", "Stage 3", "14×14×384", "blue"),
        ("s4", "Stage 4", "7×7×768", "blue"),
    ]
    blocks: dict[str, Block] = {}
    for i, (key, name, shape, color) in enumerate(specs):
        blocks[key] = block3d(
            ax, x, y0 - i * gap, w, h, f"{name}\n{shape}", color=color
        )
    for source, target in zip(specs, specs[1:]):
        connect(
            ax,
            blocks[source[0]],
            blocks[target[0]],
            color=DOWN,
            from_side="bottom",
            to_side="top",
        )
    if v2:
        ax.text(
            x + w + 0.32,
            y0 + 0.16,
            "V2 backbone: GRN",
            fontsize=8.4,
            color=PURPLE_SIDE,
            fontweight="bold",
        )
    return blocks


def stage_projection_row(ax, stages: dict[str, Block], x: float = 3.75) -> dict[str, Block]:
    specs = [
        ("s2", "GAP + LayerNorm\n192 → 128", "teal"),
        ("s3", "GAP + LayerNorm\n384 → 128", "teal"),
        ("s4", "GAP + LayerNorm\n768 → 128", "teal"),
    ]
    blocks: dict[str, Block] = {}
    for key, label, color in specs:
        y = mid_y(stages[key]) - 0.36
        blocks[key] = block3d(ax, x, y, 2.05, 0.72, label, color=color, fontsize=7.7)
        connect(ax, stages[key], blocks[key], color=GRAY, dashed=True, lw=1.3)
    return blocks


def legend(ax, x: float, y: float) -> None:
    entries = [
        ("Backbone", NAVY, False),
        ("Down path", DOWN, False),
        ("Skip", GRAY, True),
        ("Fusion", GREEN, False),
    ]
    row_h = 0.3
    h = 0.58 + len(entries) * row_h
    w = 3.35
    panel(ax, x, y, w, h)
    ax.text(x + 0.22, y + h - 0.28, "Legend", fontsize=9.2, color=NAVY, fontweight="bold")
    for i, (label, color, dashed) in enumerate(entries):
        yy = y + h - 0.63 - i * row_h
        arrow(ax, x + 0.28, yy, x + 1.05, yy, color=color, dashed=dashed, lw=1.7)
        ax.text(x + 1.2, yy, label, fontsize=7.8, color=NAVY, va="center")


def draw_a() -> None:
    fig, ax = setup(
        "Model A - ConvNeXt V1 Baseline",
        "Final Stage 4 feature + classifier",
    )
    backbone = vertical_backbone(ax)
    head = chain(
        ax,
        4.0,
        1.55,
        [
            ("Global Average Pool\n7×7 → 1×1", 2.45, "teal", 0.72),
            ("Dropout\n0.2", 1.45, "purple", 0.72),
            ("Classifier\n768 → logits", 2.0, "blue", 0.72),
            ("Output", 0.85, "green", 0.56),
        ],
    )
    connect(ax, backbone["s4"], head[0])
    legend(ax, 9.35, 5.95)
    save_figure(fig, "architecture_a_baseline")


def draw_b() -> None:
    fig, ax = setup(
        "Model B - ConvNeXt V1 Multi-Scale Concat",
        "Stage 2 + Stage 3 + Stage 4 concatenation",
    )
    backbone = vertical_backbone(ax)
    projections = stage_projection_row(ax, backbone)
    concat = block3d(
        ax, 6.25, mid_y(projections["s3"]) - 0.45, 1.7, 0.9,
        "Concat\n3×128", color="purple",
    )
    for block in projections.values():
        connect(ax, block, concat, color=GREEN)
    head = chain(
        ax,
        8.35,
        mid_y(concat) - 0.36,
        [
            ("Dropout\n0.2", 1.35, "purple", 0.72),
            ("Classifier\n384 → logits", 2.15, "blue", 0.72),
            ("Output", 0.85, "green", 0.56),
        ],
    )
    connect(ax, concat, head[0])
    legend(ax, 10.05, 6.35)
    save_figure(fig, "architecture_b_concat")


def draw_c() -> None:
    fig, ax = setup(
        "Model C - ConvNeXt V1 Weighted Fusion",
        "Learned weights over Stage 2 + Stage 3 + Stage 4",
    )
    backbone = vertical_backbone(ax)
    projections = stage_projection_row(ax, backbone)
    weights = block3d(
        ax, 6.25, mid_y(projections["s3"]) - 0.45, 1.9, 0.9,
        "Softmax Weights\n3", color="purple",
    )
    weighted = block3d(
        ax, 8.55, mid_y(weights) - 0.45, 1.9, 0.9,
        "Weighted Sum\n128", color="green",
    )
    for block in projections.values():
        connect(ax, block, weights, color=GREEN)
    connect(ax, weights, weighted)
    head = chain(
        ax,
        10.85,
        mid_y(weighted) - 0.36,
        [
            ("Dropout\n0.2", 1.35, "purple", 0.72),
            ("Classifier\n128 → logits", 2.15, "blue", 0.72),
            ("Output", 0.85, "green", 0.56),
        ],
        gap=0.3,
    )
    connect(ax, weighted, head[0])
    legend(ax, 9.9, 6.35)
    save_figure(fig, "architecture_c_weighted")


def draw_d() -> None:
    fig, ax = setup(
        "Model D - ConvNeXt V1 SGA",
        "Stage 3 Key / Value + Stage 4 Query + Residual Gate",
    )
    backbone = vertical_backbone(ax)
    query = block3d(
        ax, 3.5, 2.0, 2.15, 0.72, "Stage 4 Query\nGAP 768 → 128", color="blue",
        fontsize=7.6,
    )
    key_value = block3d(
        ax, 3.5, 5.25, 2.15, 0.72, "Stage 3 Key / Value\n14×14 → 196×128",
        color="teal", fontsize=7.3,
    )
    attention = block3d(
        ax, 5.95, 3.6, 1.9, 0.9, "Cross-Attention\n196 → 128", color="purple"
    )
    gate = block3d(
        ax, 8.15, 3.6, 1.8, 0.9, "Residual Gate\nsigmoid(alpha)", color="green",
        fontsize=7.7,
    )
    fused = block3d(
        ax, 10.25, 3.6, 1.6, 0.9, "Fused Feature\n128", color="green"
    )
    layer_norm = block3d(
        ax, 12.15, 4.85, 1.7, 0.72, "LayerNorm\n128", color="purple",
        fontsize=7.8,
    )
    classifier = block3d(
        ax, 12.15, 3.55, 1.7, 0.82, "Classifier\n128 → 5 classes", color="blue",
        fontsize=7.4,
    )
    output = block3d(
        ax, 12.15, 2.3, 1.7, 0.62, "Output\n5 classes", color="green",
        fontsize=7.6,
    )

    connect(ax, backbone["s4"], query, color=GRAY, dashed=True, lw=1.3)
    connect(ax, backbone["s3"], key_value, color=GRAY, dashed=True, lw=1.3)
    connect(ax, query, attention, color=BLUE)
    connect(ax, key_value, attention, color=TEAL)
    connect(ax, attention, gate)
    connect(ax, query, gate, color=BLUE, rad=0.15)
    connect(ax, gate, fused)
    connect(ax, fused, layer_norm)
    connect(ax, layer_norm, classifier, from_side="bottom", to_side="top")
    connect(ax, classifier, output, from_side="bottom", to_side="top")
    legend(ax, 8.7, 6.35)
    save_figure(fig, "architecture_d_sga")


def draw_e() -> None:
    fig, ax = setup(
        "Model E - ConvNeXt V2 Baseline",
        "V2 backbone with GRN + classifier",
    )
    backbone = vertical_backbone(ax, v2=True)
    head = chain(
        ax,
        3.7,
        1.55,
        [
            ("Global Average Pool\n7×7 → 1×1", 2.45, "teal", 0.72),
            ("Dropout\n0.2", 1.35, "purple", 0.72),
            ("Classifier\n768 → logits", 2.0, "blue", 0.72),
            ("Output", 0.85, "green", 0.56),
        ],
    )
    connect(ax, backbone["s4"], head[0])
    legend(ax, 9.35, 5.95)
    save_figure(fig, "architecture_e_v2_baseline")


def draw_f() -> None:
    fig, ax = setup(
        "Model F - ConvNeXt V2 Multi-Scale SGA",
        "Stage 4 Query + Stage 3 K/V + Stage 2 Skip + Multi-Scale Fusion",
    )
    backbone = vertical_backbone(ax, v2=True)

    stage2 = block3d(
        ax, 3.35, 5.55, 2.35, 0.72, "Stage 2 Skip\nGAP 192 → 128", color="teal",
        fontsize=7.6,
    )
    semantic = block3d(
        ax, 3.35, 4.2, 2.35, 0.72, "Stage 4 Semantic\nGAP 768 → 128", color="blue",
        fontsize=7.4,
    )
    query = block3d(
        ax, 3.35, 2.85, 2.35, 0.72, "Stage 4 Query\nGAP 768 → 128", color="purple",
        fontsize=7.5,
    )
    key_value = block3d(
        ax, 3.35, 1.5, 2.35, 0.72, "Stage 3 Key / Value\n14×14 → 196×128",
        color="teal", fontsize=7.2,
    )
    attention = block3d(
        ax, 6.0, 4.2, 1.9, 0.9, "Cross-Attention\n196 → 128", color="purple"
    )
    gate = block3d(
        ax, 8.2, 4.2, 1.75, 0.9, "Residual Gate\nsigmoid(alpha)", color="green",
        fontsize=7.4,
    )
    multi_scale = block3d(
        ax, 8.2, 2.25, 1.75, 0.9, "Multi-Scale\nStage 2 + Stage 4", color="green",
        fontsize=7.3,
    )
    fusion = block3d(
        ax, 10.35, 3.25, 1.7, 1.0, "Fusion\nz = u + alpha·m", color="green",
        fontsize=7.1,
    )
    layer_norm = block3d(
        ax, 12.4, 4.85, 1.7, 0.72, "LayerNorm\n128", color="purple",
        fontsize=7.8,
    )
    classifier = block3d(
        ax, 12.4, 3.55, 1.7, 0.82, "Classifier\n128 → 5 classes", color="blue",
        fontsize=7.4,
    )
    output = block3d(
        ax, 12.4, 2.3, 1.7, 0.62, "Output\n5 classes", color="green",
        fontsize=7.6,
    )

    connect(ax, backbone["s2"], stage2, color=GRAY, dashed=True, lw=1.3)
    connect(ax, backbone["s4"], semantic, color=GRAY, dashed=True, lw=1.3)
    connect(ax, backbone["s4"], query, color=GRAY, dashed=True, lw=1.3)
    connect(ax, backbone["s3"], key_value, color=GRAY, dashed=True, lw=1.3)
    connect(ax, query, attention, color=PURPLE)
    connect(ax, key_value, attention, color=TEAL)
    connect(ax, attention, gate)
    connect(ax, query, gate, color=PURPLE, rad=0.12)
    connect(ax, stage2, multi_scale, color=TEAL)
    connect(ax, semantic, multi_scale, color=BLUE)
    connect(ax, gate, fusion)
    connect(ax, multi_scale, fusion)
    connect(ax, fusion, layer_norm)
    connect(ax, layer_norm, classifier, from_side="bottom", to_side="top")
    connect(ax, classifier, output, from_side="bottom", to_side="top")
    legend(ax, 8.7, 6.35)
    save_figure(fig, "architecture_f_v2_msf")


def save_figure(fig, name: str) -> None:
    png_path = OUT_DIR / f"{name}.png"
    svg_path = OUT_DIR / f"{name}.svg"
    fig.savefig(png_path, dpi=320, facecolor=WHITE)
    fig.savefig(svg_path, facecolor=WHITE)
    plt.close(fig)
    with Image.open(png_path) as image:
        print(f"{png_path.name}: {image.width}x{image.height}")


def main() -> None:
    draw_a()
    draw_b()
    draw_c()
    draw_d()
    draw_e()
    draw_f()


if __name__ == "__main__":
    main()
