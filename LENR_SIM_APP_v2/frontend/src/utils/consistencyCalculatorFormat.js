/** Display helpers for the Review 03 consistency calculator. */

export function formatSci(value, digits = 3) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    return '—';
  }
  const number = Number(value);
  if (!Number.isFinite(number)) return '—';
  if (number === 0) return '0';
  return number.toExponential(digits);
}

export function epsilonIsReady(raw) {
  if (raw === '' || raw === null || raw === undefined) return false;
  const epsilon = Number(raw);
  return Number.isFinite(epsilon) && epsilon > 0 && epsilon <= 1;
}

export function sinkIsReady(raw) {
  return Boolean(String(raw || '').trim());
}
