import { test, expect } from './fixtures.js';

const CHANNELS = {
  schema_version: 'consistency-calculator-v1',
  lenr_proved: false,
  channels: [
    {
      channel_id: 'dd_he4_23p85_mev_account',
      label: 'Hypothetical D + D → ⁴He energy account',
      q_MeV: 23.85,
      recommended_sink: 'lattice_or_third_body',
      claim_tier: 'established_reference',
      products: { He4: 1 },
    },
    {
      channel_id: 'dd_n_he3',
      label: 'D(d,n)³He neutron branch',
      q_MeV: 3.269,
      recommended_sink: 'neutron_escape',
      claim_tier: 'established_reference',
      products: { n: 1, He3: 1 },
    },
  ],
};

const SECTION4 = {
  schema_version: 'consistency-calculator-v1',
  lenr_proved: false,
  predicted_yield: false,
  output_kind: 'conditional_requirement',
  deposited_fraction: 1,
  deposited_fraction_label:
    'Named full-deposition case for reproducing Review 03 §4; not a calculator default.',
  q_MeV: 23.85,
  energy_momentum_sink: 'lattice_or_third_body',
  rows: [
    { power_W: 0.001, required_event_rate_s: 2.62e8, produced_he4_per_day: 2.26e13 },
    { power_W: 0.1, required_event_rate_s: 2.62e10, produced_he4_per_day: 2.26e15 },
    { power_W: 1, required_event_rate_s: 2.62e11, produced_he4_per_day: 2.26e16 },
    { power_W: 10, required_event_rate_s: 2.62e12, produced_he4_per_day: 2.26e17 },
  ],
};

test.describe('Review 03 consistency calculator', () => {
  test.beforeEach(async ({ page }) => {
    await page.route('**/api/physics/consistency-calculator/channels', async (route) => {
      await route.fulfill({ json: CHANNELS });
    });
    await page.route('**/api/physics/consistency-calculator/section4', async (route) => {
      await route.fulfill({ json: SECTION4 });
    });
    await page.route('**/api/physics/consistency-calculator', async (route) => {
      if (route.request().method() !== 'POST') {
        await route.fallback();
        return;
      }
      const body = route.request().postDataJSON();
      await route.fulfill({
        json: {
          mode: body.mode,
          output_kind: 'conditional_requirement',
          predicted_yield: false,
          channel_id: body.channel_id,
          q_MeV: body.channel_id === 'dd_n_he3' ? 3.269 : 23.85,
          q_J: 3.8212e-12,
          energy_momentum_sink: body.energy_momentum_sink,
          deposited_fraction: body.deposited_fraction,
          required_event_rate_s: 2.62e11 / body.deposited_fraction,
          produced_he4_per_day: body.channel_id === 'dd_n_he3' ? 0 : 2.26e16 / body.deposited_fraction,
          notes: 'Conditional requirement. Not a predicted yield.',
        },
      });
    });
  });

  test('reproduces §4, requires ε, and labels conditional requirements', async ({ page }) => {
    await page.goto('/consistency-calculator');
    await expect(page.getByTestId('consistency-calculator-page')).toBeVisible();
    await expect(page.getByTestId('cc-section4-rate-0.001')).toHaveText(/2\.62e\+8/i);
    await expect(page.getByTestId('cc-section4-rate-10')).toHaveText(/2\.62e\+12/i);
    await expect(page.getByTestId('cc-compute')).toBeDisabled();
    await page.getByTestId('cc-epsilon').fill('0.5');
    await page.getByTestId('cc-sink').fill('host_lattice');
    await expect(page.getByTestId('cc-compute')).toBeEnabled();
    await page.getByTestId('cc-compute').click();
    await expect(page.getByTestId('cc-result')).toContainText(/Conditional requirement/i);
    await expect(page.getByTestId('cc-result-rate')).toContainText(/5\.24\d*e\+11/i);
    await expect(page.getByTestId('cc-yield-chip')).toContainText(/not a predicted yield/i);
  });
});
