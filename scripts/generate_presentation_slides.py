# -*- coding: utf-8 -*-
"""Sinh slide thuyet trinh De tai 6 — cau truc theo bao cao cuoi ky (Report_Structure.md).

Chuong 1 Gioi thieu | Chuong 2 Co so ly thuyet | Chuong 3 Phuong phap |
Chuong 4 Hien thuc ket qua | Chuong 5 Ket luan | Tai lieu tham khao.

So lieu chot: MAD=1 tu logs/backup/mad_1. Figshare chi de kiem chung, khong dung chon nguong.
Kien truc slide A-E: A/B/C/D ve bang pptx shapes; E (uncertainty fusion) chen figure tu script.

Run:  python scripts/generate_presentation_slides.py
Out:  docs/Project/Main/Presentation/slides_thuyet_trinh_de_tai6.pptx
"""
from pathlib import Path
import csv
import json
from decimal import Decimal, ROUND_HALF_UP

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.xmlchemy import OxmlElement
from pptx.enum.dml import MSO_LINE_DASH_STYLE

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs" / "Project" / "Main" / "Presentation"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT = OUT_DIR / "slides_thuyet_trinh_de_tai6.pptx"

# ---------------- Palette (HUFLIT) ----------------
NAVY_DARK = RGBColor(0x1A, 0x36, 0x5D)
NAVY_TITLE = RGBColor(0x1F, 0x3A, 0x7E)
TEAL = RGBColor(0x17, 0xA2, 0xB8)
GREEN = RGBColor(0x16, 0xA3, 0x4A)
PURPLE = RGBColor(0x7C, 0x3A, 0xED)
RED = RGBColor(0xDC, 0x26, 0x26)
AMBER = RGBColor(0xF5, 0x9E, 0x0B)
GRAY_BODY = RGBColor(0x47, 0x55, 0x69)
LIGHT = RGBColor(0xF1, 0xF5, 0xF9)
WARN = RGBColor(0xFE, 0xF3, 0xC7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TABLE_HDR = NAVY_DARK
TABLE_ALT = RGBColor(0xEA, 0xF2, 0xF8)

FONT = "Arial"
SW_IN, SH_IN = 13.333, 7.5
MAD_THRESHOLD = 1

# Bai bao goc: Liu et al., "A ConvNet for the 2020s", CVPR 2022 (ConvNeXt-T).
PAPER_CONVNEXT_T = {
    "name": "Liu et al. 2022 - ConvNeXt-T (bai bao goc)",
    "imagenet_top1": "82,1%",
    "params": "29M",
    "flops": "4,5G",
    "setting": "ImageNet-1K, 224x224, train tu dau",
}

# Slide labels map to internal artifact keys. E is internal G, not ConvNeXtV2.
SLIDE_MODELS = (
    ("a", "A", "ConvNeXt-Tiny baseline"),
    ("b", "B", "Concat fusion"),
    ("c", "C", "Weighted fusion"),
    ("d", "D", "SGA-Fusion"),
    ("g", "E", "Uncertainty fusion"),
)

INTERNAL = {
    "a": {"accuracy": 0.904444, "macro_f1": 0.905875, "myringo_f1": 0.909091, "latency": "7,79 ms", "params": "27,82M"},
    "b": {"accuracy": 0.864444, "macro_f1": 0.868587, "myringo_f1": 0.790419, "latency": "33,73 ms", "params": "28,01M"},
    "c": {"accuracy": 0.864444, "macro_f1": 0.868393, "myringo_f1": 0.800000, "latency": "37,59 ms", "params": "28,01M"},
    "d": {"accuracy": 0.942222, "macro_f1": 0.942972, "myringo_f1": 0.896552, "latency": "10,33 ms", "params": "28,04M"},
    "g": {"accuracy": 0.966667, "macro_f1": 0.966883, "myringo_f1": 0.933333, "latency": "—", "params": "39,53M"},
}

TRAIN_VAL = {
    "a": {"best_f1": 0.935272, "epoch": 26},
    "b": {"best_f1": 0.923481, "epoch": 22},
    "c": {"best_f1": 0.928931, "epoch": 21},
    "d": {"best_f1": 0.966616, "epoch": 27},
    "g": {"best_f1": 0.984463, "epoch": 26},
}

CLINICAL = {
    "a": {"accuracy": 0.904444, "macro_f1": 0.905875, "balanced_accuracy": 0.904444,
          "macro_precision": 0.913166, "macro_recall": 0.904444, "macro_specificity": 0.976111,
          "mcc": 0.882196, "kappa": 0.880556, "roc_auc": 0.985883, "pr_auc": 0.959883},
    "b": {"accuracy": 0.864444, "macro_f1": 0.868587, "balanced_accuracy": 0.864444,
          "macro_precision": 0.891836, "macro_recall": 0.864444, "macro_specificity": 0.966111,
          "mcc": 0.836227, "kappa": 0.830556, "roc_auc": 0.974287, "pr_auc": 0.913499},
    "c": {"accuracy": 0.864444, "macro_f1": 0.868393, "balanced_accuracy": 0.864444,
          "macro_precision": 0.885562, "macro_recall": 0.864444, "macro_specificity": 0.966111,
          "mcc": 0.834599, "kappa": 0.830556, "roc_auc": 0.977198, "pr_auc": 0.940241},
    "d": {"accuracy": 0.942222, "macro_f1": 0.942972, "balanced_accuracy": 0.942222,
          "macro_precision": 0.945769, "macro_recall": 0.942222, "macro_specificity": 0.985556,
          "mcc": 0.928351, "kappa": 0.927778, "roc_auc": 0.982438, "pr_auc": 0.939130},
    "g": {"accuracy": 0.966667, "macro_f1": 0.966883, "balanced_accuracy": 0.966667,
          "macro_precision": 0.967312, "macro_recall": 0.966667, "macro_specificity": 0.991667,
          "mcc": 0.958387, "kappa": 0.958333, "roc_auc": 0.990883, "pr_auc": 0.981400},
}

PROXY_LOC = {
    "a_p_outer_ms": 0.9365, "d_p_outer_ms": 0.5714, "a_entropy_ms": 0.8262,
    "d_entropy_ms": 0.8801, "n_myringo": 72, "n_correct_d": 412, "n_test": 432,
}

# Macro-F1 on the common 4 classes, excluding AOM.
INTERNAL_F1_4 = {
    "a": 0.882344,
    "b": 0.835734,
    "c": 0.835491,
    "d": 0.928715,
    "g": 0.958604,
}

# Confusion matrices from MAD=1 JSON artifacts. Rows = true classes, columns = predicted classes.
CONFUSION_MATRICES = {
    "A": [[90, 0, 0, 0, 0], [0, 90, 0, 0, 0], [0, 0, 69, 0, 21], [0, 0, 0, 80, 10], [0, 0, 6, 6, 78]],
    "B": [[90, 0, 0, 0, 0], [0, 89, 1, 0, 0], [0, 0, 65, 0, 25], [0, 0, 0, 66, 24], [0, 0, 0, 11, 79]],
    "C": [[90, 0, 0, 0, 0], [0, 86, 4, 0, 0], [0, 0, 67, 0, 23], [0, 0, 0, 68, 22], [0, 0, 0, 12, 78]],
    "D": [[90, 0, 0, 0, 0], [0, 88, 2, 0, 0], [0, 0, 84, 0, 6], [0, 0, 0, 78, 12], [0, 0, 0, 6, 84]],
    "E": [[90, 0, 0, 0, 0], [0, 90, 0, 0, 0], [0, 0, 87, 0, 3], [0, 0, 0, 84, 6], [0, 0, 0, 6, 84]],
}
CM_CLASS_SHORT = ("AOM", "Cer", "COM", "Myr", "Normal")


prs = Presentation()
prs.slide_width = Inches(SW_IN)
prs.slide_height = Inches(SH_IN)
BLANK = prs.slide_layouts[6]

TITLES = []
page_no = 0

ATTN_DIR = ROOT / "runs" / "localization_eval" / "attention_maps"
ATTN_CLASS_DIR = ROOT / "docs" / "Project" / "Main" / "Presentation" / "Slides" / "figures" / "attention_classes"
ATTN_CLASS_META = json.loads((ATTN_CLASS_DIR / "attention_class_slides.json").read_text(encoding="utf-8"))
FIGSHARE_TEST_CSV = ROOT / "logs" / "test" / "figshare_all_mad_all_models_test.csv"


def load_figshare_metrics():
    """Đọc kết quả kiểm chứng Figshare từ artifact test cuối cùng."""
    result = {}
    if FIGSHARE_TEST_CSV.is_file():
        with FIGSHARE_TEST_CSV.open(encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh):
                result[(int(r["threshold"]), r["model"].upper())] = r
    return result


FIGSHARE_METRICS = load_figshare_metrics()
MAD_BACKUP_DIR = ROOT / "logs" / "backup"


def load_mad_internal_metrics():
    """Đọc test nội bộ 5 lớp của A–E cho từng ngưỡng MAD từ logs/backup."""
    result = {}
    for thr in range(1, 7):
        for key, _, _ in SLIDE_MODELS:
            clinical = MAD_BACKUP_DIR / f"mad_{thr}" / "figures" / f"clinical_metrics_evaluate_{key}.json"
            if clinical.is_file():
                data = json.loads(clinical.read_text(encoding="utf-8"))
                metrics = data.get("metrics", {})
                per_class = metrics.get("per_class_f1") or []
                result[(thr, key)] = {
                    "accuracy": metrics.get("accuracy"),
                    "macro_f1": metrics.get("macro_f1"),
                    "myringo_f1": per_class[3] if len(per_class) > 3 else None,
                    "n": data.get("n_samples"),
                }
                continue
            # mad_6 không có figures/: dùng test_evaluation.json của run.
            runs = [p for p in (MAD_BACKUP_DIR / f"mad_{thr}").glob(f"{key}_*") if p.is_dir()]
            eval_path = runs[0] / "test_evaluation.json" if runs else None
            if eval_path and eval_path.is_file():
                data = json.loads(eval_path.read_text(encoding="utf-8"))
                per_class = data.get("per_class_f1") or []
                if isinstance(per_class, dict):
                    myringo = per_class.get("Myringosclerosis")
                else:
                    myringo = per_class[3] if len(per_class) > 3 else None
                matrix = data.get("confusion_matrix") or []
                result[(thr, key)] = {
                    "accuracy": data.get("accuracy"),
                    "macro_f1": data.get("macro_f1"),
                    "myringo_f1": myringo,
                    "n": sum(sum(row) for row in matrix) if matrix else None,
                }
    return result


MAD_INTERNAL = load_mad_internal_metrics()


def fmt_pct(x):
    pct = Decimal(str(float(x) * 100)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{pct}%".replace(".", ",")


def fmt_f1(x):
    val = Decimal(str(float(x))).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    return f"{val}".replace(".", ",")


def fmt_f4(x):
    val = Decimal(str(float(x))).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
    return f"{val}".replace(".", ",")


# ---------------- Helpers ----------------
def add_slide():
    return prs.slides.add_slide(BLANK)


def add_page_number(slide):
    global page_no
    page_no += 1
    tb = slide.shapes.add_textbox(Inches(SW_IN - 0.9), Inches(SH_IN - 0.42),
                                  Inches(0.6), Inches(0.32))
    p = tb.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    r = p.add_run(); r.text = str(page_no)
    r.font.name = FONT; r.font.size = Pt(12); r.font.color.rgb = GRAY_BODY


def add_header(slide, title_text, accent=TEAL):
    TITLES.append(title_text)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(SW_IN), Inches(1.0))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY_DARK; bar.line.fill.background()
    bar.shadow.inherit = False
    acc = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.12), Inches(1.0))
    acc.fill.solid(); acc.fill.fore_color.rgb = accent; acc.line.fill.background()
    acc.shadow.inherit = False
    tb = slide.shapes.add_textbox(Inches(0.35), Inches(0.08), Inches(SW_IN - 0.7), Inches(0.85))
    tf = tb.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = title_text
    r.font.name = FONT; r.font.size = Pt(28); r.font.bold = True; r.font.color.rgb = WHITE


def add_bullets(slide, items, left=0.55, top=1.3, width=12.2, height=5.7, size=17):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame; tf.word_wrap = True
    first = True
    for it in items:
        lvl, text = it[0], it[1]
        col = it[2] if len(it) > 2 else None
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.level = lvl
        p.space_after = Pt(8)
        r = p.add_run()
        r.text = ("• " if lvl == 0 else "– ") + text
        r.font.name = FONT
        r.font.size = Pt(size if lvl == 0 else size - 2)
        if lvl == 0:
            r.font.bold = True; r.font.color.rgb = NAVY_DARK
        else:
            r.font.color.rgb = col or GRAY_BODY
    return tb


def add_two_col(slide, left_items, right_items, left_title="", right_title="",
                size=16, lx=0.55, rx=6.9, top=1.35, col_w=6.0):
    for x, t in ((lx, left_title), (rx, right_title)):
        if not t:
            continue
        tb = slide.shapes.add_textbox(Inches(x), Inches(top), Inches(col_w), Inches(0.4))
        p = tb.text_frame.paragraphs[0]; r = p.add_run(); r.text = t
        r.font.name = FONT; r.font.size = Pt(18); r.font.bold = True; r.font.color.rgb = TEAL
    add_bullets(slide, left_items, left=lx, top=top + 0.45, width=col_w, height=5.0, size=size)
    add_bullets(slide, right_items, left=rx, top=top + 0.45, width=col_w, height=5.0, size=size)


