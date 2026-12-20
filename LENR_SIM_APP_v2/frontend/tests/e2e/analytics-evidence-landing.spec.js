import { test, expect } from './fixtures.js';

/**
 * Analytics first screen is the frozen holdout verdict and literature
 * comparison. SQL hydrate averages stay on Overview.
 */
test.describe('Analytics evidence landing', () => {
  test('opens on holdout and literature, then parks SQL averages on Overview', async ({
    page,
  }) => {
    await page.goto('/analytics');

    await expect(page.getByRole('tab', { name: /^Evidence$/i })).toHaveAttribute(
      'aria-selected',
      'true',
    );
    await expect(page.getByTestId('holdout-status-board-panel')).toBeVisible();
    await expect(page.getByTestId('holdout-status-board-verdict')).toHaveText(
      'insufficient_holdout_data',
    );
    await expect(page.getByTestId('holdout-status-board-computable')).toHaveText(
      'computable holdout: 0',
    );
    await expect(page.getByTestId('literature-heat-comparison-panel')).toBeVisible();
    await expect(page.getByTestId('evidence-honesty-blurb')).toContainText(
      /not laboratory measurements/i,
    );
    await expect(page.getByText('Avg Enhancement')).toHaveCount(0);
    await expect(page.getByTestId('enhancement-sql-chart')).toHaveCount(0);

    await page.getByRole('tab', { name: /^Overview$/i }).click();
    await expect(page.getByText('Avg Enhancement')).toBeVisible();
    await expect(page.getByTestId('completion-vs-scientific-note')).toContainText(
      /Neither card validates LENR/i,
    );
    await expect(page.getByTestId('enhancement-sql-chart')).toBeVisible();
    await expect(page.getByTestId('model-output-disclaimer')).toContainText(
      /model outputs/i,
    );
  });
});
