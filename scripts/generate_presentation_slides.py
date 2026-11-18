# -*- coding: utf-8 -*-
"""Sinh slide thuyet trinh De tai 6 — cau truc theo bao cao cuoi ky (Report_Structure.md).

Chuong 1 Gioi thieu | Chuong 2 Co so ly thuyet | Chuong 3 Phuong phap |
Chuong 4 Hien thuc ket qua | Chuong 5 Ket luan | Tai lieu tham khao.

So lieu = PLACEHOLDER — chi dien sau khi chay xong ablation MAD va chot nguong.
Kien truc A/B/C/D ve bang pptx shapes (S14-S17) — priority cao nhat.

Run:  python scripts/generate_presentation_slides.py
Out:  docs/Project/Main/Presentation/slides_thuyet_trinh_de_tai6.pptx
"""
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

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
    (1, "1 dataset nội bộ: Kaggle Otoscopic (5 lớp, 484 ảnh gốc × 6 dihedral = 3.000 file)"),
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
    ["2. Cơ sở lý thuyết", "ConvNeXt, Multi-Scale Fusion, Attention & metric, chống leakage", "S6–S10"],
    ["3. Phương pháp", "Yêu cầu bài toán, kiến trúc A/B/C/D, MAD clustering, giao thức", "S11–S19"],
    ["4. Hiện thực kết quả", "Hệ thống & dữ liệu, kết quả nội bộ / CV / external / localization", "S20–S25"],
    ["5. Kết luận", "Kết quả đạt được, ưu nhược, hướng mở rộng", "S26–S29"],
    ["Tài liệu tham khảo + Q&A", "", "S30–S31"],
], y=1.5, fs=14, col_w=[3, 7.5, 1.7], hl_last=False)
add_page_number(s)

# =============================================================================
# CHƯƠNG 2 — CƠ SỞ LÝ THUYẾT (S6–S10)
# =============================================================================
section_divider("CHƯƠNG 2", "Cơ sở lý thuyết")

# S7 — 2.1 ConvNeXt
s = add_slide(); add_header(s, "2.1 ConvNeXt-Tiny (CVPR 2022)")
add_bullets(s, [
    (0, "\"A ConvNet for the 2020s\" — hiện đại hoá CNN theo tinh thần Vision Transformer"),
    (0, "Thay đổi chính so với ResNet:"),
    (1, "Stem patchify 4×4 stride 4 (thay conv 7×7)"),
    (1, "Depthwise conv 7×7 (thay 3×3) — receptive field lớn"),
    (1, "Inverted bottleneck: mở rộng kênh 4× rồi thu gọn"),
    (1, "LayerNorm (thay GroupNorm/BatchNorm), ít activation hơn"),
    (0, "Shapes ConvNeXt-Tiny @224px (timm 1.0.30, đã probe):"),
], top=1.3, size=16)
add_table(s, [
    ["Khối", "Output shape", "Vai trò trong fusion"],
    ["stage2", "(B, 192, 28, 28)", "đặc trưng nông — chi tiết cục bộ"],
    ["stage3", "(B, 384, 14, 14)", "trung gian — Keys/Values cho Model D"],
    ["stage4", "(B, 768, 7, 7)", "đặc trưng sâu — ngữ cảnh toàn cục, Query cho D"],
], x=0.55, y=4.6, w=12.2, fs=13, col_w=[2, 4, 6])
add_page_number(s)

# S8 — 2.2 Multi-scale fusion
s = add_slide(); add_header(s, "2.2 Multi-Scale Feature Fusion")
add_bullets(s, [
    (0, "Vấn đề của baseline: chỉ dùng stage 4 sau GAP → mất thông tin không gian"),
    (0, "Quan sát với ảnh nội soi tai:"),
    (1, "Tổn thương nhỏ (xơnh myringo, vi cấu trúc) → nằm ở đặc trưng NÔNG (chi tiết)"),
    (1, "Ngữ cảnh toàn cảnh (màng nhĩ, ống tai) → nằm ở đặc trưng SÂU"),
    (0, "Ba cách hợp nhất đa tỉ lệ (thứ tự phức tạp tăng dần):"),
    (1, "B — Concat: nối vector đặc trưng từng stage"),
    (1, "C — Weighted: học trọng số softmax cho từng stage"),
    (1, "D — Cross-Attention (SGA): để đặc trưng sâu \"hỏi\" đặc trưng nông theo không gian"),
    (0, " Hypothesis: hợp nhất đúng cách sẽ cải thiện lớp hiếm & khó (Myringosclerosis, COM)"),
], top=1.4, size=16)
add_page_number(s)

