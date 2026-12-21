import {
  formatModelGasFill,
  formatSolverValidityBand,
  resolveModelGasFill,
  resolveSolverThatRan,
  resolveSolverValidity,
  resolvedReadoutPointer,
} from './solverGasLabels';

const NI_H = {
  collapse_results: {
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
    collapse_extrema_readout: {
      production: {
        min_radius_m: { value: 2.55e-6, value_um: 2.55 },
        validity: { regime: 'km_marginal', within_validity: true, peak_mach: 0.332 },
      },
      resolved: {
        min_radius_m: { value: 4.0e-7, value_um: 0.4 },
      },
    },
  },
};

describe('solverGasLabels', () => {
  test('reports the KM solver and KM marginal band instead of the RP-style regime', () => {
    expect(resolveSolverThatRan(NI_H).label).toBe('Keller–Miksis');
    expect(resolveSolverValidity(NI_H).regime).toBe('km_marginal');
    expect(formatSolverValidityBand(resolveSolverValidity(NI_H))).toMatch(/KM marginal band/);
    expect(formatSolverValidityBand(resolveSolverValidity(NI_H))).not.toMatch(
      /compressibility_significant/,
    );
  });

  test('labels deuterium fill as a model gas label', () => {
    const fill = resolveModelGasFill(NI_H);
    expect(fill.gasType).toBe('deuterium');
    expect(formatModelGasFill(fill)).toMatch(/deuterium/);
    expect(fill.laboratoryMeasurement).toBe(false);
  });

  test('points Inspect at the resolved Results readout', () => {
    const pointer = resolvedReadoutPointer(NI_H);
    expect(pointer.text).toMatch(/resolved-integrator readout is on Results/);
    expect(pointer.text).toMatch(/0\.400 μm/);
    expect(pointer.text).toMatch(/not a laboratory collapse/);
  });
});
