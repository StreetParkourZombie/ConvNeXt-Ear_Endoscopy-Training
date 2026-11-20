# -*- coding: utf-8 -*-
"""Sinh slide thuyet trinh De tai 6 — cau truc theo bao cao cuoi ky (Report_Structure.md).

Chuong 1 Gioi thieu | Chuong 2 Co so ly thuyet | Chuong 3 Phuong phap |
Chuong 4 Hien thuc ket qua | Chuong 5 Ket luan | Tai lieu tham khao.

So lieu = PLACEHOLDER — chi dien sau khi chay xong ablation MAD va chot nguong.
Kien truc A/B/C/D ve bang pptx shapes (S19-S22) — priority cao nhat.

Run:  python scripts/generate_presentation_slides.py
Out:  docs/Project/Main/Presentation/slides_thuyet_trinh_de_tai6.pptx
"""
from pathlib import Path
import csv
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
PLACEHOLDER = "[SỐ SAU KHI CHỐT MAD]"

prs = Presentation()
prs.slide_width = Inches(SW_IN)
prs.slide_height = Inches(SH_IN)
BLANK = prs.slide_layouts[6]

TITLES = []
page_no = 0

ATTN_DIR = ROOT / "runs" / "localization_eval" / "attention_maps"
FIGSHARE_METRICS_CSV = ROOT / "logs" / "backup" / "figshare_bestpt_metrics_mad_1_to_6.csv"


def load_figshare_metrics():
    """Đọc kết quả external thật từ CSV đo bằng best.pt (Figshare, 4 lớp)."""
    if not FIGSHARE_METRICS_CSV.is_file():
        return {}
    with FIGSHARE_METRICS_CSV.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    return {(int(r["threshold"]), r["model"]): r for r in rows}


FIGSHARE_METRICS = load_figshare_metrics()


def fmt_pct(x):
    pct = Decimal(str(float(x) * 100)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{pct}%"


def fmt_f1(x):
    val = Decimal(str(float(x))).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
    return f"{val}"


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


def add_table(slide, rows, x=0.55, y=1.3, w=12.2, h=None, fs=13, col_w=None, hl_last=False):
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
            elif hl_last and ri == nr - 1:
                cell.fill.fore_color.rgb = WARN
            else:
                cell.fill.fore_color.rgb = WHITE if ri % 2 else TABLE_ALT
            tf = cell.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if (ri == 0 and ci == 0) else PP_ALIGN.CENTER
            r = p.add_run(); r.text = str(val)
            r.font.name = FONT
            r.font.size = Pt(fs if ri else fs + 1)
            r.font.bold = (ri == 0) or (hl_last and ri == nr - 1)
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
     (1, "Thiết kế & cải tiến mô hình: 3 biến thể Fusion (B/C/D)"),
     (1, "Hậu xử lý / đánh giá: attention, IoU/Dice, external validation"),
     (1, "Demo inference + attention map")],
    [(0, "Mục tiêu nghiên cứu"),
     (1, "Độ chính xác cao (macro-F1)"),
     (1, "Cân bằng giữa các lớp (per-class F1)"),
     (1, "Chống leakage giữa train/test"),
     (1, "Giải thích được bằng attention map"),
     (1, "Kiểm chứng tổng quát hoá trên dataset ngoài (Figshare)")],
    left_title="Nội dung", right_title="Mục tiêu")
add_page_number(s)

# S4 — 1.3 Giới hạn
s = add_slide(); add_header(s, "1.3 Giới hạn đề tài")
add_bullets(s, [
    (0, "Phạm vi dữ liệu"),
    (1, "1 dataset nội bộ: Kaggle Otoscopic (5 lớp, 3000 file từ ~484 ảnh gốc, mỗi ảnh có 6 bản xoay/lật)"),
    (1, "1 dataset external: Figshare (4 lớp — không có AOM, 160 ảnh test)"),
    (0, "Phạm vi kỹ thuật"),
    (1, "So sánh 4 mô hình nội bộ A/B/C/D; đối chiếu phương pháp đã công bố"),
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
    ["3. Phương pháp", "Yêu cầu, pipeline, tiền xử lý/augmentation, MAD, giao thức, A/B/C/D", "S13–S22"],
    ["4. Hiện thực kết quả", "Hệ thống & dữ liệu, kết quả nội bộ / CV / external / localization", "S23–S28"],
    ["5. Kết luận", "Kết quả đạt được, ưu nhược, hướng mở rộng", "S29–S32"],
    ["Tài liệu tham khảo + Q&A", "", "S33–S34"],
], y=1.5, fs=14, col_w=[3, 7.5, 1.7], hl_last=False)
add_page_number(s)

