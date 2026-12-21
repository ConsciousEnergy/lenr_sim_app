import { test, expect } from './fixtures.js';

/**
 * Dashboard research guide sits after the named-case Unified path.
 * Plan download is local. Heat withholds a rate until a fraction is chosen.
 */
test.describe('Dashboard research guide', () => {
  test('keeps the named-case path first and offers testable questions', async ({
    page,
    dashboardPage,
  }) => {
    await dashboardPage.goto();

    await expect(page.getByRole('button', { name: /Run a named case/i })).toBeVisible();
    await expect(page.getByTestId('dashboard-researcher-path')).toContainText('1. Case');
    await expect(page.getByTestId('dashboard-researcher-path')).toContainText('4. Open Questions');

    const guide = page.getByTestId('dashboard-research-guide');
    await expect(guide).toBeVisible();
    await expect(guide.getByRole('heading', { name: 'Research guide' })).toBeVisible();
    await expect(
      guide.getByText(/Model outputs are not laboratory measurements/i),
    ).toBeVisible();

    await expect(page.getByTestId('research-guide-bubble-status')).toContainText('8.18 µm at 61.05 µs');
    await page.getByRole('button', { name: '1.0 bar' }).click();
    await expect(page.getByTestId('research-guide-bubble-status')).toContainText('5.05 µm at 58.22 µs');
    await expect(page.getByRole('link', { name: /Open 1.0 bar in simulator/i })).toHaveAttribute(
      'href',
      /\/unified-theory\?.*pressure=1\.0/,
    );
  });

  test('heat has no rate until a fraction is chosen', async ({ page, dashboardPage }) => {
    await dashboardPage.goto();
    await page.getByRole('button', { name: 'Heat balance' }).click();
    await expect(page.getByTestId('research-guide-heat-status')).toContainText('Choose a fraction');
    await expect(page.getByText(/Miles literature peak 0.52 W/i)).toBeVisible();
    await page.getByRole('button', { name: '50%' }).click();
    await expect(page.getByTestId('research-guide-heat-status')).toContainText('523.4 billion');
    await expect(page.getByTestId('research-guide-heat-status')).toContainText('required rate');
    await expect(page.getByTestId('research-guide-heat-status')).toContainText('not a predicted rate');
  });

  test('downloads a local experiment plan with no lab results', async ({ page, dashboardPage }) => {
    await dashboardPage.goto();
    await page.getByRole('button', { name: 'Experiment plan' }).click();
    await page.getByRole('group', { name: 'Measurement' }).getByRole('button', { name: 'Particle counts' }).click();
    await expect(page.getByTestId('research-guide-plan-question')).toContainText(
      'Are counts above the matched background?',
    );

    const downloadPromise = page.waitForEvent('download');
    await page.getByRole('button', { name: 'Download plan' }).click();
    const download = await downloadPromise;
    expect(download.suggestedFilename()).toBe('research-plan-particle-counts.txt');
    const stream = await download.createReadStream();
    const chunks = [];
    for await (const chunk of stream) chunks.push(chunk);
    const text = Buffer.concat(chunks).toString('utf8');
    expect(text).toContain('matched background');
    expect(text).toContain('No data have been assessed');
    expect(text).toContain('no laboratory results');
  });

  test('named-case button still opens Unified Theory', async ({ page, dashboardPage }) => {
    await dashboardPage.goto();
    await page.getByRole('button', { name: /Run a named case/i }).click();
    await expect(page).toHaveURL(/\/unified-theory/);
  });
});
