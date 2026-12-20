import React from 'react';
import { render, screen, waitFor } from '../../tests/test-utils';
import LiteratureHeatComparisonPanel from './LiteratureHeatComparisonPanel';
import * as fetchMod from './fetchLiteratureHeatComparison';

jest.mock('./fetchLiteratureHeatComparison', () => ({
  fetchLiteratureHeatComparison: jest.fn(),
}));

describe('LiteratureHeatComparisonPanel', () => {
  beforeEach(() => {
    fetchMod.fetchLiteratureHeatComparison.mockResolvedValue(null);
  });

  it('renders Miles two scales, Kasagi pairs, and McKubre seed rows from freeze', async () => {
    render(<LiteratureHeatComparisonPanel />);
    expect(screen.getByTestId('literature-heat-comparison-panel')).toBeInTheDocument();
    expect(screen.getByTestId('literature-heat-comparison-honesty')).toHaveTextContent(
      /not proof/i,
    );
    expect(screen.getByTestId('literature-heat-comparison-kasagi-pairs')).toHaveTextContent(
      'Kasagi discovery-grade pairs: 2',
    );
    expect(screen.getByTestId('literature-heat-comparison-source')).toHaveTextContent(
      'spa_freeze',
    );
    expect(
      screen.getByTestId('literature-heat-board-miles-1993-q-miles-1993'),
    ).toHaveTextContent('seed 1 W');
    expect(
      screen.getByTestId('literature-heat-board-miles-1993-q-miles-1993'),
    ).toHaveTextContent('literature peak 0.52 W');
    expect(
      screen.getByTestId(
        'literature-heat-board-kasagi-nicu-radiant-2026-q-kasagi-nicu-radiant-2026',
      ),
    ).toHaveTextContent('1.1 W ± 0.08 W');
    expect(
      screen.getByTestId(
        'literature-heat-board-mckubre-sri-p13-p14-1992-pairing-mckubre-sri-p13-p14-1992',
      ),
    ).toHaveTextContent('sigma_q_absent');
    await waitFor(() => {
      expect(fetchMod.fetchLiteratureHeatComparison).toHaveBeenCalled();
    });
  });
});
