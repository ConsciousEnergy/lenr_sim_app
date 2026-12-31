import React from 'react';
import { render, screen } from '../tests/test-utils';
import FusionSimulationPage from './FusionSimulationPage';

jest.mock('../components/visualizations/FusionVisualization', () => {
  return function MockFusionVisualization() {
    return <div data-testid="mock-fusion-viz" />;
  };
});

describe('FusionSimulationPage legacy isolation', () => {
  test('does not offer a canonical Analytics save', async () => {
    render(<FusionSimulationPage />);

    expect(await screen.findByText(/excluded from canonical/i)).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /save to analytics/i })).not.toBeInTheDocument();
  });
});
