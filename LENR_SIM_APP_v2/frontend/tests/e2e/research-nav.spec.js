import { test, expect, dismissResearchOnboardingIfOpen } from './fixtures.js';

/**
 * Theme C / NAV-01 + NAV-04: Research group is first-class; onboarding dismiss clears overlay.
 */
test.describe('Researcher nav (Theme C)', () => {
  test('Research group exposes Theory Paper and Open Questions without Documentation', async ({
    page,
  }) => {
    await page.goto('/');
    await page.getByTestId('nav-submenu-research').click();
    await expect(page.getByRole('link', { name: /Theory Paper/i })).toHaveAttribute(
      'href',
      '/theory-paper',
    );
    await expect(page.getByRole('link', { name: /Open Questions/i })).toHaveAttribute(
      'href',
      '/unified-theory?tab=open-questions',
    );
    await expect(page.getByRole('link', { name: /Laboratory Experiments/i })).toHaveAttribute(
      'href',
      '/lab-experiments',
    );
    // Documentation no longer nests Theory Paper (still one Research link only)
    await page.getByTestId('nav-submenu-documentation').click();
    await expect(page.getByRole('link', { name: /Overview/i })).toBeVisible();
    await expect(page.getByRole('link', { name: /Theory Guide/i })).toBeVisible();
    await expect(page.getByRole('link', { name: /^Theory Paper$/i })).toHaveCount(1);
  });

  test('forced research onboarding dismiss clears the overlay', async ({ page }) => {
    // Fixture pre-dismisses onboarding; clear that key AFTER the fixture init script
    // so ?research_onboarding=1 can open despite webdriver + prior dismiss.
    await page.addInitScript(() => {
      try {
        localStorage.removeItem('lenr-research-onboarding-dismissed');
      } catch (_) {}
    });
    await page.goto('/?research_onboarding=1');
    const dismiss = page.getByTestId('research-onboarding-dismiss');
    await expect(dismiss).toBeVisible();
    await dismissResearchOnboardingIfOpen(page);
    await expect(dismiss).toBeHidden();
    // Interactive chrome is clickable again (no modal backdrop)
    await page.getByRole('link', { name: /Unified Theory/i }).click();
    await expect(page).toHaveURL(/\/unified-theory/);
  });

  test('first-visit onboarding lists Case, Result, Literature, then Open Questions', async ({
    page,
  }) => {
    await page.addInitScript(() => {
      try {
        localStorage.removeItem('lenr-research-onboarding-dismissed');
      } catch (_) {}
    });
    await page.goto('/?research_onboarding=1');
    const steps = page.getByTestId('research-onboarding-steps');
    await expect(steps.getByRole('link')).toHaveText([
      '1. Case',
      '2. Result',
      '3. Literature',
      '4. Open Questions',
    ]);
    await expect(steps.getByRole('link', { name: '1. Case' })).toHaveAttribute(
      'href',
      '/unified-theory',
    );
    await expect(steps.getByRole('link', { name: '4. Open Questions' })).toHaveAttribute(
      'href',
      '/unified-theory?tab=open-questions',
    );
    await expect(page.getByTestId('research-onboarding-reference-paper')).toContainText(
      'Theory Paper',
    );
    await expect(page.getByRole('link', { name: '1. Theory Paper' })).toHaveCount(0);
  });
});
