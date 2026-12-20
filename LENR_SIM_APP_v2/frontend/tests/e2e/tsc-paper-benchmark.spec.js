import { test, expect } from './fixtures.js';

const TRAJECTORY = {
  old: {
    label: 'Vs1(2,2), Nf=6',
    to_20_fm_fs: 1.450,
    status: 'jumped_through_floor',
    rows: [
      { t_fs: 0.1, rdd_pm: 73.9, ed_kev: 0.01 },
      { t_fs: 0.8, rdd_pm: 40, ed_kev: 1.2 },
      { t_fs: 1.45, rdd_pm: 0.02, ed_kev: 12 },
    ],
  },
  new: {
    label: 'Vs1(1,1), Nf=4',
    to_20_fm_fs: 2.809,
    status: 'jumped_through_floor',
    rows: [
      { t_fs: 0.1, rdd_pm: 73.9, ed_kev: 0.01 },
      { t_fs: 1.5, rdd_pm: 30, ed_kev: 2.0 },
      { t_fs: 2.81, rdd_pm: 0.02, ed_kev: 9 },
    ],
  },
};

const PAYLOAD = {
  schema_version: 'takahashi-tsc-paper-benchmark-v1',
  title: 'Paper benchmark — Takahashi TSC',
  claim_tier: 'speculative_exploratory',
  default_force_mode: 'listing_faithful',
  listing_faithful_chip: 'as published; see corrected mode',
  chips: [
    'Paper model estimate — not a measurement',
    'Formation rate unconstrained',
    'Does not affect scoring or EQ-OPEN',
  ],
  formation: {
    rate_status: 'not_computable',
    notes: 'Formation rate unconstrained. Q_tsc has no default.',
  },
  langevin: {
    land_policy:
      'Diadon chose to land the Langevin benchmark with tolerance misses recorded, not retuned. This Langevin table includes both force modes, listing_faithful and gradient_consistent. Listing-faithful new-face time, muonic length, and D3+ length miss the agreed ±5% / ±2%. All four gradient_consistent rows are recorded misses. EQPET comparisons stay in their own table.',
    mismatches: [
      {
        id: 'listing_faithful_new_face_vs_jcf14_3p6fs',
        paper_value: 3.6,
        computed: 2.809,
        matched_within_diadon_tolerance: false,
        status_label: 'recorded miss — not a successful reproduction',
        successful_reproduction: false,
      },
      {
        id: 'listing_faithful_muonic_gs_vs_0p79pm',
        paper_value: 0.79,
        computed: 0.700,
        matched_within_diadon_tolerance: false,
        status_label: 'recorded miss — not a successful reproduction',
        successful_reproduction: false,
      },
      {
        id: 'listing_faithful_d3_gs_vs_85pm',
        paper_value: 85,
        computed: 79.5,
        matched_within_diadon_tolerance: false,
        status_label: 'recorded miss — not a successful reproduction',
        successful_reproduction: false,
      },
    ],
  },
  eqpet: {
    mismatches: [
      {
        id: 'printed_ddee_token_vs_plan_minus_259',
        paper_value: '-2.59E+02',
        computed: -258.765,
        matched_within_2pct: true,
        status_label: 'within the benchmark\'s 2% comparison band — still a paper model estimate',
        successful_reproduction: false,
      },
    ],
  },
  trajectories: {
    listing_faithful: TRAJECTORY,
    gradient_consistent: TRAJECTORY,
  },
};

async function stubPanel(page) {
  await page.route('**/api/physics/takahashi-tsc-paper-benchmark', async (route) => {
    if (route.request().method() !== 'GET') {
      await route.fallback();
      return;
    }
    await route.fulfill({ json: PAYLOAD });
  });
  await page.route('**/api/physics/takahashi-tsc-paper-benchmark/formation', async (route) => {
    const body = route.request().postDataJSON() || {};
    if (body.q_tsc_m3_s == null) {
      await route.fulfill({
        json: { rate_status: 'not_computable', notes: 'Formation rate unconstrained.' },
      });
      return;
    }
    await route.fulfill({
      json: {
        rate_status: 'model_estimate',
        rate_per_m3_s: body.q_tsc_m3_s * body.per_cluster_yield,
        notes: 'R = Q_tsc · η',
      },
    });
  });
  await page.route('**/api/physics/takahashi-tsc-paper-benchmark/required-rate', async (route) => {
    await route.fulfill({
      json: {
        required_formation_rate_s: 1.311e11,
        q_MeV: 47.6,
        predicted_yield: false,
      },
    });
  });
}

