import {
  formatMach,
  formatRadiusUm,
  formatSpeedMs,
  formatTimeUs,
  hasCollapseExtremaReadout,
  productionFollowCaption,
} from './collapseExtremaReadout';

const READOUT = {
  production: { min_radius_m: { value: 8.205203e-6, value_um: 8.205203, time_s: 12.064e-6 } },
  resolved: { min_radius_m: { value: 7.653e-8, value_um: 0.07653, time_s: 65.544e-6 } },
};

describe('collapseExtremaReadout helpers', () => {
  test('detects a dual readout only when both extrema are present', () => {
    expect(hasCollapseExtremaReadout({ collapse_results: { collapse_extrema_readout: READOUT } })).toBe(true);
    expect(hasCollapseExtremaReadout({ collapse_results: { min_radius_um: 8.2 } })).toBe(false);
  });

  test('formats radius, time, speed, and Mach for both scales', () => {
    expect(formatRadiusUm(8.205203)).toBe('8.205 μm');
    expect(formatRadiusUm(0.07653)).toBe('0.077 μm');
    expect(formatTimeUs(12.064e-6)).toBe('12.064 μs');
    expect(formatSpeedMs(324.28)).toBe('324.3 m/s');
    expect(formatSpeedMs(1.446e5)).toBe('1.446e+5 m/s');
    expect(formatMach(0.219)).toBe('0.219');
    expect(formatMach(97.67)).toBe('97.7');
  });

  test('names the production extremum as the source of peak conditions', () => {
    expect(productionFollowCaption('Peak temperature')).toMatch(/production output-grid extremum/);
  });
});
