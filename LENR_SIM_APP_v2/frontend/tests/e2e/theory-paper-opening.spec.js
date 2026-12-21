import { test, expect } from './fixtures.js';

/**
 * Theory Paper first screen is readable for a researcher.
 * Manuscript title, abstract, and contributor list stay available.
 * Open questions stay OPEN. Model outputs stay labelled as not laboratory
 * measurements.
 */
test.describe('Theory Paper opening', () => {
  test('leads with a plain opening and keeps title, abstract, and contributors', async ({
    page,
  }) => {
    await page.goto('/theory-paper');
    await expect(page.getByTestId('theory-paper-opening')).toBeVisible();
    await expect(page.getByTestId('theory-paper-page-title')).toHaveText(
      'Theory Paper',
    );

    const lead = page.getByTestId('theory-paper-plain-lead');
    await expect(lead).toBeVisible();
    await expect(lead).toContainText(
      /computational framework that evaluates proposed low-energy nuclear reaction mechanisms/i,
    );
    await expect(lead).toContainText(/All five open questions remain OPEN/i);
    await expect(lead).toContainText(/not laboratory measurements/i);

    await expect(page.getByTestId('theory-paper-manuscript-title')).toBeVisible();
    await expect(page.getByTestId('theory-paper-manuscript-title')).toContainText(
      /A Computational Framework for Evaluating Proposed Low-Energy Nuclear Reaction Mechanisms/i,
    );
    await expect(page.getByTestId('theory-paper-opening-abstract')).toBeVisible();
    await expect(page.getByTestId('theory-paper-opening-abstract')).toContainText(
      /We present an open computational framework for evaluating proposed LENR mechanisms/i,
    );

    const contributors = page.getByTestId('theory-paper-contributors');
    await expect(contributors).toBeVisible();
    await contributors.locator('summary').click();
    await expect(contributors).toContainText(/Composer \(Cursor\)/i);
    await expect(page.getByTestId('manuscript-revision-chip')).toBeVisible();

    await expect(page.getByText(/lenr_proved:\s*true/i)).toHaveCount(0);
    await expect(page.getByText(/EQ-OPEN-[A-Z]+-01: CLOSED/)).toHaveCount(0);
  });
});