test.describe('Paper benchmark — Takahashi TSC', () => {
  test.beforeEach(async ({ page }) => {
    await stubPanel(page);
  });

  test('shows chips, both face plots, recorded misses, and no default Q_tsc', async ({ page }) => {
    await page.goto('/paper-benchmark-tsc');
    await expect(page.getByTestId('tsc-paper-benchmark-page')).toBeVisible();
    await expect(page.getByRole('heading', { name: /Paper benchmark — Takahashi TSC/i })).toBeVisible();
    await expect(page.getByTestId('tsc-honesty-chip-0')).toHaveText('Paper model estimate — not a measurement');
    await expect(page.getByTestId('tsc-honesty-chip-1')).toHaveText('Formation rate unconstrained');
    await expect(page.getByTestId('tsc-honesty-chip-2')).toHaveText('Does not affect scoring or EQ-OPEN');
    await expect(page.getByTestId('tsc-face-old-rdd')).toBeVisible();
    await expect(page.getByTestId('tsc-face-new-rdd')).toBeVisible();
    await expect(page.getByTestId('tsc-face-old-ed')).toBeVisible();
    await expect(page.getByTestId('tsc-face-new-ed')).toBeVisible();
    await expect(page.getByTestId('tsc-langevin-misses-listing_faithful_new_face_vs_jcf14_3p6fs'))
      .toContainText(/recorded miss/i);
    await expect(page.getByTestId('tsc-langevin-misses-listing_faithful_muonic_gs_vs_0p79pm'))
      .toContainText(/not a successful reproduction/i);
    await expect(page.getByTestId('tsc-land-policy')).toContainText(/both force modes/i);
    await expect(page.getByTestId('tsc-land-policy')).toContainText(/EQPET comparisons stay in their own table/i);
    await expect(page.getByTestId('tsc-eqpet-misses-printed_ddee_token_vs_plan_minus_259'))
      .toContainText(/paper model estimate/i);
    await expect(page.getByTestId('tsc-q-tsc')).toHaveValue('');
    await expect(page.getByTestId('tsc-formation-compute')).toBeDisabled();
    await expect(page.getByTestId('tsc-required-compute')).toBeDisabled();
    await expect(page.getByRole('textbox', { name: /Q_tsc/i })).toBeVisible();
    await expect(page.getByRole('radio', { name: /listing_faithful/i })).toBeChecked();
  });

  test('required-rate calculator needs explicit inputs', async ({ page }) => {
    await page.goto('/paper-benchmark-tsc');
    await page.getByTestId('tsc-q-tsc').fill('1e20');
    await page.getByTestId('tsc-eta').fill('1');
    await expect(page.getByTestId('tsc-formation-compute')).toBeEnabled();
    await page.getByTestId('tsc-formation-compute').click();
    await expect(page.getByTestId('tsc-formation-status')).toContainText(/model_estimate/);
    await page.getByTestId('tsc-power').fill('1');
    await page.getByTestId('tsc-epsilon').fill('1');
    await page.getByTestId('tsc-sink').fill('host_lattice');
    await page.getByTestId('tsc-required-compute').click();
    await expect(page.getByTestId('tsc-required-result')).toContainText(/not a predicted yield/i);
    await expect(page.getByTestId('tsc-required-result')).toContainText(/1\.311e\+11/);
  });

  test('narrow viewport still shows both face plots and chips', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto('/paper-benchmark-tsc');
    await expect(page.getByRole('heading', { name: /Paper benchmark — Takahashi TSC/i })).toBeVisible();
    await expect(page.getByTestId('tsc-honesty-chip-0')).toBeVisible();
    await expect(page.getByTestId('tsc-face-old-rdd')).toBeVisible();
    await expect(page.getByTestId('tsc-face-new-ed')).toBeVisible();
    await expect(page.getByTestId('tsc-q-tsc')).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 24);
    expect(overflow).toBeFalsy();
  });

  test('exposes labelled controls, named charts, and keyboard-reachable inputs', async ({ page }) => {
    await page.goto('/paper-benchmark-tsc');
    await expect(page.getByRole('heading', { level: 1, name: /Paper benchmark — Takahashi TSC/i })).toBeVisible();
    await expect(page.getByRole('radiogroup', { name: /Force mode/i })).toBeVisible();
    await expect(page.getByRole('radio', { name: /listing_faithful/i })).toBeChecked();
    await expect(page.getByRole('img', { name: /Rdd\(t\) versus time/i }).first()).toBeVisible();
    await expect(page.getByRole('img', { name: /ED\(t\) versus time/i }).first()).toBeVisible();
    await expect(page.getByRole('table', { name: /Langevin comparisons against Diadon/i })).toBeVisible();
    const qTsc = page.getByRole('textbox', { name: /Q_tsc/i });
    await qTsc.focus();
    await expect(qTsc).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('textbox', { name: /Per-cluster yield/i })).toBeFocused();
  });

  test('static model page records the Langevin misses', async ({ page }) => {
    await page.goto('/models/takahashi_tsc.html');
    await expect(page.getByRole('heading', { name: /Paper benchmark — Takahashi TSC/i })).toBeVisible();
    await expect(page.getByText(/recorded misses/i)).toBeVisible();
    await expect(page.getByText(/not successful reproductions/i)).toBeVisible();
  });
});
