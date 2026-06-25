import io

from fastapi.testclient import TestClient
from PIL import Image
from pypdf import PdfReader

from label_generator.main import app

client = TestClient(app)

SAMPLE_FORM = {
    "name": "TB-500",
    "strength": "10mg",
    "mol_formula": "C212H350N56O78S",
    "mol_weight": "4963.44 g/mol",
    "pubchem_cid": "16132341",
}


def test_index_page_loads():
    response = client.get("/")
    assert response.status_code == 200
    assert "DVLPD" in response.text


def test_export_pdf_small_dimensions():
    response = client.post("/api/export/pdf", data={**SAMPLE_FORM, "label_size": "small"})
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    reader = PdfReader(io.BytesIO(response.content))
    page = reader.pages[0]
    assert abs(float(page.mediabox.width) - 108) < 1
    assert abs(float(page.mediabox.height) - 54) < 1


    for size in ("small", "medium", "large"):
        response = client.post("/api/export/pdf", data={**SAMPLE_FORM, "label_size": size})
        assert response.status_code == 200
        reader = PdfReader(io.BytesIO(response.content))
        assert len(reader.pages) == 1


def test_export_png_high_res():
    response = client.post("/api/export/png", data={**SAMPLE_FORM, "png_size": "1200x900"})
    assert response.status_code == 200
    img = Image.open(io.BytesIO(response.content))
    assert img.size == (1200, 900)


def test_preview_png():
    response = client.post("/api/preview/png", data={**SAMPLE_FORM, "png_size": "800x600"})
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/png"


def test_long_product_name_pdf():
    data = {
        **SAMPLE_FORM,
        "name": "Very-Long-Product-Name-That-Should-Still-Fit",
        "label_size": "small",
    }
    response = client.post("/api/export/pdf", data=data)
    assert response.status_code == 200


def test_export_png_standard():
    response = client.post("/api/export/png", data={**SAMPLE_FORM, "png_size": "800x600"})
    assert response.status_code == 200
    img = Image.open(io.BytesIO(response.content))
    assert img.size == (800, 600)
