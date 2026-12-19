import { finiteNumber } from './pressureReportingLabels';

export const FUSION_PROBABILITY_UNAVAILABLE_LABEL = 'Unavailable · model not coupled';

/**
 * @param {number | null | undefined} fusionProbability
 * @returns {string}
 */
export function formatFusionProbabilityDisplay(fusionProbability) {
  const value = finiteNumber(fusionProbability);
  if (fusionProbability == null && value == null) {
    return FUSION_PROBABILITY_UNAVAILABLE_LABEL;
  }
  if (value == null) return FUSION_PROBABILITY_UNAVAILABLE_LABEL;
  if (value === 0) return '0';
  return value.toExponential(2);
}

/**
 * Unit-consistent pressure for Bubble Fusion peaks (prefer MPa over rounded-to-zero GPa).
 *
 * @param {{ max_pressure_pa?: number, max_pressure_gpa?: number, max_pressure_bar?: number }} collapse
 * @returns {string | null}
 */
export function formatBubbleFusionPeakPressureDisplay(collapse) {
  if (!collapse || typeof collapse !== 'object') return null;
  const pa = finiteNumber(collapse.max_pressure_pa)
    ?? (finiteNumber(collapse.max_pressure_bar) != null
      ? finiteNumber(collapse.max_pressure_bar) * 1e5
      : null)
    ?? (finiteNumber(collapse.max_pressure_gpa) != null
      ? finiteNumber(collapse.max_pressure_gpa) * 1e9
      : null);
  if (pa == null) return null;

  const gpa = pa / 1e9;
  if (gpa >= 0.1) return `${gpa.toFixed(2)} GPa`;

  const mpa = pa / 1e6;
  if (mpa >= 0.01) return `${mpa.toFixed(2)} MPa`;

  const bar = pa / 1e5;
  if (bar >= 0.01) return `${bar.toFixed(2)} bar`;

  return `${pa.toLocaleString('en-US', { maximumFractionDigits: 0 })} Pa`;
}