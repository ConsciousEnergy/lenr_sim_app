/**
 * ResultsPanel — collapse hydro is labelled as modelled / contested, not nuclear proof.
 */
import React from 'react';
import { render, screen } from '../../tests/test-utils';
import ResultsPanel from './ResultsPanel';

const SIM = {
  collapse_results: {
    min_radius_um: 0.5,
    max_temperature_k: 5000,
    max_pressure_bar: 1000,
    compression_ratio: 10,
  },
};

describe('ResultsPanel epistemic posture', () => {
  test('labels collapse outputs as modelled / contested hydro', () => {
    render(<ResultsPanel simulationData={SIM} parameters={{}} onOpenGlossary={() => {}} />);
    expect(screen.getByTestId('compression-initial-over-minimum')).toHaveTextContent(
      'Compression (initial radius / minimum, production grid): 10.0x',
    );
    expect(screen.getByTestId('collapse-hydro-chip')).toHaveTextContent('Modelled / Contested Hydro');
    expect(
      screen.getByText(/Hydrodynamic collapse outputs are modelled enhancement \/ contested hydro — not nuclear-rate/i),
    ).toBeInTheDocument();
  });

  test('withholds quantitative proxy pressure on schematic preview', () => {
    render(
      <ResultsPanel
        simulationData={{
          ...SIM,
          validation: { route_mode: 'local_fallback' },
          collapse_results: { ...SIM.collapse_results, max_pressure_bar: null },
        }}
        parameters={{}}
        onOpenGlossary={() => {}}
      />,
    );
    expect(screen.getByTestId('preview-provenance-banner')).toHaveTextContent(
      /Schematic preview · API unavailable/,
    );
    expect(screen.getByTestId('max-reporting-proxy-pressure')).toHaveTextContent(
      /withheld on schematic preview/,
    );
  });

  test('labels the solver that ran, its validity band, and the model gas fill', () => {
    render(
      <ResultsPanel
        simulationData={{
          ...SIM,
          collapse_results: {
            ...SIM.collapse_results,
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
              gas_fill: {
                gas_type: 'deuterium',
                polytropic_index: 1.399,
                kind: 'model_label',
                laboratory_measurement: false,
              },
            },
          },
        }}
        parameters={{ reactant: 'hydrogen' }}
        onOpenGlossary={() => {}}
      />,
    );
    expect(screen.getByTestId('solver-that-ran')).toHaveTextContent('Keller–Miksis');
    expect(screen.getByTestId('solver-validity-band')).toHaveTextContent('KM marginal band');
    expect(screen.getByTestId('solver-validity-band')).not.toHaveTextContent(
      'compressibility_significant',
    );
    expect(screen.getByTestId('model-gas-fill')).toHaveTextContent('deuterium');
    expect(screen.getByTestId('model-gas-fill')).toHaveTextContent(/model gas label/);
  });

  test('shows production and resolved collapse extrema side by side', () => {
    render(
      <ResultsPanel
        simulationData={{
          ...SIM,
          collapse_results: {
            ...SIM.collapse_results,
            min_radius_um: 8.205203,
            peak_field_v_m: 1.48e8,
            peak_enhancement: 40.3,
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
                validity: { within_validity: false },
              },
            },
          },
        }}
        parameters={{}}
        onOpenGlossary={() => {}}
      />,
    );
    expect(screen.getByTestId('production-min-radius')).toHaveTextContent('8.205 μm');
    expect(screen.getByTestId('resolved-min-radius')).toHaveTextContent('0.077 μm');
    expect(screen.getByText(/Max Temperature \(follows production extremum\)/)).toBeInTheDocument();
    expect(screen.getByTestId('max-reporting-proxy-pressure')).toHaveTextContent(
      /follows production extremum/,
    );
    expect(screen.getByTestId('peak-field-production')).toHaveTextContent(/follows production extremum/);
    expect(screen.getByTestId('peak-enhancement-production')).toHaveTextContent(
      /follows production extremum/,
    );
  });

  test('shows the opt-in RP/KM comparison on Results after it has been requested', () => {
    render(
      <ResultsPanel
        simulationData={{
          ...SIM,
          validation: { route_mode: 'bubble_lattice_legacy' },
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
        }}
        parameters={{}}
        onOpenGlossary={() => {}}
        showFirstResultCard={false}
      />,
    );
    expect(screen.getByTestId('results-rp-km-rp-extrema')).toHaveTextContent('0.077 μm');
    expect(screen.getByTestId('results-rp-km-integral-ratio')).toHaveTextContent('1.47');
    expect(screen.queryByTestId('results-rp-km-compare-button')).not.toBeInTheDocument();
  });

  test('labels the collapse peak as the reporting proxy, not solver gas-law pressure', () => {
    render(<ResultsPanel simulationData={SIM} parameters={{}} onOpenGlossary={() => {}} />);
    expect(screen.getByTestId('max-reporting-proxy-pressure')).toHaveTextContent(
      /Max reporting-proxy pressure: 1000 bar/,
    );
    expect(screen.getByTestId('reporting-proxy-explanation')).toHaveTextContent(
      /not the solver gas-law pressure/i,
    );
    expect(screen.queryByText(/^Max Pressure:/)).not.toBeInTheDocument();
  });

  test('frames the force-regime narrative as an exploratory model', () => {
    render(<ResultsPanel simulationData={SIM} parameters={{}} onOpenGlossary={() => {}} />);
    const note = screen.getByTestId('results-exploratory-model-note');
    expect(note).toHaveTextContent(/exploratory model/);
    expect(note).toHaveTextContent(/not proof of nuclear rates/);
    expect(note).toHaveTextContent(/lenr_proved stays false/);
  });

  test('Explorer leads with the scientific conclusion and hides proton phases', () => {
    render(<ResultsPanel simulationData={SIM} parameters={{}} onOpenGlossary={() => {}} />);
    expect(screen.getByTestId('first-result-card')).toBeInTheDocument();
    expect(screen.queryByText('Peak Proton Phases')).not.toBeInTheDocument();
    expect(screen.getByTestId('formal-audit-details')).toBeInTheDocument();
  });

  test('Researcher shows proton phases and keeps formal IDs behind the expander', () => {
    render(
      <ResultsPanel
        simulationData={{
          ...SIM,
          proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
          open_questions: { schema: 'lenr-open-questions-v1', determination: { status: 'OPEN' } },
        }}
        parameters={{}}
        onOpenGlossary={() => {}}
        detailLevel="researcher"
      />,
    );
    expect(screen.getByText('Peak Proton Phases')).toBeInTheDocument();
    expect(screen.getByTestId('formal-audit-details')).toBeInTheDocument();
  });

  test('Open Questions landing expands the five OPEN rows', () => {
    render(
      <ResultsPanel
        simulationData={{
          ...SIM,
          open_questions: {
            schema: 'lenr-open-questions-v1',
            determination: { status: 'OPEN' },
            q_mev_gap: { id: 'EQ-OPEN-MEV-01', status: 'OPEN' },
            q_radiation: { id: 'EQ-OPEN-RAD-01', status: 'OPEN' },
            q_statistical: { id: 'EQ-OPEN-RATE-01', status: 'OPEN' },
            q_electron_capture: { id: 'EQ-OPEN-EC-01', status: 'OPEN' },
            q_integrated_yield: { id: 'EQ-OPEN-YIELD-01', status: 'OPEN' },
            lenr_proved: false,
          },
        }}
        parameters={{}}
        onOpenGlossary={() => {}}
        expandOpenQuestions
      />,
    );
    expect(screen.getByTestId('formal-audit-details')).toHaveAttribute('id', 'open-questions');
    expect(screen.getByTestId('open-questions-virtual-lab')).toBeVisible();
    expect(screen.getByTestId('open-questions-short-rows')).toBeInTheDocument();
    expect(screen.getByTestId('open-questions-short-row-EQ-OPEN-MEV-01')).toHaveTextContent('OPEN');
    expect(screen.getByTestId('open-questions-short-row-EQ-OPEN-YIELD-01')).toHaveTextContent(
      /Still missing:/,
    );
    expect(screen.getByTestId('open-questions-lean-affirm-details')).toBeInTheDocument();
  });
});