# =============================================================================
# CHƯƠNG 2 — CƠ SỞ LÝ THUYẾT  (chỉ nền tảng, KHÔNG nói mô hình A/B/C/D)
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
    (1, "Bootstrap CI: khoảng tin cậy — nói kết quả có ổn định hay không trên tập nhỏ"),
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
# CHƯƠNG 3 — PHƯƠNG PHÁP  (làm cụ thể: tiền xử lý, augmentation, split, A/B/C/D)
# =============================================================================
section_divider("CHƯƠNG 3", "Phương pháp")

# S13 — 3.1 Yêu cầu bài toán
s = add_slide(); add_header(s, "3.1 Yêu cầu bài toán")
add_two_col(s,
    [(0, "Đầu vào / đầu ra"),
     (1, "Input: ảnh nội soi tai 5 lớp bệnh lý"),
     (1, "Output: nhãn lớp + vùng attention + độ tin cậy"),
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
steps = [
    ("Dữ liệu thô\nKaggle Otoscopic\n3.000 file", NAVY_DARK),
    ("Tiền xử lý\nkiểm tra ảnh hư\nchuẩn hoá cơ bản", NAVY_DARK),
    ("Chống lọt\nMD5 + MAD\nUnion-Find", TEAL),
    ("Chia theo cụm\ntrain / val / test\nseed 42", NAVY_DARK),
    ("Augmentation\nCHỈ train\nxoay / crop / màu", TEAL),
    ("Train + đánh giá\nA / B / C / D\nin + external", GREEN),
]
x0, y0, bw, bh, gap = 0.15, 2.2, 2.0, 1.5, 0.22
for i, (txt, col) in enumerate(steps):
    x = x0 + i * (bw + gap)
    lines = [(t, 12, True, WHITE) for t in txt.split(chr(10))]
    abox(s, x, y0, bw, bh, lines, col)
    if i < len(steps) - 1:
        arrh(s, x + bw, y0 + bh / 2 - 0.09, w=gap, h=0.18)
add_bullets(s, [
    (0, "Màu teal = chống lọt TRƯỚC split, augmentation SAU split và chỉ làm trên train"),
    (0, "Màu xanh lá = đánh giá 3 tầng: test nội bộ + 5-fold CV + dataset ngoài Figshare"),
    (0, "Mọi bước đều có script/notebook và log đi kèm → có thể làm lại từ đầu"),
], top=4.15, size=14)
add_page_number(s)

# S15 — 3.2 Tiền xử lý & Augmentation (chi tiết)
s = add_slide(); add_header(s, "3.2 Tiền xử lý & Augmentation — sau khi split")
add_two_col(s,
    [(0, "Tiền xử lý"),
     (1, "Đưa về 224×224, chia cho giá trị trung bình/độ lệch ImageNet"),
     (1, "Đọc ảnh, bỏ file hư (kiểm tra: 0 ảnh hư), lấy thumbnail 64×64 để so MAD"),
     (1, "Gán nhãn theo tên thư mục: AOM, Cerumen, COM, Myringo, Normal"),
     (1, "Giữ nguyên định dạng ảnh → không đổi nội dung bệnh lý")],
    [(0, "Augmentation — SAU split, CHỈ train"),
     (1, "Cắt ngẫu nhiên (crop), xoay nhỏ ±12°, lật ngang"),
     (1, "Đổi độ sáng / tương phản / màu ở mức nhẹ"),
     (1, "Giúp mô hình không \"nhớ máy\" khi ảnh chụp sáng/tối khác đi"),
     (1, "Không thêm vertical flip: bộ Kaggle đã có sẵn bản lật dọc trong 6 dihedral rồi"),
     (1, "Thêm lần nữa = nhân bản + đổi hướng tai → dễ lọt sang test"),
     (1, "Val/test giữ nguyên → số liệu phản ánh ảnh thật")],
    left_title="Tiền xử lý", right_title="Augmentation", size=14)
add_page_number(s)

# S16 — 3.2 Chống lọt: MAD + Union-Find
s = add_slide(); add_header(s, "3.2 Chống lọt — MAD + Union-Find", accent=GREEN)
add_bullets(s, [
    (0, "Thứ tự chạy: MD5 + MAD + Union-Find → chia theo cụm → augmentation"),
    (0, "Cách làm:"),
    (1, "So mỗi cặp ảnh qua cả 6 kiểu xoay/lật → lấy khoảng cách nhỏ nhất (MAD)"),
    (1, "Nếu MAD ≤ ngưỡng → coi là cùng một ảnh gốc, gộp vào 1 cụm (Union-Find)"),
    (1, "Chia train/val/test theo CỤM, không theo từng file"),
    (0, "Vì sao phải chọn ngưỡng cẩn thận:"),
    (1, "Ngưỡng quá nhỏ → bản cùng ảnh chưa gộp hết → \"bản sinh đôi\" vẫn lọt sang test"),
    (1, "Ngưỡng quá lớn → gộp nhầm ảnh khác nhau → mất cụm, có thể dính cả 2 lớp bệnh"),
    (1, "Đang thử nhiều ngưỡng (1 → 100) rồi mới chốt số cuối cùng"),
    (0, "Kiểm tra sau chia: số cặp cross-split có MAD dưới ngưỡng phải bằng 0"),
], top=1.35, size=15)
add_card(s, f"Ngưỡng chốt + bảng ablation: {PLACEHOLDER}",
         0.7, 5.9, 11.9, 0.75, bg=WARN, fg=RED, size=16)
add_page_number(s)

# S17 — 3.2 Huấn luyện & đánh giá
s = add_slide(); add_header(s, "3.2 Huấn luyện & đánh giá")
add_two_col(s,
    [(0, "Huấn luyện"),
     (1, "AdamW + giảm learning rate dần (cosine), khởi động 5 epoch"),
     (1, "Dừng sớm nếu 10 epoch không cải thiện (patience 10)"),
     (1, "Chọn checkpoint theo macro-F1 trên tập val"),
     (1, "Batch 8, seed 42, train từ đầu"),
     (1, "Train từ split gốc hoặc bản augment chỉ của tập train; val/test không augment"),
     (0, "Đánh giá nội bộ"),
     (1, "Test set + 5-fold CV chia theo cụm"),
     (1, "Bootstrap CI 95% để nói kết quả có ổn định không"),
     (1, "Accuracy, Top-1/Top-5, macro-F1, per-class F1, ma trận nhầm")],
    [(0, "Đánh giá ngoài (Figshare)"),
     (1, "160 ảnh test, 4 lớp (không có AOM)"),
     (1, "Khi dự đoán, bỏ lớp AOM ra khỏi ứng viên → công bằng cho 4 lớp chung"),
     (1, "Đây là thước đo tổng quát hoá thật sự"),
     (0, "Vì sao làm vậy?"),
     (1, "Test nội bộ đẹp chưa chắc đúng ở máy/chỗ chụp khác"),
     (1, "Chênh internal → external đo được → báo cáo minh bạch, không giấu"),
     (1, "Attention: IoU/Dice so mask GT; cột _AM là trần tham khảo")],
    left_title="Giao thức", right_title="Kiểm chứng ngoài", size=14)
add_page_number(s)

# S18 — 3.2 Mô hình A (diagram) — README-style connector arrows
s = add_slide(); add_header(s, "3.2 Mô hình A — Baseline ConvNeXt-Tiny")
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
note(s, 0.45, 3.5, 12.3, "Diễn giải: A chỉ lấy đặc trưng tầng cuối (stage 4) → GAP rút về 1 vector 768 chiều → classifier. Toàn bộ thông tin không gian bị mất ở GAP.", size=14)
add_bullets(s, [
    (0, "Vai trò: mốc so sánh (baseline) — mọi cải tiến B/C/D đối chiếu lại đây"),
    (0, f"Params: ~27.8M | Kết quả test: {PLACEHOLDER}"),
], top=4.5, size=16)
add_page_number(s)

# S19 — 3.2 Mô hình B (diagram) — README-style branches
s = add_slide(); add_header(s, "3.2 Mô hình B — Concat-Fusion")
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
note(s, 0.5, 6.3, 11.7, "Diễn giải: 3 stage đều bị GAP sớm rồi ghép thẳng (concat). Giữ được chi tiết nông lẫn ngữ cảnh sâu, NHƯNG GAP sớm làm mất bản đồ không gian của từng stage.", size=13)
note(s, 0.5, 6.85, 11.7, f"Kết quả test: {PLACEHOLDER}", size=13, color=NAVY_DARK, bold=True)
add_page_number(s)

# S20 — 3.2 Mô hình C (diagram) — README-style branches
s = add_slide(); add_header(s, "3.2 Mô hình C — Weighted-Fusion")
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
note(s, 0.5, 6.4, 11.7, "Diễn giải: thay concat bằng tổ hợp có trọng số — mô hình tự học stage nào quan trọng hơn. Trọng số gần đều → 3 scale đóng góp tương đương, chưa khai thác được khác biệt.", size=13)
note(s, 0.5, 6.9, 11.7, f"Kết quả test: {PLACEHOLDER}", size=13, color=NAVY_DARK, bold=True)
add_page_number(s)

# S21 — 3.2 Mô hình D (diagram) — README-style Q/KV + skip
s = add_slide(); add_header(s, "3.2 Mô hình D — SGA-Fusion (đóng góp chính)", accent=GREEN)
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
note(s, 0.5, 6.5, 11.7, "Diễn giải: Query tầng sâu hỏi bản đồ không gian tầng nông — vùng nào có tổn thương nhỏ? Gate học mức độ kết hợp. Khắc phục nhược điểm GAP-sớm của B/C.", size=12)
note(s, 0.5, 6.95, 11.7, f"Kết quả test: {PLACEHOLDER} | latency [SỐ SAU]", size=12, color=NAVY_DARK, bold=True)
add_page_number(s)

# =============================================================================
# CHƯƠNG 4 — HIỆN THỰC KẾT QUẢ (S20–S25)
# =============================================================================
section_divider("CHƯƠNG 4", "Hiện thực & kết quả")

# S21 — 4.1 Hệ thống & dữ liệu
s = add_slide(); add_header(s, "4.1 Yêu cầu hệ thống & tập dữ liệu thực nghiệm")
add_table(s, [
    ["Thành phần", "Chi tiết"],
    ["Phần cứng", "RTX 4050 6GB VRAM"],
    ["Phần mềm", "PyTorch cu128, timm 1.0.30, Python 3.11"],
    ["Dữ liệu nội bộ", "Kaggle Otoscopic — 5 lớp, 3000 file từ ~484 ảnh gốc (6 bản/ảnh)"],
    ["Dữ liệu external", "Figshare — 4 lớp (không AOM), 160 test + 720 train-validation = 880 file"],
    ["Split nội bộ", "train / val / test theo cụm (seed 42) — số liệu [SỐ SAU KHI CHỐT MAD]"],
], y=1.5, fs=14, col_w=[3, 9.2])
add_page_number(s)

# S22 — 4.2 (1) So sánh A/B/C/D nội bộ
s = add_slide(); add_header(s, "4.2 Kết quả (1) — So sánh A/B/C/D trên test set nội bộ")
add_table(s, [
    ["Model", "Params", "Accuracy (Top-1)", "Macro-F1", "Myringo F1", "Latency"],
    ["A Baseline", "27.82M", PLACEHOLDER, PLACEHOLDER, PLACEHOLDER, "—"],
    ["B Concat", "28.01M", PLACEHOLDER, PLACEHOLDER, PLACEHOLDER, "—"],
    ["C Weighted", "28.01M", PLACEHOLDER, PLACEHOLDER, PLACEHOLDER, "—"],
    ["D SGA (ours)", "28.04M", PLACEHOLDER, PLACEHOLDER, PLACEHOLDER, PLACEHOLDER],
], y=1.6, fs=14, col_w=[2.6, 1.8, 2.4, 1.8, 1.8, 1.8], hl_last=True)
add_bullets(s, [
    (0, "Bảng điền sau khi chốt ngưỡng MAD — hiện placeholder"),
    (0, "So sánh công bằng: cùng seed, cùng split theo cụm, cùng giao thức"),
], top=4.6, size=15)
add_page_number(s)

# S23 — 4.2 (2) K-Fold + CI
s = add_slide(); add_header(s, "4.2 Kết quả (2) — 5-Fold CV + Bootstrap CI")
add_bullets(s, [
    (0, "5-Fold CV chia theo CỤM ảnh gốc (chống leak ở cả 5 fold)"),
    (0, f"Macro-F1: {PLACEHOLDER} ± [SỐ SAU]"),
    (0, f"Bootstrap CI 95%: [SỐ SAU KHI CHỐT MAD]"),
    (0, "Ý nghĩa: khoảng tin cậy cho biết độ ổn định của kết luận trên dataset nhỏ"),
], top=1.6, size=17)
add_card(s, "Lưu ý: số CV sẽ được chạy lại sau khi chốt ngưỡng MAD (tránh mất thời gian hiện tại) — nếu không kịp, báo cáo ngoại suy từ test set + external",
         0.7, 4.6, 11.9, 1.2, bg=LIGHT, fg=NAVY_DARK, size=14, bold=False)
add_page_number(s)

# S24 — 4.2 (3) External Figshare
s = add_slide(); add_header(s, "4.2 Kết quả (3) — External validation trên Figshare", accent=AMBER)
add_table(s, [
    ["Model", "Internal test (Kaggle)", "External (Figshare)", "Drop"],
    ["A Baseline", PLACEHOLDER, PLACEHOLDER, PLACEHOLDER],
    ["B Concat", PLACEHOLDER, PLACEHOLDER, PLACEHOLDER],
    ["C Weighted", PLACEHOLDER, PLACEHOLDER, PLACEHOLDER],
    ["D SGA (ours)", PLACEHOLDER, PLACEHOLDER, PLACEHOLDER],
], y=1.6, fs=14, col_w=[3, 3.6, 3.2, 2.4])
add_bullets(s, [
    (0, "Figshare chỉ có 4 lớp (không AOM) → mask lớp AOM khi chọn dự đoán"),
    (0, "Drop internal → external = domain shift (máy chụp / bệnh viện khác) — ĐO ĐƯỢC, báo cáo minh bạch"),
    (0, "Đây là bằng chứng trung thực hơn mọi con số internal \"đẹp\""),
], top=4.5, size=15)
add_page_number(s)

# S24b — 4.2 (3b) External Figshare theo ngưỡng MAD (đo từ best.pt)
s = add_slide(); add_header(s, "4.2 Kết quả (3b) — Figshare theo ngưỡng MAD (best.pt)", accent=AMBER)
_model_cols = [("a", "A Baseline"), ("b", "B Concat"), ("c", "C Weighted"), ("d", "D SGA")]
_fig_rows = [["MAD", "A Baseline", "B Concat", "C Weighted", "D SGA"]]
for _thr in range(1, 7):
    _row = [str(_thr)]
    for _key, _label in _model_cols:
        _m = FIGSHARE_METRICS.get((_thr, _key))
        _row.append(f"{fmt_pct(_m['accuracy'])} / {fmt_f1(_m['macro_f1'])}" if _m else "—")
    _fig_rows.append(_row)
add_table(s, _fig_rows, y=1.45, fs=12, col_w=[1.2, 2.8, 2.8, 2.8, 2.8])
note(s, 0.55, 4.55, 12.2, "Mỗi ô = Accuracy / Macro-F1 trên 160 ảnh Figshare Testing (4 lớp, 40 ảnh/lớp). 24 checkpoint best.pt từ logs/backup/mad_1..mad_6.", size=12, bold=True, color=NAVY_DARK)
add_bullets(s, [
    (0, "Cao nhất: D SGA ở MAD=1 — Accuracy 90.63%, Macro-F1 0.907; D ở MAD=2 đạt 90.00% / 0.900"),
    (0, "Không có ngưỡng thắng nhất quán trên cả 4 model; MAD=6 làm A giảm còn 63.13% / 0.625"),
    (0, "Đây là external validation — KHÔNG dùng Figshare để chọn/tune ngưỡng; phải đối chiếu cùng leakage audit"),
], top=5.0, size=13)
add_page_number(s)

# S25 — 4.2 (4) Attention & IoU/Dice
s = add_slide(); add_header(s, "4.2 Kết quả (4) — Attention map & IoU/Dice localization")
add_image(s, ATTN_DIR / "mys_(10)_orig.png", 0.7, 1.4, w=3.4, h=3.4)
add_image(s, ATTN_DIR / "mys_(10)_attn.png", 4.4, 1.4, w=3.4, h=3.4)
note(s, 0.7, 4.85, 3.4, "Ảnh gốc (Myringosclerosis)", size=12, align=PP_ALIGN.CENTER)
note(s, 4.4, 4.85, 3.4, "Attention overlay (xanh=GT, đỏ=model, vàng=trùng)", size=12, align=PP_ALIGN.CENTER)
add_bullets(s, [
    (0, "Định lượng trên toàn nhóm Myringosclerosis (72 ảnh):"),
    (1, f"IoU mean ± std: {PLACEHOLDER}"),
    (1, f"Dice mean ± std: {PLACEHOLDER}"),
    (1, "Cột _AM = area-matched upper bound"),
    (0, "⚠ Lưu ý: attention không phải bằng chứng vị trí chắc chắn — chỉ là ước lượng tham khảo"),
], left=8.1, top=1.5, width=4.9, height=4.5, size=14)
add_page_number(s)

# =============================================================================
# CHƯƠNG 5 — KẾT LUẬN (S26–S31)
# =============================================================================
section_divider("CHƯƠNG 5", "Kết luận")

# S27 — 5.1 Kết quả đạt được
s = add_slide(); add_header(s, "5.1 Kết quả đạt được")
add_bullets(s, [
    (0, "1. Phát hiện & sửa data leakage nghiêm trọng (99.1% twin) bằng MAD + Union-Find"),
    (0, "2. Xây dựng & so sánh 4 kiến trúc: baseline A + 3 fusion B / C / D (SGA cross-attention)"),
    (0, "3. Bộ đánh giá 3 tầng: test nội bộ + 5-Fold CV + bootstrap CI + EXTERNAL Figshare"),
    (0, "4. Phân tích localization bằng attention map (IoU/Dice, area-matched upper bound)"),
    (0, "5. Toàn bộ pipeline tái lập được (seed 42, notebook + script + log đầy đủ)"),
], top=1.6, size=18)
add_page_number(s)

# S28 — 5.2 Ưu và nhược điểm
s = add_slide(); add_header(s, "5.2 Ưu và nhược điểm")
add_two_col(s,
    [(0, "Ưu điểm"),
     (1, "Pipeline chống leak minh bạch, audit được (0 cặp cross-split)"),
     (1, "External validation — nhiều đề tài không làm"),
     (1, "Model D chỉ +0.7% params so baseline nhưng đổi kiến trúc attention có lý do"),
     (1, "Đánh giá đa tầng: per-class F1, CM, CI, localization")],
    [(0, "Nhược điểm"),
     (1, "Dataset nhỏ (484 ảnh gốc) → phương sai kết quả còn lớn"),
     (1, "Figshare không có lớp AOM → external chỉ phủ 4/5 lớp"),
     (1, "Attention chưa chứng minh localization định lượng trên toàn tập (thiếu GT mask)"),
     (1, f"Chênh lệch internal/external (domain shift) — số chi tiết: {PLACEHOLDER}")],
    left_title="Ưu", right_title="Nhược", size=15)
add_page_number(s)

# S29 — 5.3 Hướng mở rộng
s = add_slide(); add_header(s, "5.3 Hướng mở rộng tương lai")
add_bullets(s, [
    (0, "Chốt ngưỡng MAD bằng ablation đầy đủ (đang chạy) + chạy lại K-Fold với ngưỡng chốt"),
    (0, "Giảm domain shift cho Model D: augmentation màu mạnh hơn (RandAugment) / fine-tune cross-domain"),
    (0, "Multi-seed training + bootstrap CI đầy đủ cho mọi kết luận"),
    (0, "Xây dựng bộ bbox/mask GT → validate localization định lượng toàn tập"),
    (0, "Triển khai: INT8 / TensorRT, demo web cho bác sĩ"),
], top=1.6, size=18)
add_page_number(s)

# S30 — Tài liệu tham khảo
s = add_slide(); add_header(s, "Tài liệu tham khảo")
add_bullets(s, [
    (0, "Liu, T. et al. \"A ConvNet for the 2020s\" (ConvNeXt), CVPR 2022"),
    (0, "Nguyễn Phúc Thịnh, Tô Phát Đạt, Đinh Quang Vinh — ConvNeXt, AI Việt Nam AIO2025."),
    (0, "Selvaraju, R. R. et al. \"Grad-CAM: Visual Explanations from Deep Networks\", ICCV 2017"),
    (0, "Wightman, R. — timm: PyTorch Image Models library (v1.0.30)"),
    (0, "Kaggle Dataset: Otoscopic Images Classification (5 lớp bệnh lý tai)"),
    (0, "Figshare Dataset: otoscopic imaging (COM, earwax plug, myringosclerosis, normal)"),
    (0, "Bài giảng IT252DLNA — Deep Learning & Applications: metric phân loại / phát hiện / phân vùng / sinh"),
], top=1.6, size=16)
add_page_number(s)

# S31 — Q&A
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
