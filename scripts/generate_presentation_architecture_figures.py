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
    head: bool = True,
) -> None:
    patch = FancyArrowPatch(
        (x1, y1),
        (x2, y2),
        arrowstyle="-|>" if head else "-",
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


def elbow(
    ax,
    source: Block,
    target: Block,
    color: str = NAVY,
    dashed: bool = False,
    lw: float = 1.6,
    lane_x: float | None = None,
    target_side: str = "left",
    target_y: float | None = None,
) -> None:
    """Route an arrow with two right-angle bends to reduce crossing."""
    x1, y1 = edge_point(source, "right")
    if target_y is None:
        x2, y2 = edge_point(target, target_side)
    else:
        x2 = target[0] if target_side == "left" else target[0] + target[2]
        y2 = target_y
    if lane_x is None:
        lane_x = (x1 + x2) / 2
    arrow(ax, x1, y1, lane_x, y1, color=color, dashed=dashed, lw=lw, head=False)
    arrow(ax, lane_x, y1, lane_x, y2, color=color, dashed=dashed, lw=lw, head=False)
    arrow(ax, lane_x, y2, x2, y2, color=color, dashed=dashed, lw=lw, head=True)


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



def comparison_legend(ax, x: float, y: float, entries: list[tuple[str, str, bool]]) -> None:
    """Small legend using the same panel/arrow primitives as models A-F."""
    row_h = 0.28
    h = 0.55 + len(entries) * row_h
    w = 3.2
    panel(ax, x, y, w, h)
    ax.text(x + 0.2, y + h - 0.27, "Legend", fontsize=9, color=NAVY, fontweight="bold")
    for i, (label, color, dashed) in enumerate(entries):
        yy = y + h - 0.6 - i * row_h
        arrow(ax, x + 0.28, yy, x + 1.0, yy, color=color, dashed=dashed, lw=1.7)
        ax.text(x + 1.15, yy, label, fontsize=7.5, color=NAVY, va="center")


def draw_panicker_adaf() -> None:
    """Panicker 2026 ADAF, paper Section 3 / Eq. 3-8 / Table 8."""
    fig, ax = setup(
        "Panicker 2026 - ADAF Dual Backbone Fusion",
        "ResNet-50 + ConvNeXt-Base -> attention weights -> HAE latent -> MLP",
    )
    # Parallel horizontal rows keep the two streams visually separated.
    res = block3d(ax, 0.6, 6.45, 2.3, 0.76, "ResNet-50\npretrained", color="blue", fontsize=7.6)
    res_gap = block3d(ax, 3.25, 6.45, 2.25, 0.76, "GAP + projection\n1024-D", color="teal", fontsize=7.5)
    res_att = block3d(ax, 5.85, 6.45, 2.05, 0.76, "Attention MLP\n1024->512->1\nalpha_R", color="blue", fontsize=6.9)

    conv = block3d(ax, 0.6, 3.45, 2.3, 0.76, "ConvNeXt-Base\npretrained", color="blue", fontsize=7.3)
    conv_gap = block3d(ax, 3.25, 3.45, 2.25, 0.76, "GAP + projection\n1024-D", color="teal", fontsize=7.5)
    conv_att = block3d(ax, 5.85, 3.45, 2.05, 0.76, "Attention MLP\n1024->512->1\nalpha_C", color="blue", fontsize=6.9)

    gate = block3d(ax, 8.45, 4.35, 2.1, 1.75, "Softmax weights\nalpha_R + alpha_C = 1", color="purple", fontsize=7.3)
    weighted = block3d(ax, 10.95, 4.98, 1.65, 0.9, "Weighted sum\nu = sum alpha u", color="green", fontsize=7.1)
    autoencoder = block3d(ax, 12.9, 4.98, 1.8, 0.9, "HAE encoder\n1024->512->256", color="purple", fontsize=7.0)
    head = block3d(ax, 15.0, 4.98, 0.85, 0.9, "MLP\nhead", color="blue", fontsize=7.4)
    output = block3d(ax, 15.0, 3.3, 0.85, 0.7, "Out", color="green", fontsize=7.5)

    connect(ax, res, res_gap)
    connect(ax, res_gap, res_att)
    connect(ax, conv, conv_gap)
    connect(ax, conv_gap, conv_att)
    elbow(ax, res_att, gate, lane_x=8.05, target_side="top")
    elbow(ax, conv_att, gate, lane_x=8.15, target_side="bottom")
    connect(ax, gate, weighted)
    connect(ax, weighted, autoencoder)
    connect(ax, autoencoder, head)
    connect(ax, head, output, from_side="bottom", to_side="top")

    ax.text(0.6, 1.25, "Source: Panicker 2026, Section 3 / Eq. 3-8 / Table 8. No public code used.",
            fontsize=8.2, color=GRAY)
    comparison_legend(ax, 10.6, 1.2, [("Backbone", NAVY, False), ("Projection", TEAL, False),
                                      ("Fusion/gate", PURPLE, False), ("Latent/head", GREEN, False)])
    save_figure(fig, "architecture_panicker_adaf")


def draw_uagf() -> None:
    """UAGF 2026 code: AdaptiveFusionModule + temperature.py."""
    fig, ax = setup(
        "UAGF 2026 - Uncertainty-Guided Adaptive Gated Fusion",
        "3 backbones + SE -> branch heads -> 9D uncertainty -> MLP gate -> XGBoost",
    )
    rows = [
        (6.55, "ConvNeXt-V2 + SE", "blue"),
        (4.95, "Swin Transformer + SE", "teal"),
        (3.35, "EfficientNet-B3 + SE", "green"),
    ]
    heads = []
    for y, label, color in rows:
        br = block3d(ax, 0.6, y, 2.65, 0.72, label, color=color, fontsize=7.5)
        hd = block3d(ax, 3.75, y, 2.35, 0.72, "Branch head\nsoftmax / T_k\nentropy/max/margin",
                     color="purple", fontsize=6.8)
        connect(ax, br, hd)
        heads.append(hd)

    gate = block3d(ax, 7.35, 4.15, 2.35, 1.85,
                   "MLP gate\nfeature + 9D uncertainty\n1024->512->128->3", color="purple", fontsize=7.0)
    fused = block3d(ax, 10.1, 4.85, 1.75, 0.95, "Weighted fusion\nw1 f1 + w2 f2 + w3 f3",
                    color="green", fontsize=7.0)
    xgb = block3d(ax, 12.2, 4.85, 2.0, 0.95, "Optuna-XGBoost\nmeta-classifier", color="blue", fontsize=7.3)
    output = block3d(ax, 14.55, 4.85, 0.8, 0.95, "Out", color="green", fontsize=7.5)
    temp = block3d(ax, 7.35, 2.05, 2.35, 0.75, "Fit T_k on val\nNLL, bounds 0.1-10",
                   color="teal", fontsize=7.2)

    elbow(ax, heads[0], gate, lane_x=6.45, target_y=5.72)
    elbow(ax, heads[1], gate, lane_x=6.75, target_y=5.05)
    elbow(ax, heads[2], gate, lane_x=7.05, target_y=4.38)
    connect(ax, gate, fused)
    connect(ax, fused, xgb)
    connect(ax, xgb, output)
    connect(ax, temp, gate, color=TEAL, dashed=True, from_side="top", to_side="bottom")

    ax.text(0.6, 1.25, "Source: UAGF repo models/fusion_module.py:61-130 and models/temperature.py:14-68.",
            fontsize=8.2, color=GRAY)
    comparison_legend(ax, 10.75, 1.2, [("Solid path", NAVY, False), ("Backbone + SE", BLUE, False),
                                       ("Uncertainty/gate", PURPLE, False), ("Val temp fit", TEAL, True)])
    save_figure(fig, "architecture_uagf")


def draw_dbcanet() -> None:
    """DBCANet 2026 code: dual branch + bidirectional cross-attention + calibration."""
    fig, ax = setup(
        "DBCANet 2026 - Dual-Branch Cross-Attention",
        "EfficientNet-B4 + Swin-T -> 256-D 7x7 -> bidirectional MHCA -> average -> head",
    )
    cnn = block3d(ax, 0.6, 6.35, 2.55, 0.76, "EfficientNet-B4\nlocal texture", color="blue", fontsize=7.4)
    cnn_align = block3d(ax, 3.45, 6.35, 2.3, 0.76, "DimensionAligner\n1x1 conv -> 256, 7x7",
                        color="teal", fontsize=7.0)
    swin = block3d(ax, 0.6, 3.45, 2.55, 0.76, "Swin-T\nglobal context", color="blue", fontsize=7.5)
    swin_align = block3d(ax, 3.45, 3.45, 2.3, 0.76, "DimensionAligner\n1x1 conv -> 256, 7x7",
                         color="teal", fontsize=7.0)

    attn = block3d(ax, 6.15, 4.25, 2.25, 1.75,
                   "Bidirectional\nmulti-head cross-attention\nQ/K/V on 49 tokens", color="purple", fontsize=7.0)
    avg = block3d(ax, 8.9, 4.82, 1.6, 0.9, "Average\nF = 0.5(Fc + Ft)", color="green", fontsize=7.1)
    head = block3d(ax, 10.9, 4.35, 2.1, 1.55,
                   "Classification head\nGAP -> FC512 -> BN\nReLU -> Dropout -> FC5", color="blue", fontsize=6.9)
    output = block3d(ax, 13.45, 4.82, 1.5, 0.9, "Output\n5 classes", color="green", fontsize=7.5)
    calib = block3d(ax, 10.9, 2.0, 2.1, 0.8, "Calibration\n15-bin ECE, val T",
                    color="teal", fontsize=7.2)

    connect(ax, cnn, cnn_align)
    connect(ax, swin, swin_align)
    elbow(ax, cnn_align, attn, lane_x=6.0, target_side="top")
    elbow(ax, swin_align, attn, lane_x=6.3, target_side="bottom")
    connect(ax, attn, avg)
    connect(ax, avg, head)
    connect(ax, head, output)
    connect(ax, head, calib, color=TEAL, dashed=True, from_side="bottom", to_side="top")

    ax.text(0.6, 1.25, "Source: DBCANet repo src/models/* and src/evaluation/calibration.py.",
            fontsize=8.2, color=GRAY)
    comparison_legend(ax, 13.0, 1.55, [("Solid path", NAVY, False), ("Alignment", TEAL, False),
                                       ("Calibration", TEAL, True), ("Fusion/head", GREEN, False)])
    save_figure(fig, "architecture_dbcanet")


def draw_model_g_presentation() -> None:
    """Model G implementation in src/models/model_g.py."""
    fig, ax = setup(
        "Model G - ConvNeXt-Tiny + ResNet-18 Uncertainty Fusion",
        "GAP + LN + Linear x2 -> entropy/max_prob/margin -> JS-modulated gate -> weighted fusion -> classifier",
    )
    sem = block3d(ax, 0.6, 6.35, 2.4, 0.8, "ConvNeXt-Tiny\nsemantic 7x7x768", color="blue", fontsize=7.3)
    sem_proj = block3d(ax, 3.25, 6.35, 2.4, 0.8, "GAP -> LN -> Linear\nLN -> Linear 256-D",
                       color="teal", fontsize=7.0)
    sem_head = block3d(ax, 6.0, 6.35, 2.0, 0.8, "Branch head\np_sem + uncertainty",
                       color="purple", fontsize=7.0)

    tex = block3d(ax, 0.6, 4.05, 2.4, 0.8, "ResNet-18\ntexture 7x7x512", color="blue", fontsize=7.4)
    tex_proj = block3d(ax, 3.25, 4.05, 2.4, 0.8, "GAP -> LN -> Linear\nLN -> Linear 256-D",
                       color="teal", fontsize=7.0)
    tex_head = block3d(ax, 6.0, 4.05, 2.0, 0.8, "Branch head\np_tex + uncertainty",
                       color="purple", fontsize=7.0)

    gate = block3d(ax, 8.65, 4.15, 2.05, 1.75,
                   "Uncertainty gate\n518 -> 128 -> 2\nsoftmax weights", color="purple", fontsize=7.1)
    js = block3d(ax, 6.0, 2.1, 2.0, 0.75, "JS(p_sem,p_tex)\ndisagreement", color="teal", fontsize=7.2)
    fused = block3d(ax, 11.15, 4.62, 1.8, 0.95, "Weighted sum\nw_c f_c + w_r f_r\nLayerNorm",
                    color="green", fontsize=7.0)
    head = block3d(ax, 13.3, 4.62, 1.45, 0.95, "Classifier\n256 -> 5", color="blue", fontsize=7.3)
    output = block3d(ax, 15.05, 4.62, 0.75, 0.95, "Out", color="green", fontsize=7.5)

    connect(ax, sem, sem_proj)
    connect(ax, sem_proj, sem_head)
    connect(ax, tex, tex_proj)
    connect(ax, tex_proj, tex_head)
    elbow(ax, sem_head, gate, lane_x=8.25, target_side="top")
    elbow(ax, tex_head, gate, lane_x=8.35, target_y=4.95)
    connect(ax, js, gate, color=TEAL, dashed=True, from_side="top", to_side="bottom")
    connect(ax, tex_head, js, color=TEAL, dashed=True, from_side="bottom", to_side="top")
    connect(ax, gate, fused)
    connect(ax, fused, head)
    connect(ax, head, output)

    ax.text(0.65, 1.15, "Adapted from UAGF gate + Panicker dual backbone + DBCANet otoscopy protocol; from scratch.",
            fontsize=8.0, color=GRAY)
    comparison_legend(ax, 10.55, 1.25, [("Solid path", NAVY, False), ("Projection", TEAL, False),
                                        ("JS / dashed", TEAL, True), ("Gate/fusion", PURPLE, False)])
    save_figure(fig, "architecture_g_uncertainty_fusion_presentation")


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
    draw_panicker_adaf()
    draw_uagf()
    draw_dbcanet()
    draw_model_g_presentation()


if __name__ == "__main__":
    main()
