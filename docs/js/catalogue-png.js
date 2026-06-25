import { PNG_DIMENSIONS, BRAND_COLORS } from './constants.js';
import { ensureCanvasFonts, setCanvasFont } from './fonts.js';

function textWidth(ctx, text) {
  return ctx.measureText(text).width;
}

function fitFontSize(ctx, text, baseSize, maxWidth, bold = false, minSize = 10) {
  let size = baseSize;
  while (size > minSize) {
    setCanvasFont(ctx, size, bold);
    if (textWidth(ctx, text) <= maxWidth) return size;
    size -= 1;
  }
  return minSize;
}

function drawCentered(ctx, text, centerX, y, fill) {
  const width = textWidth(ctx, text);
  ctx.fillStyle = fill;
  ctx.fillText(text, centerX - width / 2, y);
}

export async function renderCataloguePng(product, sizeKey) {
  await ensureCanvasFonts();

  const { width, height } = PNG_DIMENSIONS[sizeKey];
  const scale = width / 800;

  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext('2d');

  ctx.fillStyle = BRAND_COLORS.white;
  ctx.fillRect(0, 0, width, height);

  const headerH = Math.round(72 * scale);
  ctx.fillStyle = BRAND_COLORS.darkNavy;
  ctx.fillRect(0, 0, width, headerH);
  ctx.fillStyle = BRAND_COLORS.vibrantBlue;
  ctx.fillRect(0, headerH - Math.round(4 * scale), width, Math.round(4 * scale));

  setCanvasFont(ctx, Math.round(28 * scale), true);
  drawCentered(ctx, 'DVLPD LABS', width / 2, Math.round(18 * scale) + Math.round(28 * scale), BRAND_COLORS.white);

  const contentWidth = width - Math.round(80 * scale);
  const centerX = width / 2;
  let y = headerH + Math.round(36 * scale);

  const nameSize = fitFontSize(ctx, product.name, Math.round(52 * scale), contentWidth, true);
  setCanvasFont(ctx, nameSize, true);
  drawCentered(ctx, product.name, centerX, y + nameSize, BRAND_COLORS.black);
  y += Math.round(70 * scale);

  const accentW = Math.round(120 * scale);
  ctx.fillStyle = BRAND_COLORS.teal;
  ctx.fillRect(centerX - accentW / 2, y, accentW, Math.round(3 * scale));
  y += Math.round(28 * scale);

  const fields = [
    ['Mol. Formula', product.formattedFormula],
    ['Mol. Weight', product.molWeight || '—'],
    ['Strength', product.strength],
    ['PubChem CID', product.formattedCid],
  ];

  const rowGap = Math.round(52 * scale);
  for (const [label, value] of fields) {
    setCanvasFont(ctx, Math.round(18 * scale), true);
    drawCentered(ctx, label, centerX, y + Math.round(18 * scale), BRAND_COLORS.teal);
    y += Math.round(26 * scale);

    const valueSize = fitFontSize(ctx, value, Math.round(26 * scale), contentWidth);
    setCanvasFont(ctx, valueSize);
    drawCentered(ctx, value, centerX, y + valueSize, BRAND_COLORS.black);
    y += rowGap;
  }

  const blob = await new Promise((resolve) => canvas.toBlob(resolve, 'image/png'));
  return blob;
}

export async function cataloguePreviewDataUrl(product, sizeKey) {
  const blob = await renderCataloguePng(product, sizeKey);
  return URL.createObjectURL(blob);
}