def add_table(slide, rows, x=0.55, y=1.3, w=12.2, h=None, fs=13, col_w=None, hl_last=False, hl_rows=None, hl_col=None):
    nr, nc = len(rows), len(rows[0])
    if h is None:
        h = 0.45 * nr
    shp = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = shp.table
    if col_w:
        tot = sum(col_w)
        for i, cw in enumerate(col_w):
            tbl.columns[i].width = Emu(int(Inches(w) * cw / tot))
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = TABLE_HDR
            elif (hl_rows and ri in hl_rows) or (hl_last and ri == nr - 1) or (hl_col is not None and ci == hl_col):
                cell.fill.fore_color.rgb = WARN
            else:
                cell.fill.fore_color.rgb = WHITE if ri % 2 else TABLE_ALT
            tf = cell.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if (ri == 0 and ci == 0) else PP_ALIGN.CENTER
            r = p.add_run(); r.text = str(val)
            r.font.name = FONT
            r.font.size = Pt(fs if ri else fs + 1)
            r.font.bold = (ri == 0) or (hl_last and ri == nr - 1) or (hl_rows and ri in hl_rows) or (hl_col is not None and ci == hl_col)
            r.font.color.rgb = WHITE if ri == 0 else NAVY_DARK
    return tbl


def add_card(slide, text, x, y, w, h, bg=WARN, fg=RED, size=18, bold=True):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid(); box.fill.fore_color.rgb = bg
    box.line.fill.background(); box.shadow.inherit = False
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.15)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    r.font.name = FONT; r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = fg
    return box


def note(slide, x, y, w, text, size=13, color=GRAY_BODY, bold=False, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.45))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = align
    r = p.add_run(); r.text = text
    r.font.name = FONT; r.font.size = Pt(size); r.font.color.rgb = color; r.font.bold = bold
    return tb


def add_kpi(slide, x, y, w, h, big, small, color=TEAL):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid(); box.fill.fore_color.rgb = LIGHT
    box.line.color.rgb = color; box.line.width = Pt(1.5)
    box.shadow.inherit = False
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.12)
    tf.margin_top = tf.margin_bottom = Inches(0.04)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(big)
    r.font.name = FONT; r.font.size = Pt(24); r.font.bold = True; r.font.color.rgb = color
    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run(); r2.text = str(small)
    r2.font.name = FONT; r2.font.size = Pt(11); r2.font.color.rgb = GRAY_BODY
    return box


def add_pill(slide, x, y, w, text, color=GREEN):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.42))
    box.fill.solid(); box.fill.fore_color.rgb = color
    box.line.fill.background(); box.shadow.inherit = False
    tf = box.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(text)
    r.font.name = FONT; r.font.size = Pt(12); r.font.bold = True; r.font.color.rgb = WHITE
    return box


def add_image(slide, path, x, y, w=None, h=None):
    p = Path(path)
    if not p.exists():
        add_card(slide, f"[thiếu ảnh: {p.name}]", x, y, w or 3.0, h or 2.0,
                 bg=LIGHT, fg=RED, size=12, bold=False)
        return None
    kw = {}
    if w: kw["width"] = Inches(w)
    if h: kw["height"] = Inches(h)
    return slide.shapes.add_picture(str(p), Inches(x), Inches(y), **kw)


def section_divider(title, subtitle=""):
    s = add_slide()
    TITLES.append(title)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(SW_IN), Inches(SH_IN))
    bg.fill.solid(); bg.fill.fore_color.rgb = NAVY_TITLE; bg.line.fill.background()
    bg.shadow.inherit = False
    tb = s.shapes.add_textbox(Inches(0.8), Inches(2.6), Inches(SW_IN - 1.6), Inches(1.5))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = title
    r.font.name = FONT; r.font.size = Pt(40); r.font.bold = True; r.font.color.rgb = WHITE
    if subtitle:
        p2 = tf.add_paragraph(); r2 = p2.add_run(); r2.text = subtitle
        r2.font.name = FONT; r2.font.size = Pt(20); r2.font.color.rgb = TEAL
    add_page_number(s)
    return s


# ---- Diagram helpers (pptx shapes) ----
def abox(slide, x, y, w, h, lines, fill, size=11, rounded=True):
    """lines: str hoặc list của (text, pt_size, bold, color)."""
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sp = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.fill.solid(); sp.fill.fore_color.rgb = fill
    sp.line.fill.background(); sp.shadow.inherit = False
    tf = sp.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    if isinstance(lines, str):
        lines = [lines]
    first = True
    for ln in lines:
        text, sz, bd, col = (ln if isinstance(ln, tuple) else (ln, size, True, WHITE))
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = text
        r.font.name = FONT; r.font.size = Pt(sz); r.font.bold = bd; r.font.color.rgb = col
    return sp


def arrh(slide, x, y, w=0.28, h=0.18, color=RED):
    a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid(); a.fill.fore_color.rgb = color; a.line.fill.background()
    a.shadow.inherit = False
    return a


def arrv(slide, x, y, w=0.18, h=0.24, color=RED):
    a = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(y), Inches(w), Inches(h))
    a.fill.solid(); a.fill.fore_color.rgb = color; a.line.fill.background()
    a.shadow.inherit = False
    return a


def legend_row(slide, y, items, x0=0.6, step=4.2):
    for i, (col, txt) in enumerate(items):
        x = x0 + i * step
        sq = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.22), Inches(0.22))
        sq.fill.solid(); sq.fill.fore_color.rgb = col; sq.line.fill.background()
        sq.shadow.inherit = False
        note(slide, x + 0.32, y - 0.05, step - 0.5, txt, size=12)


def connect(slide, x1, y1, x2, y2, color=RED, width=2.0, dashed=False):
    """Straight connector with arrow head at (x2,y2) — points INTO target box."""
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,
                                   Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    if dashed:
        c.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    ln = c._element.spPr.ln
    tail = OxmlElement("a:tailEnd")
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    ln.append(tail)
    return c


