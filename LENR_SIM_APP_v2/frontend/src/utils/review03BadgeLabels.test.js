import {
  deriveEnhancementIndicatorMetrics,
  deriveEnhancementStatusKey,
  formatUncertaintyBandLabel,
  hasComputedUncertainty,
} from './review03BadgeLabels';
import {
  appliedScreeningFactor,
  deriveTopMechanismChips,
  formatScreeningLicenseBrief,
  formatScreeningMechanismChipLabel,
} from './appliedScreeningDisplay';

const UNLICENSED_PD_RUN = {
  peak_conditions: {
    enhancement_factor: 40.3,
    enhancement_breakdown: {
      total: 40.3,
      screening: 1e5,
      phonon: 7.1,
      loading: 2.5,
      qed: 1.01,
      saturation: {
        mechanisms: {
          screening: {
            value: 1e5,
            applied_value: 1.0,
            entered_product: false,
            physical_status: 'omitted_not_licensed',
          },
        },
      },
    },
  },
  collapse_results: {
    mechanism_provenance: {
      screening: {
        ue_over_e: 16280.57,
        accuracy_max_ue_over_e: 0.1,
        accuracy_licensed: false,
        approximation_license: 'approximation_not_licensed',
        physical_enhancement: null,
        physical_status: 'omitted_not_licensed',
        presentation_ceiling: 1e5,
        screening_potential_ev: 800,
        thermal_energy_ev: 0.049144,
      },
    },
  },
};

describe('review03BadgeLabels', () => {
  test('linear vs log gauge: 40.3× vs 1e5 reference is not log10 ratio percent', () => {
    const metrics = deriveEnhancementIndicatorMetrics(40.3, 1e5);
    expect(metrics.linearFractionOfReference).toBeCloseTo(0.0403, 3);
    expect(metrics.log10Peak).toBeCloseTo(Math.log10(40.3), 5);
    expect(metrics.log10Reference).toBe(5);
    expect(metrics.linearBarValue).toBeCloseTo(0.0403, 3);
    expect(metrics.linearBarValue).not.toBeCloseTo((Math.log10(40.3) / 5) * 100, 1);
  });

  test('header status keeps the scenario-reference band when screening is unlicensed', () => {
    expect(deriveEnhancementStatusKey(40.3, false)).toBe('sub-threshold');
    expect(deriveEnhancementStatusKey(40.3, true)).toBe('licensed-screening-band');
    expect(deriveEnhancementStatusKey(2, false)).toBe('sub-threshold');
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
    expect(formatUncertaintyBandLabel(data)).toMatch(/Conditional model ranges: collapse proxy \(64 draws\)/);
  });

  test('unlicensed screening chips use applied 1.0, not the 1e5 presentation ceiling', () => {
    expect(appliedScreeningFactor(UNLICENSED_PD_RUN)).toBe(1.0);
    expect(formatScreeningMechanismChipLabel(UNLICENSED_PD_RUN)).toBe('screening: 1.0 omitted');
    const chips = deriveTopMechanismChips(UNLICENSED_PD_RUN);
    expect(chips[0].label).toBe('screening: 1.0 omitted');
    expect(chips.map((chip) => chip.label).join(' ')).not.toMatch(/1\.0e\+5/);
    expect(chips.map((chip) => chip.name)).toEqual(['screening', 'phonon', 'loading', 'qed']);
  });

  test('licensed screening chips show the applied physical factor', () => {
    const licensed = {
      peak_conditions: {
        enhancement_breakdown: {
          total: 40.3,
          screening: 1e5,
          phonon: 7.1,
        },
      },
      collapse_results: {
        mechanism_provenance: {
          screening: {
            accuracy_licensed: true,
            approximation_license: 'licensed',
            physical_status: 'computed',
            physical_enhancement: 12.4,
          },
        },
      },
    };
    expect(appliedScreeningFactor(licensed)).toBe(12.4);
    expect(formatScreeningMechanismChipLabel(licensed)).toBe('screening: 1.2e+1');
    expect(deriveTopMechanismChips(licensed)[0].label).toBe('screening: 1.2e+1');
  });

  test('license brief states U_e, E, the ratio, the 0.1 ceiling, and that omission is not absence', () => {
    expect(formatScreeningLicenseBrief(UNLICENSED_PD_RUN)).toBe(
      'Screening potential 800 eV is far larger than the 0.049 eV collision energy '
      + '(ratio 16,281; this formula is used only up to 0.1). '
      + 'Screening is left out of this result (applied factor 1.0). '
      + 'That does not show screening is absent in a real material.',
    );
  });

  test('license brief is absent when screening is licensed', () => {
    expect(formatScreeningLicenseBrief({
      collapse_results: {
        mechanism_provenance: {
          screening: { accuracy_licensed: true, approximation_license: 'licensed' },
        },
      },
    })).toBeNull();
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
    expect(formatUncertaintyBandLabel(withIds('point'))).toBe('Conditional model ranges: reaction-rate quantiles');
    expect(hasComputedUncertainty(withIds('other'))).toBe(false);
    expect(formatUncertaintyBandLabel(withIds('other'))).toBe('Uncertainty not run');
    const legacy = { reaction_rate_engine: { rate: {}, uncertainty: { credible_interval: ci } } };
    expect(hasComputedUncertainty(legacy)).toBe(false);
  });
});