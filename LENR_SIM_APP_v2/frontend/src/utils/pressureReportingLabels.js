/**
 * Review 06 item 2 — shared copy that names the reporting proxy.
 *
 * Timeline pressure_bar and collapse max_pressure_* are the ambient-normalized
 * reporting proxy. Solver gas-law pressure is a different quantity. These
 * labels do not change either law or the enhancement input.
 */

export const REPORTING_PROXY_PEAK_LABEL = 'Max reporting-proxy pressure';
export const REPORTING_PROXY_SERIES_NAME = 'Reporting-proxy pressure';
export const GAS_LAW_PEAK_LABEL = 'Peak solver gas-law pressure';
export const GAS_LAW_AT_MINIMUM_LABEL = 'Solver gas-law pressure at fitted minimum';
export const PROXY_AT_MINIMUM_LABEL = 'Reporting-proxy pressure at fitted minimum';

export const REPORTING_PROXY_EXPLANATION =
  'The reporting proxy is the ambient-normalized power law min(p0 * (R0/R)^(3*gamma), 1e10 Pa). '
  + 'Enhancement, the 50-row timeline, and max_pressure_bar use this proxy. '
  + 'It is not the solver gas-law pressure.';

export const GAS_LAW_EXPLANATION =
  'Solver gas-law pressure is (p0 + 2*sigma/R0) * ((R0^3 - h^3)/(R^3 - h^3))^gamma '
  + 'with hard core h = R0/1000. It is not the enhancement input.';

export const TIMELINE_SUMMARY_NOTE =
  '50-row enhancement-timeline summary, not the retained collapse trajectory. '
  + 'The fitted minimum radius can sit between these rows.';

export const TRAJECTORY_CSV_TOOLTIP =
  'Download the retained collapse trajectory: stored seconds, sample index, '
  + 'radius, signed wall velocity, phase as a presentation cue, and the aligned '
  + 'pressure terms. This is not the 50-row summary CSV. Misaligned rows are refused.';

export const TRAJECTORY_CSV_SUCCESS =
  'Retained collapse trajectory exported as CSV. Phase names are presentation cues. '
  + 'Pressure terms are the solver gas law, the reporting proxy, and the wall terms.';

export const PRESSURE_FIELDS_NOTE =
  'Static absolute pressure, acoustic amplitude, initial internal gas pressure, '
  + 'and vapor pressure are distinct quantities and are not summed.';

export function finiteNumber(value) {
  if (value == null || value === '') return null;
  const n = Number(value);
  return Number.isFinite(n) ? n : null;
}

export function peakFinite(series) {
  if (!Array.isArray(series)) return null;
  let peak = null;
  for (const value of series) {
    const n = finiteNumber(value);
    if (n == null) continue;
    peak = peak == null || n > peak ? n : peak;
  }
  return peak;
}

export function sampleAtIndex(series, index) {
  if (!Array.isArray(series) || !Number.isInteger(index) || index < 0 || index >= series.length) {
    return null;
  }
  return finiteNumber(series[index]);
}

export function formatPa(value) {
  const n = finiteNumber(value);
  if (n == null) return 'not reported';
  return `${n.toLocaleString('en-US', { maximumFractionDigits: 2 })} Pa`;
}
