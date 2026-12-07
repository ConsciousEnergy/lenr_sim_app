import { test, expect, dismissResearchOnboardingIfOpen } from './fixtures.js';

/**
 * Theme C / NAV-01 + NAV-04: Research group is first-class; onboarding dismiss clears overlay.
 */
test.describe('Researcher nav (Theme C)', () => {
  test('Research group exposes Theory Paper and Open Questions without Documentation', async ({
    page,
  }) => {
    await page.goto('/');
    await page.getByRole('button', { name: /^Research$/i }).click();
    await expect(page.getByRole('link', { name: /Theory Paper/i })).toHaveAttribute(
      'href',
      '/theory-paper',
    );
    await expect(page.getByRole('link', { name: /Open Questions/i })).toHaveAttribute(
      'href',
      '/unified-theory?tab=results',
    );
    await expect(page.getByRole('link', { name: /Laboratory Experiments/i })).toHaveAttribute(
      'href',
      '/lab-experiments',
    );
    // Documentation no longer nests Theory Paper (still one Research link only)
    await page.getByRole('button', { name: /Documentation/i }).click();
    await expect(page.getByRole('link', { name: /Overview/i })).toBeVisible();
    await expect(page.getByRole('link', { name: /Theory Guide/i })).toBeVisible();
    await expect(page.getByRole('link', { name: /^Theory Paper$/i })).toHaveCount(1);
  });

  test('forced research onboarding dismiss clears the overlay', async ({ page }) => {
    // Override fixture pre-dismiss + webdriver skip via query force
    await page.goto('/?research_onboarding=1');
    await expect(page.getByTestId('research-onboarding-dismiss')).toBeVisible();
    await dismissResearchOnboardingIfOpen(page);
    await expect(page.getByTestId('research-onboarding-dismiss')).toHaveCount(0);
    // Interactive chrome is clickable again
    await page.getByRole('link', { name: /Unified Theory/i }).click();
    await expect(page).toHaveURL(/\/unified-theory/);
  });
});
