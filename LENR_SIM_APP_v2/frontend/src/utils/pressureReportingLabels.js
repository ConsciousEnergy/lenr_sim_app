/**
 * Review 06 item 2 / item 9 — shared copy that names the reporting proxy and
 * the versioned enhancement pressure choice.
 *
 * Timeline pressure_bar and collapse max_pressure_* are the ambient-normalized
 * reporting proxy. Solver gas-law pressure is a different quantity. Enhancement
 * defaults to the reporting proxy; enhancement_pressure_choice=gas_law is opt-in.
 */

export const REPORTING_PROXY_PEAK_LABEL = 'Max reporting-proxy pressure';
export const REPORTING_PROXY_SERIES_NAME = 'Reporting-proxy pressure';
export const GAS_LAW_PEAK_LABEL = 'Peak solver gas-law pressure';
export const GAS_LAW_AT_MINIMUM_LABEL = 'Gas pressure at fitted minimum';
export const PROXY_AT_MINIMUM_LABEL = 'Proxy at minimum';
export const ENHANCEMENT_PRESSURE_CHOICE_LABEL = 'Enhancement pressure choice';

export const REPORTING_PROXY_EXPLANATION =
  'The reporting proxy is the ambient-normalized power law min(p0 * (R0/R)^(3*gamma), 1e10 Pa). '
  + 'By default enhancement, the 50-row timeline pressure_bar, and max_pressure_bar use this proxy '
  + '(enhancement_pressure_choice=reporting_proxy). '
  + 'It is not the solver gas-law pressure.';

export const GAS_LAW_EXPLANATION =
  'Solver gas-law pressure is (p0 + 2*sigma/R0) * ((R0^3 - h^3)/(R^3 - h^3))^gamma '
  + 'with hard core h = R0/1000. By default it is not the enhancement input; '
  + 'set enhancement_pressure_choice=gas_law to opt in. Displayed pressure_bar stays the proxy.';

export const ENHANCEMENT_PRESSURE_CHOICE_NOTE =
  'Versioned option lenr-enhancement-pressure-choice-v1. Default reporting_proxy keeps '
  + 'archived comparisons. Opt-in gas_law feeds enhancement only; it does not replace the '
  + 'proxy globally.';

export const TIMELINE_SUMMARY_NOTE =
  '50-row enhancement-timeline summary, not the retained collapse trajectory. '
  + 'The fitted minimum radius can sit between these rows. '
  + 'Scientific minima and eligibility follow the solver extrema, not this summary.';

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

export function formatBarFromPa(value) {
  const n = finiteNumber(value);
  if (n == null) return null;
  return n / 1e5;
}

export function formatProxyMinimumPairLabel(proxyPa, gasPa) {
  const proxyBar = formatBarFromPa(proxyPa);
  const gasBar = formatBarFromPa(gasPa);
  if (proxyBar == null && gasBar == null) return 'not reported';
  const proxyText = proxyBar == null ? 'n/a' : `${proxyBar.toFixed(3)} bar`;
  const gasText = gasBar == null ? 'n/a' : `${gasBar.toFixed(3)} bar`;
  return `${proxyText} · gas ${gasText}`;
}
