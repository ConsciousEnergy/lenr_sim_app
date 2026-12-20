import React from 'react';
import { fireEvent, render, screen } from '../../tests/test-utils';
import RpKmComparisonPanel from './RpKmComparisonPanel';

const ENGINE_RUN = {
  validation: { route_mode: 'bubble_lattice_legacy' },
  collapse_results: { min_radius_um: 8.205 },
};

const COMPARISON_RUN = {
  ...ENGINE_RUN,
  dynamics_comparison: {
    schema: 'rp-km-comparison-v1',
    inputs_identical: true,
    models: {
      rayleigh_plesset: {
        refinement: [{
          extrema: {
            min_radius_m: { value: 7.653e-8 },
            peak_wall_speed_m_s: { value: 1.446e5 },
            peak_mach: { value: 97.67 },
          },
        }],
        validity: {
          resolved_peak_mach: 97.67,
          regime: 'rp_outside_validity',
          within_validity: false,
        },
      },
      keller_miksis: {
        refinement: [{
          extrema: {
            min_radius_m: { value: 6.466e-7 },
            peak_wall_speed_m_s: { value: 2500 },
            peak_mach: { value: 1.69 },
          },
        }],
        validity: {
          resolved_peak_mach: 1.69,
          regime: 'km_outside_validity',
          within_validity: false,
        },
      },
    },
    solver_switch: {
      threshold_peak_mach: 0.3,
      rp_engine_peak_mach: 0.219,
      rp_resolved_peak_mach: 97.67,
      switches_on_engine_value: false,
      switches_on_resolved_value: true,
      decision_stable: false,
    },
    synchronized_rate_timeline: { km_over_rp_integral_ratio: 1.47 },
  },
};

describe('RpKmComparisonPanel', () => {
  test('offers the comparison after an integrated result and does not auto-show diagnostics', () => {
    const onRequest = jest.fn();
    render(
      <RpKmComparisonPanel
        simulationData={ENGINE_RUN}
        onRequestComparison={onRequest}
      />,
    );
    expect(screen.getByTestId('rp-km-compare-button')).toHaveTextContent(
      /Compare Rayleigh–Plesset and Keller–Miksis/,
    );
    expect(screen.queryByTestId('rp-km-rp-extrema')).not.toBeInTheDocument();
    fireEvent.click(screen.getByTestId('rp-km-compare-button'));
    expect(onRequest).toHaveBeenCalledTimes(1);
  });

  test('shows matched-input extrema, validity, auto-switch, and integral ratio as diagnostics', () => {
    render(<RpKmComparisonPanel simulationData={COMPARISON_RUN} showRequest={false} />);
    expect(screen.getByTestId('rp-km-rp-extrema')).toHaveTextContent('0.077 μm');
    expect(screen.getByTestId('rp-km-km-extrema')).toHaveTextContent('0.647 μm');
    expect(screen.getByTestId('rp-km-rp-extrema')).toHaveTextContent(/outside RP validity/);
    expect(screen.getByTestId('rp-km-km-extrema')).toHaveTextContent(/outside KM validity/);
    expect(screen.getByTestId('rp-km-auto-switch')).toHaveTextContent('Decision stable: no');
    expect(screen.getByTestId('rp-km-integral-ratio')).toHaveTextContent('1.47');
    expect(screen.getByTestId('rp-km-honesty')).toHaveTextContent(/not a nuclear-rate claim/);
    expect(screen.getByTestId('rp-km-honesty')).toHaveTextContent(/winning solver/);
    expect(screen.getByTestId('rp-km-claim-tier')).toHaveAttribute(
      'data-claim-tier',
      'speculative_exploratory',
    );
  });

  test('hides the request on schematic preview', () => {
    render(
      <RpKmComparisonPanel
        simulationData={{ validation: { route_mode: 'local_fallback' } }}
        onRequestComparison={() => {}}
      />,
    );
    expect(screen.queryByTestId('rp-km-compare-button')).not.toBeInTheDocument();
  });
});
