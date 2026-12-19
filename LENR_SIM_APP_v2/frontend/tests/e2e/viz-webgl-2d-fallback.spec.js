import { test, expect } from './fixtures.js';

/**
 * Review 03 M10 — UBLV shows synchronized 2-D plots when WebGL is unavailable.
 */

const SATURATING_RESPONSE = {
  success: true,
  contract_version: 'v0.4.4-beta-science-gate-1',
  collapse_results: {
    min_radius_um: 6.0,
    max_temperature_k: 2539,
    max_pressure_bar: 1200,
    compression_ratio: 6.0,
    mechanism_provenance: {
      casimir: { domain_valid: true, spacing_m: 2e-9, threshold_m: 1e-9 },
    },
  },
  proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
  enhancement_timeline: Array.from({ length: 12 }, (_, index) => ({
    normalized_time: index / 11,
    phase: index > 6 ? 'MINIMUM' : 'EXPANSION',
    enhancement: 10 ** (index / 3),
    enhancement_log10_raw: index / 3,
    enhancement_is_saturated: false,
    radius_um: 10 - index * 0.5,
    temperature_k: 300 + index * 150,
    pressure_bar: 1 + index * 40,
  })),
  collapse_trajectory: {
    time_s: Array.from({ length: 12 }, (_, i) => i * 2e-6),
    radius_um: Array.from({ length: 12 }, (_, i) => 10 - i * 0.4),
    wall_velocity_m_s: Array.from({ length: 12 }, (_, i) => -200 + i * 30),
    sample_count: 12,
    source: 'rayleigh_plesset_trajectory',
  },
  validation: { route_mode: 'bubble_lattice_legacy' },
  reaction_rate_engine: {},
};

async function stubSimulation(page) {
  await page.route('**/api/unified/bubble-lattice', async (route) => {
    await route.fulfill({ json: SATURATING_RESPONSE });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
}

test.describe('UBLV WebGL 2-D fallback (M10)', () => {
  test.beforeEach(async ({ page }) => {
    await page.addInitScript(() => {
      HTMLCanvasElement.prototype.getContext = function getContextNoWebGL() {
        return null;
      };
    });
    await stubSimulation(page);
  });

  test('visualization tab shows synchronized 2-D fallback and scrubber', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await unifiedTheoryPage.tab(/3d visualization/i).click();

    const fallback = page.getByTestId('viz-webgl-2d-fallback');
    await expect(fallback).toBeVisible();
    await expect(fallback).toContainText(/WebGL is not available/i);
    await expect(page.getByTestId('bubble-lattice-timeline-controls')).toBeVisible();
    await expect(page.getByTestId('ublv-scrubber')).toBeVisible();
    await expect(page.getByTestId('viz-webgl-2d-scrub-readout')).toBeVisible();
    await expect(page.locator('canvas').first()).toHaveCount(0);
  });

  test('scrubber updates the synchronized readout', async ({ page, unifiedTheoryPage }) => {
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await unifiedTheoryPage.tab(/3d visualization/i).click();

    const scrubber = unifiedTheoryPage.scrubber();
    await scrubber.scrollIntoViewIfNeeded();
    const slider = scrubber.locator('input[type="range"]');
    await slider.fill('1');
    await expect(page.getByTestId('viz-webgl-2d-scrub-readout')).toContainText(/Scrub 100%/);
  });
});