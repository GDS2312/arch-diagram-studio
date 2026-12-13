#!/usr/bin/env python3
"""100% Native, Flat, Zero-Shadow Editable PowerPoint (.pptx) Exporter for Arch Diagram Studio.

Maps the canonical 1600x900 layout geometry 1:1 onto a 16:9 widescreen slide (13.333in x 7.5in).
Every header, sidebar, layer box, card, connector arrow, and takeaway bar is an editable native shape.
"""

from __future__ import annotations

import io
from typing import Any, Dict, List, Optional

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

import diagram_engine as eng

SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.5
PX_TO_IN = SLIDE_W_IN / eng.CANVAS_W  # ~0.008333 in per px
PX_TO_PT = 0.60  # 1600px -> 960pt => exact 0.60 pt/px


def _hex_rgb(hex_color: str, fallback: str = "#0F172A") -> RGBColor:
    s = (hex_color or fallback).strip().lstrip("#")
    if len(s) != 6:
        s = fallback.lstrip("#")
    return RGBColor(int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def _in(px: float) -> Inches:
    return Inches(px * PX_TO_IN)


def _add_flat_rect(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    fill_hex: str,
    border_hex: Optional[str] = None,
    border_pt: float = 1.0,
    rounded: bool = True,
    name: str = "",
) -> Any:
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, _in(x), _in(y), _in(w), _in(h))
    if name:
        shape.name = name
    shape.shadow.inherit = False
    shape.fill.solid()
    shape.fill.fore_color.rgb = _hex_rgb(fill_hex)
    if border_hex:
        shape.line.color.rgb = _hex_rgb(border_hex)
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    if rounded:
        try:
            shape.adjustments[0] = 0.06
        except Exception:
            pass
    return shape


def _set_shape_text(
    shape: Any,
    lines: List[Dict[str, Any]],
    *,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.MIDDLE,
    margin_lr_in: float = 0.08,
    margin_tb_in: float = 0.04,
) -> None:
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin_lr_in)
    tf.margin_right = Inches(margin_lr_in)
    tf.margin_top = Inches(margin_tb_in)
    tf.margin_bottom = Inches(margin_tb_in)
    tf.clear()

    for idx, item in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = item.get("align", align)
        if item.get("space_before"):
            p.space_before = Pt(item["space_before"])
        run = p.add_run()
        run.text = str(item.get("text", ""))
        run.font.name = "PingFang SC"
        run.font.size = Pt(max(8.5, float(item.get("size_pt", 11.0))))
        run.font.bold = bool(item.get("bold", False))
        run.font.color.rgb = _hex_rgb(item.get("color", "#0F172A"))


def _add_textbox(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    lines: List[Dict[str, Any]],
    *,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.TOP,
    name: str = "",
) -> Any:
    tb = slide.shapes.add_textbox(_in(x), _in(y), _in(w), _in(h))
    if name:
        tb.name = name
    tb.shadow.inherit = False
    _set_shape_text(tb, lines, align=align, valign=valign, margin_lr_in=0.04, margin_tb_in=0.02)
    return tb


