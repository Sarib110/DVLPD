const SUBSCRIPT_MAP = {
  '0': '₀', '1': '₁', '2': '₂', '3': '₃', '4': '₄',
  '5': '₅', '6': '₆', '7': '₇', '8': '₈', '9': '₉',
};

const SUB_TO_DIGIT = Object.fromEntries(
  Object.entries(SUBSCRIPT_MAP).map(([digit, sub]) => [sub, digit]),
);

function normalizeDigits(formula) {
  let normalized = (formula || '').trim();
  for (const [sub, digit] of Object.entries(SUB_TO_DIGIT)) {
    normalized = normalized.split(sub).join(digit);
  }
  return normalized;
}

export function formatFormula(formula) {
  if (!formula) return '';

  return normalizeDigits(formula).replace(/([A-Z][a-z]?)(\d*)/g, (_, element, count) => {
    if (!count) return element;
    return element + count.split('').map((d) => SUBSCRIPT_MAP[d] || d).join('');
  });
}

export function parseFormulaSegments(formula) {
  const normalized = normalizeDigits(formula);
  if (!normalized) return [];

  const segments = [];
  const pattern = /([A-Z][a-z]?|\d+|[^A-Za-z0-9]+)/g;
  let match;
  while ((match = pattern.exec(normalized)) !== null) {
    const token = match[1];
    segments.push({
      text: token,
      subscript: /^\d+$/.test(token),
    });
  }
  return segments;
}

export function formatFormulaHtml(formula) {
  return parseFormulaSegments(formula)
    .map(({ text, subscript }) => {
      const escaped = text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');
      return subscript ? `<sub>${escaped}</sub>` : escaped;
    })
    .join('');
}

export function formatCid(cid) {
  const trimmed = (cid || '').trim();
  if (!trimmed) return 'CID: 000000';
  if (trimmed.toUpperCase().startsWith('CID:')) {
    return `CID: ${trimmed.split(':').slice(1).join(':').trim()}`;
  }
  return `CID: ${trimmed}`;
}

export function safeFilename(name) {
  const safe = name.replace(/[^a-zA-Z0-9_-]/g, '_').replace(/^_|_$/g, '');
  return safe || 'product';
}

export function getProductData(form) {
  const data = new FormData(form);
  const molFormula = data.get('mol_formula') || '';
  return {
    name: (data.get('name') || '').trim(),
    strength: (data.get('strength') || '').trim(),
    molFormula,
    molWeight: (data.get('mol_weight') || '').trim(),
    pubchemCid: (data.get('pubchem_cid') || '').trim(),
    formattedFormula: formatFormula(molFormula),
    formattedCid: formatCid(data.get('pubchem_cid') || ''),
  };
}
