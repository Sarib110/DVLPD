import re
from typing import NamedTuple

_SUBSCRIPT_TO_DIGIT = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
_DIGIT_TO_SUBSCRIPT = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")

_ELEMENT_PATTERN = re.compile(r"([A-Z][a-z]?)(\d*)")
_SEGMENT_PATTERN = re.compile(r"([A-Z][a-z]?|\d+|[^A-Za-z0-9]+)")


class FormulaSegment(NamedTuple):
    text: str
    subscript: bool


def _normalize_digits(text: str) -> str:
    return text.translate(_SUBSCRIPT_TO_DIGIT)


def format_formula(formula: str) -> str:
    """Convert plain molecular formula text to Unicode subscript layout."""
    if not formula:
        return ""

    normalized = _normalize_digits(formula.strip())

    def replace_element(match: re.Match[str]) -> str:
        element, count = match.groups()
        if count:
            count = count.translate(_DIGIT_TO_SUBSCRIPT)
        return element + count

    return _ELEMENT_PATTERN.sub(replace_element, normalized)


def parse_formula_segments(formula: str) -> list[FormulaSegment]:
    """Split a formula into draw segments with true subscript flags."""
    if not formula:
        return []

    normalized = _normalize_digits(formula.strip())
    segments: list[FormulaSegment] = []

    for token in _SEGMENT_PATTERN.findall(normalized):
        if token.isdigit():
            segments.append(FormulaSegment(token, True))
        else:
            segments.append(FormulaSegment(token, False))

    return segments


def format_formula_html(formula: str) -> str:
    """HTML with <sub> tags for preview rendering."""
    parts: list[str] = []
    for segment in parse_formula_segments(formula):
        escaped = (
            segment.text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        if segment.subscript:
            parts.append(f"<sub>{escaped}</sub>")
        else:
            parts.append(escaped)
    return "".join(parts)
