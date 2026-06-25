from enum import Enum

from pydantic import BaseModel, Field, field_validator

from label_generator.formula import format_formula


class LabelSize(str, Enum):
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"


class PngSize(str, Enum):
    STANDARD = "800x600"
    HIGH = "1200x900"


LABEL_DIMENSIONS: dict[LabelSize, tuple[float, float]] = {
    LabelSize.SMALL: (1.5, 0.75),
    LabelSize.MEDIUM: (1.75, 0.75),
    LabelSize.LARGE: (3.4, 0.94),
}

PNG_DIMENSIONS: dict[PngSize, tuple[int, int]] = {
    PngSize.STANDARD: (800, 600),
    PngSize.HIGH: (1200, 900),
}


class ProductInput(BaseModel):
    name: str = Field(..., min_length=1, max_length=80)
    strength: str = Field(..., min_length=1, max_length=40)
    mol_formula: str = Field(..., min_length=1, max_length=120)
    mol_weight: str = Field(default="", max_length=40)
    pubchem_cid: str = Field(..., min_length=1, max_length=30)

    @field_validator("name", "strength", "mol_formula", "mol_weight", "pubchem_cid")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        return value.strip()

    @property
    def formatted_formula(self) -> str:
        return format_formula(self.mol_formula)

    @property
    def formatted_cid(self) -> str:
        cid = self.pubchem_cid.strip()
        if cid.upper().startswith("CID:"):
            number = cid.split(":", 1)[1].strip()
            return f"CID: {number}"
        return f"CID: {cid}"

    def safe_filename(self) -> str:
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in self.name)
        return safe.strip("_") or "product"
