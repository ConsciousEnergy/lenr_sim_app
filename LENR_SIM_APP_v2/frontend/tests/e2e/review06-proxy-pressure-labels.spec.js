import { test, expect } from './fixtures.js';

/**
 * Review 06 item 2 — a reader can tell the reporting proxy from solver gas-law
 * pressure on the Results tab and the WebGL 2-D fallback.
 */

const LABELLED_RESPONSE = {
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
    enhancement_log10_raw: index / 3,
    radius_um: 10 - index * 0.15,
    temperature_k: 300 + index * 8,
    pressure_bar: 1.01325 + index * 0.2,
  })),
  collapse_trajectory: {
    time_s: [0, 1.2064007e-5],
    radius_um: [10, 8.205203],
    wall_velocity_m_s: [0, 0],
    sample_count: 2,
    min_radius_sample_index: 1,
  },
  pressure_trace: {
    schema: 'lenr-pressure-trace-v1',
    min_radius_sample_index: 1,
    gas_law_pa: [115885, 265824.05],
    reporting_proxy_pa: [101325, 232425.44],
  },
  pressure_fields: {
    static_absolute: { solver_pa: 101325 },
    acoustic_amplitude: { pa: 150000 },
    internal_gas: { initial_pa: 115885 },
    vapor: { value_pa: null, status: 'solvent_isotope_not_modelled:d2o' },
    phase: { classification: 'unknown' },
  },
  validation: { route_mode: 'bubble_lattice_legacy' },
  reaction_rate_engine: {},
};

async function stubSimulation(page) {
  await page.route('**/api/unified/bubble-lattice', async (route) => {
    await route.fulfill({ json: LABELLED_RESPONSE });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
}

test.describe('Review 06 reporting-proxy labels', () => {
  test.beforeEach(async ({ page }) => {
    await stubSimulation(page);
  });

  test('Results tab names the reporting proxy and the solver gas law', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await unifiedTheoryPage.openResults();

    await expect(page.getByTestId('max-reporting-proxy-pressure')).toContainText(
      /Max reporting-proxy pressure: 2324 bar/,
    );
    await expect(page.getByTestId('reporting-proxy-explanation')).toContainText(
      /not the solver gas-law pressure/i,
    );
    await expect(page.getByTestId('gas-law-at-minimum')).toContainText('265,824.05 Pa');
    await expect(page.getByTestId('reporting-proxy-at-minimum')).toContainText(
      '2.324 bar · gas 2.658 bar',
    );
    await expect(page.getByTestId('proxy-at-minimum-pa')).toContainText('232,425.44 Pa');
    await expect(page.getByTestId('pressure-fields-block')).toContainText(/not summed/i);
    await expect(page.getByTestId('pressure-fields-gas')).toContainText('115,885 Pa');
  });

  test('WebGL fallback pressure plot is labelled as the reporting proxy', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await page.addInitScript(() => {
      HTMLCanvasElement.prototype.getContext = function getContextNoWebGL() {
        return null;
      };
    });
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await unifiedTheoryPage.tab(/3d visualization/i).click();

    const fallback = page.getByTestId('viz-webgl-2d-fallback');
    await expect(fallback).toBeVisible();
    await expect(fallback).toContainText(/Reporting-proxy pressure/);
    await expect(page.getByTestId('viz-webgl-2d-pressure-proxy-note')).toContainText(
      /not the solver gas-law pressure/i,
    );
    await expect(page.getByTestId('viz-webgl-2d-scrub-readout')).toContainText(/P_proxy=/);
  });
});
