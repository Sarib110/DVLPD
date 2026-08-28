from __future__ import annotations

import io
from typing import TYPE_CHECKING

from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

from label_generator.formula import parse_formula_segments
from label_generator.layout import (
    FORMULA_SUBSCRIPT_OFFSET,
    FORMULA_SUBSCRIPT_SCALE,
    LABEL_LAYOUT,
)
from label_generator.models import LABEL_DIMENSIONS, LabelSize, ProductInput

if TYPE_CHECKING:
    from reportlab.pdfgen.canvas import Canvas

# Helvetica matches common print-label originals better than DejaVu Bold.
REGULAR = "Helvetica"
BOLD = "Helvetica-Bold"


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


def _formula_width(c: Canvas, formula: str, letter_size: float) -> float:
    sub_size = letter_size * FORMULA_SUBSCRIPT_SCALE
    width = 0.0
    for segment in parse_formula_segments(formula):
        size = sub_size if segment.subscript else letter_size
        width += c.stringWidth(segment.text, REGULAR, size)
    return width


def _fit_formula_size(
    c: Canvas,
    formula: str,
    base_size: float,
    max_width: float,
    min_size: float = 4,
) -> float:
    size = base_size
    while size > min_size and _formula_width(c, formula, size) > max_width:
        size -= 0.25
    return size


def _draw_centered_formula(
    c: Canvas,
    formula: str,
    center_x: float,
    baseline_y: float,
    base_size: float,
    max_width: float,
) -> None:
    letter_size = _fit_formula_size(c, formula, base_size, max_width)
    sub_size = letter_size * FORMULA_SUBSCRIPT_SCALE
    total_width = _formula_width(c, formula, letter_size)
    x = center_x - total_width / 2

    for segment in parse_formula_segments(formula):
        if segment.subscript:
            size = sub_size
            y = baseline_y - letter_size * FORMULA_SUBSCRIPT_OFFSET
        else:
            size = letter_size
            y = baseline_y
        c.setFont(REGULAR, size)
        c.drawString(x, y, segment.text)
        x += c.stringWidth(segment.text, REGULAR, size)


def render_label_pdf(product: ProductInput, label_size: LabelSize) -> bytes:
    width_in, height_in = LABEL_DIMENSIONS[label_size]
    page_width = width_in * inch
    page_height = height_in * inch

    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=(page_width, page_height))

    base_font = height_in * 14
    margin_x = page_width * 0.08
    content_max_width = page_width - (margin_x * 2) - (page_width * 0.12)

    name_layout = LABEL_LAYOUT["name"]
    name_font = BOLD if name_layout["bold"] else REGULAR
    _draw_centered_text(
        c,
        product.name,
        page_width * name_layout["x"],
        page_height * (1 - name_layout["y"]) - base_font * name_layout["scale"] * 0.35,
        name_font,
        base_font * name_layout["scale"],
        content_max_width,
    )

    formula_layout = LABEL_LAYOUT["formula"]
    _draw_centered_formula(
        c,
        product.mol_formula,
        page_width * formula_layout["x"],
        page_height * (1 - formula_layout["y"]) - base_font * formula_layout["scale"] * 0.2,
        base_font * formula_layout["scale"],
        content_max_width,
    )

    strength_layout = LABEL_LAYOUT["strength"]
    strength_font = BOLD if strength_layout["bold"] else REGULAR
    _draw_centered_text(
        c,
        product.strength,
        page_width * strength_layout["x"],
        page_height * (1 - strength_layout["y"]) - base_font * strength_layout["scale"] * 0.35,
        strength_font,
        base_font * strength_layout["scale"],
        content_max_width,
    )

    cid_layout = LABEL_LAYOUT["cid"]
    cid_text = product.formatted_cid
    cid_font_size = _fit_font_size(
        c,
        cid_text,
        REGULAR,
        base_font * cid_layout["scale"],
        page_height * 0.85,
    )
    cid_x = page_width * cid_layout["x"]
    cid_y = page_height * (1 - cid_layout["y"])

    c.saveState()
    c.translate(cid_x, cid_y)
    c.rotate(90)
    c.setFont(REGULAR, cid_font_size)
    c.drawCentredString(0, 0, cid_text)
    c.restoreState()

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.read()
