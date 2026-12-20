import { test, expect } from './fixtures.js';

/**
 * Laboratory Experiments corpus hub leads with researcher-readable pairing
 * language. Counts and OPEN status stay visible. Model outputs stay labelled
 * as not laboratory measurements.
 */
test.describe('Laboratory Experiments hub wording', () => {
  test('leads the corpus hub in plain language and keeps counts and OPEN', async ({
    page,
  }) => {
    await page.goto('/lab-experiments');
    await expect(page.getByTestId('lab-experiments-page')).toBeVisible();
    await expect(page.getByTestId('lab-experiments-title')).toHaveText(
      'Laboratory Experiments',
    );
    await expect(page.getByText(/not laboratory measurements/i).first()).toBeVisible();

    const hub = page.getByTestId('lab-experiments-corpus-hub');
    await expect(hub).toBeVisible();
    const lead = page.getByTestId('lab-experiments-corpus-lead');
    await expect(lead).toContainText(
      /2 of 26 calorimetry records currently pair a published heat measurement/i,
    );
    await expect(lead).toContainText(/Kasagi NiCu and the Kasagi nickel control/i);
    await expect(lead).toContainText(/All five open questions remain OPEN/i);
    await expect(lead).not.toContainText(/Cite-gated discovery/i);
    await expect(lead).not.toContainText(/EQ_OPEN_RUNWAY/i);
    await expect(page.getByTestId('lab-experiments-corpus-count')).toHaveText(
      'Pairing count: 2/26',
    );
    await expect(page.getByTestId('lab-experiments-corpus-status')).toHaveText(
      'Status: OPEN',
    );
    await expect(hub).toContainText(/not laboratory measurements/i);

    const chips = page.getByTestId('lab-experiments-honesty-chips');
    await expect(chips).toContainText('EQ-OPEN-YIELD-01: OPEN');
    await expect(page.getByText(/EQ-OPEN-[A-Z]+-01: CLOSED/)).toHaveCount(0);
    await expect(page.getByText(/lenr_proved:\s*true/i)).toHaveCount(0);
  });
});
