import { test, expect } from './fixtures.js';

/**
 * Review 07 PR C — trajectory chart axes, solver title, and simulation source badges.
 */

const TRAJECTORY_RESPONSE = {
  success: true,
  contract_version: 'v0.4.3-beta-science-gate-1',
  collapse_results: {
    min_radius_um: 6.0,
    bubble_dynamics: {
      mode: 'keller_miksis',
      bounds_solver_used: 'keller_miksis',
      peak_mach: 0.35,
    },
    time_basis: { simulated_duration_s: 1e-4, num_cycles: 2 },
  },
  enhancement_timeline: Array.from({ length: 8 }, (_, index) => ({
    normalized_time: index / 7,
    phase: 'EXPANSION',
    enhancement: 10 ** (index / 4),
    radius_um: 10 - index * 0.2,
    temperature_k: 300,
    pressure_bar: 1,
  })),
  collapse_trajectory: {
    time_s: [0, 2e-5, 5e-5, 1e-4],
    radius_um: [10, 7, 12, 9],
    wall_velocity_m_s: [120, -40, 80, -10],
    min_radius_sample_index: 1,
    sample_count: 4,
    source: 'keller_miksis_trajectory',
  },
  validation: { route_mode: 'bubble_lattice_legacy' },
  reaction_rate_engine: {},
};

async function stubSimulation(page) {
  await page.route('**/api/unified/bubble-lattice', async (route) => {
    await route.fulfill({ json: TRAJECTORY_RESPONSE });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
}

test.describe('Review 07 chart and source badges', () => {
  test.beforeEach(async ({ page, unifiedTheoryPage }) => {
    await stubSimulation(page);
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await unifiedTheoryPage.openEnhancementTimeline();
    await expect(page.getByTestId('collapse-trajectory-chart-panel')).toBeVisible({
      timeout: 15000,
    });
  });

  test('trajectory heading uses effective solver from response', async ({ page }) => {
    await expect(page.getByTestId('collapse-trajectory-heading')).toContainText('Keller–Miksis');
    await expect(page.getByTestId('collapse-trajectory-heading')).not.toContainText(
      'Rayleigh-Plesset',
    );
  });

  test('chart panel carries simulated source badges', async ({ page }) => {
    await expect(page.getByTestId('simulation-source-simulated-chip')).toContainText(
      'Simulated · model output',
    );
    await expect(page.getByTestId('simulation-source-solver-chip')).toContainText('Keller–Miksis');
  });

  test('signed wall velocity series is plotted on a visible axis', async ({ page }) => {
    await expect(
      page.locator('.recharts-legend-item-text', { hasText: /Signed wall velocity/i }).first(),
    ).toBeVisible();
    const yAxes = page.locator('.recharts-yAxis');
    expect(await yAxes.count()).toBeGreaterThanOrEqual(2);
  });

  test('visualization scene shows simulated source badges', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await unifiedTheoryPage.gotoVisualization();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(page.getByTestId('simulation-source-badges')).toBeVisible();
    await expect(page.getByTestId('simulation-source-simulated-chip')).toContainText(
      'Simulated · model output',
    );
  });
});