# S9 — 2.3 Attention & localization
s = add_slide(); add_header(s, "2.3 Attention và đo lường localization")
add_bullets(s, [
    (0, "Cross-Attention: Attended = Softmax(Q·Kᵀ / √d) · V"),
    (1, "Q = truy vấn (ngữ cảnh sâu), K/V = bản đồ không gian (chi tiết nông)"),
    (0, "Grad-CAM / attention map: vùng ảnh mô hình \"nhìn\" khi dự đoán"),
    (0, "Định lượng localization — so mask attention với Ground-Truth mask:"),
    (1, "IoU (Jaccard) = |A ∩ B| / |A ∪ B|"),
    (1, "Dice = 2|A ∩ B| / (|A| + |B|)"),
    (1, "Cột _AM (area-matched) = upper bound khi ép diện tích mask dự đoán bằng diện tích GT"),
    (0, "⚠ Caveat trung thực: attention ≠ bằng chứng localization tuyệt đối"),
    (1, "Chỉ kết luận mạnh khi có bộ bbox/mask GT đầy đủ trên toàn tập test"),
], top=1.4, size=16)
add_page_number(s)

# S10 — 2.4 Chống leakage & hệ metric
s = add_slide(); add_header(s, "2.4 Chống data leakage & hệ metric đánh giá")
add_bullets(s, [
    (0, "Data leakage: bản sao dihedral của CÙNG ảnh gốc lọt cả train lẫn test → metric ảo cao"),
    (0, "Công cụ chống leak: MAD (Mean Absolute Difference) + Union-Find clustering"),
    (0, "Metric theo nhóm nhiệm vụ (bài giảng) và mức áp dụng trong đề tài:"),
], top=1.25, size=15, height=1.9)
add_table(s, [
    ["Nhóm nhiệm vụ", "Metric (bài giảng)", "Áp dụng trong đề tài"],
    ["Phân loại", "Top-1 / Top-5 Accuracy", "Top-1 = accuracy; Top-5 = 1.0 (num_classes = 5)"],
    ["Phát hiện", "IoU, mAP@0.5:0.95 (COCO)", "KHÔNG trực tiếp (cần bbox GT); IoU trên attention = proxy tham khảo"],
    ["Phân vùng / Sinh", "Dice, FID", "Dice có (attention vs GT mask); FID KHÔNG (không sinh ảnh)"],
    ["Tổng hợp", "Macro-F1, per-class P/R/F1, CM, bootstrap CI", "Thang đo chính — lớp không cân bằng"],
], x=0.55, y=3.3, w=12.2, fs=12, col_w=[2.4, 4.2, 5.6])
add_page_number(s)

# =============================================================================
# CHƯƠNG 3 — PHƯƠNG PHÁP (S11–S19)
# =============================================================================
section_divider("CHƯƠNG 3", "Phương pháp")

# S12 — 3.1 Yêu cầu bài toán
s = add_slide(); add_header(s, "3.1 Yêu cầu bài toán")
add_two_col(s,
    [(0, "Đầu vào / Đầu ra"),
     (1, "Input: ảnh nội soi tai (5 lớp bệnh lý)"),
     (1, "Output: nhãn lớp + attention map + độ tin cậy (probability)"),
     (1, "Thời gian suy luận thực tế trên GPU consumer")],
    [(0, "Ràng buộc kỹ thuật"),
     (1, "Train from scratch (pretrained=False) — kiểm soát thí nghiệm"),
     (1, "~28M params, chạy được trên RTX 4050 6GB"),
     (1, "Seed 42 cố định — tái lập được hoàn toàn"),
     (1, "Split phải chống leakage theo cụm ảnh gốc")],
    left_title="Bài toán", right_title="Ràng buộc")
add_page_number(s)

# S13 — 3.2 Pipeline tổng thể
s = add_slide(); add_header(s, "3.2 Pipeline tổng thể")
steps = [
    ("Dữ liệu\n484 ảnh × 6 dihedral\n= 3.000 file", NAVY_DARK),
    ("Chống leak\nMD5 dedupe + MAD\n+ Union-Find", TEAL),
    ("Split theo cụm\ntrain / val / test\nstratified", NAVY_DARK),
    ("Augment\ntrain-only\n(không vflip)", NAVY_DARK),
    ("Train\nA / B / C / D\nAdamW + cosine", NAVY_DARK),
    ("Đánh giá\ninternal + CV\n+ Figshare external", GREEN),
]
x0, y0, bw, bh, gap = 0.15, 2.2, 2.0, 1.5, 0.22
for i, (txt, col) in enumerate(steps):
    x = x0 + i * (bw + gap)
    lines = [(t, 12, True, WHITE) for t in txt.split(chr(10))]
    abox(s, x, y0, bw, bh, lines, col)
    if i < len(steps) - 1:
        arrh(s, x + bw + 0.0, y0 + bh / 2 - 0.09, w=gap, h=0.18)
