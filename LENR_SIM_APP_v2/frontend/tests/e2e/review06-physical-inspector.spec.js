import { test, expect } from './fixtures.js';

/**
 * Review 06 item 4 — a reader can inspect stored radius, absolute seconds,
 * signed wall velocity, and aligned pressures beside the research-preview scene.
 */

const INSPECTOR_RESPONSE = {
  success: true,
  contract_version: 'v0.4.4-beta-science-gate-1',
  collapse_results: {
    min_radius_um: 8.205203,
    max_temperature_k: 380,
    max_pressure_bar: 2324,
    compression_ratio: 1.22,
  },
  proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
  peak_conditions: { enhancement_factor: 40.3 },
  enhancement_timeline: Array.from({ length: 12 }, (_, index) => ({
    normalized_time: index / 11,
    phase: index > 6 ? 'MINIMUM' : 'EXPANSION',
    enhancement: 10 ** (index / 3),
    radius_um: 10 - index * 0.15,
    temperature_k: 300 + index * 8,
    pressure_bar: 1.01325 + index * 0.2,
  })),
  collapse_trajectory: {
    time_s: [0, 1.2064007e-5, 2.5e-5],
    radius_um: [10, 8.205203, 11.2],
    wall_velocity_m_s: [-1.2, 0, 4.1],
    sample_count: 3,
    min_radius_sample_index: 1,
  },
  pressure_trace: {
    schema: 'lenr-pressure-trace-v1',
    sample_count: 3,
    min_radius_sample_index: 1,
    time_s: [0, 1.2064007e-5, 2.5e-5],
    radius_um: [10, 8.205203, 11.2],
    gas_law_pa: [115885, 265824.05, 140000],
    reporting_proxy_raw_pa: [101325, 232425.44, 90000],
    reporting_proxy_pa: [101325, 232425.44, 90000],
    far_field_pa: [101325, 251325, 80000],
    surface_pa: [14560, 17744, 13000],
    viscous_pa: [0, 0, -12.3],
    electric_pa: [44270.94, 97780, 30000],
    net_drive_pa: [44270.94, 94649.34, 20000],
    gas_over_proxy_raw: [1.1437, 1.1437, 1.2],
  },
  schedule_provenance: {
    schema: 'lenr-schedule-provenance-v1',
    phase_names_are_motion_labels: false,
    frequency_hz: 20000,
  },
  validation: { route_mode: 'bubble_lattice_legacy' },
  reaction_rate_engine: {},
};

async function stubSimulation(page) {
  await page.route('**/api/unified/bubble-lattice', async (route) => {
    await route.fulfill({ json: INSPECTOR_RESPONSE });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
}

test.describe('Review 06 physical inspector', () => {
  test.beforeEach(async ({ page }) => {
    await stubSimulation(page);
  });

  test('shows stored samples, aligned pressures, and a phase/velocity flag', async ({
    page,
    unifiedTheoryPage,
  }) => {
    // Default Playwright test timeout is 30s; 45s chip wait needs a longer budget.
    test.setTimeout(90_000);

    await unifiedTheoryPage.gotoVisualization();
    await unifiedTheoryPage.runSimulationButton().click();

    await expect(page.getByTestId('animated-scene-presentation-note')).toContainText(
      /illustrative emission are explanatory cues/i,
    );
    await expect(page.getByTestId('physical-inspector')).toBeVisible();
    const sceneChip = page.getByTestId('physical-clock-scene-chip');
    // Chip mounts with lazy UBLV timeline controls; CI UBLV waits use 45s.
    await expect(sceneChip).toBeVisible({ timeout: 45_000 });
    await expect(sceneChip).toContainText('Fitted minimum');
    await expect(sceneChip).toContainText('12.064');
    await expect(sceneChip).toContainText('8.205');
    await expect(page.getByTestId('physical-inspector-radius')).toContainText('8.205203 µm');
    await expect(page.getByTestId('physical-inspector-time')).toContainText('12.064007 µs');
    await expect(page.getByTestId('physical-inspector-index')).toContainText('1 of 2');

    await page.getByTestId('physical-inspector-prev').click();
    await expect(page.getByTestId('physical-inspector-radius')).toContainText('10.000000 µm');
    await expect(page.getByTestId('physical-inspector-velocity')).toContainText('inward');
    await expect(page.getByTestId('physical-inspector-disagreement')).toBeVisible();

    await page.getByTestId('physical-inspector-min').click();
    await expect(page.getByTestId('physical-inspector-radius')).toContainText('8.205203 µm');
    await expect(page.getByTestId('physical-inspector-gas_law_pa')).toContainText('265,824.05 Pa');
    await expect(page.getByTestId('physical-inspector-reporting_proxy_pa')).toContainText('232,425.44 Pa');

    const slider = page.getByTestId('physical-inspector-time-slider').locator('input');
    await slider.fill('0.2');
    await expect(page.getByTestId('physical-inspector-interpolation')).toContainText(
      /Time-uniform interpolation between stored samples/,
    );
  });
});
