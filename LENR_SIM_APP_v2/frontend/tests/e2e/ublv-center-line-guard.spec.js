import { test, expect } from './fixtures.js';

/**
 * P0 — thin gold horizontal center line must not mount in default UBLV scene.
 * Guard reads canvas data-ublv-center-gold-line-artifact set at WebGL init.
 */
test.describe('UBLV center gold line guard', () => {
  test('visualization canvas reports no center gold line artifact', async ({
    unifiedTheoryPage,
  }) => {
    await unifiedTheoryPage.gotoVisualization();
    const canvas = unifiedTheoryPage.visualizationCanvas();
    await expect(canvas).toBeVisible({ timeout: 45_000 });
    await expect(canvas).toHaveAttribute('data-ublv-center-gold-line-artifact', '0', {
      timeout: 45_000,
    });
  });
});