add_bullets(s, [
    (0, "Điểm nhấn (teal): bước chống leakage — MAD clustering + split theo CỤM, không theo file"),
    (0, "Điểm nhấn (xanh lá): đánh giá 3 tầng — test nội bộ + K-Fold CV + external Figshare"),
    (0, "Toàn bộ pipeline tái lập được: seed 42, cấu hình lưu JSON trong runs/"),
], top=4.2, size=15)
add_page_number(s)

# S14 — 3.2 Mô hình A (diagram)
s = add_slide(); add_header(s, "3.2 Mô hình A — Baseline ConvNeXt-Tiny")
abox(s, 0.5, 2.0, 1.9, 1.0, [("Ảnh nội soi", 12, True, WHITE), ("224×224", 11, False, WHITE)], NAVY_DARK)
arrh(s, 2.45, 2.41)
abox(s, 2.8, 1.8, 3.4, 1.4, [("ConvNeXt-Tiny backbone", 13, True, WHITE),
                             ("stem + stage 1–4", 11, False, WHITE),
                             ("stage4: 768×7×7", 10, False, TEAL)], NAVY_DARK)
arrh(s, 6.25, 2.41)
abox(s, 6.6, 2.0, 1.9, 1.0, [("GAP", 13, True, WHITE), ("→ 768", 11, False, WHITE)], TEAL)
arrh(s, 8.55, 2.41)
abox(s, 8.9, 2.0, 1.8, 1.0, [("Dropout", 12, True, WHITE), ("0.2", 11, False, WHITE)], TEAL)
arrh(s, 10.75, 2.41)
abox(s, 11.1, 2.0, 1.9, 1.0, [("Linear", 13, True, WHITE), ("768 → 5", 11, False, WHITE)], GREEN)
note(s, 0.5, 3.5, 12.3, "Diễn giải: A chỉ lấy đặc trưng tầng cuối (stage 4) → Global Average Pooling rút gọn về 1 vector 768 chiều → classifier. Toàn bộ thông tin không gian bị mất ở bước GAP.", size=14)
add_bullets(s, [
    (0, "Vai trò: mốc so sánh (baseline) — mọi cải tiến B/C/D đối chiếu lại đây"),
    (0, f"Params: ~27.8M | Kết quả test: {PLACEHOLDER}"),
], top=4.5, size=16)
add_page_number(s)

# S15 — 3.2 Mô hình B (diagram)
s = add_slide(); add_header(s, "3.2 Mô hình B — Concat-Fusion")
abox(s, 5.7, 1.2, 1.9, 0.45, [("Ảnh 224×224", 12, True, WHITE)], NAVY_DARK)
arrv(s, 6.56, 1.68)
abox(s, 4.4, 1.95, 4.5, 0.45, [("stem + stage 1", 12, True, WHITE)], NAVY_DARK)
arrv(s, 2.35, 2.42); arrv(s, 6.56, 2.42); arrv(s, 10.75, 2.42)
branches = [
    (0.6, TEAL, "Stage 2 (192, 28, 28)", "GAP → LN → Linear 128"),
    (4.85, GREEN, "Stage 3 (384, 14, 14)", "GAP → LN → Linear 128"),
    (9.1, PURPLE, "Stage 4 (768, 7, 7)", "GAP → LN → Linear 128"),
]
for x, col, t1, t2 in branches:
    abox(s, x, 2.68, 3.6, 0.8, [(t1, 12, True, WHITE), (t2, 11, False, WHITE)], col)
    arrv(s, x + 1.71, 3.5)
abox(s, 4.2, 3.78, 4.9, 0.55, [("Concat 3 vector → 384", 12, True, WHITE)], NAVY_DARK)
arrv(s, 6.56, 4.36)
abox(s, 4.2, 4.62, 4.9, 0.5, [("Dropout 0.2 → Linear 384 → 5", 12, True, WHITE)], GREEN)
note(s, 10.6, 1.2, 2.6, "28.01M params", size=12, bold=True)
legend_row(s, 5.35, [(TEAL, "stage 2 — nông"), (GREEN, "stage 3 — trung gian"), (PURPLE, "stage 4 — sâu")])
note(s, 0.5, 5.85, 12.3, "Diễn giải: 3 stage đều bị GAP sớm rồi ghép thẳng (concat). Giữ được cả chi tiết nông lẫn ngữ cảnh sâu, NHƯNG GAP sớm làm mất bản đồ không gian của từng stage.", size=14)
note(s, 0.5, 6.55, 12.3, f"Kết quả test: {PLACEHOLDER}", size=14, color=NAVY_DARK, bold=True)
add_page_number(s)

