from __future__ import annotations

"""Generate detailed editorial Architecture diagrams with diagram-design conventions.

Source of truth: scripts/generate_presentation_architecture_figures.py and model code.
Output: self-contained HTML; SVG and PNG exported with the skill exporters.
"""
from pathlib import Path
import html

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "Project" / "Main" / "Presentation" / "Slides" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

PAPER = "#f5f5f5"
INK = "#2d3142"
MUTED = "#4f5d75"
SOFT = "#5a6580"
RULE = "rgba(45,49,66,0.12)"
ACCENT = "#bf4520"
ACCENT_TINT = "rgba(191,69,32,0.08)"
LINK = "#2e5aa8"
W = 1280
H = 720
NODE_H = 64
RAD = 8

Node = dict[str, object]
Edge = dict[str, object]


def n(x: int, y: int, w: int, title: str, sub: str = "", kind: str = "step", focal: bool = False) -> Node:
    return {"x": x, "y": y, "w": w, "h": NODE_H, "title": title, "sub": sub,
            "kind": kind, "focal": focal}


def e(src: str, dst: str, style: str = "", via: int | None = None,
      from_side: str = "right", to_side: str = "left",
      dpath: str | None = None) -> Edge:
    return {"src": src, "dst": dst, "style": style, "via": via,
            "from_side": from_side, "to_side": to_side, "dpath": dpath}


