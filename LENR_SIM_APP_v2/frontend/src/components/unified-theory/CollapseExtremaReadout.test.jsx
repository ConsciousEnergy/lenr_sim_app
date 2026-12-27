import React from 'react';
import { render, screen } from '../../tests/test-utils';
import CollapseExtremaReadout from './CollapseExtremaReadout';

const SIM = {
  collapse_results: {
    min_radius_um: 8.205203,
    collapse_extrema_readout: {
      production: {
        min_radius_m: { value: 8.205203e-6, value_um: 8.205203, time_s: 12.064007e-6 },
        peak_wall_speed_m_s: { value: 324.28, time_s: 65.533e-6 },
        peak_mach: { value: 0.219, time_s: 65.533e-6 },
      },
      resolved: {
        min_radius_m: { value: 7.653e-8, value_um: 0.07653, time_s: 65.543941e-6 },
        peak_wall_speed_m_s: { value: 1.446e5, time_s: 65.543941e-6 },
        peak_mach: { value: 97.67, time_s: 65.543941e-6 },
        validity: { within_validity: false, both_models_can_leave_validity_at_resolved_mach: true },
      },
    },
  },
};

describe('CollapseExtremaReadout', () => {
  test('shows production and resolved minima with their own times', () => {
    render(<CollapseExtremaReadout simulationData={SIM} />);
    expect(screen.getByTestId('production-min-radius')).toHaveTextContent('8.205 μm');
    expect(screen.getByTestId('production-min-radius')).toHaveTextContent('12.064 μs');
    expect(screen.getByTestId('production-min-radius')).toHaveTextContent('Mach 0.219');
    expect(screen.getByTestId('resolved-min-radius')).toHaveTextContent('0.077 μm');
    expect(screen.getByTestId('resolved-min-radius')).toHaveTextContent('65.544 μs');
    expect(screen.getByTestId('resolved-min-radius')).toHaveTextContent('Mach 97.7');
    expect(screen.getByTestId('peak-conditions-follow-production')).toHaveTextContent(
      /Peak temperature, reporting-proxy pressure, field, and enhancement use that production extremum/,
    );
    expect(screen.getByTestId('resolved-collapse-honesty')).toHaveTextContent(/not a laboratory collapse/);
    expect(screen.getByTestId('resolved-collapse-honesty')).toHaveTextContent(/lenr_proved stays false/);
    expect(screen.getByTestId('resolved-collapse-honesty')).toHaveTextContent(/validity band/);
  });

  test('keeps the 50-point timeline minimum from overriding the solver minimum', () => {
    render(
      <CollapseExtremaReadout
        simulationData={{
          collapse_results: {
            ...SIM.collapse_results,
            waveform_decision: {
              timeline: { min_radius_um: 8.44963 },
              sampling_gap_um: 0.27046,
            },
          },
        }}
      />,
    );
    expect(screen.getByTestId('waveform-timeline-gap')).toHaveTextContent(
      /50-point timeline minimum 8\.450 μm cannot override the solver minimum/,
    );
    expect(screen.getByTestId('waveform-timeline-gap')).toHaveTextContent(/Sampling gap 0\.270 μm/);
  });

  test('stays hidden when the dual readout is absent', () => {
    render(<CollapseExtremaReadout simulationData={{ collapse_results: { min_radius_um: 8.2 } }} />);
    expect(screen.queryByTestId('collapse-extrema-readout')).not.toBeInTheDocument();
  });
});
