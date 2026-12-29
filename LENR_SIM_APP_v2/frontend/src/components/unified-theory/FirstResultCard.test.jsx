import React from 'react';
import { render, screen } from '../../tests/test-utils';
import FirstResultCard from './FirstResultCard';
import {
  PAPER_BENCHMARK_FIXED_EXPOSURE,
  SCREENING_OUTSIDE_RANGE,
  TWO_BODY_BELOW_DISPLAY,
} from '../../utils/review03ProgressiveDisclosure';

const UNDERFLOW_RUN = {
  reaction_spec: {
    requested_reactant: 'deuterium',
    loaded_isotope: 'D',
    reaction_id: 'D(d,n)He3',
    rate_status: 'computed',
  },
  reaction_rate_engine: {
    rate: {
      mode: 'two_body',
      rate_status: 'computed',
      rate_per_m3_s: 0,
      claim_tier: 'established_reference',
      provenance: { rate_value_status: 'underflow' },
    },
  },
  collapse_results: {
    mechanism_provenance: {
      screening: {
        accuracy_licensed: false,
        approximation_license: 'approximation_not_licensed',
        ue_over_e: 16280.57,
        accuracy_max_ue_over_e: 0.1,
        physical_status: 'omitted_not_licensed',
        physical_enhancement: null,
        screening_potential_ev: 800,
        thermal_energy_ev: 0.049144,
      },
    },
  },
  open_questions: {
    determination: { status: 'RATE_BUDGET_DOES_NOT_CLOSE' },
    when: { paper_benchmark: { compact_sum: '23+12+5−80' } },
  },
};

