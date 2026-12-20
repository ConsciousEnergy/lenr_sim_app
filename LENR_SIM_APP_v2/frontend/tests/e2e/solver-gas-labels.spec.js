import { test, expect } from './fixtures.js';

/**
 * Rank 4 / 0.4.4: label the solver that ran, that solver's validity band, and
 * the model bubble fill. Inspect / MetricReplay point at the resolved Results
 * readout. Labels only.
 */

const DUAL_EXTREMA = {
  production: {
    min_radius_m: { value: 8.205203e-6, value_um: 8.205203, time_s: 12.064007e-6 },
    peak_wall_speed_m_s: { value: 324.28, time_s: 65.533e-6 },
    peak_mach: { value: 0.219, time_s: 65.533e-6 },
    validity: { peak_mach: 0.219, regime: 'rp_outside_validity', within_validity: false },
  },
  resolved: {
    min_radius_m: { value: 7.653e-8, value_um: 0.07653, time_s: 65.543941e-6 },
    peak_wall_speed_m_s: { value: 1.446e5, time_s: 65.543941e-6 },
    peak_mach: { value: 97.67, time_s: 65.543941e-6 },
    validity: { within_validity: false },
  },
};

const PD_D_RESPONSE = {
  success: true,
  contract_version: 'v0.4.4-beta-science-gate-1',
  collapse_results: {
    min_radius_um: 8.205203,
    max_temperature_k: 380,
    max_pressure_bar: 1200,
    compression_ratio: 6.0,
    collapse_extrema_readout: DUAL_EXTREMA,
    bubble_dynamics: {
      mode: 'rayleigh_plesset',
      bounds_solver_used: 'rayleigh_plesset',
      solver_that_ran: 'rayleigh_plesset',
      km_auto_selected: false,
      peak_mach: 0.219,
      compressibility_regime: 'compressibility_significant',
      solver_validity: {
        peak_mach: 0.219,
        regime: 'rp_outside_validity',
        within_validity: false,
      },
      gas_type: 'deuterium',
      polytropic_index: 1.399,
      gas_fill: {
        gas_type: 'deuterium',
        polytropic_index: 1.399,
        kind: 'model_label',
        laboratory_measurement: false,
      },
    },
  },
  peak_conditions: { enhancement_factor: 40.3 },
  enhancement_timeline: [],
  collapse_trajectory: {
    time_s: [0, 1.2064007e-5, 2.5e-5],
    radius_um: [10, 8.205203, 11.2],
    wall_velocity_m_s: [-1.2, 0, 4.1],
    sample_count: 3,
    min_radius_sample_index: 1,
  },
  pressure_trace: {
    schema: 'lenr-pressure-trace-v1',
    sample_count: 3,
    min_radius_sample_index: 1,
    time_s: [0, 1.2064007e-5, 2.5e-5],
    radius_um: [10, 8.205203, 11.2],
    gas_law_pa: [115885, 265824.05, 140000],
    reporting_proxy_raw_pa: [101325, 232425.44, 90000],
    reporting_proxy_pa: [101325, 232425.44, 90000],
    far_field_pa: [101325, 251325, 80000],
    surface_pa: [14560, 17744, 13000],
    viscous_pa: [0, 0, -12.3],
    electric_pa: [44270.94, 97780, 30000],
    net_drive_pa: [44270.94, 94649.34, 20000],
    gas_over_proxy_raw: [1.1437, 1.1437, 1.2],
  },
  schedule_provenance: {
    schema: 'lenr-schedule-provenance-v1',
    phase_names_are_motion_labels: false,
    frequency_hz: 20000,
  },
  validation: { route_mode: 'bubble_lattice_legacy' },
  reaction_rate_engine: {},
};

