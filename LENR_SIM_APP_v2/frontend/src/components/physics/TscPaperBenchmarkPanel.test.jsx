import React from 'react';
import { fireEvent, render, screen, waitFor } from '../../tests/test-utils';
import TscPaperBenchmarkPanel from './TscPaperBenchmarkPanel';
import { api } from '../../api/client';

jest.mock('../../api/client', () => ({
  api: {
    get: jest.fn(),
    post: jest.fn(),
  },
}));

const PAYLOAD = {
  title: 'Paper benchmark — Takahashi TSC',
  claim_tier: 'speculative_exploratory',
  default_force_mode: 'listing_faithful',
  listing_faithful_chip: 'as published; see corrected mode',
  chips: [
    'Paper model estimate — not a measurement',
    'Formation rate unconstrained',
    'Does not affect scoring or EQ-OPEN',
  ],
  formation: {
    rate_status: 'not_computable',
    notes: 'Formation rate unconstrained.',
  },
  langevin: {
    land_policy: (
      'Diadon chose to land the Langevin benchmark with tolerance misses recorded, not retuned. '
      + 'This Langevin table includes both force modes, listing_faithful and gradient_consistent. '
      + 'Listing-faithful new-face time, muonic length, and D3+ length miss the agreed ±5% / ±2%. '
      + 'All four gradient_consistent rows are recorded misses. EQPET comparisons stay in their own table.'
    ),
    mismatches: [
      {
        id: 'listing_faithful_new_face_vs_jcf14_3p6fs',
        paper_value: 3.6,
        computed: 2.809,
        status_label: 'recorded miss — not a successful reproduction',
        successful_reproduction: false,
      },
    ],
  },
  eqpet: {
    mismatches: [
      {
        id: 'printed_ddee_token_vs_plan_minus_259',
        paper_value: '-2.59E+02',
        computed: -258.765,
        matched_within_2pct: true,
        status_label: 'within the benchmark\'s 2% comparison band — still a paper model estimate',
        successful_reproduction: false,
      },
    ],
  },
  trajectories: {
    listing_faithful: {
      old: {
        label: 'Vs1(2,2), Nf=6',
        to_20_fm_fs: 1.45,
        status: 'jumped_through_floor',
        rows: [{ t_fs: 0.1, rdd_pm: 74, ed_kev: 0.01 }, { t_fs: 1.45, rdd_pm: 0.02, ed_kev: 10 }],
      },
      new: {
        label: 'Vs1(1,1), Nf=4',
        to_20_fm_fs: 2.809,
        status: 'jumped_through_floor',
        rows: [{ t_fs: 0.1, rdd_pm: 74, ed_kev: 0.01 }, { t_fs: 2.81, rdd_pm: 0.02, ed_kev: 8 }],
      },
    },
    gradient_consistent: {
      old: { label: 'old', rows: [{ t_fs: 0.1, rdd_pm: 70, ed_kev: 0.02 }] },
      new: { label: 'new', rows: [{ t_fs: 0.1, rdd_pm: 70, ed_kev: 0.02 }] },
    },
  },
};

describe('TscPaperBenchmarkPanel', () => {
  beforeEach(() => {
    api.get.mockResolvedValue(PAYLOAD);
    api.post.mockImplementation((url, body) => {
      if (url.endsWith('/formation')) {
        return Promise.resolve({
          rate_status: 'model_estimate',
          rate_per_m3_s: body.q_tsc_m3_s * body.per_cluster_yield,
          notes: 'R = Q_tsc · η',
        });
      }
      return Promise.resolve({
        required_formation_rate_s: 1.311e11,
        q_MeV: 47.6,
        predicted_yield: false,
      });
    });
  });

  test('shows honesty chips, both faces, recorded misses, and an empty Q_tsc', async () => {
    render(<TscPaperBenchmarkPanel />);
    expect(await screen.findByRole('heading', { name: /Paper benchmark — Takahashi TSC/i })).toBeInTheDocument();
    expect(screen.getByText('Paper model estimate — not a measurement')).toBeInTheDocument();
    expect(screen.getByText('Formation rate unconstrained')).toBeInTheDocument();
    expect(screen.getByText('Does not affect scoring or EQ-OPEN')).toBeInTheDocument();
    expect(screen.getByTestId('tsc-face-old-rdd')).toBeInTheDocument();
    expect(screen.getByTestId('tsc-face-new-ed')).toBeInTheDocument();
    expect(screen.getByTestId('tsc-langevin-misses-listing_faithful_new_face_vs_jcf14_3p6fs'))
      .toHaveTextContent(/recorded miss/i);
    expect(screen.getByTestId('tsc-land-policy')).toHaveTextContent(/both force modes/i);
    expect(screen.getByTestId('tsc-land-policy')).toHaveTextContent(/EQPET comparisons stay in their own table/i);
    expect(screen.getByTestId('tsc-eqpet-misses-printed_ddee_token_vs_plan_minus_259'))
      .toHaveTextContent(/paper model estimate/i);
    expect(screen.getByTestId('tsc-eqpet-misses-printed_ddee_token_vs_plan_minus_259'))
      .not.toHaveTextContent(/recorded miss/i);
    expect(screen.getByTestId('tsc-q-tsc')).toHaveValue('');
    expect(screen.getByTestId('tsc-formation-compute')).toBeDisabled();
    expect(screen.getByTestId('tsc-required-compute')).toBeDisabled();
    expect(screen.getByTestId('tsc-formation-status')).toHaveTextContent(/not_computable/);
  });

  test('posts supplied Q_tsc and required-rate inputs with no silent defaults', async () => {
    render(<TscPaperBenchmarkPanel />);
    await screen.findByTestId('tsc-paper-benchmark-panel');
    fireEvent.change(screen.getByTestId('tsc-q-tsc'), { target: { value: '1e20' } });
    fireEvent.change(screen.getByTestId('tsc-eta'), { target: { value: '1' } });
    fireEvent.click(screen.getByTestId('tsc-formation-compute'));
    await waitFor(() => expect(api.post).toHaveBeenCalled());
    expect(api.post.mock.calls[0][1].q_tsc_m3_s).toBe(1e20);
    fireEvent.change(screen.getByTestId('tsc-power'), { target: { value: '1' } });
    fireEvent.change(screen.getByTestId('tsc-epsilon'), { target: { value: '1' } });
    fireEvent.change(screen.getByTestId('tsc-sink'), { target: { value: 'host_lattice' } });
    fireEvent.click(screen.getByTestId('tsc-required-compute'));
    expect(await screen.findByTestId('tsc-required-result')).toHaveTextContent(/1\.311e\+11/);
    expect(screen.getByTestId('tsc-required-result')).toHaveTextContent(/not a predicted yield/i);
  });
});
