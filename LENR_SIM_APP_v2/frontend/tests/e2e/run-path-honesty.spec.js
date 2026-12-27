import { test, expect } from './fixtures.js';

/**
 * Navigation change 5 — shorten repeated honesty and hide run-path IDs.
 * Model outputs stay labelled as not laboratory measurements.
 */

const RUN_RESPONSE = {
  success: true,
  contract_version: 'v0.4.4-beta-science-gate-1',
  collapse_results: {
    min_radius_um: 8.21,
    max_temperature_k: 380,
    max_pressure_bar: 1200,
    compression_ratio: 6.0,
    peak_enhancement: 40.3,
  },
  proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
  peak_conditions: { enhancement_factor: 40.3 },
  enhancement_timeline: [],
  validation: { route_mode: 'bubble_lattice_legacy' },
  reaction_rate_engine: { rate: { mode: 'two_body', claim_tier: 'established_reference' } },
  open_questions: {
    schema: 'lenr-open-questions-v1',
    determination: { status: 'RATE_BUDGET_DOES_NOT_CLOSE' },
    q_mev_gap: { id: 'EQ-OPEN-MEV-01', status: 'OPEN' },
    q_radiation: { id: 'EQ-OPEN-RAD-01', status: 'OPEN' },
    q_statistical: { id: 'EQ-OPEN-RATE-01', status: 'BUDGET_DOES_NOT_CLOSE' },
    q_electron_capture: { id: 'EQ-OPEN-EC-01', status: 'OPEN', dimmed: true },
    q_integrated_yield: { id: 'EQ-OPEN-YIELD-01', status: 'OPEN', dimmed: true },
    lenr_proved: false,
  },
};

async function stub(page) {
  await page.route('**/api/unified/bubble-lattice', async (route) => {
    await route.fulfill({ json: RUN_RESPONSE });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
}

test.describe('Run-path honesty wording', () => {
  test('named run hides internal IDs and keeps one laboratory-measurement sentence', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await stub(page);
    await unifiedTheoryPage.goto();
    await expect(page.getByTestId('unified-named-case')).toBeVisible();
    await expect(page.getByTestId('run-physics-simulation')).toBeVisible();
    await expect(page.getByTestId('first-result-empty')).toContainText(
      /not a laboratory measurement/i,
    );
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(unifiedTheoryPage.firstResultCard()).toBeVisible();
    await expect(unifiedTheoryPage.firstResultCard()).toContainText(
      'Modelled scenario estimate. This is not a laboratory measurement.',
    );
    await expect(page.getByText('Mode: Bubble–lattice model')).toBeVisible();
    await expect(page.getByText('bubble_lattice_legacy')).toHaveCount(0);
    await expect(page.getByText('lenr-run-export-v1')).toHaveCount(0);
    await page.getByTestId('unified-export-menu-button').click();
    await expect(page.getByTestId('unified-export-save-run')).toContainText('Save this bubble run');
    await expect(page.getByTestId('unified-export-model-json')).toContainText(
      'Separate calculation, not the bubble archive',
    );
    await expect(page.getByText('lenr-run-export-v1')).toHaveCount(0);
  });

  test('keeps first-visit order, Open Questions landing, and Inspect illustration labels', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await stub(page);
    await page.addInitScript(() => {
      try {
        localStorage.removeItem('lenr-research-onboarding-dismissed');
      } catch (_) {}
    });
    await page.goto('/?research_onboarding=1');
    const steps = page.getByTestId('research-onboarding-steps');
    await expect(steps.getByRole('link')).toHaveText([
      '1. Case',
      '2. Result',
      '3. Literature',
      '4. Open Questions',
    ]);
    await page.getByTestId('research-onboarding-dismiss').click();

    await page.getByTestId('nav-submenu-research').click();
    await page.getByRole('link', { name: 'Open Questions', exact: true }).first().click();
    await expect(page).toHaveURL(/\/unified-theory\?tab=open-questions/);
    await expect(page.getByTestId('open-questions-short-row-EQ-OPEN-RATE-01')).toContainText(
      'OPEN',
    );

    await unifiedTheoryPage.gotoVisualization();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(page.getByTestId('viz-presentation-inspect')).toBeVisible({ timeout: 60_000 });
    await page.getByTestId('viz-presentation-inspect').click();
    await expect(page.getByTestId('inspect-nest-illustration-banner')).toContainText(
      /Illustration only/i,
    );
  });
});
