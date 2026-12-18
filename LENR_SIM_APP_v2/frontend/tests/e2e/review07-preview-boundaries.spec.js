import { test, expect } from './fixtures.js';

const RUN_RESPONSE = {
  success: true,
  collapse_results: {
    min_radius_um: 8.2,
    max_temperature_k: 380,
    max_pressure_bar: 2324,
    compression_ratio: 1.22,
    time_basis: { simulated_duration_s: 1e-4, num_cycles: 2 },
  },
  schedule_provenance: { frequency_hz: 20000 },
  peak_conditions: { enhancement_factor: 40.3 },
  enhancement_timeline: Array.from({ length: 12 }, (_, index) => ({
    normalized_time: index / 11,
    phase: 'EXPANSION',
    enhancement: 10,
    radius_um: 10 - index * 0.1,
    temperature_k: 300,
    pressure_bar: 1.5,
  })),
  validation: { route_mode: 'bubble_lattice_legacy' },
};

test.describe('Review 07 preview boundaries', () => {
  test('local_fallback shows schematic banner and hides scientific save', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await page.route('**/api/health', async (route) => {
      await route.fulfill({ json: { status: 'healthy' } });
    });
    await page.route('**/api/unified/bubble-lattice', async (route) => {
      await route.fulfill({ status: 503, body: 'unavailable' });
    });
    await page.route('**/api/physics/theories', async (route) => {
      await route.fulfill({ json: [] });
    });

    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(page.getByTestId('preview-provenance-banner').first()).toContainText(
      /Schematic preview · API unavailable/,
    );
    await expect(page.getByTestId('save-to-analytics')).toHaveCount(0);
    await page.getByTestId('unified-export-menu-button').click();
    await expect(page.getByTestId('unified-export-save-run')).toBeDisabled();
    await expect(page.getByTestId('unified-export-summary-csv')).toBeDisabled();
  });

  test('integrated run enables scientific save; preview note after stream would require WS', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await page.route('**/api/health', async (route) => {
      await route.fulfill({ json: { status: 'healthy' } });
    });
    await page.route('**/api/unified/bubble-lattice', async (route) => {
      await route.fulfill({ json: RUN_RESPONSE });
    });
    await page.route('**/api/physics/theories', async (route) => {
      await route.fulfill({ json: [] });
    });

    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(page.getByTestId('run-identity-id')).toBeVisible({ timeout: 60_000 });
    await expect(page.getByTestId('save-to-analytics')).toBeVisible();
    await page.getByTestId('unified-export-menu-button').click();
    await expect(page.getByTestId('unified-export-save-run')).toBeEnabled();
    await expect(page.getByTestId('unified-export-summary-csv')).toBeEnabled();
  });
});