export const LABEL_LAYOUT = {
  // Tuned to match client "Original" vial label proportions (Helvetica, no Mol. Formula row).
  name: { x: 0.5, y: 0.20, scale: 0.90, bold: true },
  formula: { x: 0.5, y: 0.48, scale: 0.52, bold: false },
  strength: { x: 0.5, y: 0.78, scale: 1.15, bold: true },
  cid: { x: 0.985, y: 0.5, scale: 0.28, bold: false, rotation: 90 },
};

export const FORMULA_SUBSCRIPT_SCALE = 0.62;
export const FORMULA_SUBSCRIPT_OFFSET = 0.28;

export const LABEL_DIMENSIONS = {
  small: { widthIn: 1.5, heightIn: 0.75, label: '1.5" × 0.75"' },
  medium: { widthIn: 1.75, heightIn: 0.75, label: '1.75" × 0.75"' },
  large: { widthIn: 3.4, heightIn: 0.94, label: '3.4" × 0.94"' },
};

export const PNG_DIMENSIONS = {
  '800x600': { width: 800, height: 600 },
  '1200x900': { width: 1200, height: 900 },
};

export const BRAND_COLORS = {
  vibrantBlue: '#00B0EF',
  softSkyBlue: '#7ED2F6',
  teal: '#60BDB4',
  black: '#000000',
  white: '#FFFFFF',
  darkNavy: '#0B1F33',
};

export const INCH_TO_PT = 72;
