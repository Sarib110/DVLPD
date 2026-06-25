from __future__ import annotations

import io
from typing import TYPE_CHECKING

from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from label_generator.fonts import get_font_paths
from label_generator.layout import LABEL_LAYOUT
from label_generator.models import LABEL_DIMENSIONS, LabelSize, ProductInput

if TYPE_CHECKING:
    from reportlab.pdfgen.canvas import Canvas

_FONT_REGISTERED = False


def _ensure_fonts() -> tuple[str, str]:
    global _FONT_REGISTERED
    fonts = get_font_paths()
    if not _FONT_REGISTERED:
        pdfmetrics.registerFont(TTFont("DejaVu", fonts.regular))
        pdfmetrics.registerFont(TTFont("DejaVu-Bold", fonts.bold))
        _FONT_REGISTERED = True
    return "DejaVu", "DejaVu-Bold"


def _fit_font_size(
    c: Canvas,
    text: str,
    font_name: str,
    base_size: float,
    max_width: float,
    min_size: float = 4,
) -> float:
    size = base_size
    while size > min_size and c.stringWidth(text, font_name, size) > max_width:
        size -= 0.25
    return size


def _draw_centered_text(
    c: Canvas,
    text: str,
    x: float,
    y: float,
    font_name: str,
    font_size: float,
    max_width: float,
) -> None:
    fitted = _fit_font_size(c, text, font_name, font_size, max_width)
    c.setFont(font_name, fitted)
    c.drawCentredString(x, y, text)


def render_label_pdf(product: ProductInput, label_size: LabelSize) -> bytes:
    width_in, height_in = LABEL_DIMENSIONS[label_size]
    page_width = width_in * inch
    page_height = height_in * inch

    regular, bold = _ensure_fonts()
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=(page_width, page_height))

    base_font = height_in * 14
    margin_x = page_width * 0.08
    content_max_width = page_width - (margin_x * 2) - (page_width * 0.12)

    name_layout = LABEL_LAYOUT["name"]
    _draw_centered_text(
        c,
        product.name,
        page_width * name_layout["x"],
        page_height * (1 - name_layout["y"]),
        bold,
        base_font * name_layout["scale"],
        content_max_width,
    )

    formula_label_layout = LABEL_LAYOUT["formula_label"]
    _draw_centered_text(
        c,
        "Mol. Formula",
        page_width * formula_label_layout["x"],
        page_height * (1 - formula_label_layout["y"]),
        bold,
        base_font * formula_label_layout["scale"],
        content_max_width,
    )

    formula_layout = LABEL_LAYOUT["formula"]
    _draw_centered_text(
        c,
        product.formatted_formula,
        page_width * formula_layout["x"],
        page_height * (1 - formula_layout["y"]),
        regular,
        base_font * formula_layout["scale"],
        content_max_width,
    )

    strength_layout = LABEL_LAYOUT["strength"]
    _draw_centered_text(
        c,
        product.strength,
        page_width * strength_layout["x"],
        page_height * (1 - strength_layout["y"]),
        bold,
        base_font * strength_layout["scale"],
        content_max_width,
    )

    cid_layout = LABEL_LAYOUT["cid"]
    cid_text = product.formatted_cid
    cid_font_size = _fit_font_size(
        c,
        cid_text,
        regular,
        base_font * cid_layout["scale"],
        page_height * 0.85,
    )
    cid_x = page_width * cid_layout["x"]
    cid_y = page_height * (1 - cid_layout["y"])

    c.saveState()
    c.translate(cid_x, cid_y)
    c.rotate(90)
    c.setFont(regular, cid_font_size)
    c.drawCentredString(0, 0, cid_text)
    c.restoreState()

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.read()
