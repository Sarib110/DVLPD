from label_generator.formula import format_formula
from label_generator.models import ProductInput
from label_generator.renderers.catalogue_png import render_catalogue_png
from label_generator.renderers.label_pdf import render_label_pdf
from label_generator.models import LabelSize, PngSize


class TestFormatFormula:
    def test_plain_digits_to_subscripts(self):
        assert format_formula("C212H350N56O78S") == "C₂₁₂H₃₅₀N₅₆O₇₈S"

    def test_epithalon_formula(self):
        assert format_formula("C14H22N4O9") == "C₁₄H₂₂N₄O₉"

    def test_preserves_existing_subscripts(self):
        assert format_formula("C₁₄H₂₂N₄O₉") == "C₁₄H₂₂N₄O₉"

    def test_empty_string(self):
        assert format_formula("") == ""


class TestProductInput:
    def test_formatted_cid_with_prefix(self):
        product = ProductInput(
            name="TB-500",
            strength="10mg",
            mol_formula="C212H350N56O78S",
            pubchem_cid="CID: 16132341",
        )
        assert product.formatted_cid == "CID: 16132341"

    def test_formatted_cid_without_prefix(self):
        product = ProductInput(
            name="Epithalon",
            strength="10mg",
            mol_formula="C14H22N4O9",
            pubchem_cid="219042",
        )
        assert product.formatted_cid == "CID: 219042"


class TestRenderers:
  def _sample_product(self) -> ProductInput:
    return ProductInput(
        name="TB-500",
        strength="10mg",
        mol_formula="C212H350N56O78S",
        mol_weight="4963.44 g/mol",
        pubchem_cid="16132341",
    )

  def test_pdf_all_sizes(self):
    product = self._sample_product()
    for size in LabelSize:
      pdf = render_label_pdf(product, size)
      assert pdf[:4] == b"%PDF"

  def test_png_both_sizes(self):
    product = self._sample_product()
    for size in PngSize:
      png = render_catalogue_png(product, size)
      assert png[:8] == b"\x89PNG\r\n\x1a\n"
