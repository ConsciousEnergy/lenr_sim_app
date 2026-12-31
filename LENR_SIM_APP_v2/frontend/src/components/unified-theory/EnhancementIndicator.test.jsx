import React from 'react';
import { render, screen } from '../../tests/test-utils';
import EnhancementIndicator from './EnhancementIndicator';

const UNLICENSED_PD_RUN = {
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
  collapse_results: {
    mechanism_provenance: {
      screening: {
        ue_over_e: 16280.57,
        accuracy_max_ue_over_e: 0.1,
        accuracy_licensed: false,
        approximation_license: 'approximation_not_licensed',
        physical_enhancement: null,
        physical_status: 'omitted_not_licensed',
        screening_potential_ev: 800,
        thermal_energy_ev: 0.049144,
      },
    },
  },
};

describe('EnhancementIndicator screening chips', () => {
  test('shows applied omitted screening instead of the 1e5 presentation ceiling', () => {
    render(
      <EnhancementIndicator
        simulationData={UNLICENSED_PD_RUN}
        parameters={{ hostMaterial: 'palladium', reactant: 'deuterium' }}
      />,
    );

    expect(screen.queryByText(/Screening approximation unavailable/i)).not.toBeInTheDocument();
    expect(screen.getByText('Below model screening band')).toBeInTheDocument();
    expect(screen.getAllByTestId('screening-omission-chip')).toHaveLength(1);
    expect(screen.getByTestId('screening-omission-chip')).toHaveTextContent(
      'Screening omitted — small-shift approximation outside its domain',
    );
    expect(screen.queryByText(/Exploratory sensitivity \(total\)/i)).not.toBeInTheDocument();
    expect(screen.getByTestId('top-mechanism-screening')).toHaveTextContent('screening: 1.0 omitted');
    expect(screen.getByTestId('top-mechanisms')).not.toHaveTextContent('1.0e+5');
    expect(screen.getByTestId('top-mechanism-phonon')).toHaveTextContent('phonon: 7.1e+0');
    expect(screen.getByTestId('screening-license-brief')).toHaveTextContent(
      /Screening potential 800 eV is far larger than the 0.049 eV collision energy \(ratio 16,281/,
    );
    expect(screen.getByTestId('screening-license-brief')).toHaveTextContent(
      'does not show screening is absent in a real material',
    );
    expect(screen.getByTestId('peak-enhancement-follows-production')).toHaveTextContent(
      /Peak \(production\): 4.03e\+1/,
    );
  });
});
