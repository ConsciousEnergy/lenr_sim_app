import React from 'react';
import { render, screen, waitFor } from '../tests/test-utils';
import SimulationDetail from './SimulationDetail';
import { analyticsApi } from '../services/analyticsApi';

jest.mock('react-router-dom', () => ({
  ...jest.requireActual('react-router-dom'),
  useParams: () => ({ simulationId: 'exp-missing' }),
  useLocation: () => ({ state: null }),
}));

jest.mock('../services/analyticsApi', () => ({
  analyticsApi: {
    getExperiment: jest.fn(),
  },
}));

describe('SimulationDetail stored run', () => {
  test('loads stored results and keeps missing values missing', async () => {
    analyticsApi.getExperiment.mockResolvedValue({
      id: 'exp-missing',
      name: 'Stored Pd-D',
      status: 'completed',
      material: 'palladium',
      temperature_k: null,
      pressure_bar: null,
      fusion_rate: null,
      created_at: '2026-12-29T00:00:00Z',
      results: {
        quantity_results: {
          execution_id: 'exec-1',
          quantities: {
            reaction_rate: {
              value: null,
              status: 'unavailable',
              unit: 'm^-3 s^-1',
              model_id: 'bare_reference',
            },
          },
        },
      },
    });

    render(<SimulationDetail />);

    await waitFor(() => {
      expect(screen.getByTestId('stored-run-detail')).toBeInTheDocument();
    });
    expect(analyticsApi.getExperiment).toHaveBeenCalledWith('exp-missing');
    expect(screen.getAllByText('unavailable').length).toBeGreaterThanOrEqual(3);
    expect(screen.getByText('bare_reference')).toBeInTheDocument();
    expect(screen.getByText('exec-1')).toBeInTheDocument();
    expect(screen.queryByText(/schematic series/i)).toBeInTheDocument();
  });
});
