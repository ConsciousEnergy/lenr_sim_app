import React from 'react';
import { fireEvent, render, screen, waitFor } from '../../tests/test-utils';
import ConsistencyCalculatorPanel from './ConsistencyCalculatorPanel';
import { api } from '../../api/client';

jest.mock('../../api/client', () => ({
  api: {
    get: jest.fn(),
    post: jest.fn(),
  },
}));

const CHANNELS = {
  channels: [
    {
      channel_id: 'dd_he4_23p85_mev_account',
      label: 'Hypothetical D + D → ⁴He energy account',
      q_MeV: 23.85,
      recommended_sink: 'lattice_or_third_body',
      claim_tier: 'established_reference',
      products: { He4: 1 },
    },
    {
      channel_id: 'dd_n_he3',
      label: 'D(d,n)³He neutron branch',
      q_MeV: 3.269,
      recommended_sink: 'neutron_escape',
      claim_tier: 'established_reference',
      products: { n: 1, He3: 1 },
    },
  ],
};

const SECTION4 = {
  deposited_fraction: 1,
  deposited_fraction_label: 'Named full-deposition case for reproducing Review 03 §4; not a calculator default.',
  q_MeV: 23.85,
  energy_momentum_sink: 'lattice_or_third_body',
  rows: [
    { power_W: 0.001, required_event_rate_s: 2.62e8, produced_he4_per_day: 2.26e13 },
    { power_W: 1, required_event_rate_s: 2.62e11, produced_he4_per_day: 2.26e16 },
  ],
};

describe('ConsistencyCalculatorPanel', () => {
  beforeEach(() => {
    api.get.mockImplementation((url) => {
      if (url.endsWith('/channels')) return Promise.resolve(CHANNELS);
      return Promise.resolve(SECTION4);
    });
    api.post.mockResolvedValue({
      mode: 'inverse',
      output_kind: 'conditional_requirement',
      channel_id: 'dd_he4_23p85_mev_account',
      q_MeV: 23.85,
      q_J: 3.8212e-12,
      energy_momentum_sink: 'host_lattice',
      deposited_fraction: 0.5,
      required_event_rate_s: 5.24e11,
      produced_he4_per_day: 4.52e16,
      notes: 'Conditional requirement. Not a predicted yield.',
    });
  });

  test('shows the §4 table and requires ε before compute', async () => {
    render(<ConsistencyCalculatorPanel />);
    expect(await screen.findByTestId('cc-section4-table')).toBeInTheDocument();
    expect(screen.getByTestId('cc-section4-rate-1')).toHaveTextContent(/2\.62e\+11/i);
    expect(screen.getByTestId('cc-epsilon-chip')).toHaveTextContent(/no default/i);
    expect(screen.getByTestId('cc-compute')).toBeDisabled();
    fireEvent.change(screen.getByTestId('cc-sink'), { target: { value: 'host_lattice' } });
    expect(screen.getByTestId('cc-compute')).toBeDisabled();
    fireEvent.change(screen.getByTestId('cc-epsilon'), { target: { value: '0.5' } });
    expect(screen.getByTestId('cc-compute')).not.toBeDisabled();
  });

  test('posts explicit ε and labels the result a conditional requirement', async () => {
    render(<ConsistencyCalculatorPanel />);
    await screen.findByTestId('cc-section4-table');
    fireEvent.change(screen.getByTestId('cc-epsilon'), { target: { value: '0.5' } });
    fireEvent.change(screen.getByTestId('cc-sink'), { target: { value: 'host_lattice' } });
    fireEvent.click(screen.getByTestId('cc-compute'));
    await waitFor(() => expect(api.post).toHaveBeenCalled());
    expect(api.post.mock.calls[0][1].deposited_fraction).toBe(0.5);
    expect(await screen.findByTestId('cc-result-rate')).toHaveTextContent(/5\.24\d*e\+11/);
    expect(screen.getByTestId('cc-result')).toHaveTextContent(/Conditional requirement/i);
    expect(screen.getByTestId('cc-yield-chip')).toHaveTextContent(/not a predicted yield/i);
  });

  test('marks the displayed answer stale when inputs change', async () => {
    render(<ConsistencyCalculatorPanel />);
    await screen.findByTestId('cc-section4-table');
    fireEvent.change(screen.getByTestId('cc-epsilon'), { target: { value: '0.5' } });
    fireEvent.change(screen.getByTestId('cc-sink'), { target: { value: 'host_lattice' } });
    fireEvent.click(screen.getByTestId('cc-compute'));
    await screen.findByTestId('cc-assumptions-used');
    fireEvent.change(screen.getByTestId('cc-power'), { target: { value: '2' } });
    expect(screen.getByTestId('cc-inputs-stale')).toBeInTheDocument();
    expect(screen.getByTestId('cc-assumptions-used')).toHaveTextContent(/stale/i);
  });
});
