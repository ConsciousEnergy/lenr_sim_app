import React from 'react';
import { render, screen } from '../../tests/test-utils';
import SolverGasLabels from './SolverGasLabels';

const SIM = {
  collapse_results: {
    bubble_dynamics: {
      bounds_solver_used: 'keller_miksis',
      solver_that_ran: 'keller_miksis',
      km_auto_selected: true,
      solver_validity: {
        peak_mach: 0.332,
        regime: 'km_marginal',
        within_validity: true,
      },
      gas_fill: {
        gas_type: 'deuterium',
        polytropic_index: 1.399,
        kind: 'model_label',
        laboratory_measurement: false,
      },
    },
  },
};

describe('SolverGasLabels', () => {
  test('shows the KM solver, KM band, and deuterium model fill', () => {
    render(<SolverGasLabels simulationData={SIM} />);
    expect(screen.getByTestId('solver-that-ran')).toHaveTextContent('Keller–Miksis');
    expect(screen.getByTestId('solver-validity-band')).toHaveTextContent('KM marginal band');
    expect(screen.getByTestId('solver-validity-band')).toHaveTextContent(
      /not a laboratory bubble measurement/,
    );
    expect(screen.getByTestId('model-gas-fill')).toHaveTextContent('deuterium');
    expect(screen.getByTestId('model-gas-fill')).toHaveTextContent(/model gas label/);
  });
});
