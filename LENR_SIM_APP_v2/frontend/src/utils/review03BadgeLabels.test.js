import {
  deriveEnhancementIndicatorMetrics,
  deriveEnhancementStatusKey,
  formatUncertaintyBandLabel,
  hasComputedUncertainty,
} from './review03BadgeLabels';

describe('review03BadgeLabels', () => {
  test('linear vs log gauge: 40.3× vs 1e5 reference is not log10 ratio percent', () => {
    const metrics = deriveEnhancementIndicatorMetrics(40.3, 1e5);
    expect(metrics.linearFractionOfReference).toBeCloseTo(0.0403, 3);
    expect(metrics.log10Peak).toBeCloseTo(Math.log10(40.3), 5);
    expect(metrics.log10Reference).toBe(5);
    expect(metrics.linearBarValue).toBeCloseTo(0.0403, 3);
    expect(metrics.linearBarValue).not.toBeCloseTo((Math.log10(40.3) / 5) * 100, 1);
  });

  test('screening status does not claim enhanced when unlicensed', () => {
    expect(deriveEnhancementStatusKey(40.3, false)).toBe('screening-unavailable');
    expect(deriveEnhancementStatusKey(40.3, true)).toBe('licensed-screening-band');
  });

  test('uncertainty band shows not run without collapse UQ', () => {
    expect(hasComputedUncertainty({})).toBe(false);
    expect(formatUncertaintyBandLabel({})).toBe('Uncertainty not run');
  });

  test('uncertainty band names collapse quantiles when present', () => {
    const data = {
      collapse_uncertainty: {
        inputs: { n_samples: 64 },
        observables: {
          peak_temperature_k: { credible_interval: { p50: 1 } },
        },
      },
    };
    expect(hasComputedUncertainty(data)).toBe(true);
    expect(formatUncertaintyBandLabel(data)).toMatch(/Confidence band: collapse UQ \(64 samples\)/);
  });

  test('rate quantiles count only when they carry the point model ID (Review 03 P0-01)', () => {
    const ci = { p05: 1, p50: 2, p95: 3 };
    const withIds = (uqModelId) => ({
      reaction_rate_engine: {
        rate: { model_id: 'point' },
        uncertainty: { status: 'computed', credible_interval: ci, model_id: uqModelId },
      },
    });
    expect(hasComputedUncertainty(withIds('point'))).toBe(true);
    expect(formatUncertaintyBandLabel(withIds('point'))).toBe('Confidence band: reaction-rate quantiles');
    expect(hasComputedUncertainty(withIds('other'))).toBe(false);
    expect(formatUncertaintyBandLabel(withIds('other'))).toBe('Uncertainty not run');
    const legacy = { reaction_rate_engine: { rate: {}, uncertainty: { credible_interval: ci } } };
    expect(hasComputedUncertainty(legacy)).toBe(false);
  });
});