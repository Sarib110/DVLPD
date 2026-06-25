from __future__ import annotations

import io

from PIL import Image, ImageDraw, ImageFont

from label_generator.fonts import get_font_paths
from label_generator.layout import BRAND_COLORS
from label_generator.models import PNG_DIMENSIONS, PngSize, ProductInput


def _load_font(path: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def _text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont) -> float:
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def _fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    font_path: str,
    base_size: int,
    max_width: float,
    *,
    min_size: int = 10,
) -> ImageFont.ImageFont:
    size = base_size
    while size > min_size:
        font = _load_font(font_path, size)
        if _text_width(draw, text, font) <= max_width:
            return font
        size -= 1
    return _load_font(font_path, min_size)


def _draw_centered(
    draw: ImageDraw.ImageDraw,
    text: str,
    center_x: float,
    y: float,
    font: ImageFont.ImageFont,
    fill: str,
) -> None:
    width = _text_width(draw, text, font)
    draw.text((center_x - width / 2, y), text, font=font, fill=fill)


def render_catalogue_png(product: ProductInput, png_size: PngSize) -> bytes:
    width, height = PNG_DIMENSIONS[png_size]
    scale = width / 800

    fonts = get_font_paths()
    img = Image.new("RGB", (width, height), BRAND_COLORS["white"])
    draw = ImageDraw.Draw(img)

    header_h = int(72 * scale)
    draw.rectangle((0, 0, width, header_h), fill=BRAND_COLORS["dark_navy"])
    draw.rectangle((0, header_h - int(4 * scale), width, header_h), fill=BRAND_COLORS["vibrant_blue"])

    header_font = _load_font(fonts.bold, int(28 * scale))
    brand_text = "DVLPD LABS"
    brand_w = _text_width(draw, brand_text, header_font)
    draw.text(((width - brand_w) / 2, int(18 * scale)), brand_text, font=header_font, fill=BRAND_COLORS["white"])

    content_top = header_h + int(36 * scale)
    content_width = width - int(80 * scale)
    center_x = width / 2
    y = content_top

    name_font = _fit_font(draw, product.name, fonts.bold, int(52 * scale), content_width)
    _draw_centered(draw, product.name, center_x, y, name_font, BRAND_COLORS["black"])
    y += int(70 * scale)

    accent_w = int(120 * scale)
    draw.rectangle(
        (center_x - accent_w / 2, y, center_x + accent_w / 2, y + int(3 * scale)),
        fill=BRAND_COLORS["teal"],
    )
    y += int(28 * scale)

    label_font = _load_font(fonts.bold, int(18 * scale))

    fields = [
        ("Mol. Formula", product.formatted_formula),
        ("Mol. Weight", product.mol_weight or "—"),
        ("Strength", product.strength),
        ("PubChem CID", product.formatted_cid),
    ]

    row_gap = int(52 * scale)
    for label, value in fields:
        label_w = _text_width(draw, label, label_font)
        draw.text((center_x - label_w / 2, y), label, font=label_font, fill=BRAND_COLORS["teal"])
        y += int(26 * scale)

        fitted = _fit_font(draw, value, fonts.regular, int(26 * scale), content_width)
        _draw_centered(draw, value, center_x, y, fitted, BRAND_COLORS["black"])
        y += row_gap

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer.read()
