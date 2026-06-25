import { PDFDocument, rgb, degrees } from 'https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/+esm';
import fontkit from 'https://cdn.jsdelivr.net/npm/@pdf-lib/fontkit@1.1.1/+esm';
import { LABEL_LAYOUT, LABEL_DIMENSIONS, INCH_TO_PT } from './constants.js';
import { loadFontBytes } from './fonts.js';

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

export async function renderLabelPdf(product, sizeKey) {
  const dims = LABEL_DIMENSIONS[sizeKey];
  const pageWidth = dims.widthIn * INCH_TO_PT;
  const pageHeight = dims.heightIn * INCH_TO_PT;

  const { regularBytes, boldBytes } = await loadFontBytes();
  const pdfDoc = await PDFDocument.create();
  pdfDoc.registerFontkit(fontkit);
  const regular = await pdfDoc.embedFont(regularBytes);
  const bold = await pdfDoc.embedFont(boldBytes);

  const page = pdfDoc.addPage([pageWidth, pageHeight]);
  const baseFont = dims.heightIn * 14;
  const marginX = pageWidth * 0.08;
  const contentMaxWidth = pageWidth - marginX * 2 - pageWidth * 0.12;

  drawCentered(
    page, product.name, pageWidth * LABEL_LAYOUT.name.x, LABEL_LAYOUT.name.y,
    bold, baseFont * LABEL_LAYOUT.name.scale, contentMaxWidth, pageHeight,
  );

  drawCentered(
    page, 'Mol. Formula', pageWidth * LABEL_LAYOUT.formula_label.x, LABEL_LAYOUT.formula_label.y,
    bold, baseFont * LABEL_LAYOUT.formula_label.scale, contentMaxWidth, pageHeight,
  );

  drawCentered(
    page, product.formattedFormula, pageWidth * LABEL_LAYOUT.formula.x, LABEL_LAYOUT.formula.y,
    regular, baseFont * LABEL_LAYOUT.formula.scale, contentMaxWidth, pageHeight,
  );

  drawCentered(
    page, product.strength, pageWidth * LABEL_LAYOUT.strength.x, LABEL_LAYOUT.strength.y,
    bold, baseFont * LABEL_LAYOUT.strength.scale, contentMaxWidth, pageHeight,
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
