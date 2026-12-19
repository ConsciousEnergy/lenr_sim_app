/** Display helpers for the Takahashi TSC paper-benchmark panel. */

export function formatSci(value, digits = 3) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    return '—';
  }
  const number = Number(value);
  if (!Number.isFinite(number)) return '—';
  if (number === 0) return '0';
  return number.toExponential(digits);
}

export function qTscIsReady(raw) {
  if (raw === '' || raw === null || raw === undefined) return false;
  const value = Number(raw);
  return Number.isFinite(value) && value >= 0;
}

export function etaIsReady(raw) {
  if (raw === '' || raw === null || raw === undefined) return false;
  const value = Number(raw);
  return Number.isFinite(value) && value > 0;
}

export function epsilonIsReady(raw) {
  if (raw === '' || raw === null || raw === undefined) return false;
  const epsilon = Number(raw);
  return Number.isFinite(epsilon) && epsilon > 0 && epsilon <= 1;
}

export function sinkIsReady(raw) {
  return Boolean(String(raw || '').trim());
}

export function missLabel(row) {
  if (!row) return '—';
  if (row.successful_reproduction) return 'labelled as a reproduction';
  return row.status_label || 'recorded miss — not a successful reproduction';
}