def elabel(slide, x, y, text, color=GRAY_BODY, w=1.3):
    """Small label placed next to a connector."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(0.22))
    tf = tb.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    r.font.name = FONT; r.font.size = Pt(9); r.font.bold = True; r.font.color.rgb = color
    return tb


# =============================================================================
# CHƯƠNG 1 — GIỚI THIỆU (S1–S5)
# =============================================================================

# S1 — Bìa
s = add_slide()
TITLES.append("Đề tài 6 — bìa")
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(SW_IN), Inches(SH_IN))
bg.fill.solid(); bg.fill.fore_color.rgb = NAVY_TITLE; bg.line.fill.background()
bg.shadow.inherit = False
strip = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(5.17), Inches(2.35), Inches(3.0), Inches(0.06))
strip.fill.solid(); strip.fill.fore_color.rgb = TEAL; strip.line.fill.background()
strip.shadow.inherit = False
tb = s.shapes.add_textbox(Inches(0.9), Inches(1.3), Inches(11.5), Inches(2.6))
tf = tb.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
r = p.add_run(); r.text = "ĐỀ TÀI 6"
r.font.name = FONT; r.font.size = Pt(22); r.font.bold = True; r.font.color.rgb = TEAL
p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
r2 = p2.add_run()
r2.text = "Xây dựng và cải tiến mô hình học sâu ConvNeXt-Tiny kết hợp Multi-Scale Feature Fusion cho phân loại ảnh nội soi tai"
r2.font.name = FONT; r2.font.size = Pt(32); r2.font.bold = True; r2.font.color.rgb = WHITE
tb2 = s.shapes.add_textbox(Inches(0.9), Inches(4.9), Inches(11.5), Inches(1.8))
tf2 = tb2.text_frame
for i, line in enumerate(["Trần Khôi Nguyên — MIT26004", "GVHD: ............", "HUFLIT — IT252DLNA"]):
    p3 = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    r3 = p3.add_run(); r3.text = line
    r3.font.name = FONT; r3.font.size = Pt(18); r3.font.color.rgb = WHITE
add_page_number(s)

# S2 — 1.1 Giới thiệu đề tài
s = add_slide(); add_header(s, "1.1 Giới thiệu đề tài")
add_bullets(s, [
    (0, "Bệnh tai (AOM, COM, Cerumen, Myringosclerosis) chẩn đoán chủ yếu bằng nội soi thủ công"),
    (0, "Thiếu chuyên khoa tai ở vùng xa → chẩn đoán muộn, dễ sai sót"),
    (0, "Deep learning trên ảnh nội soi = công cụ sàng lọc hỗ trợ, KHÔNG thay bác sĩ"),
    (0, "Ảnh nội soi chất lượng biến động (ánh sáng, góc chụp, phủ sợi/mủ) → cần mô hình bền vững"),
    (0, "Yêu cầu khoa học: chống data leakage, chống overfitting, đánh giá trung thực"),
], top=1.5, size=18)
add_page_number(s)

# S3 — 1.2 Mục tiêu và nội dung
s = add_slide(); add_header(s, "1.2 Mục tiêu và nội dung đề tài")
add_two_col(s,
    [(0, "Nội dung nghiên cứu"),
     (1, "Tiền xử lý: dedupe, MAD clustering chống leak"),
     (1, "Thiết kế & cải tiến mô hình: A baseline; B concat; C weighted; D attention; E uncertainty fusion"),
     (1, "Hậu xử lý / đánh giá: vùng chú ý, độ trùng mask, ảnh khác nguồn"),
     (1, "Demo dự đoán + bản đồ chú ý")],
    [(0, "Mục tiêu nghiên cứu"),
     (1, "Độ chính xác cao (macro-F1)"),
     (1, "Cân bằng giữa các lớp (per-class F1)"),
     (1, "Chống leakage giữa train/test"),
     (1, "Giải thích được bằng bản đồ chú ý"),
     (1, "Kiểm chứng tổng quát hoá trên dataset ngoài (Figshare)")],
    left_title="Nội dung", right_title="Mục tiêu")
add_page_number(s)

# S4 — 1.3 Giới hạn
s = add_slide(); add_header(s, "1.3 Giới hạn đề tài")
add_bullets(s, [
    (0, "Phạm vi dữ liệu"),
    (1, "1 dataset nội bộ: Kaggle Otoscopic (5 lớp, 3000 file từ ~484 ảnh gốc, mỗi ảnh có 6 bản xoay/lật)"),
    (1, "Thêm 1 bộ ảnh khác nguồn: Figshare (4 lớp — không có AOM, 160 ảnh test)"),
    (0, "Phạm vi kỹ thuật"),
    (1, "So sánh 5 mô hình nội bộ A–E; có slide đối chiếu riêng với mô hình ConvNeXt-T trong bài báo gốc"),
    (1, "Image-level classification — KHÔNG phải phát hiện (detection) hay phân vùng (segmentation)"),
    (0, "Ngoài phạm vi"),
    (1, "Không phân tích yếu tố lâm sàng, di truyền, phác đồ điều trị"),
    (1, "Không chẩn đoán thời gian thực trên thiết bị y tế"),
], top=1.4, size=16)
add_page_number(s)

# S5 — 1.4 Cấu trúc báo cáo
s = add_slide(); add_header(s, "1.4 Cấu trúc bài trình bày (theo khung báo cáo cuối kỳ)")
add_table(s, [
    ["Chương", "Nội dung", "Slides"],
    ["1. Giới thiệu", "Động cơ, mục tiêu, giới hạn, cấu trúc", "S1–S5"],
    ["2. Cơ sở lý thuyết", "ConvNeXt, depthwise/pointwise, khối ConvNeXt, nhiều tỉ lệ, metric, leakage", "S6–S12"],
    ["3. Phương pháp", "Yêu cầu, pipeline 5 bước, tiền xử lý, chia tập, tăng dữ liệu, train/đánh giá, A–E, đối chiếu bài báo", "S14–S28"],
    ["4. Hiện thực kết quả", "Hệ thống, kết quả nội bộ, metric lâm sàng, ảnh khác nguồn, định vị", "S30–S38"],
    ["5. Kết luận", "Kết quả đạt được, ưu nhược, hướng mở rộng", "S40–S42"],
    ["Tài liệu tham khảo + Q&A", "", "S43–S44"],
], y=1.5, fs=14, col_w=[3, 7.5, 1.7], hl_last=False)
add_page_number(s)

# =============================================================================
# CHƯƠNG 2 — CƠ SỞ LÝ THUYẾT (chỉ nền tảng)
# =============================================================================
section_divider("CHƯƠNG 2", "Cơ sở lý thuyết")

# S7 — 2.1 ConvNeXt
s = add_slide(); add_header(s, "2.1 ConvNeXt — vì sao vẫn dùng mạng tích chập")
add_bullets(s, [
    (0, "Ý chính:"),
    (1, "CNN cũ (ResNet) nhìn tốt chi tiết nhưng chỉ thấy vùng nhỏ quanh mỗi điểm"),
    (1, "ViT nhìn được cả ảnh nhưng chia ảnh thành ô cố định → mất chi tiết nhỏ, tốn tính toán"),
    (1, "ConvNeXt (2022) lấy ý tưởng hay của ViT để sửa CNN — vẫn là tích chập, nên vẫn nhanh"),
    (0, "Cấu trúc tổng quan: ảnh → chia ô 4×4 → 4 stage → gom lại (GAP) → lớp phân loại"),
    (0, "ConvNeXt-Tiny là bản gọn nhất; đề tài dùng nó làm xương sống cho các mô hình ở chương 3"),
], top=1.3, size=16, height=3.3)
add_table(s, [
    ["Stage", "Kích thước @224px", "Nghĩa dễ hiểu"],
    ["stage 2", "192 kênh · 28×28", "còn nét cục bộ — vết nhỏ, đường viền"],
    ["stage 3", "384 kênh · 14×14", "vừa có hình dạng, vừa còn vị trí"],
    ["stage 4", "768 kênh · 7×7", "hiểu ngữ cảnh cả ảnh nhưng mất vị trí chi tiết"],
], x=0.55, y=4.6, w=12.2, fs=13, col_w=[2.0, 3.5, 6.7])
add_page_number(s)

# S8 — 2.2 Bên trong một khối ConvNeXt (diagram)
s = add_slide(); add_header(s, "2.2 Bên trong một khối ConvNeXt")
abox(s, 0.25, 2.05, 1.15, 0.95, [("Đầu vào", 10, True, WHITE), ("(C, H, W)", 9, False, WHITE)], NAVY_DARK)
arrh(s, 1.42, 2.43, w=0.22)
abox(s, 1.70, 1.95, 1.75, 1.15, [("Depthwise 7×7", 11, True, WHITE), ("nhìn rộng hơn", 9, False, WHITE)], TEAL)
arrh(s, 3.47, 2.43, w=0.22)
abox(s, 3.75, 2.05, 1.25, 0.95, [("LayerNorm", 10, True, WHITE), ("chuẩn hoá", 9, False, WHITE)], NAVY_DARK)
arrh(s, 5.02, 2.43, w=0.22)
abox(s, 5.30, 1.95, 1.95, 1.15, [("Pointwise 1×1", 11, True, WHITE), ("mở rộng 4×", 9, False, WHITE)], PURPLE)
arrh(s, 7.27, 2.43, w=0.22)
abox(s, 7.55, 2.05, 1.05, 0.95, [("GELU", 10, True, WHITE), ("kích hoạt", 9, False, WHITE)], NAVY_DARK)
arrh(s, 8.62, 2.43, w=0.22)
abox(s, 8.90, 1.95, 1.65, 1.15, [("Pointwise 1×1", 11, True, WHITE), ("nén lại", 9, False, WHITE)], GREEN)
arrh(s, 10.57, 2.43, w=0.22)
abox(s, 10.85, 2.05, 1.45, 0.95, [("Cộng nối", 10, True, WHITE), ("đường tắt", 9, False, WHITE)], NAVY_DARK)
note(s, 0.45, 1.45, 12.4, "Luồng chính: từng bước một — nhìn rộng hơn, trộn kênh, rồi cộng lại với đầu vào (đường tắt).", size=14)
note(s, 0.45, 3.35, 12.4, "Đường tắt (residual): cộng đầu vào vào đầu ra → lớp sau không bị mất thông tin, huấn luyện dễ hơn.", size=14)
add_table(s, [
    ["Thành phần", "Làm gì (nói đơn giản)"],
    ["Stem — tích chập 4×4", "Chia ảnh thành ô rời nhau, giảm kích thước 4 lần ngay từ đầu"],
    ["Depthwise — tích chập 7×7", "Mỗi kênh tự nhìn một vùng rộng hơn (7×7 thay vì 3×3) — mở rộng tầm mắt"],
    ["Pointwise — tích chập 1×1", "Trộn thông tin giữa các kênh; mở rộng 4 lần rồi nén lại để học nhiều mà vẫn nhẹ"],
    ["LayerNorm / GELU", "chuẩn hoá và kích hoạt mềm, giúp huấn luyện ổn định hơn"],
    ["Layer Scale", "Nhân đầu ra khối với một hệ số nhỏ tự học — giúp khối mới không làm xáo trộn mạng lúc đầu"],
    ["Drop Path", "Thỉnh thoảng bỏ qua cả một khối trong lúc huấn luyện — ép mạng không lạy quá vào một đường"],
    ["Giữa các stage: giảm 2 lần", "Ảnh nhỏ dần, số kênh tăng dần — thông tin được cô đọng, không bị tràn"],
    ["GAP ở cuối", "Gom mỗi kênh thành 1 số → thành một vector đưa vào lớp phân loại"],
], x=0.45, y=3.85, w=12.4, h=3.05, fs=11, col_w=[3.9, 8.5])
note(s, 0.45, 6.98, 11.65, "Nguồn: AI Việt Nam — ConvNeXt. Layer Scale/Drop Path không vẽ trong sơ đồ để tránh rối; xem ở bảng trên.", size=9)
add_page_number(s)

# S9 — 2.2 (tiếp) Depthwise vs Pointwise (theo AI Việt Nam, mục III.2.1)
s = add_slide(); add_header(s, "2.2 (tiếp) — Depthwise & Pointwise khác Conv thường thế nào")
note(s, 0.45, 1.2, 12.4, "Conv thường làm 2 việc cùng lúc: nhìn vùng (k×k) + trộn kênh. ConvNeXt tách thành 2 bước riêng — nhẹ hơn mà vẫn nhìn rộng.", size=14)
abox(s, 0.35, 1.85, 3.85, 1.5, [("Conv thường", 14, True, WHITE),
                                 ("kernel C×k×k", 11, False, WHITE),
                                 ("nhìn vùng + trộn kênh cùng lúc", 10, False, WHITE)], NAVY_DARK)
arrh(s, 4.28, 2.55)
abox(s, 4.5, 1.85, 3.9, 1.5, [("Depthwise", 14, True, WHITE),
                               ("mỗi kênh 1 kernel k×k", 11, False, WHITE),
                               ("chỉ nhìn vùng, không trộn kênh", 10, False, WHITE)], TEAL)
arrh(s, 8.48, 2.55)
abox(s, 8.7, 1.85, 4.05, 1.5, [("Pointwise", 14, True, WHITE),
                                ("kernel C×1×1", 11, False, WHITE),
                                ("chỉ trộn kênh, không nhìn vùng", 10, False, WHITE)], PURPLE)
add_table(s, [
    ["Loại", "Kernel", "Làm gì", "Chi phí"],
    ["Conv thường", "C×k×k", "nhìn vùng + trộn kênh cùng lúc", "C×H×W×k²×n"],
    ["Depthwise", "k×k (mỗi kênh)", "chỉ lấy đặc trưng không gian", "C×H×W×k²  (rẻ hơn n lần)"],
    ["Pointwise", "C×1×1", "trộn C kênh → n kênh", "n×C×H×W"],
    ["Tách ra (tổng)", "—", "kết quả như conv thường", "C×H×W×(k²+n)"],
], x=0.45, y=3.65, w=12.4, h=2.05, fs=11.5, col_w=[2.6, 2.6, 3.6, 3.6])
note(s, 0.45, 5.85, 12.4, "Tỉ lệ chi phí = 1/n + 1/k² → tách ra rẻ hơn nhiều. Nhờ đó ConvNeXt dùng kernel 7×7: nhìn 49 điểm thay vì 9 điểm của 3×3.", size=12)
note(s, 0.45, 6.35, 12.4, "Code: nn.Conv2d(dim, dim, kernel_size=7, padding=3, groups=dim). groups=dim → mỗi kênh tự tích chập; padding=3 giữ nguyên kích thước.", size=11)
note(s, 0.45, 6.9, 11.6, "Nguồn: AI Việt Nam — ConvNeXt, mục III.2.1–III.2.2 (tr. 9–12).", size=9)
add_page_number(s)

# S10 — 2.3 Nhiều tỉ lệ & attention (ý tưởng chung, chưa gắn tên model)
s = add_slide(); add_header(s, "2.3 Nhiều tỉ lệ và attention — ý tưởng chung")
add_bullets(s, [
    (0, "Hai loại thông tin cần lấy cùng lúc:"),
    (1, "Tầng nông → còn chi tiết nhỏ (vết xơ, đường viền màng nhĩ) nhưng chưa hiểu bệnh"),
    (1, "Tầng sâu → hiểu ngữ cảnh nhưng bị nén, mất chỗ của tổn thương"),
    (0, "Ba cách ghép thông tin (nói chung — chưa gắn tên mô hình):"),
    (1, "Nối lại thành một vector dài — đơn giản nhất"),
    (1, "Học trọng số: tầng nào quan trọng hơn thì trọng số lớn hơn"),
    (1, "Để tầng sâu \"hỏi\" tầng nông: câu hỏi (Q) so với bản đồ chi tiết (K, V) → ra vùng cần nhìn"),
    (0, "Attention hiểu nhanh: Q là câu hỏi, K/V là bản đồ chi tiết; nhân chúng lại với nhau để biết \"nhìn chỗ nào\""),
    (0, "→ Chương 3 sẽ chỉ cụ thể đề tài biến mỗi cách trên thành từng mô hình thế nào"),
], top=1.4, size=16)
add_page_number(s)

# S10 — 2.4 Metric
s = add_slide(); add_header(s, "2.4 Đọc kết quả thế nào — hệ metric")
add_table(s, [
    ["Nhóm", "Metric theo bài giảng", "Đề tài dùng cái nào"],
    ["Phân loại", "Top-1 / Top-5 Accuracy", "Top-1 = accuracy; Top-5 luôn = 1.0 vì chỉ có 5 lớp"],
    ["Phát hiện", "IoU, mAP theo thang COCO", "Không dùng trực tiếp (thiếu bbox GT); IoU trên attention chỉ là ước lượng tham khảo"],
    ["Phân vùng / Sinh", "Dice, FID", "Có Dice (so attention với mask GT); không dùng FID (không sinh ảnh)"],
    ["Tổng hợp", "macro-F1, per-class P/R/F1, ma trận nhầm", "Thang đo chính — vì các lớp không đều nhau"],
], x=0.45, y=1.35, w=12.4, fs=12, col_w=[2.2, 4.4, 5.8])
add_bullets(s, [
    (0, "Giải thích nhanh:"),
    (1, "Top-1: lớp dự đoán cao nhất có đúng không | macro-F1: trung bình F1 từng lớp → không thiên lớp nhiều ảnh"),
    (1, "IoU / Dice: độ trùng giữa hai vùng (càng gần 1 càng khớp) | ma trận nhầm: nhầm lớp nào sang lớp nào"),
], top=4.5, size=14, height=2.3)
add_page_number(s)

# S11 — 2.5 Data leakage (khái niệm, chưa nói thuật toán)
s = add_slide(); add_header(s, "2.5 Cái bẫy cần tránh — dữ liệu bị lọt", accent=RED)
add_bullets(s, [
    (0, "Dữ liệu lọt (leakage) là gì:"),
    (1, "Cùng một ảnh gốc, nhưng bản lật/xoay của nó nằm ở train trong khi bản gốc nằm ở test"),
    (1, "Mô hình không cần học bệnh — nó chỉ cần nhớ ảnh đó → số liệu tăng giả"),
    (0, "Hậu quả trong đề tài này:"),
    (1, "Dataset Kaggle có 3000 file nhưng chỉ ~484 ảnh gốc; mỗi ảnh được nhân thành 6 bản (xoay/lật)"),
    (1, "Chia ngẫu nhiên theo file → 99,1% ảnh test có \"bản sinh đôi\" trong train"),
    (1, "Kết quả F1 0,98–0,99 lúc đó KHÔNG tin được"),
    (0, "Nguyên tắc chung: các bản cùng nguồn phải nằm chung một nhóm trước khi chia train/test"),
], top=1.45, size=16)
add_card(s, "Cách đề tài gom nhóm (MAD) và chọn ngưỡng → xem chi tiết ở CHƯƠNG 3",
         0.7, 5.9, 11.9, 0.75, bg=LIGHT, fg=NAVY_DARK, size=16, bold=True)
add_page_number(s)

# =============================================================================
# CHƯƠNG 3 — PHƯƠNG PHÁP (tiền xử lý, tăng dữ liệu, split, A–E)
# =============================================================================
section_divider("CHƯƠNG 3", "Phương pháp")

# S13 — 3.1 Yêu cầu bài toán
s = add_slide(); add_header(s, "3.1 Yêu cầu bài toán")
add_two_col(s,
    [(0, "Đầu vào / đầu ra"),
     (1, "Input: ảnh nội soi tai 5 lớp bệnh lý"),
     (1, "Output: nhãn lớp + vùng attention + điểm tự tin"),
     (1, "Chạy được thời gian thực trên GPU thường"),
     (1, "Mỗi lần chạy phải ra cùng kết quả (seed cố định)")],
    [(0, "Ràng buộc"),
     (1, "Train từ đầu (không dùng trọng số có sẵn) để so sánh công bằng"),
     (1, "Khoảng 28 triệu tham số — vừa với RTX 4050 6GB"),
     (1, "Seed 42, cấu hình lưu thành JSON trong runs/"),
     (1, "Chia dữ liệu phải chống lọt theo nhóm ảnh gốc")],
    left_title="Bài toán", right_title="Ràng buộc")
add_page_number(s)

# S14 — 3.2 Pipeline tổng thể
s = add_slide(); add_header(s, "3.2 Pipeline tổng thể")
band = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.25), Inches(2.15), Inches(12.85), Inches(1.9))
band.fill.solid(); band.fill.fore_color.rgb = LIGHT
band.line.fill.background(); band.shadow.inherit = False
steps = [
    ("Dữ liệu thô", NAVY_DARK),
    ("Tiền xử lý dữ liệu", TEAL),
    ("Chia tập Train / Validation / Test", NAVY_DARK),
    ("Data Augmentation", TEAL),
    ("Train + Đánh giá", GREEN),
]
x0, y0, bw, bh, gap = 0.4, 2.35, 2.2, 1.5, 0.35
for i, (txt, col) in enumerate(steps):
    x = x0 + i * (bw + gap)
    abox(s, x, y0, bw, bh, txt, col, size=13)
    if i < len(steps) - 1:
        arrh(s, x + bw, y0 + bh / 2 - 0.1, w=gap, h=0.2)
note(s, 1.0, 4.55, 11.3, "Năm bước, mỗi bước có slide riêng ở phần sau.",
     size=16, color=NAVY_DARK, bold=True, align=PP_ALIGN.CENTER)
add_page_number(s)

# S15 — 3.2.1 Dữ liệu thô
s = add_slide(); add_header(s, "3.2.1 Dữ liệu thô — bộ ảnh bắt đầu")
add_kpi(s, 0.55, 1.3, 3.9, 0.95, "3.000", "file ảnh Kaggle", TEAL)
add_kpi(s, 4.6, 1.3, 3.9, 0.95, "~484", "ảnh gốc", PURPLE)
add_kpi(s, 8.65, 1.3, 4.1, 0.95, "5", "lớp bệnh tai", GREEN)
add_card(s, "5 lớp: AOM (viêm tai giữa cấp), Cerumen (nút ráy tai), COM (viêm tai giữa mạn), Myringosclerosis (xơ màng nhĩ), Normal (bình thường).",
         0.55, 2.45, 12.2, 0.6, bg=LIGHT, fg=NAVY_DARK, size=12, bold=False)
add_bullets(s, [
    (0, "Mỗi ảnh gốc được nhân thành 6 bản xoay/lật → 3.000 file từ ~484 ảnh."),
    (0, "Ảnh khác nhau về ánh sáng, góc chụp, có sợi bông hoặc mủ → mô hình dễ nhầm."),
    (0, "Các bản cùng nguồn là 'ảnh sinh đôi'. Chia ngẫu nhiên theo file → bản này ở train, bản kia ở test."),
], top=3.2, height=2.5, size=15)
add_card(s, "Vì vậy: gom ảnh sinh đôi thành một nhóm TRƯỚC khi chia tập.",
         0.7, 5.95, 11.9, 0.8, bg=WARN, fg=RED, size=16)
add_page_number(s)

# S16 — 3.2.2 Tiền xử lý dữ liệu
s = add_slide(); add_header(s, "3.2.2 Tiền xử lý dữ liệu")
add_pill(s, 10.1, 1.06, 2.65, "Ngưỡng chốt: MAD = 1", GREEN)
add_table(s, [
    ["Việc làm", "Lý do / số liệu thực chạy"],
    ["Kiểm tra ảnh hư", "Mở từng ảnh bằng PIL; cả 3 tập đều 0 ảnh hư."],
    ["Đọc nhãn từ tên thư mục", "AOM, Cerumen, COM, Myringo, Normal — không gán tay."],
    ["Chuyển xám + thu nhỏ 64×64", "Chỉ để so ảnh giống nhau; không đưa vào mô hình."],
    ["MD5", "Tạo mã băm cho từng file → tìm file y hệt nhau."],
    ["MAD", "Khoảng cách nhỏ nhất giữa ảnh và 6 bản xoay/lật của ảnh khác. Càng nhỏ → càng có thể cùng ảnh gốc."],
    ["Union-Find", "Gộp ảnh cùng nhóm thành 1 cụm; MAD = 1 → 486 cụm Kaggle, 0 cụm trộn 2 lớp."],
    ["Kiểm tra trùng lặp", "78 nhóm trùng MD5, 5.892 cặp ảnh gần giống (log 01)."],
], y=1.6, h=4.5, fs=12.5, col_w=[3.6, 8.6])
add_card(s, "Vì sao chọn MAD = 1: ngưỡng nhỏ → ít gộp nhầm ảnh khác bệnh. Đổi lại vẫn sót vài cặp sinh đôi — chấp nhận để tránh lỗi nghiêm trọng hơn.",
         0.7, 6.3, 11.9, 0.7, bg=LIGHT, fg=NAVY_DARK, size=12)
add_page_number(s)

# S17 — 3.2.3 Chia tập Train / Validation / Test
s = add_slide(); add_header(s, "3.2.3 Chia tập Train / Validation / Test", accent=GREEN)
add_pill(s, 9.9, 1.06, 2.85, "70 / 15 / 15 · seed 42", GREEN)
add_bullets(s, [
    (0, "Lấy các cụm ảnh đã gom ở bước tiền xử lý."),
    (0, "Chia theo CỤM, không theo từng file — 6 bản xoay/lật của cùng một ảnh luôn nằm chung một tập."),
    (0, "Tỉ lệ 70 / 15 / 15, seed 42 → chạy lại ra đúng tập cũ."),
    (0, "Sau khi chia, kiểm tra số cụm, cụm lớn nhất và cụm trộn lớp (4 ô bên dưới)."),
], top=1.45, height=3.4, size=15)
add_kpi(s, 0.55, 5.05, 2.95, 0.85, "486", "cụm ảnh Kaggle", TEAL)
add_kpi(s, 3.65, 5.05, 2.95, 0.85, "12", "ảnh trong cụm lớn nhất", GREEN)
add_kpi(s, 6.75, 5.05, 2.95, 0.85, "0", "cụm trộn 2 lớp", PURPLE)
add_kpi(s, 9.85, 5.05, 2.95, 0.85, "2100/450/450", "train / val / test", NAVY_DARK)
add_card(s, "Figshare (bộ ảnh khác nguồn): 799 cụm, 73 cụm lệch tập, 79 cặp nằm khác tập. Chỉ kiểm chứng sau khi đã chốt ngưỡng — không dùng để chọn ngưỡng.",
         0.55, 6.15, 12.2, 0.7, bg=LIGHT, fg=NAVY_DARK, size=11, bold=False)
add_page_number(s)

# S18 — 3.2.4 Data Augmentation (tăng dữ liệu)
s = add_slide(); add_header(s, "3.2.4 Data Augmentation (tăng dữ liệu)")
add_pill(s, 8.15, 1.08, 2.1, "Sau khi chia tập", TEAL)
add_pill(s, 10.4, 1.08, 2.4, "Chỉ trên tập train", GREEN)
add_table(s, [
    ["Cách tăng (log 02)", "Giá trị chạy / tác dụng"],
    ["Lật ngang", "horizontal_flip = true → thêm hướng nhìn cho cùng tổn thương."],
    ["Xoay nhỏ", "rotation_max_deg = 12 → góc chụp hơi khác vẫn nhận ra bệnh."],
    ["Đổi sáng / tương phản", "brightness 0.2 · contrast 0.2 → chụp sáng/tối hơn vẫn đoán được."],
    ["Đổi màu", "saturation 0.1 → đổi nhẹ, không làm sai màu màng nhĩ."],
    ["Không lật dọc", "vertical_flip = false (bộ gốc đã có bản lật dọc)."],
], y=1.65, h=2.6, fs=12, col_w=[4.4, 7.8])
add_card(s, "Không lật dọc: bộ Kaggle đã có sẵn 6 kiểu xoay/lật, gồm bản lật dọc. Lật thêm dễ tạo bản trùng với ảnh test.",
         0.7, 4.35, 11.9, 0.8, bg=WARN, fg=RED, size=13)
add_kpi(s, 0.55, 5.15, 3.9, 0.9, "2.100 → 10.000", "ảnh train sau tăng", TEAL)
add_kpi(s, 4.6, 5.15, 3.9, 0.9, "2.000", "ảnh cho mỗi lớp", GREEN)
add_kpi(s, 8.65, 5.15, 4.1, 0.9, "450 / 450", "val / test giữ nguyên", PURPLE)
note(s, 0.55, 6.25, 12.2, "Val và test không tăng dữ liệu → số liệu vẫn phản ánh ảnh thật.",
     size=13, bold=True, color=NAVY_DARK)
add_page_number(s)

# S19 — 3.2.5 Huấn luyện
s = add_slide(); add_header(s, "3.2.5 Huấn luyện")
add_pill(s, 9.8, 1.06, 2.95, "Seed 42 · học từ đầu", GREEN)
add_table(s, [
    ["Thiết lập", "Giá trị", "Ý nghĩa ngắn"],
    ["Khởi tạo", "Từ đầu", "Không dùng trọng số có sẵn → so sánh công bằng."],
    ["Tiền xử lý ảnh", "Resize ~256 → crop 224 → Normalize", "Train: RandomResizedCrop; eval: CenterCrop; chuẩn ImageNet mean/std."],
    ["Batch / seed", "8 / 42", "Chạy lại ra cùng kết quả."],
    ["Số lượt tối đa", "30 epoch", "Giới hạn số lần đi qua tập train."],
    ["Tối ưu", "AdamW, lr 0.0001", "Cách cập nhật trọng số."],
    ["Giảm tốc độ học", "warmup 5, cosine", "Vào học ổn định rồi học chậm dần."],
    ["Dừng sớm", "patience 10", "10 lượt không tốt hơn thì dừng."],
    ["Chọn mô hình", "macro-F1 cao nhất trên val", "Chọn theo F1, không theo accuracy."],
    ["So sánh", "A–E", "Cùng seed, cùng cách chia tập."],
    ["Epoch tốt nhất", "A 26 · B 22 · C 21 · D 27 · E 26", "Lấy checkpoint F1 cao nhất trên val (best_meta.json)."],
], y=1.35, h=4.7, fs=11, col_w=[2.8, 3.6, 5.8])
add_card(s, "Val macro-F1 tốt nhất: A 0,9353 · B 0,9235 · C 0,9289 · D 0,9666 · E 0,9845. Nguồn: best_meta.json trong logs/backup/mad_1.",
         0.7, 6.25, 11.9, 0.7, bg=LIGHT, fg=NAVY_DARK, size=11.5, bold=False)
add_page_number(s)

# S20 — 3.2.6 Đánh giá
s = add_slide(); add_header(s, "3.2.6 Đánh giá")
abox(s, 0.55, 1.35, 3.9, 1.25, [("Test nội bộ", 14, True, WHITE),
                                ("450 ảnh · 5 lớp", 12, False, WHITE)], NAVY_DARK)
abox(s, 4.6, 1.35, 3.9, 1.25, [("Nhiều lần đổi tập", 14, True, WHITE),
                               ("Thử lại trên các nhóm ảnh khác", 11, False, WHITE)], TEAL)
abox(s, 8.65, 1.35, 4.1, 1.25, [("Figshare", 14, True, WHITE),
                                ("160 ảnh · 4 lớp · máy khác", 12, False, WHITE)], PURPLE)
add_bullets(s, [
    (0, "macro-F1: thang đo chính — trung bình F1 của từng lớp, không thiên lớp nhiều ảnh."),
    (0, "F1 từng lớp: thấy lớp nào còn yếu (ví dụ Myringosclerosis)."),
    (0, "Metric y khoa (đã chạy cho A): ROC-AUC 0,986 · PR-AUC 0,960 · MCC 0,882 · specificity 0,976."),
    (0, "Ma trận nhầm: biết mô hình nhầm lớp nào sang lớp nào."),
    (0, "Accuracy: chỉ để tham khảo, vì các lớp không đều nhau."),
    (0, "Thử lại nhiều lần: đổi nhóm ảnh để xem kết quả có giữ được không."),
], top=2.85, height=2.5, size=14)
add_card(s, "Ảnh chú ý (Grad-CAM) chỉ để minh hoạ. Không có mask chuẩn → không báo IoU/Dice như số liệu chắc chắn.",
         0.7, 5.5, 11.9, 0.85, bg=WARN, fg=RED, size=14)
note(s, 0.55, 6.45, 12.2, "Figshare chỉ kiểm chứng sau khi đã chốt MAD = 1 — không dùng để chọn ngưỡng.",
     size=12.5, bold=True, color=NAVY_DARK)
add_page_number(s)

# S22 — 3.3 Mô hình A (diagram) — README-style connector arrows
s = add_slide(); add_header(s, "3.3 Mô hình A — Baseline ConvNeXt-Tiny")
abox(s, 0.35, 1.55, 1.45, 0.75, [("Ảnh", 12, True, WHITE), ("224×224", 10, False, WHITE)], NAVY_DARK)
stages_a = [
    (2.05, "Stem 4×4", "56×56 · 96"),
    (3.75, "Stage 1", "56×56 · 96"),
    (5.45, "Stage 2", "28×28 · 192"),
    (7.15, "Stage 3", "14×14 · 384"),
    (8.85, "Stage 4", "7×7 · 768"),
]
for x, t1, t2 in stages_a:
    abox(s, x, 1.55, 1.5, 0.75, [(t1, 11, True, WHITE), (t2, 9, False, TEAL)], NAVY_DARK)
connect(s, 1.80, 1.925, 2.01, 1.925)
for i in range(len(stages_a) - 1):
    x = stages_a[i][0] + 1.5
    connect(s, x, 1.925, x + 0.20, 1.925)
abox(s, 10.55, 1.55, 1.1, 0.75, [("GAP", 11, True, WHITE), ("→768", 9, False, WHITE)], TEAL)
connect(s, 10.35, 1.925, 10.51, 1.925)
abox(s, 11.85, 1.55, 1.1, 0.75, [("Head", 11, True, WHITE), ("768→5", 9, False, WHITE)], GREEN)
connect(s, 11.65, 1.925, 11.81, 1.925)
abox(s, 11.6, 2.75, 1.6, 0.45, [("5 lớp bệnh lý", 11, True, WHITE)], NAVY_DARK)
connect(s, 12.4, 2.30, 12.4, 2.73)
note(s, 0.45, 3.5, 12.3, "Diễn giải: A chỉ lấy tầng cuối (stage 4) → GAP (gộp toàn bản đồ thành 1 vector 768 chiều) → bộ phân lớp. Thông tin vị trí bị mất ở bước gộp.", size=14)
add_bullets(s, [
    (0, "Vai trò: mốc so sánh — mọi cải tiến B–E đối chiếu lại đây"),
    (0, f"27,82 triệu tham số | Test nội bộ: {fmt_pct(INTERNAL['a']['accuracy'])} · macro-F1 {fmt_f1(INTERNAL['a']['macro_f1'])}"),
], top=4.5, size=16, height=1.2)
add_page_number(s)

# S23 — 3.3 Mô hình B (diagram) — README-style branches
s = add_slide(); add_header(s, "3.3 Mô hình B — Concat-Fusion")
abox(s, 5.7, 1.15, 1.9, 0.4, [("Ảnh 224×224", 11, True, WHITE)], NAVY_DARK)
abox(s, 4.4, 1.8, 4.5, 0.4, [("stem + stage 1", 11, True, WHITE)], NAVY_DARK)
connect(s, 6.65, 1.55, 6.65, 1.78)
branches_b = [
    (0.6, TEAL, "Stage 2 · 28×28 · 192", "GAP → LN → Linear 128", 5.1, 2.4),
    (4.85, GREEN, "Stage 3 · 14×14 · 384", "GAP → LN → Linear 128", 6.65, 6.65),
    (9.1, PURPLE, "Stage 4 · 7×7 · 768", "GAP → LN → Linear 128", 8.2, 10.9),
]
for x, col, t1, t2, sx, tx in branches_b:
    abox(s, x, 2.6, 3.6, 0.8, [(t1, 11, True, WHITE), (t2, 10, False, WHITE)], col)
    connect(s, sx, 2.20, tx, 2.58, color=col, dashed=True)
abox(s, 4.2, 3.75, 4.9, 0.5, [("Concat 3 vector → 384", 12, True, WHITE)], NAVY_DARK)
connect(s, 2.4, 3.40, 5.0, 3.73, color=TEAL)
connect(s, 6.65, 3.40, 6.65, 3.73, color=GREEN)
connect(s, 10.9, 3.40, 8.3, 3.73, color=PURPLE)
abox(s, 4.2, 4.55, 4.9, 0.5, [("Dropout 0.2 → Linear 384 → 5", 12, True, WHITE)], GREEN)
connect(s, 6.65, 4.25, 6.65, 4.53)
abox(s, 5.4, 5.3, 2.5, 0.4, [("5 lớp bệnh lý", 11, True, WHITE)], NAVY_DARK)
connect(s, 6.65, 5.05, 6.65, 5.28)
note(s, 10.6, 1.15, 2.6, "28.01M params", size=12, bold=True)
legend_row(s, 5.9, [(TEAL, "stage 2 — nông"), (GREEN, "stage 3 — trung gian"), (PURPLE, "stage 4 — sâu")])
note(s, 0.5, 6.3, 11.7, "Diễn giải: cả 3 tầng đều bị gộp sớm rồi nối vector. Giữ được chi tiết nông lẫn ngữ cảnh sâu, NHƯNG mất bản đồ vị trí của từng tầng.", size=13)
note(s, 0.5, 6.85, 11.7, f"Test nội bộ: {fmt_pct(INTERNAL['b']['accuracy'])} · macro-F1 {fmt_f1(INTERNAL['b']['macro_f1'])} · Myringo F1 {fmt_f1(INTERNAL['b']['myringo_f1'])}", size=13, color=NAVY_DARK, bold=True)
add_page_number(s)

# S24 — 3.3 Mô hình C (diagram) — README-style branches
s = add_slide(); add_header(s, "3.3 Mô hình C — Weighted-Fusion")
abox(s, 5.7, 1.15, 1.9, 0.4, [("Ảnh 224×224", 11, True, WHITE)], NAVY_DARK)
abox(s, 4.4, 1.8, 4.5, 0.4, [("stem + stage 1", 11, True, WHITE)], NAVY_DARK)
connect(s, 6.65, 1.55, 6.65, 1.78)
for x, col, t1, t2, sx, tx in branches_b:
    abox(s, x, 2.6, 3.6, 0.8, [(t1, 11, True, WHITE), (t2, 10, False, WHITE)], col)
    connect(s, sx, 2.20, tx, 2.58, color=col, dashed=True)
abox(s, 3.9, 3.75, 5.5, 0.65, [("Σ wᵢ·hᵢ — trọng số học được (softmax)", 12, True, WHITE),
                               ("minh hoạ: w₂≈0.32 / w₃≈0.33 / w₄≈0.35", 10, False, WHITE)], NAVY_DARK)
connect(s, 2.4, 3.40, 5.0, 3.73, color=TEAL)
connect(s, 6.65, 3.40, 6.65, 3.73, color=GREEN)
connect(s, 10.9, 3.40, 8.3, 3.73, color=PURPLE)
abox(s, 4.2, 4.7, 4.9, 0.5, [("Dropout 0.2 → Linear 128 → 5", 12, True, WHITE)], GREEN)
connect(s, 6.65, 4.40, 6.65, 4.68)
abox(s, 5.4, 5.45, 2.5, 0.4, [("5 lớp bệnh lý", 11, True, WHITE)], NAVY_DARK)
connect(s, 6.65, 5.20, 6.65, 5.43)
note(s, 10.6, 1.15, 2.6, "28.01M params", size=12, bold=True)
legend_row(s, 6.0, [(TEAL, "stage 2 — nông"), (GREEN, "stage 3 — trung gian"), (PURPLE, "stage 4 — sâu")])
note(s, 0.5, 6.4, 11.7, "Diễn giải: thay nối vector bằng tổ hợp có trọng số — mô hình tự học tầng nào quan trọng hơn. Trọng số gần đều → 3 tầng đóng góp tương đương, chưa khai thác được khác biệt.", size=13)
note(s, 0.5, 6.9, 11.7, f"Test nội bộ: {fmt_pct(INTERNAL['c']['accuracy'])} · macro-F1 {fmt_f1(INTERNAL['c']['macro_f1'])} · Myringo F1 {fmt_f1(INTERNAL['c']['myringo_f1'])}", size=13, color=NAVY_DARK, bold=True)
add_page_number(s)

# S25 — 3.3 Mô hình D (diagram) — README-style Q/KV + skip
s = add_slide(); add_header(s, "3.3 Mô hình D — SGA-Fusion (đóng góp chính)", accent=GREEN)
abox(s, 5.55, 1.1, 2.2, 0.4, [("Ảnh 224×224", 11, True, WHITE)], NAVY_DARK)
abox(s, 3.9, 1.72, 5.5, 0.4, [("stem + stage 1 + stage 2", 11, True, WHITE)], NAVY_DARK)
connect(s, 6.65, 1.50, 6.65, 1.70)
abox(s, 0.6, 2.35, 4.0, 0.75, [("Stage 3 — 384×14×14 (nông)", 11, True, WHITE),
                               ("Conv1×1 + BN → K,V (196×128)", 10, False, WHITE)], TEAL)
abox(s, 8.7, 2.35, 4.0, 0.75, [("Stage 4 — 768×7×7 (sâu)", 11, True, WHITE),
                               ("GAP + LN + Linear → Q (1×128)", 10, False, WHITE)], PURPLE)
connect(s, 5.3, 2.12, 2.6, 2.33, color=TEAL, dashed=True)
connect(s, 8.0, 2.12, 10.7, 2.33, color=PURPLE, dashed=True)
elabel(s, 3.4, 2.05, "S3", TEAL)
elabel(s, 9.0, 2.05, "S4", PURPLE)
abox(s, 3.6, 3.35, 6.1, 0.6, [("Spatial Cross-Attention", 12, True, WHITE),
                              ("Attended = Softmax(Q·Kᵀ/√d)·V", 10, False, WHITE)], NAVY_DARK)
connect(s, 2.6, 3.10, 4.6, 3.33, color=TEAL)
connect(s, 10.7, 3.10, 8.7, 3.33, color=PURPLE)
elabel(s, 3.0, 3.12, "K,V", TEAL)
elabel(s, 8.9, 3.12, "Q", PURPLE)
abox(s, 3.6, 4.2, 6.1, 0.45, [("Gated Residual: Fused = Q + σ(Gate)·Attended", 11, True, WHITE)], GREEN)
connect(s, 6.65, 3.95, 6.65, 4.18)
connect(s, 11.8, 3.10, 9.7, 4.42, color=PURPLE, dashed=True)
elabel(s, 10.5, 3.75, "Q (nối tắt)", PURPLE, w=1.6)
abox(s, 3.6, 4.9, 6.1, 0.45, [("LN → Dropout(0.2) → Linear(128 → 5)", 11, True, WHITE)], NAVY_DARK)
connect(s, 6.65, 4.65, 6.65, 4.88)
abox(s, 5.4, 5.55, 2.5, 0.4, [("5 lớp bệnh lý", 11, True, WHITE)], NAVY_DARK)
connect(s, 6.65, 5.35, 6.65, 5.53)
note(s, 10.9, 1.1, 2.4, "28.04M params (+0.7%)", size=12, bold=True)
legend_row(s, 6.1, [(TEAL, "nhánh nông — giữ bản đồ 14×14"),
                    (PURPLE, "nhánh sâu — Query + nối tắt"),
                    (GREEN, "gate học mức độ kết hợp")], x0=0.6, step=4.3)
note(s, 0.5, 6.5, 11.7, "Diễn giải: giữ nguyên stem + 4 stage của ConvNeXt-T; sửa phần head — Query từ stage 4 hỏi bản đồ stage 3. Gate học mức kết hợp. Đây là điểm cải tiến so với bài báo gốc.", size=12)
note(s, 0.5, 6.95, 11.7, f"Test nội bộ: {fmt_pct(INTERNAL['d']['accuracy'])} · macro-F1 {fmt_f1(INTERNAL['d']['macro_f1'])} · Myringo F1 {fmt_f1(INTERNAL['d']['myringo_f1'])} · {INTERNAL['d']['latency']}", size=12, color=NAVY_DARK, bold=True)
add_page_number(s)

# S25b — 3.3 Mô hình E (uncertainty fusion)
s = add_slide(); add_header(s, "3.3 Mô hình E — Uncertainty Fusion", accent=PURPLE)
add_image(s, ROOT / "docs" / "Project" / "Main" / "Presentation" / "Slides" / "figures" / "architecture_g_uncertainty_fusion_presentation.png", 0.5, 1.3, h=4.3)
note(s, 8.2, 1.25, 4.6, "Hai nhánh ConvNeXt-Tiny semantic và ResNet-18 texture. Gate dùng entropy, max probability, top-2 margin và JS disagreement.", size=12.5, bold=True, color=NAVY_DARK)
add_bullets(s, [
    (0, "39,53M tham số · train from scratch"),
    (0, f"Test nội bộ: {fmt_pct(INTERNAL['g']['accuracy'])} · macro-F1 {fmt_f1(INTERNAL['g']['macro_f1'])}"),
    (0, f"Myringo F1 {fmt_f1(INTERNAL['g']['myringo_f1'])} · latency {INTERNAL['g']['latency']}/ảnh"),
    (0, f"ROC-AUC {fmt_f1(CLINICAL['g']['roc_auc'])} · PR-AUC {fmt_f1(CLINICAL['g']['pr_auc'])}"),
    (1, "Mục đích: kiểm tra fusion theo độ bất định có cải thiện độ tin cậy hay không"),
], left=8.2, top=2.35, width=4.6, height=3.6, size=12.5)
note(s, 0.5, 5.95, 12.3, "Diễn giải: E dùng hai xương sống — ConvNeXt-Tiny đặc trưng semantic và ResNet-18 đặc trưng texture. Mỗi nhánh tự dựng head + temperature + uncertainty (entropy, max probability, top-2 margin); JS disagreement đo mức bất đồng giữa hai phân bố. Gate nhận 518 chiều rồi sinh logit 5 lớp. Mục đích: kiểm tra fusion theo độ bất định có tăng độ tin cậy hay không.", size=11.5)
note(s, 0.5, 6.55, 12.3, "Nguồn: src/models/model_g.py · logs/backup/mad_1/g_42_local_jupyter_g/test_evaluation.json.", size=9.5)
add_page_number(s)

# S26 — 3.4 Đối chiếu với mô hình trong bài báo gốc
s = add_slide(); add_header(s, "3.4 Đối chiếu với mô hình trong bài báo gốc", accent=PURPLE)
note(s, 0.5, 1.15, 12.3,
     "Bài báo gốc: Liu et al., \"A ConvNet for the 2020s\", CVPR 2022 — dùng ConvNeXt-T làm xương sống.",
     size=14, bold=True, color=NAVY_DARK)
add_table(s, [
    ["Mô hình", "Nguồn", "Kiến trúc", "Đánh giá"],
    ["ConvNeXt-T (bài báo gốc)", PAPER_CONVNEXT_T["name"],
     "Stem + 4 stage; C = (96,192,384,768), B = (3,3,9,3)",
     "ImageNet-1K: top-1 82,1%; 29M params; 4,5G FLOPs; train từ đầu"],
    ["A — Baseline", "Dựng lại từ timm 1.0.30",
     "Giữ nguyên stem + 4 stage; thêm GAP + head 5 lớp",
     "Ảnh tai: 5 lớp; cùng split với B/C/D"],
    ["D — SGA-Fusion (đề tài)", "Cải tiến từ A",
     "Giữ backbone; thay head bằng cross-attention Q(S4) → K,V(S3) + gate",
     "Ảnh tai: 5 lớp; so sánh trong A–E"],
], y=1.65, fs=12, col_w=[3.1, 2.7, 3.7, 3.6])
add_pill(s, 10.15, 1.12, 2.7, "Khác task, khác dataset", PURPLE)
add_bullets(s, [
    (0, "Không so trực tiếp 82,1% (ImageNet) với macro-F1 (ảnh tai) — bài báo gốc không có bộ ảnh tai này."),
    (0, "Cách nói đúng: dựng lại ConvNeXt-T như bài báo, rồi giữ nguyên backbone và sửa phần đầu ra."),
    (0, "Không đổi stem, không đổi khối conv, không đổi 4 stage bên trong — thay đổi nằm ở head/fusion."),
    (0, "Bài báo gốc dùng ImageNet-1K; đề tài train từ đầu trên Kaggle ảnh nội soi tai, cùng split A–E."),
], top=5.05, size=13, height=1.3)
note(s, 0.55, 6.55, 12.2,
     "Nguồn: Liu2022_ConvNet_2020s_CVPR.pdf, tr. 6–7 (Table 1); docs/Project/Main/Architecture.md mục 4.4; src/models/attention_fusion.py.",
     size=10)
add_page_number(s)

# =============================================================================
# CHƯƠNG 4 — HIỆN THỰC KẾT QUẢ (S28–S35)
# =============================================================================
section_divider("CHƯƠNG 4", "Hiện thực & kết quả")

# S27 — 4.1 Hệ thống & dữ liệu
s = add_slide(); add_header(s, "4.1 Yêu cầu hệ thống & tập dữ liệu thực nghiệm")
add_table(s, [
    ["Thành phần", "Chi tiết"],
    ["Phần cứng", "RTX 4050 6GB VRAM"],
    ["Phần mềm", "PyTorch cu128, timm 1.0.30, Python 3.11"],
    ["Dữ liệu nội bộ", "Kaggle Otoscopic — 5 lớp, 3000 file từ ~484 ảnh gốc (6 bản/ảnh)"],
    ["Bộ ảnh khác nguồn", "Figshare — 4 lớp (không AOM), 160 test + 720 train-validation = 880 file"],
    ["Split nội bộ", "MAD=1 · seed 42 · train 2.100 / val 450 / test 450; train tăng lên 10.000 ảnh (2.000/lớp)"],
    ["Tăng dữ liệu", "Lật ngang, xoay ≤12°, brightness/contrast 0.2, saturation 0.1; không lật dọc"],
], y=1.5, fs=13, col_w=[3, 9.2])
add_page_number(s)

# S28 — 4.2 (1) So sánh A–E nội bộ
s = add_slide(); add_header(s, "4.2 Kết quả (1) — So sánh A–E trên test nội bộ", accent=TEAL)
add_table(s, [
    ["Model", "Params", "Val F1 (best)", "Accuracy", "Macro-F1", "Myringo F1", "Latency"],
    ["A Baseline", INTERNAL['a']['params'], fmt_f4(TRAIN_VAL['a']['best_f1']), fmt_pct(INTERNAL['a']['accuracy']), fmt_f1(INTERNAL['a']['macro_f1']), fmt_f1(INTERNAL['a']['myringo_f1']), INTERNAL['a']['latency']],
    ["B Concat", INTERNAL['b']['params'], fmt_f4(TRAIN_VAL['b']['best_f1']), fmt_pct(INTERNAL['b']['accuracy']), fmt_f1(INTERNAL['b']['macro_f1']), fmt_f1(INTERNAL['b']['myringo_f1']), INTERNAL['b']['latency']],
    ["C Weighted", INTERNAL['c']['params'], fmt_f4(TRAIN_VAL['c']['best_f1']), fmt_pct(INTERNAL['c']['accuracy']), fmt_f1(INTERNAL['c']['macro_f1']), fmt_f1(INTERNAL['c']['myringo_f1']), INTERNAL['c']['latency']],
    ["D SGA", INTERNAL['d']['params'], fmt_f4(TRAIN_VAL['d']['best_f1']), fmt_pct(INTERNAL['d']['accuracy']), fmt_f1(INTERNAL['d']['macro_f1']), fmt_f1(INTERNAL['d']['myringo_f1']), INTERNAL['d']['latency']],
    ["E Uncertainty", INTERNAL['g']['params'], fmt_f4(TRAIN_VAL['g']['best_f1']), fmt_pct(INTERNAL['g']['accuracy']), fmt_f1(INTERNAL['g']['macro_f1']), fmt_f1(INTERNAL['g']['myringo_f1']), INTERNAL['g']['latency']],
], y=1.45, h=2.75, fs=10.5, col_w=[2.3, 1.35, 1.65, 1.55, 1.5, 1.55, 1.5], hl_rows={5})
add_kpi(s, 0.55, 4.35, 3.9, 0.8, fmt_pct(INTERNAL['g']['accuracy']), "E — đúng cao nhất", GREEN)
add_kpi(s, 4.6, 4.35, 3.9, 0.8, fmt_f1(INTERNAL['g']['macro_f1']), "E — macro-F1 cao nhất", TEAL)
add_kpi(s, 8.65, 4.35, 4.1, 0.8, fmt_f4(TRAIN_VAL['g']['best_f1']), "E — val F1 tốt nhất", PURPLE)
add_bullets(s, [
    (0, "Cùng seed 42, cùng split MAD=1, cùng cách đo → so sánh công bằng"),
    (0, "E cao nhất: accuracy 96,67% · macro-F1 0,967 · val F1 0,9845"),
    (0, "D là cải tiến attention: 94,22% · macro-F1 0,943 · 10,33 ms/ảnh"),
    (1, "Myringo F1 = F1 riêng của Myringosclerosis — lớp khó nhất"),
    (1, "Bảng dùng 5 lớp; slide (2) bỏ AOM nên F1 khác. E chưa có latency trong artifact."),
], top=5.25, size=12, height=1.25)
note(s, 0.55, 6.78, 12.2, "Nguồn: logs/backup/mad_1/figures/clinical_metrics_evaluate_{a..d}.json, g test_evaluation.json, best_meta.json. Val F1 lấy từ best_meta.json.", size=9)
add_page_number(s)

# S29 — 4.2 (1b) Bộ metric lâm sàng A–E
s = add_slide(); add_header(s, "4.2 Kết quả (1b) — Bộ metric lâm sàng A–E", accent=TEAL)
add_pill(s, 9.95, 1.08, 2.8, "Đã chạy · MAD = 1", GREEN)
_clin_keys = ["accuracy", "macro_f1", "balanced_accuracy", "macro_precision", "macro_recall",
              "macro_specificity", "mcc", "kappa", "roc_auc", "pr_auc"]
_clin_labels = ["Accuracy", "Macro-F1", "Balanced acc", "Macro precision", "Macro recall",
                "Macro specificity", "MCC", "Cohen kappa", "ROC-AUC (macro)", "PR-AUC (macro)"]
_clin_models = [("a", "A"), ("b", "B"), ("c", "C"), ("d", "D"), ("g", "E")]
_clin_rows = [["Chỉ số"] + [_label for _, _label in _clin_models]]
for _label, _key in zip(_clin_labels, _clin_keys):
    _row = [_label]
    for _key_model, _ in _clin_models:
        _row.append(fmt_pct(CLINICAL[_key_model][_key]) if _key == "accuracy" else fmt_f1(CLINICAL[_key_model][_key]))
    _clin_rows.append(_row)
add_table(s, _clin_rows, y=1.45, h=4.8, fs=10.5, col_w=[3.2, 1.7, 1.7, 1.7, 1.7, 1.7], hl_col=5)
note(s, 0.55, 6.45, 12.2, "Nguồn: clinical_metrics_evaluate_a..d.json và g/test_evaluation.json — test nội bộ 450 ảnh / 5 lớp. Cột E = internal G.", size=9)
add_page_number(s)

# S30 — 4.2 (1c) Hình ảnh đánh giá D
s = add_slide(); add_header(s, "4.2 Kết quả (1c) — Ma trận nhầm & đường cong của D", accent=PURPLE)
note(s, 0.55, 1.08, 12.2, "Trực quan hoá model D (SGA-Fusion, MAD = 1). Ảnh nền nằm trong logs/backup/mad_1/figures.",
     size=12, bold=True, color=NAVY_DARK)
add_image(s, MAD_BACKUP_DIR / "mad_1" / "figures" / "confusion_matrix_normalized_evaluate_d.png", 2.1, 1.55, h=2.3)
add_image(s, MAD_BACKUP_DIR / "mad_1" / "figures" / "roc_curve_evaluate_d.png", 8.43, 1.55, h=2.3)
add_image(s, MAD_BACKUP_DIR / "mad_1" / "figures" / "precision_recall_curve_evaluate_d.png", 2.3, 4.2, h=2.0)
add_image(s, MAD_BACKUP_DIR / "mad_1" / "figures" / "per_class_metrics_evaluate_d.png", 7.75, 4.2, h=2.0)
note(s, 1.4, 3.95, 4.2, "Ma trận nhầm (đã chuẩn hoá)", size=10, align=PP_ALIGN.CENTER)
note(s, 7.7, 3.95, 4.2, "Đường ROC một-vs-rest", size=10, align=PP_ALIGN.CENTER)
note(s, 1.4, 6.3, 4.2, "Đường Precision–Recall", size=10, align=PP_ALIGN.CENTER)
note(s, 7.7, 6.3, 4.2, "F1 / Precision / Recall / Specificity từng lớp", size=10, align=PP_ALIGN.CENTER)
add_page_number(s)

# S30b — 4.2 (1d) Ma trận nhầm A–E
s = add_slide(); add_header(s, "4.2 Kết quả (1d) — Ma trận nhầm của A–E", accent=PURPLE)
note(s, 0.55, 1.05, 12.2, "Cùng test nội bộ 450 ảnh / 5 lớp, MAD = 1. Hàng = lớp thật, cột = lớp dự đoán; mỗi hàng có 90 ảnh, số trên đường chéo là dự đoán đúng.",
     size=10.5, bold=True, color=NAVY_DARK)
_cm_models = [("a", "A Baseline"), ("b", "B Concat"), ("c", "C Weighted"),
              ("d", "D SGA"), ("g", "E Uncertainty")]
for (_key, _label), (_x, _y) in zip(_cm_models, [(0.45, 1.5), (4.55, 1.5), (8.65, 1.5), (2.5, 4.05), (6.7, 4.05)]):
    _matrix = CONFUSION_MATRICES[_label[0]]
    _rows = [[_label, *CM_CLASS_SHORT]]
    _rows.extend([[class_name, *values] for class_name, values in zip(CM_CLASS_SHORT, _matrix)])
    add_table(s, _rows, x=_x, y=_y, w=3.7, h=2.1, fs=9.5,
              col_w=[1.05, 0.72, 0.72, 0.72, 0.72, 0.9])
note(s, 0.55, 6.35, 12.2, "Nguồn: clinical_metrics_evaluate_a..d.json và g/test_evaluation.json trong logs/backup/mad_1/figures — đã thay ảnh bằng bảng để đọc rõ số.", size=9)
add_page_number(s)

# S31 — 4.2 (2) Kiểm chứng Figshare
s = add_slide(); add_header(s, "4.2 Kết quả (2) — Kiểm chứng trên bộ ảnh khác (Figshare)", accent=AMBER)
_model_cols = [("a", "A Baseline"), ("b", "B Concat"), ("c", "C Weighted"), ("d", "D SGA"), ("g", "E Uncertainty")]
_ext_rows = [["Model", "Macro-F1 nội bộ (4 lớp)", "Macro-F1 Figshare", "Giảm"]]
for _key, _label in _model_cols:
    _in = INTERNAL_F1_4[_key]
    _out = float(FIGSHARE_METRICS[(MAD_THRESHOLD, _key.upper())]['macro_f1'])
    _drop = (_in - _out) * 100
    _ext_rows.append([_label, fmt_f1(_in), fmt_f1(_out), f"{_drop:.2f} điểm".replace(".", ",")])
add_table(s, _ext_rows, y=1.45, fs=11, col_w=[3, 4.0, 3.6, 2.6], hl_rows={4})
add_kpi(s, 0.55, 5.05, 3.9, 0.8, fmt_f1(INTERNAL_F1_4['d']), "D — nội bộ, 4 lớp", TEAL)
add_kpi(s, 4.6, 5.05, 3.9, 0.8, fmt_f1(float(FIGSHARE_METRICS[(MAD_THRESHOLD, 'D')]['macro_f1'])), "D — Figshare, 4 lớp", GREEN)
add_kpi(s, 8.65, 5.05, 4.1, 0.8, f"{(INTERNAL_F1_4['d'] - float(FIGSHARE_METRICS[(MAD_THRESHOLD, 'D')]['macro_f1'])) * 100:.2f} điểm".replace(".", ","), "D — mức giảm", AMBER)
add_bullets(s, [
    (0, "Cùng 4 lớp: bỏ AOM ở test nội bộ. Slide (1) giữ 5 lớp nên F1 khác."),
    (0, "D Figshare 0,907 — cao nhất A–E; E 0,887 · A 0,870 · C 0,786 · B 0,809."),
    (0, "D: 0,929 → 0,907, giảm 2,17 điểm; E: 0,959 → 0,887, giảm 7,13 điểm."),
    (1, "A–E cùng checkpoint MAD=1; 160 ảnh Figshare, 40 ảnh/lớp."),
], top=6.05, size=10.5, height=0.75)
note(s, 0.55, 6.8, 12.2, "Nguồn: logs/test/figshare_all_mad_all_models_test.csv; F1 nội bộ 4 lớp lấy từ clinical artifact và confusion matrix G.", size=8.5)
add_page_number(s)

# S32 — 4.2 (2b) Figshare theo ngưỡng MAD
s = add_slide(); add_header(s, "4.2 Kết quả (2b) — Figshare theo ngưỡng MAD (A–E)", accent=AMBER)
_mad_keys = [("a", "A"), ("b", "B"), ("c", "C"), ("d", "D"), ("g", "E")]
_fig_rows = [["MAD"] + [f"{_l} Acc / F1" for _, _l in _mad_keys]]
for _thr in range(1, 7):
    _row = [str(_thr)]
    for _key, _ in _mad_keys:
        _m = FIGSHARE_METRICS.get((_thr, _key.upper()))
        _row.append(f"{fmt_pct(_m['accuracy'])} / {fmt_f1(_m['macro_f1'])}" if _m else "—")
    _fig_rows.append(_row)
add_table(s, _fig_rows, y=1.45, fs=10, col_w=[0.9, 2.2, 2.2, 2.2, 2.2, 2.2], hl_rows={1})
add_pill(s, 9.85, 1.06, 2.9, "Đã chọn MAD = 1", GREEN)
note(s, 0.55, 4.7, 12.2, "Mỗi ô = đúng / macro-F1 trên 160 ảnh Figshare (4 lớp, 40 ảnh/lớp). A–E đủ cho MAD=1..6.", size=10.5, bold=True, color=NAVY_DARK)
add_bullets(s, [
    (0, "Hàng vàng = ngưỡng đã chọn. D ở MAD=1: F1 0,907 — cao nhất A–E (đúng 90,63%)"),
    (0, "MAD=2: D 0,900; E 0,862; C 0,840; thứ hạng đổi theo ngưỡng."),
    (0, "MAD=6: E đạt 0,894; A tụt còn 0,625; không đổi ngưỡng."),
    (0, "Bảng chỉ để kiểm chứng — KHÔNG dùng Figshare để chọn ngưỡng; ngưỡng chọn từ leakage audit trên Kaggle"),
], top=5.15, size=11.5, height=1.5)
add_page_number(s)

# S32b — 4.2 (2c) Test nội bộ theo ngưỡng MAD
s = add_slide(); add_header(s, "4.2 Kết quả (2c) — Test nội bộ theo ngưỡng MAD (A–E)", accent=AMBER)
_mad_keys = [("a", "A"), ("b", "B"), ("c", "C"), ("d", "D"), ("g", "E")]
_mad_rows = [["MAD"] + [f"{_l} Acc / F1" for _, _l in _mad_keys]]
for _thr in range(1, 7):
    _row = [str(_thr)]
    for _key, _ in _mad_keys:
        _m = MAD_INTERNAL.get((_thr, _key))
        if _m and _m.get("accuracy") is not None:
            _row.append(f"{fmt_pct(_m['accuracy'])} / {fmt_f1(_m['macro_f1'])}")
        else:
            _row.append("—")
    _mad_rows.append(_row)
add_table(s, _mad_rows, y=1.45, fs=10, col_w=[0.9, 2.2, 2.2, 2.2, 2.2, 2.2], hl_rows={1})
add_pill(s, 9.85, 1.06, 2.9, "Ngưỡng chốt: MAD = 1", GREEN)
note(s, 0.55, 4.75, 12.2, "Mỗi ô = accuracy / macro-F1 trên test nội bộ 5 lớp. A–E cùng split theo từng ngưỡng.", size=11.5, bold=True, color=NAVY_DARK)
add_bullets(s, [
    (0, "MAD=1: E 0,967 > D 0,943 > A 0,906 > B 0,869 ≈ C 0,868"),
    (0, "MAD=2: E 0,993 và D 0,984 — nhưng ngưỡng này gộp mạnh hơn."),
    (0, "MAD=5: A 0,988 · E 0,938 · D 0,890 — thứ hạng đổi theo ngưỡng."),
    (0, "MAD=6: E 0,971 · D 0,952 · A 0,818; vẫn giữ MAD=1 vì audit leakage."),
], top=5.2, size=12.5, height=1.5)
add_page_number(s)

for _entry in ATTN_CLASS_META["classes"]:
    _slug = _entry["slug"]
    _name = _entry["name"]
    s = add_slide(); add_header(s, f"4.2 Kết quả (3) — Chú ý theo lớp: {_name}", accent=PURPLE)
    note(s, 0.55, 1.05, 12.2,
         "Cùng một ảnh gốc cho 5 mô hình; hàng trên là ảnh gốc, hàng dưới là heatmap. Grad-CAM là saliency sau huấn luyện; D dùng cross-attention native 14×14.",
         size=10.5, bold=True, color=NAVY_DARK)
    for _i, _label in enumerate(ATTN_CLASS_META["models"]):
        _x = 0.45 + _i * 2.5
        _info = _entry["models"][_label]
        note(s, _x, 1.42, 2.25, _label, size=12, bold=True, align=PP_ALIGN.CENTER, color=NAVY_DARK)
        add_image(s, ATTN_CLASS_DIR / f"{_slug}_orig.png", _x, 1.75, w=2.25, h=1.72)
        add_image(s, ATTN_CLASS_DIR / f"{_slug}_{_label.lower()}.png", _x, 3.58, w=2.25, h=1.72)
        _caption = f"{_info['mode']} · {_info['region']}, {_info['concentration']}\n{_info['how']}"
        add_card(s, _caption, _x, 5.45, 2.25, 1.0, bg=LIGHT, fg=NAVY_DARK, size=9.5, bold=False)
    note(s, 0.55, 6.6, 12.2,
         f"Nguồn ảnh: {_entry['source']} · script: scripts/generate_presentation_attention_assets.py. Overlay chỉ để quan sát hành vi; chưa có mask GT y khoa để chấm IoU/Dice.",
         size=8.5)
    add_page_number(s)

# =============================================================================
# CHƯƠNG 5 — KẾT LUẬN (S36–S39)
# =============================================================================
section_divider("CHƯƠNG 5", "Kết luận")

# S36 — 5.1 Kết quả đạt được
s = add_slide(); add_header(s, "5.1 Kết quả đạt được", accent=GREEN)
add_pill(s, 10.2, 1.08, 2.55, "5 ý chính", GREEN)
add_kpi(s, 0.55, 1.5, 3.9, 1.0, "99,1%", "ảnh test có bản sinh đôi trước khi sửa", RED)
add_kpi(s, 4.6, 1.5, 3.9, 1.0, "486", "cụm ảnh Kaggle sau khi gộp", TEAL)
add_kpi(s, 8.65, 1.5, 4.1, 1.0, "0,967 / 0,887", "F1 của E: nội bộ / Figshare", PURPLE)
abox(s, 0.55, 2.8, 3.9, 1.5, [("1. Sửa dữ liệu", 15, True, WHITE),
                               ("Gộp ảnh sinh đôi, chia theo nhóm → không lọt sang test", 12, False, WHITE)], NAVY_DARK)
connect(s, 4.45, 3.55, 4.58, 3.55, color=TEAL)
abox(s, 4.6, 2.8, 3.9, 1.5, [("2. Thử 5 mô hình", 15, True, WHITE),
                             ("A baseline; B/C/D thử fusion; E uncertainty fusion", 11.5, False, WHITE)], TEAL)
connect(s, 8.5, 3.55, 8.63, 3.55, color=TEAL)
abox(s, 8.65, 2.8, 4.1, 1.5, [("3. Kiểm chứng", 15, True, WHITE),
                              ("Test nội bộ + ảnh Figshare + bản đồ chú ý", 12, False, WHITE)], GREEN)
abox(s, 0.55, 4.55, 6.0, 1.45, [("4. Đo thêm metric y khoa", 15, True, WHITE),
                                ("E: ROC-AUC 0,991 · PR-AUC 0,981 · MCC 0,958", 11.5, False, WHITE)], PURPLE)
abox(s, 6.75, 4.55, 6.0, 1.45, [("5. Chạy lại được", 15, True, WHITE),
                                ("Seed 42, notebook + script + log đầy đủ → cùng kết quả", 12, False, WHITE)], AMBER)
note(s, 0.55, 6.35, 12.2, "Con số chính lấy từ MAD = 1. Figshare chỉ để kiểm chứng, không dùng để chọn ngưỡng. D/E: macro-F1 0,943 / 0,967 nội bộ; 0,907 / 0,887 Figshare.", size=10.5, bold=True, color=NAVY_DARK)
add_page_number(s)

# S37 — 5.2 Ưu và nhược điểm
s = add_slide(); add_header(s, "5.2 Điểm mạnh và điểm còn yếu", accent=GREEN)
add_pill(s, 0.55, 1.08, 2.2, "Điểm mạnh", GREEN)
add_pill(s, 9.7, 1.08, 2.6, "Cần cải thiện", AMBER)
abox(s, 0.55, 1.65, 5.9, 1.05, [("Dữ liệu sạch hơn", 14, True, WHITE),
                                ("Ảnh cùng nguồn nằm chung tập; không lọt sang test", 12, False, WHITE)], TEAL)
abox(s, 0.55, 2.85, 5.9, 1.05, [("Có thêm bộ ảnh khác", 14, True, WHITE),
                                ("Thử trên Figshare, không chỉ ảnh nội bộ", 12, False, WHITE)], GREEN)
abox(s, 0.55, 4.05, 5.9, 1.05, [("D tốt mà vẫn gọn", 14, True, WHITE),
                                ("Hơn A chưa tới 1% trọng số; dự đoán ~10 ms/ảnh", 12, False, WHITE)], NAVY_DARK)
abox(s, 0.55, 5.25, 5.9, 1.05, [("Nhìn được nhiều mặt", 14, True, WHITE),
                                ("F1 từng lớp, ma trận nhầm, bản đồ chú ý", 12, False, WHITE)], TEAL)
abox(s, 6.75, 1.65, 6.0, 1.05, [("Ảnh gốc còn ít", 14, True, WHITE),
                                ("Chỉ ~484 ảnh thật → đổi tập là kết quả đổi khá nhiều", 12, False, WHITE)], AMBER)
abox(s, 6.75, 2.85, 6.0, 1.05, [("Figshare thiếu AOM", 14, True, WHITE),
                                ("Bộ này chỉ có 4 lớp; so được 4/5 lớp nội bộ", 12, False, WHITE)], RED)
abox(s, 6.75, 4.05, 6.0, 1.05, [("Chưa có mask GT y khoa", 14, True, WHITE),
                                ("Mới có proxy attention; cần bác sĩ khoanh vùng", 12, False, WHITE)], AMBER)
abox(s, 6.75, 5.25, 6.0, 1.05, [("Khác máy chụp vẫn khó", 14, True, WHITE),
                                ("D: 0,929 → 0,907, giảm 2,17 điểm khi sang Figshare", 11.5, False, WHITE)], RED)
note(s, 0.55, 6.55, 12.2, "Điểm mạnh / yếu lấy từ kết quả MAD = 1; số Figshare là kiểm chứng sau khi đã chốt ngưỡng (A–E cùng checkpoint MAD=1).", size=10.5, color=NAVY_DARK)
add_page_number(s)

# S38 — 5.3 Hướng mở rộng tương lai
s = add_slide(); add_header(s, "5.3 Việc tiếp theo", accent=PURPLE)
add_pill(s, 0.55, 1.08, 2.2, "Làm ngay", GREEN)
add_pill(s, 8.65, 1.08, 2.4, "Làm sau", PURPLE)
abox(s, 0.55, 1.65, 3.9, 1.55, [("Chạy thêm seed", 14, True, WHITE),
                                ("Giữ MAD = 1, thử nhiều lần cho cả A–E", 11.5, False, WHITE)], TEAL)
connect(s, 4.45, 2.42, 4.58, 2.42, color=TEAL)
abox(s, 4.6, 1.65, 3.9, 1.55, [("Thêm ảnh khác máy", 14, True, WHITE),
                               ("Tăng ảnh màu, đưa thêm ảnh Figshare vào lúc huấn luyện", 12, False, WHITE)], GREEN)
connect(s, 8.5, 2.42, 8.63, 2.42, color=TEAL)
abox(s, 8.65, 1.65, 4.1, 1.55, [("Tạo mask GT", 14, True, WHITE),
                                ("Bác sĩ khoanh 30–50 ảnh rồi chấm IoU/Dice", 12, False, WHITE)], PURPLE)
abox(s, 0.55, 3.5, 5.9, 1.5, [("Thử lại nhiều nhóm ảnh", 14, True, WHITE),
                              ("Đổi nhóm train/test vài lần, xem F1 có giữ được không", 12, False, WHITE)], NAVY_DARK)
abox(s, 6.75, 3.5, 6.0, 1.5, [("Demo cho bác sĩ", 14, True, WHITE),
                              ("Rút gọn mô hình, làm web để thử ảnh mới", 12, False, WHITE)], GREEN)
add_card(s, "Ưu tiên: giữ ngưỡng MAD = 1; chỉ đổi cách huấn luyện và kiểm tra, không đổi bộ test.",
         0.55, 5.3, 12.2, 0.75, bg=WARN, fg=RED, size=14)
note(s, 0.55, 6.4, 12.2, "Việc ngắn hạn ở hàng trên; việc cần thêm dữ liệu / công cụ ở hàng dưới.", size=12, color=NAVY_DARK)
add_page_number(s)

# S39 — Tài liệu tham khảo
s = add_slide(); add_header(s, "Tài liệu tham khảo")
add_bullets(s, [
    (0, "Liu, T. et al. \"A ConvNet for the 2020s\", CVPR 2022 — ConvNeXt-T gốc (slide 3.4)."),
    (0, "Nguyễn Phúc Thịnh, Tô Phát Đạt, Đinh Quang Vinh — ConvNeXt, AI Việt Nam AIO2025."),
    (0, "Selvaraju, R. R. et al. \"Grad-CAM: Visual Explanations from Deep Networks\", ICCV 2017"),
    (0, "Wightman, R. — timm: PyTorch Image Models library (v1.0.30)"),
    (0, "Kaggle Dataset: Otoscopic Images Classification (5 lớp bệnh lý tai)"),
    (0, "Figshare Dataset: otoscopic imaging (COM, earwax plug, myringosclerosis, normal)"),
    (0, "Bài giảng IT252DLNA — Deep Learning & Applications: metric phân loại / phát hiện / phân vùng / sinh"),
], top=1.6, size=16)
add_page_number(s)

# S39b — Tài liệu tham khảo (2): Đối chiếu D & E với các bài báo (Synthesis Matrix)
s = add_slide(); add_header(s, "Tài liệu tham khảo (2) — Ma trận tổng hợp B/C", accent=PURPLE)
note(s, 0.55, 1.02, 12.2,
     "Ma trận định vị từ Synthesis_Matrix.md. B/C là ablation control; số liệu bài ngoài chỉ để định vị, khác dataset/protocol.",
     size=10, bold=True, color=NAVY_DARK)
add_table(s, [
    ["Model", "Tác giả", "Tên bài", "Cách làm", "Kết quả bài", "Khoảng trống của bài", "Cải tiến / định vị của mình"],
    ["B/C", "Kim, Kim (2026)",
     "AMFF-Net: An Adaptive Multi-Layer Feature Fusion Network Based on ConvNeXtV2-B for Medical Image Classification",
     "ConvNeXtV2-B; 4 stage → 256D tại H/32; scalar weight phụ thuộc input cho từng stage + ECA",
     "Kvasir-v2 acc 96,72%, F1 96,47%; HAM10000 95,25% / 91,22%; ChestXray14 m-AUC 89,86%",
     "Dùng pretrained V2-B, weight input-dependent, ECA; B/C chỉ concat tĩnh hoặc 3 scalar toàn cục, không phải adaptive",
     "B/C: ConvNeXt-T from scratch; B nối 3 vector GAP 128D; C softmax 3 scalar cố định; giữ làm ablation control, không đòi novelty"],
    ["C", "Fan, Liu, Zhang (2021)",
     "Multi-Scale Feature Fusion with Adaptive Weighting for Diabetic Retinopathy Severity Classification",
     "Trích multi-scale; attention + GAP + phép chia để cập nhật trọng số từng feature block",
     "APTOS 2019: acc 85,32%, kappa 77,26%, AUC 0,97",
     "Bài gán weight theo feature block từ attention; C chỉ có 1 softmax 3 chiều toàn cục, không input-dependent",
     "C: 3 learnable scalar toàn cục, không adaptive; from scratch + group-dihedral split + Figshare MAD"],
    ["B/C", "Vijayan, Veerapu, Nisha (2026)",
     "A spatial adaptive multi-scale ConvNeXt framework for robust, calibrated, and statistically validated multi-class retinal OCT classification",
     "ConvNeXt-SAMC sửa bên trong backbone bằng parallel dilated depthwise conv + feature fusion; ECE/Brier/temperature/MC-dropout/McNemar",
     "OCT-C8 8 lớp: acc 98,39%, macro-F1 0,9839",
     "SAMC mạnh hơn B/C về calibration; B/C không đổi backbone, chỉ fuse sau GAP và thiếu ECE/Brier/temperature",
     "B/C: giữ backbone nguyên; điểm riêng là group-dihedral leak audit + external otoscopy Figshare MAD=1..6, không nhận là cải tiến reliability"],
], y=1.42, h=4.75, fs=8.2, col_w=[0.55, 1.7, 2.6, 1.9, 1.7, 2.4, 3.3])
note(s, 0.55, 6.42, 12.2,
     "Kết luận B/C: concat/weighted sum sau GAP là baseline kiểm soát; không gọi adaptive fusion, không đòi novelty.",
     size=10, bold=True, color=NAVY_DARK)
add_page_number(s)

# S39c — Tài liệu tham khảo (3): Ma trận D/E
s = add_slide(); add_header(s, "Tài liệu tham khảo (3) — Ma trận tổng hợp D/E", accent=PURPLE)
note(s, 0.55, 1.02, 12.2,
     "Ma trận định vị từ Synthesis_Matrix.md. D là rút gọn có kiểm soát; E là thích nghi có trích dẫn. Không ghép số bài ngoài vào bảng kết quả project.",
     size=10, bold=True, color=NAVY_DARK)
add_table(s, [
    ["Model", "Tác giả", "Tên bài", "Cách làm", "Kết quả bài", "Khoảng trống của bài", "Cải tiến / định vị của mình"],
    ["D", "El-Assiouti, El-Saadawy, Al-Berry, Tolba (2024)",
     "CTRL-F: Pairing Convolution with Transformer … Multi-Level Feature Cross-Attention and Representation Learning Fusion",
     "MBConv+SE 5 stage; patch/position embedding; 2 transformer encoder; cross-attention nhiều lớp, hai chiều",
     "Không dùng số bài để so sánh; khác dataset/protocol",
     "Chưa có cấu hình 1 backbone ConvNeXt-T from scratch, 1 chiều S4→S3, Q từ GAP, gate scalar, otoscopy + Figshare MAD",
     "D: 1 ConvNeXt-T; Q=GAP stage4; K/V=196 token stage3; 4 head; gate init 0; map 14×14; group split + Figshare"],
    ["D", "Abdellatef, Al-Makhlasawy, Abd El-Mawla, Shalaby (2026)",
     "A novel hybrid transformer-based framework (H-ConvNeXt–Swin) to classify brain tumors using MRI",
     "ConvNeXt-Tiny + Swin-T; fuse song song Stage 2; MHCA 4 head tại 14×14; residual + concat; ensemble",
     "MRI 4 lớp: acc 95,37%; +1,53 pp vs ConvNeXt; +1,10 pp vs Swin",
     "2 backbone ~59,4M, pretrained ImageNet-22K; 120 epoch/5-fold; không audit rò rỉ otoscopy",
     "D: 1 backbone 28,0M from scratch, không Swin; một chiều S4→S3 + scalar gate; Kaggle group-aware + Figshare 1..6; không so số MRI vs tai"],
    ["D", "Zhang, Zhang, Tang, Wang, Hua, Sun (2020)",
     "Feature Pyramid Transformer (FPT), ECCV 2020",
     "ST/GT/RT biến toàn bộ pyramid; self-level + top-down + bottom-up",
     "+6,4 AP detection; +6,9 mask AP so với BFP",
     "Backbone plug-and-play cho detection/segmentation; output pyramid dense; không classification ảnh-level 1 query",
     "D: 1 cặp stage (3→4), 1 query ảnh-level, 1 lớp attention, 1 gate, output vector 128D + map 14×14"],
    ["E", "Panicker, Gopakumar, Nair (2026)",
     "Adaptive dual backbone feature fusion with compact latent representation learning for pap smear image classification",
     "ResNet-50 + ConvNeXt-Base pretrained; dual attention fusion theo mẫu; hierarchical autoencoder",
     "F1 0,9945; +0,40 pp vs concat; +0,95 pp vs add/avg; +0,82 pp vs global gate",
     "Pap smear; pretrained; autoencoder/latent; không uncertainty/calibration, group audit hay external otoscopy",
     "E: ConvNeXt-T + ResNet-18 from scratch; bỏ autoencoder; uncertainty gate + JS disagreement; group split + Figshare + calibration/CI"],
    ["E", "Nguyen, Hoang, Nguyen (2026)",
     "Enhancing Skin Lesion Classification via Uncertainty-Guided Adaptive Gated Fusion of Multiple Backbones",
     "3 backbone + SEBlock; temperature; [entropy, max prob, margin] → MLP gate → weighted fusion → Optuna-XGBoost",
     "ISIC2018 F1 94,50%; ISIC2019 F1 91,77%",
     "3 backbone + SE + meta-classifier; skin lesion; full PDF UAGF vẫn chờ RG; không otoscopy 2 nhánh from scratch",
     "E: 2 nhánh, bỏ SE/XGBoost, thêm JS disagreement, từ scratch, otoscopy + group split + external"],
    ["E", "Yang (2026)",
     "Optimization research on a multi-classification diagnostic model for tympanic membrane images based on a dual-branch cross-attention network",
     "EfficientNet-B4 + Swin-T pretrained; bidirectional MHCA; CWFL; patient-level split; temperature",
     "Macro-F1 92,99 ± 0,27%; +1,41 pp vs HiFuse; +1,90 pp vs MedViT; ECE sau temp 1,86%",
     "2 backbone pretrained; cross-attention hai chiều; không group-aware dihedral audit/external otoscopy",
     "E: backbone khác, không cross-attention; gate bất định + JS; group split + Figshare; không train lại DBCANet"],
], y=1.42, h=4.75, fs=8.2, col_w=[0.55, 1.7, 2.6, 1.9, 1.7, 2.4, 3.3])
note(s, 0.55, 6.32, 12.2,
     "Cách nói an toàn: D không phải first deep-query; E không phải phát minh gate. Không dùng first/kiến trúc mới/vượt bài báo.",
     size=10, bold=True, color=NAVY_DARK)
add_page_number(s)

# S40 — Q&A
s = add_slide()
TITLES.append("Cảm ơn & Q&A")
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(SW_IN), Inches(SH_IN))
bg.fill.solid(); bg.fill.fore_color.rgb = NAVY_TITLE; bg.line.fill.background()
bg.shadow.inherit = False
tb = s.shapes.add_textbox(Inches(0.9), Inches(2.7), Inches(11.5), Inches(1.6))
tf = tb.text_frame
p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
r = p.add_run(); r.text = "CẢM ƠN THẦY/CÔ VÀ CÁC BẠN"
r.font.name = FONT; r.font.size = Pt(40); r.font.bold = True; r.font.color.rgb = WHITE
p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
r2 = p2.add_run(); r2.text = "Sẵn sàng nhận câu hỏi"
r2.font.name = FONT; r2.font.size = Pt(22); r2.font.color.rgb = TEAL
add_page_number(s)

prs.save(OUT)
print("Saved:", OUT)
print("Slides:", len(prs.slides))
for i, t in enumerate(TITLES, 1):
    print(f"S{i:02d}: {t}")