DIAGRAMS: list[dict[str, object]] = [
    {
        "slug": "dd_arch_a_baseline", "title": "Model A — ConvNeXt-Tiny Baseline",
        "desc": "ConvNeXt-Tiny final-stage features are GAP-pooled then classified.",
        "eyebrow": "MODEL A · BASELINE",
        "source": "src/models/baseline.py:9-23",
        "nodes": {
            "input": n(40, 328, 120, "Input", "224×224×3", "input"),
            "stem": n(208, 328, 136, "Stem", "conv 4×4, s4", "compute"),
            "stages": n(392, 328, 200, "Stage 1→4", "96/192/384/768", "compute"),
            "gap": n(640, 328, 160, "GAP", "mean(dim=(2,3))", "step"),
            "drop": n(848, 328, 120, "Dropout", "p = 0.2", "step"),
            "linear": n(1016, 328, 160, "Linear head", "768 → num_classes", "focal", True),
        },
        "edges": [
            e("input", "stem"), e("stem", "stages"), e("stages", "gap"),
            e("gap", "drop"), e("drop", "linear", "accent"),
        ],
        "legend": [("Backbone", "solid", INK), ("Head", "accent", ACCENT), ("Readout", "solid", MUTED)],
    },
    {
        "slug": "dd_arch_b_concat", "title": "Model B — Multi-Stage Concat Fusion",
        "desc": "Stage 2, 3, 4 features are GAP-pooled, LayerNorm-projected to 128-D then concatenated.",
        "eyebrow": "MODEL B · CONCAT",
        "source": "src/models/concat_fusion.py:11-37",
        "nodes": {
            "input": n(40, 328, 120, "Input", "224×224×3", "input"),
            "s2": n(392, 168, 176, "Stage 2", "28²·192", "compute"),
            "s3": n(392, 328, 176, "Stage 3", "14²·384", "compute"),
            "s4": n(392, 488, 176, "Stage 4", "7²·768", "compute"),
            "p2": n(616, 168, 176, "GAP + LN + Linear", "192 → 128", "step"),
            "p3": n(616, 328, 176, "GAP + LN + Linear", "384 → 128", "step"),
            "p4": n(616, 488, 176, "GAP + LN + Linear", "768 → 128", "step"),
            "cat": n(840, 328, 160, "Concat", "S·128", "fusion", True),
            "head": n(1048, 328, 192, "Dropout → Linear", "384 → num_classes", "output"),
        },
        "edges": [
            e("input", "s2", via=356), e("input", "s3", via=368),
            e("input", "s4", via=380), e("s2", "p2"), e("s3", "p3"), e("s4", "p4"),
            e("p2", "cat"), e("p3", "cat"), e("p4", "cat"), e("cat", "head", "accent"),
        ],
        "legend": [("Multi-stage", "solid", INK), ("Fusion", "accent", ACCENT), ("Head", "solid", MUTED)],
    },
    {
        "slug": "dd_arch_c_weighted", "title": "Model C — Learned Weighted Fusion",
        "desc": "Stage 2, 3, 4 features are projected to 128-D and combined by softmax-learned weights.",
        "eyebrow": "MODEL C · WEIGHTED",
        "source": "src/models/weighted_fusion.py:12-42",
        "nodes": {
            "input": n(40, 328, 120, "Input", "224×224×3", "input"),
            "s2": n(392, 168, 176, "Stage 2", "28²·192", "compute"),
            "s3": n(392, 328, 176, "Stage 3", "14²·384", "compute"),
            "s4": n(392, 488, 176, "Stage 4", "7²·768", "compute"),
            "p2": n(616, 168, 176, "GAP + LN + Linear", "192 → 128", "step"),
            "p3": n(616, 328, 176, "GAP + LN + Linear", "384 → 128", "step"),
            "p4": n(616, 488, 176, "GAP + LN + Linear", "768 → 128", "step"),
            "w": n(840, 328, 160, "softmax(w)", "fusion_weights[3]", "fusion", True),
            "sum": n(1048, 328, 192, "Σ wᵢhᵢ → Head", "128 → num_classes", "output"),
        },
        "edges": [
            e("input", "s2", via=356), e("input", "s3", via=368),
            e("input", "s4", via=380), e("s2", "p2"), e("s3", "p3"), e("s4", "p4"),
            e("p2", "w"), e("p3", "w"), e("p4", "w"), e("w", "sum", "accent"),
        ],
        "legend": [("Multi-stage", "solid", INK), ("Learned weights", "accent", ACCENT), ("Head", "solid", MUTED)],
    },
    {
        "slug": "dd_arch_d_sga", "title": "Model D — Spatial-Guided Cross-Attention",
        "desc": "Stage 4 GAP is query; Stage 3 14×14 map is K/V; residual gate mixes attended and deep features.",
        "eyebrow": "MODEL D · SGA",
        "source": "src/models/attention_fusion.py:19-107",
        "nodes": {
            "input": n(40, 328, 120, "Input", "224×224×3", "input"),
            "s1": n(200, 328, 144, "Stem + Stage 1", "56²·96", "compute"),
            "s2": n(380, 328, 160, "Stage 2", "28²·192", "compute"),
            "s3": n(580, 456, 160, "Stage 3", "14²·384", "compute"),
            "s4": n(580, 200, 160, "Stage 4", "7²·768", "compute"),
            "q": n(780, 200, 176, "Deep Query", "GAP→LN→Linear 768→128", "step"),
            "kv": n(780, 456, 176, "Spatial K/V", "Conv2d 384→128 + BN", "step"),
            "attn": n(1000, 328, 160, "Attn + gate", "QKᵀ/√d; h+σ(α)·a", "fusion", True),
            "head": n(1100, 520, 140, "Head", "128 → 5 classes", "output"),
        },
        "edges": [
            e("input", "s1"), e("s1", "s2"),
            e("s2", "s3", dpath="M 540,352 H 556 Q 564,352 564,360 V 472 Q 564,480 572,480 H 580"),
            e("s3", "s4", dpath="M 660,456 V 440 Q 660,432 668,432 H 700 Q 708,432 708,424 V 264"),
            e("s4", "q"), e("s3", "kv"), e("q", "attn"), e("kv", "attn"),
            e("attn", "head", "accent", from_side="bottom", to_side="top", dpath="M 1080,392 V 456 Q 1080,464 1088,464 H 1162 Q 1170,464 1170,472 V 520"),
        ],
        "legend": [("Query", "solid", MUTED), ("Spatial K/V", "solid", LINK), ("Attention/gate", "accent", ACCENT)],
    },
    {
        "slug": "dd_arch_e_v2_baseline", "title": "Model E — ConvNeXt-V2 Baseline",
        "desc": "ConvNeXt-V2-Tiny from scratch; GRN in stages; final features are GAP-pooled then classified.",
        "eyebrow": "MODEL E · V2 BASELINE",
        "source": "src/models/convnextv2_baseline.py:11-26",
        "nodes": {
            "input": n(40, 328, 120, "Input", "224×224×3", "input"),
            "stem": n(208, 328, 136, "Stem", "conv 4×4, s4", "compute"),
            "stages": n(392, 328, 224, "V2 Stage 1→4", "96/192/384/768 + GRN", "compute"),
            "gap": n(664, 328, 160, "GAP", "mean(dim=(2,3))", "step"),
            "drop": n(872, 328, 120, "Dropout", "p = 0.2", "step"),
            "linear": n(1040, 328, 200, "Linear head", "768 → num_classes", "focal", True),
        },
        "edges": [e("input", "stem"), e("stem", "stages"), e("stages", "gap"),
                  e("gap", "drop"), e("drop", "linear", "accent")],
        "legend": [("V2 backbone", "solid", INK), ("Head", "accent", ACCENT), ("Readout", "solid", MUTED)],
    },
    {
        "slug": "dd_arch_f_v2_msf", "title": "Model F — ConvNeXt-V2 Multi-Scale Fusion",
        "desc": "Stage 4 query attends over Stage 3 K/V; Stage 2 and Stage 4 projections form MSF branch.",
        "eyebrow": "MODEL F · V2 MSF",
        "source": "src/models/convnextv2_msf.py:13-104",
        "nodes": {
            "input": n(40, 328, 120, "Input", "224×224×3 → stem", "input"),
            "s2": n(300, 488, 160, "Stage 2", "28²·192", "compute"),
            "s3": n(300, 328, 160, "Stage 3", "14²·384", "compute"),
            "s4": n(300, 168, 160, "Stage 4", "7²·768", "compute"),
            "q": n(500, 168, 176, "Query projector", "GAP→LN→Linear 768→128", "step"),
            "kv": n(500, 328, 176, "K/V projector", "Conv2d 384→128 + BN", "step"),
            "f4": n(500, 488, 176, "Semantic projector", "GAP→LN→Linear 768→128", "step"),
            "fus": n(740, 328, 220, "Attn + MSF", "u=q+σ(g)·a; z=LN(u+αm)", "fusion", True),
            "head": n(1020, 328, 120, "Head", "5 classes", "output"),
        },
        "edges": [
            e("input", "s4", via=180), e("input", "s3", via=192), e("input", "s2", via=204),
            e("s4", "q"), e("s3", "kv"), e("s2", "f4"),
            e("q", "fus", dpath="M 676,200 H 800 Q 808,200 808,208 V 328"),
            e("kv", "fus"), e("f4", "fus"),
            e("s2", "fus", "dashed", dpath="M 380,552 V 568 Q 380,576 388,576 H 848 Q 856,576 856,568 V 392"),
            e("fus", "head", "accent"),
        ],
        "legend": [("Skip", "dashed", MUTED), ("Attention", "solid", LINK), ("Fusion", "accent", ACCENT)],
    },
    {
        "slug": "dd_arch_g_uncertainty_fusion", "title": "Model G — Uncertainty-Aware Fusion",
        "desc": "ConvNeXt-Tiny and ResNet-18 features, branch uncertainty and JS feature drive a 2-way gate.",
        "eyebrow": "MODEL G · UNCERTAINTY FUSION",
        "source": "src/models/model_g.py:83-166; src/calibrate_g.py:93-137",
        "nodes": {
            "input": n(40, 328, 120, "Input", "224×224×3", "input"),
            "sem": n(200, 136, 176, "ConvNeXt-Tiny", "7² × 768 · scratch", "compute"),
            "tex": n(200, 488, 176, "ResNet-18", "7² × 512 · scratch", "compute"),
            "psem": n(420, 136, 200, "BranchProjector", "GAP→LN→Linear→LN→Linear", "step"),
            "ptex": n(420, 488, 200, "BranchProjector", "GAP→LN→Linear→LN→Linear", "step"),
            "usem": n(664, 136, 176, "Head + T_branch + U", "entropy, max, margin", "step"),
            "utex": n(664, 488, 176, "Head + T_branch + U", "entropy, max, margin", "step"),
            "js": n(860, 312, 176, "JS disagreement", "D(p_sem ‖ p_tex)", "store"),
            "gate": n(1060, 312, 176, "Gate MLP", "519→128→2", "fusion", True),
            "head": n(1060, 488, 176, "Classifier", "Σwᵢfᵢ → LN → T_cls", "output"),
        },
        "edges": [
            e("input", "sem", via=176), e("input", "tex", via=188),
            e("sem", "psem"), e("tex", "ptex"),
            e("psem", "usem"), e("ptex", "utex"),
            e("usem", "js", "dashed", dpath="M 752,200 V 296 Q 752,304 760,304 H 932 Q 940,304 940,312"),
            e("utex", "js", "dashed", dpath="M 752,488 V 400 Q 752,392 760,392 H 932 Q 940,392 940,384 V 376"),
            e("js", "gate", "dashed"),
            e("usem", "gate", dpath="M 840,184 H 1084 Q 1092,184 1092,176 V 312"),
            e("utex", "gate", dpath="M 840,520 H 1000 Q 1008,520 1008,512 V 420 Q 1008,412 1016,412 H 1156 Q 1164,412 1164,404 V 376"),
            e("psem", "gate", dpath="M 620,152 H 628 Q 636,152 636,144 V 120 Q 636,112 644,112 H 1108 Q 1116,112 1116,120 V 312"),
            e("ptex", "gate", dpath="M 620,509 H 628 Q 636,509 636,517 V 596 Q 636,604 644,604 H 1240 Q 1248,604 1248,596 V 368 Q 1248,360 1240,360 H 1236"),
            e("gate", "head", "accent", dpath="M 1148,376 V 488"),
        ],
        "legend": [("Feature path", "solid", INK), ("JS auxiliary", "dashed", MUTED), ("Fusion/head", "accent", ACCENT)],
    },
    {
        "slug": "dd_paper_panicker_adaf", "title": "Panicker 2026 — ADAF",
        "desc": "ResNet-50 and ConvNeXt-Base features get per-sample attention weights, then a hierarchical autoencoder.",
        "eyebrow": "PAPER · PANICKER 2026",
        "source": "docs/Project/Plan/Paper_Comparision.md:27-31",
        "nodes": {
            "input": n(40, 328, 120, "Input", "224×224×3", "input"),
            "res": n(200, 136, 176, "ResNet-50", "ImageNet pretrained", "compute"),
            "conv": n(200, 488, 176, "ConvNeXt-Base", "ImageNet pretrained", "compute"),
            "rp": n(420, 136, 176, "GAP + projection", "1024-D", "step"),
            "cp": n(420, 488, 176, "GAP + projection", "1024-D", "step"),
            "ra": n(640, 136, 176, "Attention MLP", "1024→512→1 · αR", "step"),
            "ca": n(640, 488, 176, "Attention MLP", "1024→512→1 · αC", "step"),
            "gate": n(860, 312, 176, "Softmax gate", "αR + αC = 1", "fusion", True),
            "hae": n(1080, 312, 160, "HAE → MLP", "latent → classes", "output"),
        },
        "edges": [
            e("input", "res", via=176), e("input", "conv", via=188),
            e("res", "rp"), e("conv", "cp"),
            e("rp", "ra", "link"), e("cp", "ca", "link"),
            e("ra", "gate", "accent"), e("ca", "gate", "accent"), e("gate", "hae"),
        ],
        "legend": [("Backbone", "solid", INK), ("Projection", "solid", LINK), ("Fusion", "accent", ACCENT)],
    },
    {
        "slug": "dd_paper_uagf", "title": "UAGF 2026 — Uncertainty-Guided Gate",
        "desc": "Three SE-refined backbones yield calibrated uncertainty; MLP gate outputs 3 softmax weights before fusion.",
        "eyebrow": "PAPER CODE · UAGF 2026",
        "source": "docs/References/Papers/Code/UAGF/models/fusion_module.py:16-130",
        "nodes": {
            "input": n(40, 304, 120, "Input", "224×224×3", "input"),
            "c": n(200, 120, 176, "ConvNeXt-V2", "SEBlock", "compute"),
            "s": n(200, 304, 176, "Swin Transformer", "SEBlock", "compute"),
            "e": n(200, 488, 176, "EfficientNet-B3", "SEBlock", "compute"),
            "hc": n(420, 120, 176, "head_c + T_c", "U: H, max, margin", "step"),
            "hs": n(420, 304, 176, "head_s + T_s", "U: H, max, margin", "step"),
            "he": n(420, 488, 176, "head_e + T_e", "U: H, max, margin", "step"),
            "gate": n(640, 304, 200, "Gate MLP", "1024→512→128→3", "fusion", True),
            "clf": n(884, 304, 220, "Fusion + classifier", "w·SE → Proxy/XGB", "output"),
        },
        "edges": [
            e("input", "c", dpath="M 160,352 H 164 Q 172,352 172,344 V 168 Q 172,160 180,160 H 200"),
            e("input", "s", dpath="M 160,336 H 200"),
            e("input", "e", dpath="M 160,320 H 180 Q 188,320 188,328 V 512 Q 188,520 196,520 H 200"),
            e("c", "hc"), e("s", "hs"), e("e", "he"),
            e("hc", "gate", "link"), e("hs", "gate", "link"), e("he", "gate", "link"),
            e("gate", "clf", "accent"),
        ],
        "legend": [("SE backbone", "solid", INK), ("Uncertainty", "solid", LINK), ("Fusion", "accent", ACCENT)],
    },
    {
        "slug": "dd_paper_dbcanet", "title": "DBCANet 2026 — Dual-Branch Cross-Attention",
        "desc": "EfficientNet-B4 and Swin-T maps align to 256-D 7×7; bidirectional MHCA fuses them before classification.",
        "eyebrow": "PAPER CODE · DBCANET 2026",
        "source": "docs/References/Papers/Code/DBCANet/DBCANet/src/models/dbcanet.py:24-167",
        "nodes": {
            "input": n(40, 328, 120, "Input", "224×224×3", "input"),
            "cnn": n(200, 136, 176, "EfficientNet-B4", "1792 × 7 × 7", "compute"),
            "swin": n(200, 488, 176, "Swin-T", "768 × 7 × 7", "compute"),
            "ac": n(420, 136, 200, "DimensionAligner", "Conv1×1+BN+ReLU → 256", "step"),
            "at": n(420, 488, 200, "DimensionAligner", "Conv1×1+BN+ReLU → 256", "step"),
            "c2t": n(660, 136, 200, "CA c→t + FFN", "Q_c, K_t, V_t · 8 heads", "fusion"),
            "t2c": n(660, 488, 200, "CA t→c + FFN", "Q_t, K_c, V_c · 8 heads", "fusion"),
            "avg": n(900, 304, 160, "Average", "0.5(F̂c + F̂t)", "step", True),
            "head": n(1100, 304, 140, "Classification", "GAP→FC512→BN→ReLU", "output"),
        },
        "edges": [
            e("input", "cnn", via=176), e("input", "swin", via=188),
            e("cnn", "ac"), e("swin", "at"), e("ac", "c2t", "accent"), e("at", "t2c", "accent"),
            e("c2t", "avg"), e("t2c", "avg"), e("avg", "head"),
        ],
        "legend": [("Local/global", "solid", INK), ("Cross-attention", "accent", ACCENT), ("Head", "solid", MUTED)],
    },
]


