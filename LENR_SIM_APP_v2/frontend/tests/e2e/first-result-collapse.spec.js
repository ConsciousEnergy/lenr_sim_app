import { test, expect } from './fixtures.js';
import { SCREENING_OUTSIDE_RANGE } from '../../src/utils/review03ProgressiveDisclosure.js';

/**
 * Rank 1 / 0.4.4: named-case first result shows production vs resolved collapse,
 * validity, and Ni-H unsupported-channel identity. Display only.
 */

const DUAL_EXTREMA = {
  production: {
    min_radius_m: { value: 8.205203e-6, value_um: 8.205203, time_s: 12.064007e-6 },
    peak_wall_speed_m_s: { value: 324.28, time_s: 65.533e-6 },
    peak_mach: { value: 0.219, time_s: 65.533e-6 },
  },
  resolved: {
    min_radius_m: { value: 7.653e-8, value_um: 0.07653, time_s: 65.543941e-6 },
    peak_wall_speed_m_s: { value: 1.446e5, time_s: 65.543941e-6 },
    peak_mach: { value: 97.67, time_s: 65.543941e-6 },
    validity: { within_validity: false, both_models_can_leave_validity_at_resolved_mach: true },
  },
};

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
    collapse_extrema_readout: DUAL_EXTREMA,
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

const NI_H_RESPONSE = {
  ...PD_D_RESPONSE,
  reaction_spec: {
    schema: 'reaction-spec-v1',
    host_material: 'nickel',
    requested_reactant: 'hydrogen',
    loaded_isotope: 'H',
    reaction_id: 'p(p,e+nu)d',
    rate_status: 'unsupported_channel',
  },
  collapse_results: {
    ...PD_D_RESPONSE.collapse_results,
    min_radius_um: 2.55,
    collapse_extrema_readout: {
      production: {
        min_radius_m: { value: 2.55e-6, value_um: 2.55, time_s: 10.0e-6 },
        peak_wall_speed_m_s: { value: 180.0, time_s: 40.0e-6 },
        peak_mach: { value: 0.332, time_s: 40.0e-6 },
      },
      resolved: {
        min_radius_m: { value: 4.0e-7, value_um: 0.40, time_s: 41.0e-6 },
        peak_wall_speed_m_s: { value: 9.0e4, time_s: 41.0e-6 },
        peak_mach: { value: 12.4, time_s: 41.0e-6 },
        validity: { within_validity: false },
      },
    },
  },
  reaction_rate_engine: {
    rate: {
      mode: 'two_body',
      claim_tier: 'established_reference',
      rate_status: 'unsupported_channel',
      rate_per_m3_s: 0,
    },
  },
};

async function stub(page, payload) {
  await page.route('**/api/unified/bubble-lattice', async (route) => {
    await route.fulfill({ json: payload });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
}

test.describe('Named-case first result collapse and channel identity', () => {
  test('Pd-D first result shows production and resolved collapse without opening Results', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await stub(page, PD_D_RESPONSE);
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    const card = unifiedTheoryPage.firstResultCard();
    await expect(card).toBeVisible();
    await expect(page.getByTestId('first-result-production-min-radius')).toContainText('8.205 μm');
    await expect(page.getByTestId('first-result-resolved-min-radius')).toContainText('0.077 μm');
    await expect(page.getByTestId('first-result-resolved-min-radius')).toContainText('Mach 97.7');
    await expect(page.getByTestId('first-result-peak-conditions-follow-production')).toContainText(
      /Peak temperature, reporting-proxy pressure, field, and enhancement use that production extremum/,
    );
    await expect(page.getByTestId('first-result-resolved-collapse-honesty')).toContainText(
      /not a laboratory collapse/,
    );
    await expect(page.getByTestId('first-result-resolved-collapse-honesty')).toContainText(
      /validity band/,
    );
    await expect(card).toContainText('Modelled scenario estimate. This is not a laboratory measurement.');
    await expect(card).not.toContainText(/laboratory collapse result|LENR result confirmed/i);
  });

  test('Ni-H first result keeps unsupported_channel and p(p,e+nu)d after screening copy', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await stub(page, NI_H_RESPONSE);
    await unifiedTheoryPage.goto();
    await page.getByText('Nickel-Hydrogen').click();
    await unifiedTheoryPage.runSimulationButton().click();
    const card = unifiedTheoryPage.firstResultCard();
    await expect(card).toBeVisible();
    await expect(page.getByTestId('first-result-copy')).toContainText(SCREENING_OUTSIDE_RANGE);
    await expect(page.getByTestId('first-result-copy')).toContainText(
      'The selected proton–proton channel has no rate model in this release',
    );
    await expect(page.getByTestId('first-result-copy')).not.toContainText(
      'Supply active volume',
    );
    await expect(page.getByTestId('first-result-reaction-identity')).toContainText(
      'p(p,e+nu)d · loaded H in nickel · rate not computed (unsupported channel)',
    );
    await expect(page.getByTestId('first-result-production-min-radius')).toContainText('2.550 μm');
    await expect(page.getByTestId('first-result-resolved-min-radius')).toContainText('0.400 μm');
  });
});
