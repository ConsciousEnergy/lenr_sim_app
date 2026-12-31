import React from 'react';
import { render, screen, waitFor } from '../../tests/test-utils';
import HoldoutStatusBoardPanel from './HoldoutStatusBoardPanel';
import * as fetchMod from './fetchHoldoutStatusBoard';
import { HOLDOUT_STATUS_BOARD_FREEZE } from './holdoutStatusBoardFreeze';

jest.mock('./fetchHoldoutStatusBoard', () => ({
  fetchHoldoutStatusBoard: jest.fn(),
}));

describe('HoldoutStatusBoardPanel', () => {
  beforeEach(() => {
    fetchMod.fetchHoldoutStatusBoard.mockResolvedValue(null);
  });

  it('renders all 19 frozen rows with partition, typed status, and verdict', async () => {
    render(<HoldoutStatusBoardPanel />);
    expect(screen.getByTestId('holdout-status-board-panel')).toBeInTheDocument();
    expect(screen.getByTestId('holdout-status-board-verdict')).toHaveTextContent(
      'insufficient_holdout_data',
    );
    expect(screen.getByTestId('holdout-status-board-computable')).toHaveTextContent(
      'computable holdout: 0',
    );
    expect(screen.getByTestId('holdout-status-board-n-rows')).toHaveTextContent('rows: 19');
    expect(screen.getByTestId('holdout-status-board-n-studies')).toHaveTextContent(
      'holdout studies: 4',
    );
    expect(screen.getByTestId('holdout-status-board-source')).toHaveTextContent('spa_freeze');
    expect(screen.getByTestId('holdout-status-board-honesty')).toHaveTextContent(
      /not a null result about nature/i,
    );
    expect(screen.getByTestId('holdout-status-board-honesty')).toHaveTextContent(
      /not a positive LENR result/i,
    );
    expect(HOLDOUT_STATUS_BOARD_FREEZE.rows).toHaveLength(19);
    HOLDOUT_STATUS_BOARD_FREEZE.rows.forEach((row) => {
      expect(
        screen.getByTestId(`holdout-status-board-row-${row.literature_id}`),
      ).toBeInTheDocument();
      expect(
        screen.getByTestId(`holdout-status-board-partition-${row.literature_id}`),
      ).toHaveTextContent(row.partition);
      expect(
        screen.getByTestId(`holdout-status-board-status-${row.literature_id}`),
      ).toHaveTextContent(row.residual_status);
    });
    expect(
      screen.getByTestId('holdout-status-board-partition-fleischmann-pons-1989'),
    ).toHaveTextContent('holdout');
    expect(
      screen.getByTestId('holdout-status-board-status-berlinguette-arpa-e-2019'),
    ).toHaveTextContent('seed_scale_q_not_a_measurement');
    expect(screen.getByTestId('holdout-status-board-used-miles-1993')).toHaveTextContent(
      'holdout verdict: no',
    );
    await waitFor(() => {
      expect(fetchMod.fetchHoldoutStatusBoard).toHaveBeenCalled();
    });
  });

  it('hydrates from live API when honest payload returns', async () => {
    fetchMod.fetchHoldoutStatusBoard.mockResolvedValue({
      ...HOLDOUT_STATUS_BOARD_FREEZE,
      live_endpoint: 'GET /api/analytics/holdout-status-board',
    });
    render(<HoldoutStatusBoardPanel />);
    await waitFor(() => {
      expect(screen.getByTestId('holdout-status-board-source')).toHaveTextContent(
        'live_api',
      );
    });
    expect(screen.getByTestId('holdout-status-board-verdict')).toHaveTextContent(
      'insufficient_holdout_data',
    );
  });
});
