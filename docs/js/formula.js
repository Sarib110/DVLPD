const SUBSCRIPT_MAP = {
  '0': '₀', '1': '₁', '2': '₂', '3': '₃', '4': '₄',
  '5': '₅', '6': '₆', '7': '₇', '8': '₈', '9': '₉',
};

const SUB_TO_DIGIT = Object.fromEntries(
  Object.entries(SUBSCRIPT_MAP).map(([digit, sub]) => [sub, digit]),
);

export function formatFormula(formula) {
  if (!formula) return '';

  let normalized = formula.trim();
  for (const [sub, digit] of Object.entries(SUB_TO_DIGIT)) {
    normalized = normalized.split(sub).join(digit);
  }

  return normalized.replace(/([A-Z][a-z]?)(\d*)/g, (_, element, count) => {
    if (!count) return element;
    return element + count.split('').map((d) => SUBSCRIPT_MAP[d] || d).join('');
  });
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