def port_y(node: Node, index: int, count: int, side: str) -> float:
    y = float(node["y"])
    h = float(node["h"])
    if count == 1:
        return y + h / 2
    order = list(range(1, count + 1)) if side == "left" else list(range(count, 0, -1))
    return y + h * order[index] / (count + 1)


def rounded_path(sx: float, sy: float, tx: float, ty: float, via: float,
                 from_side: str, to_side: str) -> str:
    """Orthogonal path with r=8 quarter-arc bends; ports leave/enter perpendicular."""
    if abs(sy - ty) < 4 and from_side in ("left", "right") and to_side in ("left", "right"):
        return f"M {sx:.0f},{sy:.0f} H {tx:.0f}"
    if abs(tx - sx) < 4 and from_side in ("top", "bottom") and to_side in ("top", "bottom"):
        return f"M {sx:.0f},{sy:.0f} V {ty:.0f}"
    if from_side in ("left", "right") and to_side == "top":
        up = ty < sy
        bend = ty + RAD if up else ty - RAD
        return (f"M {sx:.0f},{sy:.0f} H {tx-RAD:.0f} "
                f"Q {tx:.0f},{sy:.0f} {tx:.0f},{bend:.0f} V {ty:.0f}")
    if from_side in ("left", "right") and to_side == "bottom":
        bend = ty - RAD if ty > sy else ty + RAD
        return (f"M {sx:.0f},{sy:.0f} H {tx-RAD:.0f} "
                f"Q {tx:.0f},{sy:.0f} {tx:.0f},{bend:.0f} V {ty:.0f}")
    if from_side == "bottom" and to_side in ("left", "right"):
        return (f"M {sx:.0f},{sy:.0f} V {ty-RAD:.0f} "
                f"Q {sx:.0f},{ty:.0f} {sx+RAD:.0f},{ty:.0f} H {tx:.0f}")
    if from_side == "top" and to_side in ("left", "right"):
        return (f"M {sx:.0f},{sy:.0f} V {ty+RAD:.0f} "
                f"Q {sx:.0f},{ty:.0f} {sx+RAD:.0f},{ty:.0f} H {tx:.0f}")
    if from_side == "bottom" and to_side == "top":
        return f"M {sx:.0f},{sy:.0f} V {ty:.0f}"
    if from_side == "top" and to_side == "bottom":
        return f"M {sx:.0f},{sy:.0f} V {ty:.0f}"
    mid = int(via)
    if mid % 4:
        mid += 4 - mid % 4
    down = ty > sy
    y1 = sy + RAD if down else sy - RAD
    y2 = ty - RAD if down else ty + RAD
    x1 = mid - RAD if tx > sx else mid + RAD
    x2 = mid + RAD if tx > sx else mid - RAD
    return (f"M {sx:.0f},{sy:.0f} H {x1:.0f} "
            f"Q {mid:.0f},{sy:.0f} {mid:.0f},{y1:.0f} "
            f"V {y2:.0f} Q {mid:.0f},{ty:.0f} {x2:.0f},{ty:.0f} H {tx:.0f}")


