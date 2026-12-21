import {
  canRequestRpKmComparison,
  comparisonRequestPayload,
  formatIntegralRatio,
  formatModelExtrema,
  formatValidity,
  hasRpKmComparison,
  withDynamicsComparison,
} from './rpKmComparison';

const COMPARISON = {
  schema: 'rp-km-comparison-v1',
  inputs_identical: true,
  models: {
    rayleigh_plesset: {
      refinement: [
        { extrema: { min_radius_m: { value: 1e-6 } } },
        {
          extrema: {
            min_radius_m: { value: 7.653e-8 },
            peak_wall_speed_m_s: { value: 1.446e5 },
            peak_mach: { value: 97.67 },
          },
        },
      ],
      validity: {
        resolved_peak_mach: 97.67,
        regime: 'rp_outside_validity',
        within_validity: false,
      },
    },
    keller_miksis: {
      refinement: [
        {
          extrema: {
            min_radius_m: { value: 6.466e-7 },
            peak_wall_speed_m_s: { value: 2500 },
            peak_mach: { value: 1.69 },
          },
        },
      ],
      validity: {
        resolved_peak_mach: 1.69,
        regime: 'km_outside_validity',
        within_validity: false,
      },
    },
  },
};

describe('rpKmComparison', () => {
  test('detects a populated rp-km-comparison-v1 block', () => {
    expect(hasRpKmComparison({ dynamics_comparison: COMPARISON })).toBe(true);
    expect(hasRpKmComparison({ dynamics_comparison: {} })).toBe(false);
  });

  test('offers comparison only on an integrated engine run', () => {
    expect(canRequestRpKmComparison({
      validation: { route_mode: 'bubble_lattice_legacy' },
    })).toBe(true);
    expect(canRequestRpKmComparison({
      validation: { route_mode: 'local_fallback' },
    })).toBe(false);
  });

  test('formats matched-input extrema, validity, and integral ratio', () => {
    expect(formatModelExtrema(COMPARISON.models.rayleigh_plesset)).toContain('0.077 μm');
    expect(formatModelExtrema(COMPARISON.models.keller_miksis)).toContain('0.647 μm');
    expect(formatValidity(COMPARISON.models.rayleigh_plesset.validity)).toMatch(/outside RP validity/);
    expect(formatIntegralRatio(1.47)).toBe('1.47');
  });

  test('comparison request sets only the dynamics flag and drops engine-only studies', () => {
    const payload = comparisonRequestPayload({
      num_cycles: 2,
      include_km_wall_term_study: true,
      include_zero_drive_diagnostic: true,
    });
    expect(payload.include_dynamics_comparison).toBe(true);
    expect(payload.include_km_wall_term_study).toBeUndefined();
    expect(payload.include_zero_drive_diagnostic).toBeUndefined();
    expect(payload.num_cycles).toBe(2);
  });

  test('attaches comparison without replacing production results', () => {
    const next = withDynamicsComparison(
      { collapse_results: { min_radius_um: 8.205 }, peak_conditions: { enhancement_factor: 40.3 } },
      COMPARISON,
    );
    expect(next.collapse_results.min_radius_um).toBe(8.205);
    expect(next.dynamics_comparison.schema).toBe('rp-km-comparison-v1');
  });
});
