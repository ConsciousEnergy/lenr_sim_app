import { test, expect } from './fixtures.js';

/**
 * Rank 2 / 0.4.4: named-case RP vs KM comparison stays opt-in after the first
 * result. Named-case Run does not request the diagnostic.
 */

const PD_D_RESPONSE = {
  success: true,
  contract_version: 'v0.4.4-beta-science-gate-1',
  reaction_spec: {
    schema: 'reaction-spec-v1',
    host_material: 'palladium',
    requested_reactant: 'deuterium',
    loaded_isotope: 'D',
    reaction_id: 'D(d,n)He3',
    rate_status: 'computed',
  },
  collapse_results: {
    min_radius_um: 8.205203,
    max_temperature_k: 380,
    max_pressure_bar: 1200,
    compression_ratio: 6.0,
    peak_enhancement: 40.3,
    collapse_extrema_readout: {
      production: {
        min_radius_m: { value: 8.205203e-6, value_um: 8.205203, time_s: 12.064007e-6 },
        peak_wall_speed_m_s: { value: 324.28, time_s: 65.533e-6 },
        peak_mach: { value: 0.219, time_s: 65.533e-6 },
      },
      resolved: {
        min_radius_m: { value: 7.653e-8, value_um: 0.07653, time_s: 65.543941e-6 },
        peak_wall_speed_m_s: { value: 1.446e5, time_s: 65.543941e-6 },
        peak_mach: { value: 97.67, time_s: 65.543941e-6 },
        validity: { within_validity: false },
      },
    },
    mechanism_provenance: {
      screening: {
        accuracy_licensed: false,
        approximation_license: 'approximation_not_licensed',
      },
    },
  },
  peak_conditions: { enhancement_factor: 40.3 },
  enhancement_timeline: [],
  validation: { route_mode: 'bubble_lattice_legacy' },
  reaction_rate_engine: {
    rate: {
      mode: 'two_body',
      claim_tier: 'established_reference',
      rate_status: 'computed',
      rate_per_m3_s: 0,
      provenance: { rate_value_status: 'underflow' },
    },
  },
  open_questions: {
    schema: 'lenr-open-questions-v1',
    determination: { status: 'RATE_BUDGET_DOES_NOT_CLOSE' },
    q_statistical: { id: 'EQ-OPEN-RATE-01', status: 'BUDGET_DOES_NOT_CLOSE' },
    lenr_proved: false,
  },
};

const COMPARISON = {
  schema: 'rp-km-comparison-v1',
  kind: 'solver_diagnostic',
  inputs_identical: true,
  models: {
    rayleigh_plesset: {
      refinement: [{
        extrema: {
          min_radius_m: { value: 7.653e-8 },
          peak_wall_speed_m_s: { value: 1.446e5 },
          peak_mach: { value: 97.67 },
        },
      }],
      validity: {
        resolved_peak_mach: 97.67,
        regime: 'rp_outside_validity',
        within_validity: false,
      },
    },
    keller_miksis: {
      refinement: [{
        extrema: {
          min_radius_m: { value: 6.466e-7 },
          peak_wall_speed_m_s: { value: 2500 },
          peak_mach: { value: 1.69 },
        },
      }],
      validity: {
        resolved_peak_mach: 1.69,
        regime: 'km_outside_validity',
        within_validity: false,
      },
    },
  },
  solver_switch: {
    threshold_peak_mach: 0.3,
    rp_engine_peak_mach: 0.219,
    rp_resolved_peak_mach: 97.67,
    switches_on_engine_value: false,
    switches_on_resolved_value: true,
    decision_stable: false,
  },
  synchronized_rate_timeline: {
    km_over_rp_integral_ratio: 1.47,
    note: 'Relative exposure on a base rate; not an event count or a predicted yield.',
  },
};

test.describe('Named-case opt-in RP/KM comparison', () => {
  test('researcher opens comparison after the first result', async ({
    page,
    unifiedTheoryPage,
  }) => {
    const bodies = [];
    await page.route('**/api/unified/bubble-lattice', async (route) => {
      const body = route.request().postDataJSON() || {};
      bodies.push(body);
      const json = body.include_dynamics_comparison
        ? { ...PD_D_RESPONSE, dynamics_comparison: COMPARISON }
        : PD_D_RESPONSE;
      await route.fulfill({ json });
    });
    await page.route('**/api/physics/theories', async (route) => {
      await route.fulfill({ json: [] });
    });

    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(unifiedTheoryPage.firstResultCard()).toBeVisible();
    await expect(page.getByTestId('first-result-production-min-radius')).toContainText('8.205 μm');
    await expect(page.getByTestId('first-result-resolved-min-radius')).toContainText('0.077 μm');
    expect(bodies.every((body) => body.include_dynamics_comparison !== true)).toBe(true);
    await expect(page.getByTestId('first-result-rp-km-rp-extrema')).toHaveCount(0);

    await page.getByTestId('first-result-rp-km-compare-button').click();
    await expect(page.getByTestId('first-result-rp-km-rp-extrema')).toContainText('0.077 μm');
    await expect(page.getByTestId('first-result-rp-km-km-extrema')).toContainText('0.647 μm');
    await expect(page.getByTestId('first-result-rp-km-auto-switch')).toContainText('Decision stable: no');
    await expect(page.getByTestId('first-result-rp-km-integral-ratio')).toContainText('1.47');
    await expect(page.getByTestId('first-result-rp-km-honesty')).toContainText(/not a nuclear-rate claim/);
    expect(bodies.some((body) => body.include_dynamics_comparison === true)).toBe(true);
    expect(bodies.some((body) => body.include_km_wall_term_study === true)).toBe(false);
    expect(bodies.some((body) => body.include_zero_drive_diagnostic === true)).toBe(false);

    await unifiedTheoryPage.openResults();
    await expect(page.getByTestId('results-rp-km-rp-extrema')).toContainText('0.077 μm');
    await expect(page.getByTestId('results-rp-km-integral-ratio')).toContainText('1.47');
  });
});