def path_for(edge: Edge, nodes: dict[str, Node], out_index: int, out_count: int,
             in_index: int, in_count: int) -> str:
    src = nodes[str(edge["src"])]
    dst = nodes[str(edge["dst"])]
    from_side = str(edge.get("from_side", "right"))
    to_side = str(edge.get("to_side", "left"))
    sx = float(src["x"]) + (float(src["w"]) if from_side == "right" else 0)
    sy = port_y(src, out_index, out_count, from_side)
    tx = float(dst["x"]) + (float(dst["w"]) if to_side == "right" else 0)
    ty = port_y(dst, in_index, in_count, to_side)
    via = edge.get("via")
    if via is None:
        via = int((sx + tx) / 2)
    return rounded_path(sx, sy, tx, ty, int(via), from_side, to_side)


def render_svg(d: dict[str, object]) -> str:
    slug = str(d["slug"])
    nodes: dict[str, Node] = dict(d["nodes"])  # type: ignore[arg-type]
    edges = list(d["edges"])  # type: ignore[arg-type]
    out_counts: dict[str, int] = {}
    in_counts: dict[str, int] = {}
    for edge in edges:
        out_counts[str(edge["src"])] = out_counts.get(str(edge["src"]), 0) + 1
        in_counts[str(edge["dst"])] = in_counts.get(str(edge["dst"]), 0) + 1
    out_seen: dict[str, int] = {}
    in_seen: dict[str, int] = {}

    arrow_paths = []
    for edge in edges:
        src = str(edge["src"])
        dst = str(edge["dst"])
        oi = out_seen.get(src, 0)
        ii = in_seen.get(dst, 0)
        out_seen[src] = oi + 1
        in_seen[dst] = ii + 1
        dpath = str(edge["dpath"]) if edge.get("dpath") else path_for(
            edge, nodes, oi, out_counts[src], ii, in_counts[dst]
        )
        style = str(edge.get("style", ""))
        stroke = {
            "dashed": MUTED,
            "muted": MUTED,
            "accent": ACCENT,
            "link": LINK,
        }.get(style, INK)
        dash = ' stroke-dasharray="4,3"' if style == "dashed" else ""
        marker = {
            "accent": "arrow-accent",
            "link": "arrow-link",
        }.get(style, "arrow")
        arrow_paths.append(
            f'<path d="{dpath}" fill="none" stroke="{stroke}" stroke-width="1.6"{dash} '
            f'marker-end="url(#{marker}-{slug})"/>'
        )

    node_svg = []
    for key, node in nodes.items():
        x, y, w, h = (int(node["x"]), int(node["y"]), int(node["w"]), int(node["h"]))
        cx = x + w // 2
        focal = bool(node["focal"])
        fill = ACCENT_TINT if focal else PAPER
        stroke = ACCENT if focal else RULE
        title = html.escape(str(node["title"]))
        sub = html.escape(str(node["sub"]))
        tag = html.escape(str(node["kind"]).upper())
        node_svg.append(f'''
    <g class="node" data-node-id="{key}">
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}" stroke="none"/>
      <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1"/>
      <rect x="{x+8}" y="{y+6}" width="48" height="12" rx="2" fill="transparent" stroke="{stroke}" stroke-width="0.8"/>
      <text x="{x+32}" y="{y+15}" fill="{ACCENT if focal else SOFT}" font-size="8" font-family="var(--font-mono)" text-anchor="middle" letter-spacing="0.08em">{tag}</text>
      <text x="{cx}" y="{y+35}" fill="{INK}" font-size="16" font-weight="600" font-family="var(--font-sans)" text-anchor="middle">{title}</text>
      <text x="{cx}" y="{y+53}" fill="{SOFT}" font-size="12" font-family="var(--font-mono)" text-anchor="middle">{sub}</text>
    </g>''')

    legend = d["legend"]  # type: ignore[assignment]
    legend_items = []
    for i, (label, style, color) in enumerate(legend):  # type: ignore[misc]
        lx = 40 + i * 300
        dash = ' stroke-dasharray="6,4"' if style == "dashed" else ""
        legend_items.append(
            f'<line x1="{lx}" y1="668" x2="{lx+56}" y2="668" stroke="{color}" stroke-width="3"{dash}/>'
            f'<text x="{lx+70}" y="674" fill="{INK}" font-size="14" font-weight="500" font-family="var(--font-sans)">{html.escape(str(label))}</text>'
        )

    return f'''<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{slug}-title {slug}-desc">
  <title id="{slug}-title">{html.escape(str(d["title"]))}</title>
  <desc id="{slug}-desc">{html.escape(str(d["desc"]))}</desc>
  <defs>
    <marker id="arrow-{slug}" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{MUTED}"/></marker>
    <marker id="arrow-accent-{slug}" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{ACCENT}"/></marker>
    <marker id="arrow-link-{slug}" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{LINK}"/></marker>
  </defs>
  <rect width="{W}" height="{H}" fill="{PAPER}"/>
  <g class="edges">{''.join(arrow_paths)}</g>
  <g class="nodes">{''.join(node_svg)}</g>
  <line x1="30" y1="640" x2="{W-30}" y2="640" stroke="{RULE}" stroke-width="0.8"/>
  <text x="30" y="685" fill="{INK}" font-size="13" font-weight="600" font-family="var(--font-sans)" letter-spacing="0.12em">LEGEND</text>
  {''.join(legend_items)}
</svg>'''


