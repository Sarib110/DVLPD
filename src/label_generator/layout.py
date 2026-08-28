from dataclasses import dataclass

# Tuned to match client "Original" vial label proportions (Helvetica, no Mol. Formula row).
LABEL_LAYOUT = {
    "name": {"x": 0.5, "y": 0.20, "anchor": "center", "scale": 0.90, "bold": True},
    "formula": {"x": 0.5, "y": 0.48, "anchor": "center", "scale": 0.52, "bold": False},
    "strength": {"x": 0.5, "y": 0.78, "anchor": "center", "scale": 1.15, "bold": True},
    "cid": {"x": 0.985, "y": 0.5, "anchor": "center", "scale": 0.28, "bold": False, "rotation": 90},
}

FORMULA_SUBSCRIPT_SCALE = 0.62
FORMULA_SUBSCRIPT_OFFSET = 0.28

BRAND_COLORS = {
    "vibrant_blue": "#00B0EF",
    "soft_sky_blue": "#7ED2F6",
    "teal": "#60BDB4",
    "black": "#000000",
    "white": "#FFFFFF",
    "dark_navy": "#0B1F33",
}


@dataclass(frozen=True)
class FontBundle:
    regular: str
    bold: str
