import { test, expect } from './fixtures.js';
import fs from 'node:fs';

/**
 * Review 06 item 3 — a reader can download the retained trajectory CSV
 * separately from the 50-row summary CSV.
 */

const TRAJECTORY_RESPONSE = {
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
  enhancement_timeline: Array.from({ length: 50 }, (_, index) => ({
    normalized_time: index / 49,
    phase: index > 30 ? 'MINIMUM' : 'EXPANSION',
    enhancement: 10 ** (index / 10),
    radius_um: 10 - Math.min(index, 30) * 0.05,
    temperature_k: 300 + index,
    pressure_bar: 1.01325 + index * 0.02,
  })),
  collapse_trajectory: {
    time_s: [0, 1.2064007e-5, 2.5e-5],
    radius_um: [10, 8.205203, 11.2],
    wall_velocity_m_s: [0, 0, 4.1],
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
    await route.fulfill({ json: TRAJECTORY_RESPONSE });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
}

function dataRows(csvText) {
  return csvText.split('\n').filter((line) => line && !line.startsWith('#'));
}

test.describe('Review 06 trajectory CSV', () => {
  test.beforeEach(async ({ page }) => {
    await stubSimulation(page);
  });

  test('downloads the retained trajectory separately from the 50-row summary', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await unifiedTheoryPage.openResults();

    await page.getByTestId('unified-export-menu-button').click();
    await expect(page.getByTestId('unified-export-summary-csv')).toBeEnabled();
    await expect(page.getByTestId('unified-export-trajectory-csv')).toBeEnabled();

    const summaryDownloadPromise = page.waitForEvent('download');
    await page.getByTestId('unified-export-summary-csv').click();
    const summaryDownload = await summaryDownloadPromise;
    const summaryPath = await summaryDownload.path();
    const summaryCsv = fs.readFileSync(summaryPath, 'utf8');
    expect(summaryDownload.suggestedFilename()).toMatch(/^lenr_summary_/);
    expect(summaryCsv).toContain('# Timeline summary: 50-row enhancement-timeline summary');
    expect(dataRows(summaryCsv)).toHaveLength(51);

    const trajectoryDownloadPromise = page.waitForEvent('download');
    await page.getByTestId('unified-export-menu-button').click();
    await page.getByTestId('unified-export-trajectory-csv').click();
    const trajectoryDownload = await trajectoryDownloadPromise;
    const trajectoryPath = await trajectoryDownload.path();
    const trajectoryCsv = fs.readFileSync(trajectoryPath, 'utf8');
    expect(trajectoryDownload.suggestedFilename()).toMatch(/^lenr_retained_trajectory_/);
    expect(trajectoryCsv).toContain('# Retained collapse trajectory');
    expect(trajectoryCsv).toContain('not the 50-row enhancement-timeline summary');
    const rows = dataRows(trajectoryCsv);
    expect(rows[0].split(',')).toHaveLength(14);
    expect(rows).toHaveLength(4);
    expect(rows[2]).toContain('8.205203');
    expect(rows[2]).toContain('MINIMUM');
    expect(rows[2]).toContain('265824.05');
  });
});
