import { test, expect } from './fixtures.js';

/**
 * Review 07 / shared 06–07 — Illustration vs Inspect samples toggle.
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

test.describe('Review 07 illustration vs inspect', () => {
  test.beforeEach(async ({ page }) => {
    await stubSimulation(page);
  });

  test('toggles independent-scale illustration from fixed-scale inspect readouts', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await unifiedTheoryPage.gotoVisualization();
    await unifiedTheoryPage.runSimulationButton().click();

    await expect(page.getByTestId('viz-presentation-toggle')).toBeVisible();
    await expect(page.getByTestId('illustration-independent-scales-banner')).toBeVisible();
    await expect(page.getByTestId('physical-inspector-ortho')).not.toBeVisible();

    await page.getByTestId('viz-presentation-inspect').click();
    await expect(page.getByTestId('illustration-independent-scales-banner')).not.toBeVisible();
    await expect(page.getByTestId('inspect-physical-readouts')).toBeVisible();
    await expect(page.getByTestId('inspect-physical-readouts-note')).toContainText(
      /simulated geometry/i,
    );
    await expect(page.getByTestId('physical-inspector-ortho')).toBeVisible();
    await expect(page.getByTestId('physical-inspector-ortho-radius')).toContainText('8.205');
    await expect(page.getByTestId('static-fcc-reference-lattice-constant')).toContainText('0.3890 nm');
    await expect(page.getByTestId('inspect-nest-illustration-banner')).toContainText(
      /cannot be drawn to scale/i,
    );
    await expect(page.getByTestId('inspect-nest-illustration-banner')).toContainText(
      /not evidence of lattice-confined fusion/i,
    );
    await expect(page.getByTestId('animated-scene-presentation-note')).toContainText(
      /3-D nest stays illustration/i,
    );
    const readoutsBox = await page.getByTestId('inspect-physical-readouts').boundingBox();
    const nestBox = await page.getByTestId('inspect-nest-illustration').boundingBox();
    expect(readoutsBox).toBeTruthy();
    expect(nestBox).toBeTruthy();
    expect(readoutsBox.y).toBeLessThan(nestBox.y);
    await expect(page.getByTestId('physical-clock-inspect-readout')).toBeVisible();
    await expect(page.getByTestId('physical-clock-inspect-time')).toContainText('12.064');
    await expect(page.getByTestId('physical-clock-inspect-radius')).toContainText('8.205');
    await expect(page.getByTestId('physical-clock-scene-chip')).toContainText('12.064');

    await page.getByTestId('physical-inspector-next').click();
    await expect(page.getByTestId('physical-clock-inspect-readout')).toContainText('11.2');
    await expect(page.getByTestId('physical-clock-scene-chip')).toContainText('11.2');
  });

  test('inspect samples lead with physical readouts at 390px', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await unifiedTheoryPage.gotoVisualization();
    await unifiedTheoryPage.runSimulationButton().click();
    await page.getByTestId('viz-presentation-inspect').click();

    await expect(page.getByTestId('inspect-physical-readouts')).toBeVisible();
    await expect(page.getByTestId('physical-inspector-ortho-radius')).toContainText('8.205');
    await expect(page.getByTestId('static-fcc-reference-lattice-constant')).toContainText('0.3890 nm');
    await expect(page.getByTestId('inspect-nest-illustration-chip')).toContainText(
      /Illustration only/i,
    );
    const orthoBox = await page.getByTestId('physical-inspector-ortho').boundingBox();
    const fccBox = await page.getByTestId('static-fcc-reference').boundingBox();
    const nestBox = await page.getByTestId('inspect-nest-illustration').boundingBox();
    const readoutsBox = await page.getByTestId('inspect-physical-readouts').boundingBox();
    expect(orthoBox.y).toBeLessThan(fccBox.y);
    expect(fccBox.y).toBeLessThan(nestBox.y);
    expect(readoutsBox.y).toBeLessThan(nestBox.y);
    expect(readoutsBox.width).toBeLessThanOrEqual(390);
  });
});