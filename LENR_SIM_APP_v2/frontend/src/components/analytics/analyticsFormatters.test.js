import {
  formatAssociationScore,
  formatFusionRate,
  formatRunSpread,
  formatSensitivity,
} from './analyticsFormatters';

describe('analytics honesty formatters', () => {
  it('keeps unavailable, exact zero, and underflow distinct', () => {
    expect(formatFusionRate({ fusion_rate: null })).toBe('unavailable');
    expect(formatFusionRate({ fusion_rate: 0 })).toBe('0');
    expect(
      formatFusionRate({
        fusion_rate: null,
        results: {
          quantity_results: {
            quantities: {
              reaction_rate: { status: 'underflow', value: null, log10_value: -235.82 },
            },
          },
        },
      }),
    ).toMatch(/underflow/);
    expect(
      formatFusionRate({
        fusion_rate: null,
        results: {
          quantity_results: {
            quantities: { reaction_rate: { status: 'unavailable', value: null } },
          },
        },
      }),
    ).toBe('unavailable');
  });

  it('labels skipped sensitivity and run spread without CI wording', () => {
    expect(formatSensitivity({ parameter_sensitivity: 0.5, parameter_sensitivity_status: 'not_computed' }))
      .toBe('Sens: not computed');
    expect(formatSensitivity({ parameter_sensitivity: 0.8, parameter_sensitivity_status: 'computed' }))
      .toBe('Sens: 80%');
    expect(formatRunSpread(0.4, 0.44)).toBe('Spread 40–44%');
  });

  it('does not display D17 uncalibrated scalings as association credit', () => {
    expect(formatAssociationScore(0.16, 'hagelstein_phonon')).toBe('not scored');
    expect(formatAssociationScore(0.16, 'electron_screening')).toBe('16%');
    expect(formatAssociationScore(0, { scoring_status: 'uncalibrated_not_scored' })).toBe('not scored');
  });
});
