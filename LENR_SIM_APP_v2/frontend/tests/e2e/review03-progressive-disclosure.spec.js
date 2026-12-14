import { test, expect } from './fixtures.js';
import {
  PAPER_BENCHMARK_FIXED_EXPOSURE,
  SCREENING_OUTSIDE_RANGE,
  TWO_BODY_BELOW_DISPLAY,
} from '../../src/utils/review03ProgressiveDisclosure.js';

const BASE_RESPONSE = {
  success: true,
  contract_version: 'v0.4.3-beta-science-gate-1',
  reaction_spec: {
    schema: 'reaction-spec-v1',
    host_material: 'palladium',
    requested_reactant: 'deuterium',
    loaded_isotope: 'D',
    reaction_id: 'D(d,n)He3',
    rate_status: 'computed',
  },
  collapse_results: {
    min_radius_um: 8.21,
    max_temperature_k: 380,
    max_pressure_bar: 1200,
    compression_ratio: 6.0,
    peak_enhancement: 40.3,
    mechanism_provenance: {
      screening: {
        screening_potential_ev: 800,
        thermal_energy_ev: 0.049,
        accuracy_licensed: false,
        approximation_license: 'approximation_not_licensed',
        physical_enhancement: null,
        log10_enhancement_raw: 6.47,
      },
    },
  },
  proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
  peak_conditions: {
    enhancement_factor: 40.3,
    enhancement_breakdown: { total: 40.3, screening: 40.3 },
  },
  enhancement_timeline: [],
  electrolyte_diagnostics: { support_level: 'validated' },
  regime_validity_flags: { electrolyte_molarity_validated_window: true },
  validation: { route_mode: 'bubble_lattice_legacy' },
  reaction_rate_engine: {
    rate: {
      mode: 'two_body',
      claim_tier: 'established_reference',
      rate_status: 'computed',
      rate_per_m3_s: 0,
      model_id: 'rate-model-v1|two_body|d(d,n)he3',
      provenance: { rate_value_status: 'underflow', log10_rate_per_m3_s: -1945 },
    },
  },
  open_questions: {
    schema: 'lenr-open-questions-v1',
    determination: { status: 'RATE_BUDGET_DOES_NOT_CLOSE' },
    q_statistical: {
      id: 'EQ-OPEN-RATE-01',
      status: 'BUDGET_DOES_NOT_CLOSE',
      n_events_log10_two_body: -40,
      paper_benchmark: { compact_sum: '23+12+5−80' },
    },
    when: {
      paper_benchmark: { compact_sum: '23+12+5−80' },
      active_expected_events: { status: 'withheld' },
    },
    lenr_proved: false,
  },
};

const MISSING_REACTANT_RESPONSE = {
  ...BASE_RESPONSE,
  reaction_spec: {
    schema: 'reaction-spec-v1',
    host_material: 'palladium',
    requested_reactant: 'tritium',
    loaded_isotope: null,
    reaction_id: 'unresolved',
    rate_status: 'loaded_isotope_unknown',
  },
  reaction_rate_engine: {
    rate: {
      mode: 'two_body',
      claim_tier: 'established_reference',
      rate_status: 'loaded_isotope_unknown',
      rate_per_m3_s: 0,
      reaction: { reaction_id: 'unresolved' },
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

test.describe('Review 03 M09 progressive disclosure', () => {
  test('Explorer shows the status-gated conclusion without internal identifiers', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await stub(page, BASE_RESPONSE);
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(unifiedTheoryPage.firstResultCard()).toBeVisible();
    await expect(page.getByTestId('first-result-copy')).toContainText(TWO_BODY_BELOW_DISPLAY);
    await expect(page.getByTestId('first-result-copy')).toContainText(SCREENING_OUTSIDE_RANGE);
    await expect(page.getByTestId('first-result-copy')).toContainText(PAPER_BENCHMARK_FIXED_EXPOSURE);
    await expect(page.getByTestId('first-result-copy')).not.toContainText(/EQ-OPEN|AFFIRM|EQ-ASSEN/);
    await unifiedTheoryPage.openResults();
    await expect(page.getByText('Peak Proton Phases')).toHaveCount(0);
    await expect(page.getByTestId('open-questions-virtual-lab')).not.toBeVisible();
    await expect(page.getByTestId('virtual-lab-lab-experiments-link')).not.toBeVisible();
  });

  test('Researcher reveals hydro detail and keeps the audit lab behind the expander', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await stub(page, BASE_RESPONSE);
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await unifiedTheoryPage.selectDetailLevel('Researcher');
    await unifiedTheoryPage.openResults();
    await expect(page.getByText('Peak Proton Phases')).toBeVisible();
    await expect(page.getByText('Reaction-Rate Engine')).toBeVisible();
    await expect(page.getByTestId('open-questions-virtual-lab')).not.toBeVisible();
    await unifiedTheoryPage.expandFormalAudit();
    await expect(page.getByTestId('open-questions-virtual-lab')).toBeVisible();
    await expect(page.getByTestId('virtual-lab-lab-experiments-link')).toBeVisible();
    await expect(page.getByTestId('schema-diagnostics')).toHaveCount(0);
  });

  test('Developer expands schema diagnostics and formal identifiers', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await stub(page, BASE_RESPONSE);
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await unifiedTheoryPage.selectDetailLevel('Developer');
    await unifiedTheoryPage.openResults();
    await expect(page.getByTestId('open-questions-virtual-lab')).toBeVisible();
    await expect(page.getByTestId('schema-diagnostics')).toBeVisible();
    await expect(page.getByTestId('schema-diagnostics')).toContainText('reaction-spec-v1');
    await expect(page.getByTestId('schema-diagnostics')).toContainText('rate-model-v1');
  });

  test('missing reactant is named before any rate', async ({ page, unifiedTheoryPage }) => {
    await stub(page, MISSING_REACTANT_RESPONSE);
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(page.getByTestId('missing-reactant-alert')).toContainText('Missing reactant: tritium');
    await expect(page.getByText(/Point estimate/i)).toHaveCount(0);
    await unifiedTheoryPage.openResults();
    await unifiedTheoryPage.selectDetailLevel('Researcher');
    await expect(page.getByTestId('rate-withheld-missing-reactant')).toContainText('tritium');
    await expect(page.getByText(/Point estimate/i)).toHaveCount(0);
  });

  test('detail levels remain usable on a narrow viewport', async ({ page, unifiedTheoryPage }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await stub(page, BASE_RESPONSE);
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(page.getByTestId('detail-level-toggle')).toBeVisible();
    await expect(unifiedTheoryPage.firstResultCard()).toBeVisible();
    await unifiedTheoryPage.selectDetailLevel('Researcher');
    await unifiedTheoryPage.openResults();
    await expect(page.getByText('Peak Proton Phases')).toBeVisible();
    await unifiedTheoryPage.selectDetailLevel('Developer');
    await expect(page.getByTestId('schema-diagnostics')).toBeVisible();
  });
});
