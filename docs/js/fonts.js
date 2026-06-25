let regularBytes = null;
let boldBytes = null;
let canvasFontsReady = false;

const REGULAR_FONT_URL = new URL('../fonts/DejaVuSans.ttf', import.meta.url).href;
const BOLD_FONT_URL = new URL('../fonts/DejaVuSans-Bold.ttf', import.meta.url).href;

async function fetchFontBytes(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`Font not found: ${url}`);
  }
  return response.arrayBuffer();
}

export async function loadFontBytes() {
  if (!regularBytes) {
    const [regular, bold] = await Promise.all([
      fetchFontBytes(REGULAR_FONT_URL),
      fetchFontBytes(BOLD_FONT_URL),
    ]);
    regularBytes = regular;
    boldBytes = bold;
  }
  return { regularBytes, boldBytes };
}

export async function ensureCanvasFonts() {
  if (canvasFontsReady) return;

  const regular = new FontFace('DejaVu', `url(${REGULAR_FONT_URL})`);
  const bold = new FontFace('DejaVu-Bold', `url(${BOLD_FONT_URL})`);
  await Promise.all([regular.load(), bold.load()]);
  document.fonts.add(regular);
  document.fonts.add(bold);
  canvasFontsReady = true;
}

export function canvasFont(bold = false) {
  return bold ? '700 16px DejaVu-Bold, sans-serif' : '16px DejaVu, sans-serif';
}

export function setCanvasFont(ctx, size, bold = false) {
  ctx.font = bold ? `700 ${size}px DejaVu-Bold, sans-serif` : `${size}px DejaVu, sans-serif`;
}
