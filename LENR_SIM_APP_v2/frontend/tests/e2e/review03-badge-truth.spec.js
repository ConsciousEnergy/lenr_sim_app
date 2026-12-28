import { test, expect } from './fixtures.js';

const RESPONSE_UNLICENSED_SCREENING = {
  success: true,
  collapse_results: {
    min_radius_um: 6.0,
    max_temperature_k: 380,
    max_pressure_bar: 1200,
    compression_ratio: 6.0,
    peak_enhancement: 40.3,
    mechanism_provenance: {
      screening: {
        screening_potential_ev: 800,
        thermal_energy_ev: 0.049,
        accuracy_licensed: false,
        approximation_license: 'approximation_not_licensed',
        physical_enhancement: null,
        physical_status: 'omitted_not_licensed',
        ue_over_e: 16280.57,
        accuracy_max_ue_over_e: 0.1,
        log10_enhancement_raw: 6.47,
      },
    },
  },
  proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
  peak_conditions: {
    enhancement_factor: 40.3,
    enhancement_breakdown: {
      total: 40.3,
      screening: 1e5,
      phonon: 7.1,
      loading: 2.5,
      saturation: {
        mechanisms: {
          screening: {
            value: 1e5,
            applied_value: 1.0,
            entered_product: false,
            physical_status: 'omitted_not_licensed',
          },
        },
      },
    },
  },
  enhancement_timeline: [],
  electrolyte_diagnostics: { support_level: 'validated' },
  regime_validity_flags: { electrolyte_molarity_validated_window: true },
  validation: { route_mode: 'bubble_lattice_legacy' },
};

test.describe('Review 03 badge truth', () => {
  test.beforeEach(async ({ page }) => {
    await page.route('**/api/unified/bubble-lattice', async (route) => {
      await route.fulfill({ json: RESPONSE_UNLICENSED_SCREENING });
    });
    await page.route('**/api/physics/theories', async (route) => {
      await route.fulfill({ json: [] });
    });
  });

  test('scenario reference gauge and honesty chips on unified theory', async ({ unifiedTheoryPage }) => {
    // The mocked run renders the full results page, including the 3D scene; under
    // a parallel headless load that alone can exceed the default 30 s budget.
    test.setTimeout(90_000);
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(unifiedTheoryPage.page.getByTestId('enhancement-scenario-reference')).toBeVisible();
    await expect(unifiedTheoryPage.page.getByText(/not fusion progress/i)).toBeVisible();
    const scenarioCard = unifiedTheoryPage.page.getByTestId('enhancement-scenario-reference');
    await expect(scenarioCard.getByText('Below model screening band')).toBeVisible();
    await expect(scenarioCard.getByTestId('screening-omission-chip')).toHaveCount(1);
    await expect(scenarioCard.getByTestId('screening-omission-chip')).toHaveText(
      'Screening omitted — small-shift approximation outside its domain',
    );
    await expect(scenarioCard.getByTestId('screening-license-brief')).toContainText(
      'Screening potential 800 eV is far larger than the 0.049 eV collision energy (ratio 16,281',
    );
    await expect(unifiedTheoryPage.page.getByText(/Screening approximation unavailable/i)).toHaveCount(0);
    await expect(unifiedTheoryPage.page.getByText(/Exploratory sensitivity \(total\)/i)).toHaveCount(0);
    await expect(
      unifiedTheoryPage.page.getByTestId('top-mechanism-screening'),
    ).toHaveText('screening: 1.0 omitted');
    await expect(
      unifiedTheoryPage.page.getByTestId('top-mechanisms'),
    ).not.toContainText('1.0e+5');
    await expect(unifiedTheoryPage.page.getByTestId('uncertainty-band-chip')).toHaveText(
      /Uncertainty not run/i,
    );
    await unifiedTheoryPage.openCaseDetails();
    await expect(
      unifiedTheoryPage.page.getByText(/Electrolyte concentration within configured range/i).first(),
    ).toBeVisible();
  });
});