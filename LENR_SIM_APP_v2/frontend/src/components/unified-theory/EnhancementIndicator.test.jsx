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

    expect(screen.getAllByText(/Screening approximation unavailable/i).length).toBeGreaterThan(0);
    expect(screen.getByTestId('top-mechanism-screening')).toHaveTextContent('screening: 1.0 omitted');
    expect(screen.getByTestId('top-mechanisms')).not.toHaveTextContent('1.0e+5');
    expect(screen.getByTestId('top-mechanism-phonon')).toHaveTextContent('phonon: 7.1e+0');
    expect(screen.getByTestId('screening-license-brief')).toHaveTextContent(
      /Ue\/E 1.63e\+4 vs license 0.1/,
    );
    expect(screen.getByTestId('screening-license-brief')).toHaveTextContent('omitted_not_licensed');
    expect(screen.getByTestId('peak-enhancement-follows-production')).toHaveTextContent(
      /Peak \(production\): 4.03e\+1/,
    );
  });
});
