import { test, expect } from './fixtures.js';

const OPEN_IDS = [
  'EQ-OPEN-MEV-01',
  'EQ-OPEN-RAD-01',
  'EQ-OPEN-RATE-01',
  'EQ-OPEN-EC-01',
  'EQ-OPEN-YIELD-01',
];

const LANDING_RESPONSE = {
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
    await route.fulfill({ json: LANDING_RESPONSE });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
}

async function expectFiveOpenRows(page) {
  await expect(page.getByTestId('open-questions-short-rows')).toBeVisible();
  for (const id of OPEN_IDS) {
    const row = page.getByTestId(`open-questions-short-row-${id}`);
    await expect(row).toBeVisible();
    await expect(row).toContainText(id);
    await expect(row).toContainText('OPEN');
    await expect(row).toContainText(/Still missing:/);
  }
  await expect(page.getByText('LENR_PROVED', { exact: true })).toHaveCount(0);
  await expect(page.getByTestId('open-questions-lean-affirm-details')).toBeVisible();
  await expect(page.getByText(/AFFIRM Eligible is Lean\/IR bookkeeping/i)).toBeHidden();
}

test.describe('Open Questions landing', () => {
  test('sidebar Open Questions opens Results, expands, and shows five OPEN rows', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await stub(page);
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(unifiedTheoryPage.firstResultCard()).toBeVisible();
    await page.getByTestId('nav-submenu-research').click();
    await page.getByRole('link', { name: 'Open Questions', exact: true }).first().click();
    await expect(page).toHaveURL(/\/unified-theory\?tab=open-questions/);
    await expect(page.getByRole('tab', { name: /^results$/i })).toHaveAttribute(
      'aria-selected',
      'true',
    );
    await expect(page.getByTestId('formal-audit-details')).toBeVisible();
    await expect(
      page.getByTestId('formal-audit-details').getByRole('button').first(),
    ).toHaveAttribute('aria-expanded', 'true');
    await expectFiveOpenRows(page);
    await expect(page.locator('#open-questions')).toBeInViewport();
  });

  test('sidebar Open Questions lands from the Visualization tab before a run', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await stub(page);
    await unifiedTheoryPage.goto();
    await expect(page.getByRole('tab', { name: /3d visualization/i })).toHaveAttribute(
      'aria-selected',
      'true',
    );
    await page.getByTestId('nav-submenu-research').click();
    await page.getByRole('link', { name: 'Open Questions', exact: true }).first().click();
    await expect(page).toHaveURL(/\/unified-theory\?tab=open-questions/);
    await expect(page.getByRole('tab', { name: /^results$/i })).toHaveAttribute(
      'aria-selected',
      'true',
    );
    await expect(page.getByTestId('open-questions-landing')).toBeVisible();
    await expect(page.getByTestId('open-questions-short-rows')).toBeVisible();
    for (const id of OPEN_IDS) {
      const row = page.getByTestId(`open-questions-short-row-${id}`);
      await expect(row).toBeVisible();
      await expect(row).toContainText('OPEN');
      await expect(row).toContainText(/Still missing:/);
    }
    await expect(page.locator('#open-questions')).toBeInViewport();
  });

  test('wayfinding Open Q expands the same five OPEN rows', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await stub(page);
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await page.getByRole('button', { name: /Open Q:/i }).click();
    await expect(page).toHaveURL(/tab=open-questions/);
    await expect(page.getByRole('tab', { name: /^results$/i })).toHaveAttribute(
      'aria-selected',
      'true',
    );
    await expectFiveOpenRows(page);
    await expect(page.locator('#open-questions')).toBeInViewport();
  });

  test('landing stays usable at 390px', async ({ page, unifiedTheoryPage }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await stub(page);
    await page.goto('/unified-theory?tab=open-questions');
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(page.getByRole('tab', { name: /^results$/i })).toHaveAttribute(
      'aria-selected',
      'true',
    );
    await expectFiveOpenRows(page);
    await expect(page.getByTestId('open-questions-short-row-EQ-OPEN-MEV-01')).toBeVisible();
  });

  test('sidebar Open Questions closes the mobile drawer and shows the five OPEN rows', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await stub(page);
    await unifiedTheoryPage.goto();
    await page.getByRole('button', { name: /toggle drawer/i }).click();
    await page.getByTestId('nav-submenu-research').click();
    await page.getByRole('link', { name: 'Open Questions', exact: true }).first().click();
    await expect(page).toHaveURL(/\/unified-theory\?tab=open-questions/);
    await expect(page.getByRole('tab', { name: /^results$/i })).toHaveAttribute(
      'aria-selected',
      'true',
    );
    await expect(page.getByTestId('open-questions-short-row-EQ-OPEN-MEV-01')).toBeVisible();
    await expect(page.getByTestId('open-questions-short-row-EQ-OPEN-YIELD-01')).toContainText('OPEN');
  });
});
