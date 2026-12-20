import { test, expect } from './fixtures.js';
import { buildTimelineCsv } from '../../src/utils/timelineCsvExport.js';
import {
  analyticsDurationSeconds,
  buildCommittedRunSnapshot,
  buildSaveThisRunArtifact,
} from '../../src/utils/runIdentity.js';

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
  collapse_trajectory: {
    time_s: [0, 5e-5, 1e-4],
    radius_um: [10, 8.2, 11],
    wall_velocity_m_s: [-1, 0, 2],
    sample_count: 3,
    min_radius_sample_index: 1,
  },
  validation: { route_mode: 'bubble_lattice_legacy' },
};

async function stubSimulation(page) {
  await page.route('**/api/health', async (route) => {
    await route.fulfill({ json: { status: 'healthy' } });
  });
  await page.route('**/api/unified/bubble-lattice', async (route) => {
    await route.fulfill({ json: RUN_RESPONSE });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
}

test.describe('Review 07 run identity', () => {
  test.beforeEach(async ({ page }) => {
    await stubSimulation(page);
  });

  test('freezes exports after input edits and exposes run controls', async ({
    page,
    unifiedTheoryPage,
  }) => {
    // Default Playwright test timeout is 30s. After Run, Case details and the
    // Frequency slider sit below the first-result card while the 3D tab paints.
    // scrollIntoViewIfNeeded waits for that slider to be stable; give the same
    // 90s budget used by other Unified Theory e2e checks that share this page.
    test.setTimeout(90_000);

    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.openCaseDetails();
    await expect(page.getByText(/Frequency: 20 kHz/)).toBeVisible();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(page.getByTestId('run-identity-id')).toBeVisible({ timeout: 60_000 });
    await page.getByTestId('unified-export-menu-button').click();
    await expect(page.getByTestId('unified-export-save-run')).toBeVisible();
    await page.keyboard.press('Escape');

    await unifiedTheoryPage.openCaseDetails();
    const frequencySlider = page.getByRole('slider', { name: 'Frequency kHz' });
    await frequencySlider.scrollIntoViewIfNeeded({ timeout: 45_000 });
    await frequencySlider.press('ArrowRight');
    await expect(page.getByText(/Frequency: 21 kHz/)).toBeVisible();
    await expect(page.getByTestId('run-identity-changed')).toContainText('last run 20 kHz');
    await expect(page.getByTestId('run-identity-run-again')).toBeVisible();
    await expect(page.getByTestId('run-identity-restore')).toBeVisible();
  });

  test('duration helper respects time_basis for 1/2/5 cycles', async () => {
    expect(analyticsDurationSeconds({
      collapse_results: { time_basis: { simulated_duration_s: 1 / 20e3 } },
      enhancement_timeline: new Array(50),
    }, { numCycles: 1 })).toBeCloseTo(1 / 20e3);
    expect(analyticsDurationSeconds({
      collapse_results: { time_basis: { simulated_duration_s: 1e-4 } },
      enhancement_timeline: new Array(50),
    }, { numCycles: 2 })).toBe(1e-4);
    expect(analyticsDurationSeconds({
      collapse_results: { time_basis: { simulated_duration_s: 5 / 20e3 } },
      enhancement_timeline: new Array(200),
    }, { numCycles: 5 })).toBeCloseTo(5 / 20e3);
  });

  test('one run id is stamped on summary CSV and save-this-run artifact', async () => {
    const params = {
      hostMaterial: 'palladium',
      reactant: 'deuterium',
      temperature: 300,
      loadingRatio: 0.9,
      drivingPressure: 1.5,
      frequency: 20,
      initialBubbleRadius: 10,
      numCycles: 2,
    };
    const committed = buildCommittedRunSnapshot({
      runId: 'run-acceptance-123',
      committedAt: '2026-01-01T00:00:00.000Z',
      requestPayload: { num_cycles: 2 },
      uiParameters: params,
      selectedSystem: 'pd_d',
      rateMode: 'two_body',
      includeUncertainty: false,
      uncertaintySamples: 256,
      randomSeed: '',
      eventBasis: { volumeM3: '', dutyFraction: '', duration: '' },
      simulationData: RUN_RESPONSE,
      physicalClockSelection: { anchor: 'fitted_minimum', sampleIndex: 0 },
      routeMode: 'api',
    });
    const csv = buildTimelineCsv({
      simulationData: RUN_RESPONSE,
      parameters: params,
      systemName: 'Pd-D',
      generatedAt: '2026-01-01',
      runId: committed.run_id,
    });
    const artifact = buildSaveThisRunArtifact(committed);
    expect(csv).toContain('Run ID: run-acceptance-123');
    expect(artifact.run_id).toBe('run-acceptance-123');
    expect(artifact.simulated_duration_s).toBe(1e-4);
  });
});