# S16 — 3.2 Mô hình C (diagram)
s = add_slide(); add_header(s, "3.2 Mô hình C — Weighted-Fusion")
abox(s, 5.7, 1.2, 1.9, 0.45, [("Ảnh 224×224", 12, True, WHITE)], NAVY_DARK)
arrv(s, 6.56, 1.68)
abox(s, 4.4, 1.95, 4.5, 0.45, [("stem + stage 1", 12, True, WHITE)], NAVY_DARK)
arrv(s, 2.35, 2.42); arrv(s, 6.56, 2.42); arrv(s, 10.75, 2.42)
for x, col, t1, t2 in branches:
    abox(s, x, 2.68, 3.6, 0.8, [(t1, 12, True, WHITE), (t2, 11, False, WHITE)], col)
    arrv(s, x + 1.71, 3.5)
abox(s, 3.9, 3.78, 5.5, 0.7, [("Σ wᵢ·hᵢ — trọng số học được (softmax)", 12, True, WHITE),
                              ("minh hoạ: w₂≈0.32 / w₃≈0.33 / w₄≈0.35", 11, False, WHITE)], NAVY_DARK)
arrv(s, 6.56, 4.5)
abox(s, 4.2, 4.76, 4.9, 0.5, [("Dropout 0.2 → Linear 128 → 5", 12, True, WHITE)], GREEN)
note(s, 10.6, 1.2, 2.6, "28.01M params", size=12, bold=True)
legend_row(s, 5.45, [(TEAL, "stage 2 — nông"), (GREEN, "stage 3 — trung gian"), (PURPLE, "stage 4 — sâu")])
note(s, 0.5, 5.95, 12.3, "Diễn giải: thay concat bằng tổ hợp có trọng số — mô hình tự học stage nào quan trọng hơn. Kết quả: trọng số gần đều → 3 scale đóng góp tương đương, chưa khai thác được khác biệt.", size=14)
note(s, 0.5, 6.6, 12.3, f"Kết quả test: {PLACEHOLDER}", size=14, color=NAVY_DARK, bold=True)
add_page_number(s)

# S17 — 3.2 Mô hình D (diagram, quan trọng nhất)
s = add_slide(); add_header(s, "3.2 Mô hình D — SGA-Fusion (đóng góp chính)", accent=GREEN)
abox(s, 5.55, 1.15, 2.2, 0.45, [("Ảnh 224×224", 12, True, WHITE)], NAVY_DARK)
arrv(s, 6.56, 1.62)
abox(s, 3.9, 1.88, 5.5, 0.45, [("stem + stage 1 + stage 2", 12, True, WHITE)], NAVY_DARK)
arrv(s, 2.5, 2.35); arrv(s, 10.5, 2.35)
abox(s, 0.6, 2.62, 4.0, 0.8, [("Stage 3 — 384×14×14 (nông)", 12, True, WHITE),
                              ("Conv1×1 + BN → Keys/Values K,V (196×128)", 10, False, WHITE)], TEAL)
abox(s, 8.7, 2.62, 4.0, 0.8, [("Stage 4 — 768×7×7 (sâu)", 12, True, WHITE),
                              ("GAP + LN + Linear → Query Q (1×128)", 10, False, WHITE)], PURPLE)
arrv(s, 2.5, 3.44); arrv(s, 10.6, 3.44)
abox(s, 3.6, 3.7, 6.1, 0.65, [("Cross-Attention", 13, True, WHITE),
                              ("Attended = Softmax(Q·Kᵀ/√d)·V", 11, False, WHITE)], NAVY_DARK)
arrv(s, 6.56, 4.37)
abox(s, 3.6, 4.6, 6.1, 0.5, [("Gated Residual: Fused = Q + σ(Gate)·Attended", 12, True, WHITE)], GREEN)
arrv(s, 6.56, 5.12)
abox(s, 3.6, 5.35, 6.1, 0.45, [("LN → Dropout(0.2) → Linear(128 → 5)", 12, True, WHITE)], NAVY_DARK)
note(s, 10.9, 1.15, 2.4, "28.04M params (+0.7%)", size=12, bold=True)
legend_row(s, 5.95, [(TEAL, "nhánh nông — giữ bản đồ không gian"),
                     (PURPLE, "nhánh sâu — ngữ cảnh (Query)"),
                     (GREEN, "gate học mức độ kết hợp")], x0=0.6, step=4.3)
