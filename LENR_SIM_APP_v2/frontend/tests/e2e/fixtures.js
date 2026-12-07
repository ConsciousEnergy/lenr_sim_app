import { test as base } from '@playwright/test';
import { HomePage } from './pages/HomePage.js';
import { UnifiedTheoryPage } from './pages/UnifiedTheoryPage.js';
import { AdvancedAnalysisPage } from './pages/AdvancedAnalysisPage.js';
import { DashboardPage } from './pages/DashboardPage.js';
import { TheoryPaperPage } from './pages/TheoryPaperPage.js';

/** Mirror BetaNotice / ResearchOnboarding localStorage dismiss keys (NAV-04 e2e-safe). */
const DISMISS_INIT = `
  try {
    localStorage.setItem('lenr-research-onboarding-dismissed', '1');
    localStorage.setItem('lenr-beta-notice-dismissed', '1');
  } catch (_) {}
`;

/**
 * Shared fixtures. Extend with more page objects as E2E coverage grows.
 * Pre-dismiss chrome overlays so Drawer/banner never intercept Playwright clicks.
 */
export const test = base.extend({
  page: async ({ page }, use) => {
    await page.addInitScript(DISMISS_INIT);
    await use(page);
  },
  homePage: async ({ page }, use) => {
    await use(new HomePage(page));
  },
  unifiedTheoryPage: async ({ page }, use) => {
    await use(new UnifiedTheoryPage(page));
  },
  advancedAnalysisPage: async ({ page }, use) => {
    await use(new AdvancedAnalysisPage(page));
  },
  dashboardPage: async ({ page }, use) => {
    await use(new DashboardPage(page));
  },
  theoryPaperPage: async ({ page }, use) => {
    await use(new TheoryPaperPage(page));
  },
});

/**
 * Click the research-onboarding dismiss control if the drawer is open.
 * Prefer initScript pre-dismiss for most specs; use this after ?research_onboarding=1.
 */
export async function dismissResearchOnboardingIfOpen(page) {
  const dismiss = page.getByTestId('research-onboarding-dismiss');
  if (await dismiss.isVisible().catch(() => false)) {
    await dismiss.click();
  }
}

export { expect } from '@playwright/test';
