import { LABEL_DIMENSIONS, PNG_DIMENSIONS } from './constants.js';
import { formatFormula, formatCid, getProductData, safeFilename } from './formula.js';
import { renderLabelPdf } from './label-pdf.js';
import { cataloguePreviewDataUrl, renderCataloguePng } from './catalogue-png.js';

const form = document.getElementById('product-form');
const labelPreview = document.getElementById('label-preview');
const cataloguePreview = document.getElementById('catalogue-preview');

let previewTimer = null;
let catalogueObjectUrl = null;

function downloadBlob(blob, filename) {
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = filename;
  link.click();
  URL.revokeObjectURL(link.href);
}

function updateLabelPreview() {
  const product = getProductData(form);
  const name = product.name || 'Product Name';
  const strength = product.strength || '10mg';
  const formula = product.formattedFormula || formatFormula('CnHm');
  const cid = product.formattedCid || formatCid('');

  labelPreview.querySelector('.preview-name').textContent = name;
  labelPreview.querySelector('.preview-formula').textContent = formula;
  labelPreview.querySelector('.preview-strength').textContent = strength;
  labelPreview.querySelector('.preview-cid').textContent = cid;

  const sizeKey = document.getElementById('label_size').value;
  const dims = LABEL_DIMENSIONS[sizeKey];
  labelPreview.style.aspectRatio = `${dims.widthIn} / ${dims.heightIn}`;
}

async function updateCataloguePreview() {
  const product = getProductData(form);
  if (!product.name || !product.strength || !product.molFormula || !product.pubchemCid) {
    return;
  }

  const sizeKey = document.getElementById('png_size').value;
  if (catalogueObjectUrl) {
    URL.revokeObjectURL(catalogueObjectUrl);
  }
  catalogueObjectUrl = await cataloguePreviewDataUrl(product, sizeKey);
  cataloguePreview.src = catalogueObjectUrl;
}

function updatePreview() {
  updateLabelPreview();
  clearTimeout(previewTimer);
  previewTimer = setTimeout(() => {
    updateCataloguePreview().catch(console.error);
  }, 200);
}

form.addEventListener('input', updatePreview);
document.getElementById('label_size').addEventListener('change', updateLabelPreview);
document.getElementById('png_size').addEventListener('change', updatePreview);

document.querySelectorAll('.tab').forEach((tab) => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach((t) => t.classList.remove('active'));
    document.querySelectorAll('.preview-wrap').forEach((w) => w.classList.remove('active'));
    tab.classList.add('active');
    const wrapId = tab.dataset.tab === 'label' ? 'label-preview-wrap' : 'catalogue-preview-wrap';
    document.getElementById(wrapId).classList.add('active');
  });
});

document.getElementById('download-pdf').addEventListener('click', async () => {
  const product = getProductData(form);
  if (!product.name || !product.strength || !product.molFormula || !product.pubchemCid) {
    form.reportValidity();
    return;
  }

  const sizeKey = document.getElementById('label_size').value;
  const dims = LABEL_DIMENSIONS[sizeKey];
  const pdfBytes = await renderLabelPdf(product, sizeKey);
  const blob = new Blob([pdfBytes], { type: 'application/pdf' });
  downloadBlob(blob, `${safeFilename(product.name)}_label_${dims.widthIn}x${dims.heightIn}.pdf`);
});

document.getElementById('download-png').addEventListener('click', async () => {
  const product = getProductData(form);
  if (!product.name || !product.strength || !product.molFormula || !product.pubchemCid) {
    form.reportValidity();
    return;
  }

  const sizeKey = document.getElementById('png_size').value;
  const { width, height } = PNG_DIMENSIONS[sizeKey];
  const blob = await renderCataloguePng(product, sizeKey);
  downloadBlob(blob, `${safeFilename(product.name)}_catalogue_${width}x${height}.png`);
});

updatePreview();