note(s, 0.5, 6.45, 12.3, "Diễn giải: Query tầng sâu \"hỏi\" bản đồ không gian tầng nông — vùng nào có tổn thương nhỏ/vi cấu trúc bất thường? Gate học mức độ kết hợp. Khắc phục nhược điểm GAP-sớm của B/C.", size=13)
note(s, 0.5, 6.95, 12.3, f"Kết quả test: {PLACEHOLDER} | latency [SỐ SAU]", size=13, color=NAVY_DARK, bold=True)
add_page_number(s)

# S18 — 3.3 MAD + Union-Find
s = add_slide(); add_header(s, "3.3 Chống leakage — MAD + Union-Find", accent=GREEN)
add_bullets(s, [
    (0, "Vấn đề phát hiện: split theo file khiến 99.1% ảnh test có \"twin\" trong train → F1 0.98–0.99 ảo"),
    (0, "Giải pháp:"),
    (1, "Tính MAD (block-vectorized) giữa mọi cặp ảnh qua 6 biến thể dihedral → ma trận khoảng cách"),
    (1, "Union-Find: MAD ≤ ngưỡng ⇒ cùng cụm (cùng ảnh gốc)"),
    (1, "Split theo CỤM ảnh gốc, stratified theo lớp — không theo file"),
    (0, "Audit: cặp cross-split có MAD < ngưỡng = 0"),
    (0, "Đang ablation ngưỡng MAD (1 → 100): số cụm / max cụm / cụm trộn lớp thay đổi thế nào"),
    (1, "Ngưỡng quá cao → over-merge (nhiều ảnh gốc khác nhau bị gộp 1 cụm)"),
    (1, "Ngưỡng quá thấp → under-merge (biến thể của cùng ảnh gốc lọt sang split khác)"),
], top=1.35, size=15)
add_card(s, "Kết quả ablation + ngưỡng chốt: [SỐ SAU KHI CHỐT MAD]",
         0.7, 5.9, 11.9, 0.8, bg=WARN, fg=RED, size=16)
add_page_number(s)

# S19 — 3.3 Metric & giao thức huấn luyện
s = add_slide(); add_header(s, "3.3 Metric & giao thức huấn luyện")
add_two_col(s,
    [(0, "Giao thức huấn luyện"),
     (1, "AdamW + cosine schedule + warmup 5 epochs"),
     (1, "Early stopping patience 10, chọn checkpoint theo VAL macro-F1"),
     (1, "Batch 8, seed 42, train from scratch"),
     (1, "Augmentation chỉ trên train (không vflip)"),
     (0, "Đánh giá nội bộ"),
     (1, "Test set + 5-Fold CV theo cụm + bootstrap CI 95%"),
     (1, "Accuracy, Top-1/Top-5, macro-F1, per-class P/R/F1, CM"),
     (1, "IoU/Dice trên attention (cột _AM = upper bound)"),
     (0, "External validation"),
     (1, "Figshare Testing: 160 ảnh, 4 lớp (không có AOM)"),
     (1, "Mask lớp AOM khi chọn dự đoán → công bằng cho 4 lớp chung")],
    [(0, "Vì sao cần external?"),
     (1, "Internal test đẹp chưa đảm bảo tổng quát hoá"),
     (1, "Domain shift: máy chụp / bệnh viện khác → drop đo được"),
     (1, "Là bằng chứng trung thực nhất của đề tài"),
     (0, "Vì sao macro-F1 là chính?"),
     (1, "Lớp không cân bằng → accuracy dễ gây nhiễu"),
     (1, "Per-class F1 chỉ rõ lớp nào còn yếu"),
     (0, "Vì sao bootstrap CI?"),
     (1, "Dataset nhỏ → khoảng tin cậy phản ánh độ ổn định"),
     (1, "Mọi kết luận A/B/C phải kèm CI")],
    left_title="Giao thức", right_title="Lý do chọn", size=14)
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
    ["Dữ liệu nội bộ", "Kaggle Otoscopic — 5 lớp, 484 ảnh gốc × 6 dihedral = 3.000 file"],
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
    (0, "⚠ Caveat: attention ≠ localization tuyệt đối — chỉ định tính + proxy"),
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
