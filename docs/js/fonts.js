let regularBytes = null;
let boldBytes = null;
let canvasFontsReady = false;

const BASE = import.meta.url.replace(/\/js\/fonts\.js$/, '/');

export async function loadFontBytes() {
  if (!regularBytes) {
    const [regular, bold] = await Promise.all([
      fetch(`${BASE}../fonts/DejaVuSans.ttf`).then((r) => r.arrayBuffer()),
      fetch(`${BASE}../fonts/DejaVuSans-Bold.ttf`).then((r) => r.arrayBuffer()),
    ]);
    regularBytes = regular;
    boldBytes = bold;
  }
  return { regularBytes, boldBytes };
}

export async function ensureCanvasFonts() {
  if (canvasFontsReady) return;

  const regular = new FontFace('DejaVu', `url(${BASE}../fonts/DejaVuSans.ttf)`);
  const bold = new FontFace('DejaVu-Bold', `url(${BASE}../fonts/DejaVuSans-Bold.ttf)`);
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