def render_html(d: dict[str, object]) -> str:
    slug = str(d["slug"])
    title = html.escape(str(d["title"]))
    eyebrow = html.escape(str(d["eyebrow"]))
    source = html.escape(str(d["source"]))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    :root {{ --paper:{PAPER}; --ink:{INK}; --muted:{MUTED}; --accent:{ACCENT};
      --font-sans:'Geist',system-ui,sans-serif; --font-mono:'Geist Mono',ui-monospace,monospace; }}
    body {{ background:var(--paper); color:var(--ink); font-family:var(--font-sans); padding:32px; }}
    .frame {{ max-width:1280px; margin:0 auto; }}
    .eyebrow {{ font:500 11px var(--font-mono); letter-spacing:.18em; color:var(--muted); text-transform:uppercase; }}
    h1 {{ font-family:'Instrument Serif',serif; font-size:34px; font-weight:400; margin:8px 0 20px; }}
    .diagram-container {{ width:100%; overflow-x:auto; }}
    svg {{ width:100%; min-width:1280px; display:block; }}
    footer {{ border-top:1px solid {RULE}; margin-top:12px; padding-top:8px;
      font:400 10px var(--font-mono); color:var(--muted); }}
    @media print {{ .diagram-container {{ overflow-x:visible; }} svg {{ min-width:0; }} }}
  </style>
</head>
<body>
  <div class="frame">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{title}</h1>
    <div class="diagram-container">
      {render_svg(d)}
    </div>
    <footer>Source: {source} · diagram-design architecture · slide-16x9 · default skin</footer>
  </div>
</body>
</html>
'''


def main() -> None:
    for d in DIAGRAMS:
        path = OUT / f"{d['slug']}.html"
        path.write_text(render_html(d), encoding="utf-8")
        print(f"HTML {path.name} nodes={len(d['nodes'])} edges={len(d['edges'])}")


if __name__ == "__main__":
    main()
