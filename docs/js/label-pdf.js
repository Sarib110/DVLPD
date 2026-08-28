import { PDFDocument, StandardFonts, rgb, degrees } from 'https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/+esm';
import {
  LABEL_LAYOUT,
  LABEL_DIMENSIONS,
  INCH_TO_PT,
  FORMULA_SUBSCRIPT_SCALE,
  FORMULA_SUBSCRIPT_OFFSET,
} from './constants.js';
import { parseFormulaSegments } from './formula.js';

function fitFontSize(font, text, baseSize, maxWidth, minSize = 4) {
  let size = baseSize;
  while (size > minSize && font.widthOfTextAtSize(text, size) > maxWidth) {
    size -= 0.25;
  }
  return size;
}

function drawCentered(page, text, centerX, yFromTop, font, baseSize, maxWidth, pageHeight) {
  const size = fitFontSize(font, text, baseSize, maxWidth);
  const textWidth = font.widthOfTextAtSize(text, size);
  const x = centerX - textWidth / 2;
  const y = pageHeight * (1 - yFromTop) - size * 0.35;
  page.drawText(text, { x, y, size, font, color: rgb(0, 0, 0) });
}

function formulaWidth(font, formula, letterSize) {
  const subSize = letterSize * FORMULA_SUBSCRIPT_SCALE;
  let width = 0;
  for (const segment of parseFormulaSegments(formula)) {
    const size = segment.subscript ? subSize : letterSize;
    width += font.widthOfTextAtSize(segment.text, size);
  }
  return width;
}

function fitFormulaSize(font, formula, baseSize, maxWidth, minSize = 4) {
  let size = baseSize;
  while (size > minSize && formulaWidth(font, formula, size) > maxWidth) {
    size -= 0.25;
  }
  return size;
}

function drawCenteredFormula(page, formula, centerX, yFromTop, font, baseSize, maxWidth, pageHeight) {
  const letterSize = fitFormulaSize(font, formula, baseSize, maxWidth);
  const subSize = letterSize * FORMULA_SUBSCRIPT_SCALE;
  const totalWidth = formulaWidth(font, formula, letterSize);
  let x = centerX - totalWidth / 2;
  const baselineY = pageHeight * (1 - yFromTop) - letterSize * 0.2;

  for (const segment of parseFormulaSegments(formula)) {
    const size = segment.subscript ? subSize : letterSize;
    const y = segment.subscript
      ? baselineY - letterSize * FORMULA_SUBSCRIPT_OFFSET
      : baselineY;
    page.drawText(segment.text, {
      x,
      y,
      size,
      font,
      color: rgb(0, 0, 0),
    });
    x += font.widthOfTextAtSize(segment.text, size);
  }
}

export async function renderLabelPdf(product, sizeKey) {
  const dims = LABEL_DIMENSIONS[sizeKey];
  const pageWidth = dims.widthIn * INCH_TO_PT;
  const pageHeight = dims.heightIn * INCH_TO_PT;

  const pdfDoc = await PDFDocument.create();
  const regular = await pdfDoc.embedFont(StandardFonts.Helvetica);
  const bold = await pdfDoc.embedFont(StandardFonts.HelveticaBold);

  const page = pdfDoc.addPage([pageWidth, pageHeight]);
  const baseFont = dims.heightIn * 14;
  const marginX = pageWidth * 0.08;
  const contentMaxWidth = pageWidth - marginX * 2 - pageWidth * 0.12;

  const nameFont = LABEL_LAYOUT.name.bold ? bold : regular;
  drawCentered(
    page, product.name, pageWidth * LABEL_LAYOUT.name.x, LABEL_LAYOUT.name.y,
    nameFont, baseFont * LABEL_LAYOUT.name.scale, contentMaxWidth, pageHeight,
  );

  drawCenteredFormula(
    page,
    product.molFormula,
    pageWidth * LABEL_LAYOUT.formula.x,
    LABEL_LAYOUT.formula.y,
    regular,
    baseFont * LABEL_LAYOUT.formula.scale,
    contentMaxWidth,
    pageHeight,
  );

  const strengthFont = LABEL_LAYOUT.strength.bold ? bold : regular;
  drawCentered(
    page, product.strength, pageWidth * LABEL_LAYOUT.strength.x, LABEL_LAYOUT.strength.y,
    strengthFont, baseFont * LABEL_LAYOUT.strength.scale, contentMaxWidth, pageHeight,
  );

  const cidLayout = LABEL_LAYOUT.cid;
  const cidText = product.formattedCid;
  const cidSize = fitFontSize(
    regular, cidText, baseFont * cidLayout.scale, pageHeight * 0.85,
  );
  const cidX = pageWidth * cidLayout.x;
  const cidYCenter = pageHeight * (1 - cidLayout.y);
  const textWidth = regular.widthOfTextAtSize(cidText, cidSize);

  page.drawText(cidText, {
    x: cidX - cidSize * 0.35,
    y: cidYCenter - textWidth / 2,
    size: cidSize,
    font: regular,
    color: rgb(0, 0, 0),
    rotate: degrees(90),
  });

  return pdfDoc.save();
}
