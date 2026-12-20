import React from 'react';
import { render, screen } from '../../tests/test-utils';
import LiteratureHeatComparison, {
  resolveLiteratureHeatComparison,
} from './LiteratureHeatComparison';
import {
  LITERATURE_HEAT_COMPARISON_FREEZE,
  associationFromHistoryRow,
} from '../analytics/literatureHeatComparisonFreeze';

describe('LiteratureHeatComparison', () => {
  it('shows Miles seed and literature peak as two scales beside model watts', () => {
    const comparison = resolveLiteratureHeatComparison({
      literatureId: 'miles-1993',
    });
    render(
      <LiteratureHeatComparison
        comparison={comparison}
        modelWatts={1.2e-18}
        testIdPrefix="lit-heat"
      />,
    );
    expect(screen.getByTestId('lit-heat-model-watts')).toHaveTextContent('1.20e-18 W');
    expect(screen.getByTestId('lit-heat-q-miles-1993')).toHaveTextContent('seed 1 W');
    expect(screen.getByTestId('lit-heat-q-miles-1993')).toHaveTextContent(
      'literature peak 0.52 W',
    );
    expect(screen.getByTestId('lit-heat-moe-miles-1993')).toHaveTextContent(
      'literature_reported_instrument_precision',
    );
    expect(screen.getByTestId('lit-heat-pairing-miles-1993')).toHaveTextContent(
      'unverified',
    );
    expect(screen.getByTestId('lit-heat-honesty')).toHaveTextContent(
      /not the literature wattage/i,
    );
  });

  it('shows both Kasagi discovery-grade calorimetry pairs', () => {
    const comparison = resolveLiteratureHeatComparison({
      hostMaterial: 'nickel',
      reactant: 'hydrogen',
      radiant: true,
    });
    render(
      <LiteratureHeatComparison comparison={comparison} modelWatts={0} />,
    );
    expect(screen.getByTestId('literature-heat-comparison-q-kasagi-nicu-radiant-2026'))
      .toHaveTextContent('1.1 W ± 0.08 W');
    expect(screen.getByTestId('literature-heat-comparison-q-kasagi-ni-radiant-2026'))
      .toHaveTextContent('0.9 W ± 0.08 W');
    expect(
      screen.getByTestId('literature-heat-comparison-kasagi-pair-kasagi-nicu-radiant-2026'),
    ).toHaveTextContent(/analytics flag/);
    expect(LITERATURE_HEAT_COMPARISON_FREEZE.n_discovery_grade_calorimetry_pairs).toBe(2);
  });

  it('does not invent McKubre sigma_Q and labels seed-scale watts', () => {
    const comparison = resolveLiteratureHeatComparison({
      literatureId: 'mckubre-sri-p13-p14-1992',
    });
    render(<LiteratureHeatComparison comparison={comparison} compact />);
    expect(screen.getByTestId('literature-heat-comparison-q-mckubre-sri-p13-p14-1992'))
      .toHaveTextContent(/seed-scale, not a measurement/);
    expect(screen.getByTestId('literature-heat-comparison-pairing-mckubre-sri-p13-p14-1992'))
      .toHaveTextContent('sigma_q_absent');
    expect(comparison.rows.every((row) => row.sigma_q_w == null)).toBe(true);
  });

  it('associates history cells from host, reactant, and radiant flags', () => {
    const pdD = resolveLiteratureHeatComparison(
      associationFromHistoryRow({
        material: 'Palladium',
        parameters: { reactant: 'deuterium' },
      }),
    );
    expect(pdD.rows.map((row) => row.literature_id)).toEqual([
      'miles-1993',
      'mckubre-sri-p13-p14-1992',
      'mckubre-high-loading-1998',
    ]);
    const radiant = resolveLiteratureHeatComparison(
      associationFromHistoryRow({
        material: 'Graphite',
        parameters: { reactant: 'hydrogen', radiant_calorimetry: true },
      }),
    );
    expect(radiant.rows.map((row) => row.literature_id)).toEqual([
      'kasagi-nicu-radiant-2026',
      'kasagi-ni-radiant-2026',
    ]);
    const theoryPdD = resolveLiteratureHeatComparison(
      associationFromHistoryRow({
        material: 'Palladium',
        parameters: { material_system: 'palladium_deuterium' },
      }),
    );
    expect(theoryPdD.families).toEqual(['miles', 'mckubre']);
  });

  it('returns null when the cell is not associated', () => {
    expect(
      resolveLiteratureHeatComparison({ literatureId: 'berlinguette-arpa-e-2019' }),
    ).toBeNull();
    const { container } = render(
      <LiteratureHeatComparison comparison={null} modelWatts={0} />,
    );
    expect(container).toBeEmptyDOMElement();
  });
});
