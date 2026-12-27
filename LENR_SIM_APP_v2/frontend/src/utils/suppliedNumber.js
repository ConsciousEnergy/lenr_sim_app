/**
 * Keep a supplied numeric 0. Fall back only when the value is missing.
 *
 * @param {unknown} value
 * @param {number} fallback
 * @returns {number}
 */
export function suppliedNumber(value, fallback) {
  if (value === '' || value == null) return fallback;
  const numeric = Number(value);
  return Number.isFinite(numeric) ? numeric : fallback;
}
