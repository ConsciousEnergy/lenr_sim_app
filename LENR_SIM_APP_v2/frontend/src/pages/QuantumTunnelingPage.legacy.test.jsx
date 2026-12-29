import React from 'react';
import { render, screen } from '../tests/test-utils';
import QuantumTunnelingPage from './QuantumTunnelingPage';

jest.mock('../components/visualization/QuantumTunnelingVisualizer', () => {
  const MockReact = require('react');
  return function MockVisualizer({ onProbabilityCalculated }) {
    MockReact.useEffect(() => {
      onProbabilityCalculated(1e-20);
    }, [onProbabilityCalculated]);
    return MockReact.createElement('div', { 'data-testid': 'mock-tunneling-visualizer' });
  };
});

describe('QuantumTunnelingPage legacy isolation', () => {
  test('labels the route as legacy and does not show the client temperature factor', async () => {
    render(<QuantumTunnelingPage />);

    expect(screen.getByTestId('quantum-legacy-isolation-banner')).toHaveTextContent(
      /excluded from canonical saves, ranking, and evidence/i,
    );
    expect(await screen.findByTestId('quantum-visualization-ratio')).toBeInTheDocument();
    expect(screen.queryByText(/Temperature:/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/Total:/i)).not.toBeInTheDocument();
  });
});
