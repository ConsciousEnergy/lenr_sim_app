import { test, expect } from './fixtures.js';

/**
 * Review 06 item 6 — static geometric FCC reference panel.
 * Spacing in nm only; no occupancy; no atomic motion; not the lattice animation.
 */

const FCC_RESPONSE = {
  success: true,
  contract_version: 'v0.4.3-beta-science-gate-1',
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
    radius_um: 10 - index * 0.1,
    temperature_k: 300 + index * 8,
    pressure_bar: 1.01325 + index * 0.2,
  })),
  collapse_trajectory: {
    time_s: [0, 1.2064007e-5, 2.5e-5],
    radius_um: [10, 8.205203, 11.2],
    wall_velocity_m_s: [0, 0, 1.2],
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
    await route.fulfill({ json: FCC_RESPONSE });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
}

test.describe('Review 06 static FCC reference panel', () => {
  test.beforeEach(async ({ page }) => {
    await stubSimulation(page);
  });

  test('shows a static geometric FCC reference beside the inspector, not as the lattice animation', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await unifiedTheoryPage.gotoVisualization();
    await unifiedTheoryPage.runSimulationButton().click();

    await expect(page.getByTestId('static-fcc-reference')).toBeVisible();
    await expect(page.getByTestId('static-fcc-reference')).toContainText(
      /Static geometric FCC reference/i,
    );
    await expect(page.getByTestId('static-fcc-reference-contract')).toContainText(
      /no simulated occupancy/i,
    );
    await expect(page.getByTestId('static-fcc-reference-contract')).toContainText(
      /no atomic motion/i,
    );
    await expect(page.getByTestId('static-fcc-reference-contract')).toContainText(
      /not the animated lattice/i,
    );
    await expect(page.getByTestId('static-fcc-reference-lattice-constant')).toContainText(/nm/);
    await expect(page.getByTestId('static-fcc-reference-nearest-neighbor')).toContainText(/nm/);
    await expect(page.getByTestId('static-fcc-reference-svg')).toBeVisible();
    await expect(page.getByTestId('physical-inspector')).toBeVisible();
    await expect(page.getByTestId('animated-scene-presentation-note')).toBeVisible();
  });
});
