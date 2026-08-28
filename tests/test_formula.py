from label_generator.formula import format_formula, format_formula_html, parse_formula_segments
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


class TestParseFormulaSegments:
    def test_splits_letters_and_digit_runs(self):
        segments = parse_formula_segments("C221H342N46O68")
        assert [(s.text, s.subscript) for s in segments] == [
            ("C", False),
            ("221", True),
            ("H", False),
            ("342", True),
            ("N", False),
            ("46", True),
            ("O", False),
            ("68", True),
        ]

    def test_html_uses_sub_tags(self):
        assert format_formula_html("C14H22") == "C<sub>14</sub>H<sub>22</sub>"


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
            name="Retatrutide",
            strength="20mg",
            mol_formula="C221H342N46O68",
            mol_weight="4731.33 g/mol",
            pubchem_cid="171390338",
        )

    def test_pdf_all_sizes(self):
        product = self._sample_product()
        for size in LabelSize:
            pdf = render_label_pdf(product, size)
            assert pdf[:4] == b"%PDF"

    def test_pdf_omits_mol_formula_label(self):
        import io

        from pypdf import PdfReader

        product = self._sample_product()
        pdf = render_label_pdf(product, LabelSize.SMALL)
        text = "".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(pdf)).pages)
        assert "Mol. Formula" not in text
        assert "Retatrutide" in text
        assert "20mg" in text

    def test_png_both_sizes(self):
        product = self._sample_product()
        for size in PngSize:
            png = render_catalogue_png(product, size)
            assert png[:8] == b"\x89PNG\r\n\x1a\n"
