from dataclasses import dataclass

LABEL_LAYOUT = {
    "name": {"x": 0.5, "y": 0.18, "anchor": "center", "scale": 1.0, "bold": True},
    "formula_label": {"x": 0.5, "y": 0.46, "anchor": "center", "scale": 0.38, "bold": True},
    "formula": {"x": 0.5, "y": 0.56, "anchor": "center", "scale": 0.42, "bold": False},
    "strength": {"x": 0.5, "y": 0.82, "anchor": "center", "scale": 1.0, "bold": True},
    "cid": {"x": 0.965, "y": 0.5, "anchor": "center", "scale": 0.32, "bold": False, "rotation": 90},
}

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
