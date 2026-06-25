from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from jinja2 import Environment, FileSystemLoader, select_autoescape

from label_generator.formula import format_formula
from label_generator.models import (
    LABEL_DIMENSIONS,
    PNG_DIMENSIONS,
    LabelSize,
    PngSize,
    ProductInput,
)
from label_generator.renderers.catalogue_png import render_catalogue_png
from label_generator.renderers.label_pdf import render_label_pdf

PACKAGE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="DVLPD Labs Label Generator", version="0.1.0")
app.mount("/static", StaticFiles(directory=str(PACKAGE_DIR / "static")), name="static")
jinja_env = Environment(
    loader=FileSystemLoader(str(PACKAGE_DIR / "templates")),
    autoescape=select_autoescape(["html", "xml"]),
    cache_size=0,
)
templates = Jinja2Templates(env=jinja_env)


def _product_from_form(
    name: str,
    strength: str,
    mol_formula: str,
    mol_weight: str,
    pubchem_cid: str,
) -> ProductInput:
    return ProductInput(
        name=name,
        strength=strength,
        mol_formula=mol_formula,
        mol_weight=mol_weight,
        pubchem_cid=pubchem_cid,
    )


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "label_sizes": [
                {"value": size.value, "label": f'{w}" × {h}"', "width": w, "height": h}
                for size, (w, h) in LABEL_DIMENSIONS.items()
            ],
            "png_sizes": [
                {"value": size.value, "label": f"{w} × {h}"}
                for size, (w, h) in PNG_DIMENSIONS.items()
            ],
        },
    )


@app.post("/api/format-formula")
async def api_format_formula(formula: str = Form("")) -> dict[str, str]:
    return {"formatted": format_formula(formula)}


@app.post("/api/export/pdf")
async def export_pdf(
    name: str = Form(...),
    strength: str = Form(...),
    mol_formula: str = Form(...),
    mol_weight: str = Form(""),
    pubchem_cid: str = Form(...),
    label_size: LabelSize = Form(LabelSize.SMALL),
) -> Response:
    product = _product_from_form(name, strength, mol_formula, mol_weight, pubchem_cid)
    pdf_bytes = render_label_pdf(product, label_size)
    w, h = LABEL_DIMENSIONS[label_size]
    filename = f"{product.safe_filename()}_label_{w}x{h}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.post("/api/export/png")
async def export_png(
    name: str = Form(...),
    strength: str = Form(...),
    mol_formula: str = Form(...),
    mol_weight: str = Form(""),
    pubchem_cid: str = Form(...),
    png_size: PngSize = Form(PngSize.STANDARD),
) -> Response:
    product = _product_from_form(name, strength, mol_formula, mol_weight, pubchem_cid)
    png_bytes = render_catalogue_png(product, png_size)
    w, h = PNG_DIMENSIONS[png_size]
    filename = f"{product.safe_filename()}_catalogue_{w}x{h}.png"
    return Response(
        content=png_bytes,
        media_type="image/png",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.post("/api/preview/png")
async def preview_png(
    name: str = Form(...),
    strength: str = Form(...),
    mol_formula: str = Form(...),
    mol_weight: str = Form(""),
    pubchem_cid: str = Form(...),
    png_size: PngSize = Form(PngSize.STANDARD),
) -> Response:
    product = _product_from_form(name, strength, mol_formula, mol_weight, pubchem_cid)
    png_bytes = render_catalogue_png(product, png_size)
    return Response(content=png_bytes, media_type="image/png")


def main() -> None:
    import uvicorn

    uvicorn.run("label_generator.main:app", host="0.0.0.0", port=8000, reload=True)