def export_diagram_pptx_bytes(raw_diagram: Dict[str, Any]) -> bytes:
    """Export the architecture diagram as a 1-slide, 100% editable, flat, shadow-free .pptx."""
    g = eng.compute_layout(raw_diagram)
    t = g["theme"]

    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Slide background
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = _hex_rgb(t["bg"])

    # 1. Header Band
    h = g["header"]
    _add_flat_rect(slide, h["x"], h["y"], h["w"], h["h"], t["header_bg"], rounded=True, name="顶部标题栏")
    _add_flat_rect(slide, h["x"], h["y"], 8, h["h"], t["header_accent"], rounded=False, name="标题强调竖条")
    hdr_lines = [{"text": h["title"], "size_pt": 18, "bold": True, "color": t["header_title"]}]
    if h["subtitle"]:
        hdr_lines.append({"text": h["subtitle"], "size_pt": 10.5, "bold": False, "color": t["header_sub"], "space_before": 3})
    _add_textbox(slide, h["x"] + 24, h["y"] + 8, h["w"] - 260, h["h"] - 14, hdr_lines, valign=MSO_ANCHOR.MIDDLE, name="主标题与副标题")

    if h["badge"]:
        pill_w = min(220.0, max(120.0, len(h["badge"]) * 15.0 + 36.0))
        pill_x = h["x"] + h["w"] - pill_w - 20.0
        pill_y = h["y"] + (h["h"] - 34.0) / 2.0
        pill = _add_flat_rect(slide, pill_x, pill_y, pill_w, 34.0, t["header_pill_bg"], rounded=True, name="视图标签")
        _set_shape_text(
            pill,
            [{"text": h["badge"], "size_pt": 10, "bold": True, "color": t["header_pill_text"]}],
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )

    # 2. Left & Right Guard Sidebars
    for sb in g["sidebars"]:
        acc = sb["accent"]
        side_label = "左护航栏" if sb["side"] == "left" else "右护航栏"
        _add_flat_rect(slide, sb["x"], sb["y"], sb["w"], sb["h"], acc["soft"], acc["border"], 1.0, rounded=True, name=f"{side_label}容器")
        sb_hdr = _add_flat_rect(slide, sb["x"], sb["y"], sb["w"], sb["header_h"], acc["main"], rounded=True, name=f"{side_label}标题")
        _set_shape_text(
            sb_hdr,
            [{"text": sb["title"], "size_pt": 10.5, "bold": True, "color": "#FFFFFF"}],
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        for idx, it in enumerate(sb["items"]):
            card = _add_flat_rect(
                slide, it["x"], it["y"], it["w"], it["h"], t["layer_bg"], acc["border"], 0.75, rounded=True, name=f"{side_label}项{idx + 1}"
            )
            _set_shape_text(
                card,
                [{"text": it["text"], "size_pt": 9.5, "bold": False, "color": t["text_primary"]}],
                align=PP_ALIGN.CENTER,
                valign=MSO_ANCHOR.MIDDLE,
            )

    # 3. Layers / Columns / Swimlanes / Matrix
    for lyr in g["layers"]:
        acc = lyr["accent"]
        mode = lyr["mode"]
        rec = bool(lyr.get("recommended", False))
        stroke_col = acc["main"] if rec else t["layer_border"]
        stroke_pt = 2.0 if rec else 1.0

        _add_flat_rect(slide, lyr["x"], lyr["y"], lyr["w"], lyr["h"], t["layer_bg"], stroke_col, stroke_pt, rounded=True, name=f"层级-{lyr['title']}")

        if mode == "layered":
            lb = lyr["label_box"]
            lbl_shape = _add_flat_rect(slide, lb["x"], lb["y"], lb["w"], lb["h"], acc["main"], rounded=True, name=f"层标题-{lyr['title']}")
            lbl_lines = [{"text": lyr["title"], "size_pt": 12, "bold": True, "color": "#FFFFFF"}]
            if lyr["subtitle"]:
                lbl_lines.append({"text": lyr["subtitle"], "size_pt": 8.5, "bold": False, "color": "#E2E8F0", "space_before": 3})
            _set_shape_text(lbl_shape, lbl_lines, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        else:
            hb = lyr["header_box"]
            hdr_shape = _add_flat_rect(slide, hb["x"], hb["y"], hb["w"], hb["h"], acc["main"], rounded=True, name=f"栏标题-{lyr['title']}")
            if mode == "dual_column":
                hl = [{"text": lyr["title"] + (f"  ｜  {lyr['subtitle']}" if lyr["subtitle"] else ""), "size_pt": 11.5, "bold": True, "color": "#FFFFFF"}]
                _set_shape_text(hdr_shape, hl, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE)
            else:
                hl = [{"text": lyr["title"], "size_pt": 12, "bold": True, "color": "#FFFFFF"}]
                if lyr["subtitle"]:
                    hl.append({"text": lyr["subtitle"], "size_pt": 9, "bold": False, "color": "#E2E8F0", "space_before": 2})
                _set_shape_text(hdr_shape, hl, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
                if rec:
                    rec_pill = _add_flat_rect(slide, hb["x"] + hb["w"] - 72, hb["y"] + 8, 62, 22, "#FDE047", rounded=True, name="推荐标签")
                    _set_shape_text(rec_pill, [{"text": "推荐", "size_pt": 8.5, "bold": True, "color": "#0F172A"}], align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin_lr_in=0.02, margin_tb_in=0.01)

        # Module Cards
        for c in lyr["cards"]:
            cacc = c["accent"]
            card_shape = _add_flat_rect(
                slide, c["x"], c["y"], c["w"], c["h"], cacc["soft"], cacc["border"], 1.0, rounded=True, name=f"卡片-{c['title']}"
            )
            _add_flat_rect(slide, c["x"], c["y"], 5, c["h"], cacc["main"], rounded=False, name=f"卡片色条-{c['title']}")
            card_lines = [{"text": c["title"], "size_pt": 10.5, "bold": True, "color": t["text_primary"]}]
            for tag in c.get("tags", []):
                card_lines.append({"text": f"• {tag}", "size_pt": 9.0, "bold": False, "color": t["text_secondary"], "space_before": 2})
            _set_shape_text(card_shape, card_lines, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, margin_lr_in=0.11, margin_tb_in=0.06)

    # 4. Flow Connectors (crisp native PowerPoint arrows)
    for idx, conn in enumerate(g["connectors"]):
        cx, cy, col = conn["cx"], conn["cy"], conn["color"]
        if conn["dir"] == "down":
            arr = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, _in(cx - 10), _in(cy - 6), _in(20), _in(12))
        elif conn["dir"] == "right":
            arr = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, _in(cx - 8), _in(cy - 10), _in(16), _in(20))
        else:
            arr = slide.shapes.add_shape(MSO_SHAPE.LEFT_RIGHT_ARROW, _in(cx - 12), _in(cy - 7), _in(24), _in(14))
        arr.name = f"连接箭头{idx + 1}"
        arr.shadow.inherit = False
        arr.fill.solid()
        arr.fill.fore_color.rgb = _hex_rgb(col)
        arr.line.fill.background()

    # 5. Bottom Conclusion Bar
    f = g["footer"]
    if f["enabled"]:
        _add_flat_rect(slide, f["x"], f["y"], f["w"], f["h"], t["footer_bg"], t["layer_border"], 0.75, rounded=True, name="底部结论栏")
        badge_w = 118.0
        bshape = _add_flat_rect(slide, f["x"] + 12, f["y"] + 11, badge_w, f["h"] - 22, t["footer_badge_bg"], rounded=True, name="结论标签")
        _set_shape_text(
            bshape,
            [{"text": f["badge"], "size_pt": 10, "bold": True, "color": t["footer_badge_text"]}],
            align=PP_ALIGN.CENTER,
            valign=MSO_ANCHOR.MIDDLE,
        )
        _add_textbox(
            slide,
            f["x"] + badge_w + 26,
            f["y"] + 6,
            f["w"] - badge_w - 42,
            f["h"] - 12,
            [{"text": f["text"], "size_pt": 11, "bold": True, "color": t["footer_text"]}],
            align=PP_ALIGN.LEFT,
            valign=MSO_ANCHOR.MIDDLE,
            name="核心结论文本",
        )

    out = io.BytesIO()
    prs.save(out)
    return out.getvalue()
