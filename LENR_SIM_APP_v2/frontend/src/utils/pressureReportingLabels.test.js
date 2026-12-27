import {
  ENHANCEMENT_PRESSURE_CHOICE_NOTE,
  GAS_LAW_EXPLANATION,
  PRESSURE_FIELDS_NOTE,
  REPORTING_PROXY_EXPLANATION,
  REPORTING_PROXY_PEAK_LABEL,
  TIMELINE_SUMMARY_NOTE,
  TRAJECTORY_CSV_TOOLTIP,
  formatPa,
  formatProxyMinimumPairLabel,
  peakFinite,
  sampleAtIndex,
} from './pressureReportingLabels';

describe('pressureReportingLabels', () => {
  test('peak label names the reporting proxy', () => {
    expect(REPORTING_PROXY_PEAK_LABEL).toMatch(/reporting-proxy pressure/i);
  });

  test('explanations keep the proxy and the gas law distinct', () => {
    expect(REPORTING_PROXY_EXPLANATION).toMatch(/not the solver gas-law pressure/i);
    expect(REPORTING_PROXY_EXPLANATION).toMatch(/enhancement_pressure_choice=reporting_proxy/i);
    expect(GAS_LAW_EXPLANATION).toMatch(/enhancement_pressure_choice=gas_law/i);
    expect(ENHANCEMENT_PRESSURE_CHOICE_NOTE).toMatch(/lenr-enhancement-pressure-choice-v1/i);
    expect(TIMELINE_SUMMARY_NOTE).toMatch(/fitted minimum radius can sit between these rows/i);
    expect(TIMELINE_SUMMARY_NOTE).toMatch(/solver extrema, not this summary/i);
    expect(TRAJECTORY_CSV_TOOLTIP).toMatch(/not the 50-row summary CSV/i);
    expect(PRESSURE_FIELDS_NOTE).toMatch(/not summed/i);
  });

  test('peakFinite skips blanks and keeps the largest finite sample', () => {
    expect(peakFinite([101325, null, 232425.44, undefined])).toBe(232425.44);
    expect(peakFinite([])).toBeNull();
    expect(peakFinite(null)).toBeNull();
  });

  test('sampleAtIndex returns a finite sample or null', () => {
    expect(sampleAtIndex([115885, 265824.05], 1)).toBe(265824.05);
    expect(sampleAtIndex([115885, null], 1)).toBeNull();
    expect(sampleAtIndex([115885], 4)).toBeNull();
  });

  test('formatPa does not invent a number for a missing value', () => {
    expect(formatPa(115885)).toBe('115,885 Pa');
    expect(formatPa(null)).toBe('not reported');
  });

  test('formatProxyMinimumPairLabel pairs proxy and gas at the minimum in bar', () => {
    expect(formatProxyMinimumPairLabel(232425.44, 265824.05)).toBe(
      '2.324 bar · gas 2.658 bar',
    );
  });
});