describe('FirstResultCard', () => {
  test('shows Review 03 copy only when those statuses apply', () => {
    render(
      <FirstResultCard
        simulationData={UNDERFLOW_RUN}
        parameters={{ reactant: 'deuterium' }}
        eventBasis={{}}
      />,
    );
    const copy = screen.getByTestId('first-result-copy');
    expect(copy).toHaveTextContent(TWO_BODY_BELOW_DISPLAY);
    expect(copy).toHaveTextContent(SCREENING_OUTSIDE_RANGE);
    expect(copy).toHaveTextContent(PAPER_BENCHMARK_FIXED_EXPOSURE);
    expect(copy.textContent).not.toMatch(/EQ-OPEN|AFFIRM|EQ-ASSEN/);
    expect(screen.getByTestId('first-result-screening-license')).toHaveTextContent(
      'Screening potential 800 eV is far larger than the 0.049 eV collision energy (ratio 16,281; this formula is used only up to 0.1).',
    );
    expect(screen.getByTestId('first-result-screening-license')).toHaveTextContent(
      'does not show screening is absent in a real material',
    );
  });

  test('omits screening sentence when the approximation is licensed', () => {
    render(
      <FirstResultCard
        simulationData={{
          ...UNDERFLOW_RUN,
          collapse_results: {
            mechanism_provenance: {
              screening: { accuracy_licensed: true, approximation_license: 'licensed' },
            },
          },
        }}
        parameters={{ reactant: 'deuterium' }}
      />,
    );
    expect(screen.getByTestId('first-result-copy')).not.toHaveTextContent(SCREENING_OUTSIDE_RANGE);
    expect(screen.queryByTestId('first-result-screening-license')).not.toBeInTheDocument();
  });

  test('names a missing reactant before any rate', () => {
    render(
      <FirstResultCard
        simulationData={{
          reaction_spec: {
            requested_reactant: 'tritium',
            loaded_isotope: null,
            reaction_id: 'unresolved',
            rate_status: 'loaded_isotope_unknown',
          },
          reaction_rate_engine: {
            rate: { mode: 'two_body', rate_status: 'loaded_isotope_unknown', rate_per_m3_s: 0 },
          },
        }}
        parameters={{ reactant: 'tritium' }}
      />,
    );
    expect(screen.getByTestId('missing-reactant-alert')).toHaveTextContent('Missing reactant: tritium');
    expect(screen.queryByText(/Point estimate/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/reactions·m/i)).not.toBeInTheDocument();
  });

  test('places Miles two scales beside model watts on a Pd-D run', () => {
    render(
      <FirstResultCard
        simulationData={{
          ...UNDERFLOW_RUN,
          quantity_results: {
            quantities: {
              nuclear_heat: { status: 'finite', value: 1e-18 },
            },
          },
        }}
        parameters={{ hostMaterial: 'palladium', reactant: 'deuterium' }}
        eventBasis={{}}
      />,
    );
    expect(screen.getByTestId('first-result-literature-heat-readout-model-watts')).toHaveTextContent(
      '1.00e-18 W',
    );
    expect(screen.getByTestId('first-result-literature-heat-readout-q-miles-1993')).toHaveTextContent(
      'seed 1 W',
    );
    expect(screen.getByTestId('first-result-literature-heat-readout-q-miles-1993')).toHaveTextContent(
      'literature peak 0.52 W',
    );
    expect(screen.getByTestId('first-result-literature-heat-readout-honesty')).toHaveTextContent(
      /not the literature wattage/i,
    );
    expect(screen.getByTestId('first-result-heat-source')).toHaveTextContent(
      /canonical nuclear heat from the event ledger/i,
    );
  });

  test('shows production and resolved collapse without hiding the production number', () => {
    render(
      <FirstResultCard
        simulationData={{
          ...UNDERFLOW_RUN,
          collapse_results: {
            ...UNDERFLOW_RUN.collapse_results,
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
        parameters={{ reactant: 'deuterium' }}
        eventBasis={{}}
      />,
    );
    expect(screen.getByTestId('first-result-production-min-radius')).toHaveTextContent('8.205 μm');
    expect(screen.getByTestId('first-result-resolved-min-radius')).toHaveTextContent('0.077 μm');
    expect(screen.getByTestId('first-result-resolved-min-radius')).toHaveTextContent('Mach 97.7');
    expect(screen.getByTestId('first-result-peak-conditions-follow-production')).toHaveTextContent(
      /Peak temperature, reporting-proxy pressure, field, and enhancement use that production extremum/,
    );
    expect(screen.getByTestId('first-result-resolved-collapse-honesty')).toHaveTextContent(
      /not a laboratory collapse/,
    );
    expect(screen.getByTestId('first-result-resolved-collapse-honesty')).toHaveTextContent(
      /validity band/,
    );
  });

  test('offers RP/KM comparison only after a result and keeps collapse disagreement visible', () => {
    const onRequest = jest.fn();
    render(
      <FirstResultCard
        simulationData={{
          ...UNDERFLOW_RUN,
          validation: { route_mode: 'bubble_lattice_legacy' },
          collapse_results: {
            ...UNDERFLOW_RUN.collapse_results,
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
        parameters={{ reactant: 'deuterium' }}
        eventBasis={{}}
        onRequestDynamicsComparison={onRequest}
      />,
    );
    expect(screen.getByTestId('first-result-production-min-radius')).toHaveTextContent('8.205 μm');
    expect(screen.getByTestId('first-result-rp-km-compare-button')).toBeInTheDocument();
    expect(screen.queryByTestId('first-result-rp-km-rp-extrema')).not.toBeInTheDocument();
  });

  test('keeps Ni-H unsupported channel identity on the first result after screening copy', () => {
    render(
      <FirstResultCard
        simulationData={{
          reaction_spec: {
            host_material: 'nickel',
            requested_reactant: 'hydrogen',
            loaded_isotope: 'H',
            reaction_id: 'p(p,e+nu)d',
            rate_status: 'unsupported_channel',
          },
          reaction_rate_engine: {
            rate: {
              mode: 'two_body',
              rate_status: 'unsupported_channel',
              rate_per_m3_s: 0,
              claim_tier: 'established_reference',
            },
          },
          collapse_results: {
            mechanism_provenance: {
              screening: {
                accuracy_licensed: false,
                approximation_license: 'approximation_not_licensed',
              },
            },
          },
        }}
        parameters={{ hostMaterial: 'nickel', reactant: 'hydrogen' }}
      />,
    );
    expect(screen.getByTestId('first-result-copy')).toHaveTextContent(
      /proton–proton channel has no rate model/,
    );
    expect(screen.getByTestId('first-result-copy')).toHaveTextContent(SCREENING_OUTSIDE_RANGE);
    expect(screen.getByTestId('first-result-copy')).not.toHaveTextContent(
      /Supply active volume/,
    );
    expect(screen.getByTestId('first-result-reaction-identity')).toHaveTextContent(
      'p(p,e+nu)d · loaded H in nickel · rate not computed (unsupported channel)',
    );
    expect(screen.getByTestId('first-result-claim-tier')).toHaveAttribute(
      'data-claim-tier',
      'unknown',
    );
    expect(screen.getByTestId('first-result-claim-tier')).not.toHaveTextContent(
      /Established reference/i,
    );
  });

  test('does not invent an established-reference tier when status is missing', () => {
    render(
      <FirstResultCard
        simulationData={{
          reaction_rate_engine: { rate: { mode: 'two_body', rate_per_m3_s: 1e-20 } },
        }}
        parameters={{ reactant: 'deuterium' }}
      />,
    );
    expect(screen.getByTestId('first-result-claim-tier')).toHaveAttribute(
      'data-claim-tier',
      'unknown',
    );
  });
});
