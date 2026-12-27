import { test, expect } from './fixtures.js';

const VIEWPORTS = [
  { width: 320, height: 720, name: '320px' },
  { width: 390, height: 844, name: '390px' },
  { width: 768, height: 1024, name: '768px' },
  { width: 1440, height: 960, name: '1440px' },
];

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

async function stubHealthySimulation(page) {
  await page.route('**/api/health', async (route) => {
    await route.fulfill({ json: { status: 'healthy' } });
  });
  await page.route('**/api/unified/bubble-lattice', async (route) => {
    await route.fulfill({ json: RUN_RESPONSE });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
  await page.route('**/api/physics/bubble-fusion', async (route) => {
    await route.fulfill({
      json: {
        collapse_results: {
          max_temperature_k: 5000,
          min_radius_um: 4.5,
          max_pressure_pa: 2.93e8,
          compression_ratio: 12,
          collapse_time_ns: 120,
          fusion_probability: null,
        },
      },
    });
  });
}

for (const viewport of VIEWPORTS) {
  test.describe(`Review 07 mobile layout @ ${viewport.name}`, () => {
    test.beforeEach(async ({ page }) => {
      await page.setViewportSize({ width: viewport.width, height: viewport.height });
      await stubHealthySimulation(page);
    });

    test('dashboard exposes measured system status and primary actions in viewport', async ({
      page,
    }) => {
      await page.goto('/');
      await expect(page.getByRole('heading', { name: /LENR Simulation Platform/i })).toBeVisible();
      await expect(page.getByTestId('dashboard-system-status')).toBeVisible();
      const start = page.getByRole('button', { name: /Run a named case/i });
      await start.scrollIntoViewIfNeeded();
      await expect(start).toBeVisible();
      const box = await start.boundingBox();
      expect(box.width).toBeGreaterThan(0);
      expect(box.x + box.width).toBeLessThanOrEqual(viewport.width + 2);
    });

    test('unified theory keeps run + export controls in viewport', async ({
      page,
      unifiedTheoryPage,
    }) => {
      await unifiedTheoryPage.goto();
      const run = page.getByTestId('run-physics-simulation');
      await run.scrollIntoViewIfNeeded();
      await expect(run).toBeVisible();
      const exportBtn = page.getByTestId('unified-export-menu-button');
      await exportBtn.scrollIntoViewIfNeeded();
      await expect(exportBtn).toBeVisible();
      const preview = page.getByTestId('live-stream-collapse');
      await preview.scrollIntoViewIfNeeded();
      await expect(preview).toContainText(/Preview collapse/i);
    });

    test('bubble fusion canvas host fits narrow width', async ({ page }) => {
      await page.goto('/bubble-fusion');
      const host = page.getByTestId('bubble-fusion-canvas-host');
      await expect(host).toBeVisible();
      const box = await host.boundingBox();
      expect(box).toBeTruthy();
      expect(box.width).toBeLessThanOrEqual(viewport.width);
      expect(box.x).toBeGreaterThanOrEqual(-1);
    });
  });
}

test.describe('Review 07 export menu naming', () => {
  test('lists Review 07 file names after integrated run', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await stubHealthySimulation(page);
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(page.getByTestId('run-identity-id')).toBeVisible({ timeout: 60_000 });
    await page.getByTestId('unified-export-menu-button').click();
    await expect(page.getByTestId('unified-export-summary-csv')).toContainText('Export timeline');
    await expect(page.getByTestId('unified-export-trajectory-csv')).toContainText(
      'Retained trajectory CSV',
    );
    await expect(page.getByTestId('unified-export-model-json')).toContainText('Unified model JSON');
  });
});