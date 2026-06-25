import re

_SUBSCRIPT_TO_DIGIT = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
_DIGIT_TO_SUBSCRIPT = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")

_ELEMENT_PATTERN = re.compile(r"([A-Z][a-z]?)(\d*)")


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
