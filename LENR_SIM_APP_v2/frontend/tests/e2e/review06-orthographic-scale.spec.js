import { test, expect } from './fixtures.js';

/**
 * Review 06 item 5 — orthographic scale and subpixel warning on the
 * quantitative physical inspector only.
 */

const ORTHO_RESPONSE = {
  success: true,
  contract_version: 'v0.4.4-beta-science-gate-1',
  collapse_results: {
    min_radius_um: 0.1,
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
    radius_um: 150 - index * 10,
    temperature_k: 300 + index * 8,
    pressure_bar: 1.01325 + index * 0.2,
  })),
  collapse_trajectory: {
    time_s: [0, 1.2064007e-5, 2.5e-5],
    radius_um: [150, 0.1, 120],
    wall_velocity_m_s: [0, 0, 1.2],
    sample_count: 3,
    min_radius_sample_index: 1,
  },
  pressure_trace: {
    schema: 'lenr-pressure-trace-v1',
    sample_count: 3,
    min_radius_sample_index: 1,
    time_s: [0, 1.2064007e-5, 2.5e-5],
    radius_um: [150, 0.1, 120],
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
    await route.fulfill({ json: ORTHO_RESPONSE });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
}

test.describe('Review 06 orthographic scale panel', () => {
  test.beforeEach(async ({ page }) => {
    await stubSimulation(page);
  });

  test('shows shared-scale orthographic panel and subpixel warning on the inspector only', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await unifiedTheoryPage.gotoVisualization();
    await unifiedTheoryPage.runSimulationButton().click();
    await page.getByTestId('viz-presentation-inspect').click();

    await expect(page.getByTestId('physical-inspector')).toBeVisible();
    await expect(page.getByTestId('physical-inspector-ortho')).toBeVisible();
    await expect(page.getByTestId('physical-inspector-ortho')).toContainText(
      /Glow and flashes stay off/i,
    );
    await expect(page.getByTestId('inspect-nest-illustration-banner')).toBeVisible();
    await expect(page.getByTestId('animated-scene-presentation-note')).toContainText(
      /3-D nest stays illustration/i,
    );

    await page.getByTestId('physical-inspector-min').click();
    await expect(page.getByTestId('physical-inspector-radius')).toContainText('0.100000 µm');
    await expect(page.getByTestId('physical-inspector-ortho-radius')).toContainText('0.100000 µm');
    await expect(page.getByTestId('physical-inspector-ortho-ruler-label')).toContainText(
      /Shared ruler/i,
    );
    await expect(page.getByTestId('physical-inspector-subpixel-warning')).toContainText(
      /below one CSS pixel/i,
    );
  });
});