const NI_H_RESPONSE = {
  ...PD_D_RESPONSE,
  collapse_results: {
    ...PD_D_RESPONSE.collapse_results,
    min_radius_um: 2.55,
    collapse_extrema_readout: {
      production: {
        min_radius_m: { value: 2.55e-6, value_um: 2.55, time_s: 10.0e-6 },
        peak_wall_speed_m_s: { value: 492.0, time_s: 40.0e-6 },
        peak_mach: { value: 0.332, time_s: 40.0e-6 },
        validity: { peak_mach: 0.332, regime: 'km_marginal', within_validity: true },
      },
      resolved: {
        min_radius_m: { value: 4.0e-7, value_um: 0.40, time_s: 41.0e-6 },
        peak_wall_speed_m_s: { value: 9.0e4, time_s: 41.0e-6 },
        peak_mach: { value: 12.4, time_s: 41.0e-6 },
        validity: { within_validity: false },
      },
    },
    bubble_dynamics: {
      mode: 'keller_miksis',
      bounds_solver_used: 'keller_miksis',
      solver_that_ran: 'keller_miksis',
      km_auto_selected: true,
      peak_mach: 0.332,
      compressibility_regime: 'compressibility_significant',
      solver_validity: {
        peak_mach: 0.332,
        regime: 'km_marginal',
        within_validity: true,
      },
      gas_type: 'deuterium',
      polytropic_index: 1.399,
      gas_fill: {
        gas_type: 'deuterium',
        polytropic_index: 1.399,
        kind: 'model_label',
        laboratory_measurement: false,
      },
    },
  },
};

async function stub(page, payload) {
  await page.route('**/api/unified/bubble-lattice', async (route) => {
    await route.fulfill({ json: payload });
  });
  await page.route('**/api/physics/theories', async (route) => {
    await route.fulfill({ json: [] });
  });
}

test.describe('Solver, validity band, and model gas-fill labels', () => {
  test('Pd-D Results labels RP, RP validity, and deuterium model fill', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await stub(page, PD_D_RESPONSE);
    await unifiedTheoryPage.goto();
    await unifiedTheoryPage.runSimulationButton().click();
    await unifiedTheoryPage.openResults();
    await expect(page.getByTestId('solver-that-ran')).toContainText('Rayleigh–Plesset');
    await expect(page.getByTestId('solver-validity-band')).toContainText('outside RP validity band');
    await expect(page.getByTestId('solver-validity-band')).toContainText(
      /not a laboratory bubble measurement/,
    );
    await expect(page.getByTestId('model-gas-fill')).toContainText('deuterium');
    await expect(page.getByTestId('model-gas-fill')).toContainText(/model gas label/);
    await expect(page.getByTestId('production-min-radius')).toContainText('8.205 μm');
    await expect(page.getByTestId('resolved-min-radius')).toContainText('0.077 μm');
  });

  test('Ni-H keeps hydrogen reactant, KM band, and deuterium model fill', async ({
    page,
    unifiedTheoryPage,
  }) => {
    await stub(page, NI_H_RESPONSE);
    await unifiedTheoryPage.goto();
    await page.getByText('Nickel-Hydrogen').click();
    await unifiedTheoryPage.runSimulationButton().click();
    await unifiedTheoryPage.openResults();
    await expect(page.getByTestId('solver-that-ran')).toContainText('Keller–Miksis');
    await expect(page.getByTestId('solver-validity-band')).toContainText('KM marginal band');
    await expect(page.getByTestId('solver-validity-band')).not.toContainText(
      'compressibility_significant',
    );
    await expect(page.getByTestId('model-gas-fill')).toContainText('deuterium');
    await expect(page.getByTestId('model-gas-fill')).not.toContainText(/hydrogen/i);
  });

  test('Inspect points at the resolved Results readout and keeps the fitted minimum', async ({
    page,
    unifiedTheoryPage,
  }) => {
    test.setTimeout(90_000);
    await stub(page, PD_D_RESPONSE);
    await unifiedTheoryPage.gotoVisualization();
    await unifiedTheoryPage.runSimulationButton().click();
    await expect(page.getByTestId('physical-inspector')).toBeVisible();
    await page.getByTestId('viz-presentation-inspect').click();
    await expect(page.getByTestId('inspect-resolved-readout-pointer')).toContainText(
      /resolved-integrator readout is on Results/,
    );
    await expect(page.getByTestId('inspect-resolved-readout-pointer')).toContainText('0.077 μm');
    await expect(page.getByTestId('physical-inspector-radius')).toContainText('8.205203 µm');
  });
});
