/**
 * Review 03 M06 — KG-RP locking is shown as a separate scenario with its own inputs.
 */
import React from 'react';
import { render, screen } from '../../tests/test-utils';
import ReactionRateGovernancePanel from './ReactionRateGovernancePanel';

const RATE = { rate_per_m3_s: 1e-30, mode: 'two_body', claim_tier: 'established_reference', collective_factor: 1 };

const KGRP = {
  locking_ratio: 0.49,
  nearest_integer_harmonic: 0,
  detuning: 1,
  is_locked: false,
  compression_invariant: 1.3,
  mach_invariant: 0.0079,
  claim_tier: 'speculative_exploratory',
  inputs: {
    drive_frequency_hz: 20000,
    simulated_duration_s: 1e-4,
    sound_speed_m_s: 1481,
    sample_count: 50,
  },
};

describe('ReactionRateGovernancePanel KG-RP block', () => {
  test('labels KG-RP as a separate scenario and lists its inputs', () => {
    render(<ReactionRateGovernancePanel block={{ rate: RATE, kgrp: KGRP }} />);
    expect(screen.getByText(/KG-RP harmonic locking \(separate scenario\)/)).toBeInTheDocument();
    expect(screen.getByText(/not the main solver's extrema/)).toBeInTheDocument();
    expect(screen.getByText(/sampled maximum \/ sampled minimum/)).toBeInTheDocument();
    expect(screen.getByText(/50 timeline samples/)).toBeInTheDocument();
    expect(screen.getByTestId('kgrp-phase-lock-status')).toHaveTextContent(
      /Insufficient evidence for phase locking/,
    );
    expect(screen.getByText(/drive 20\.0 kHz over 100\.0 µs simulated, c = 1481 m\/s/)).toBeInTheDocument();
  });

  test('older payloads without inputs still render without the inputs line', () => {
    const { inputs, ...legacy } = KGRP;
    render(<ReactionRateGovernancePanel block={{ rate: RATE, kgrp: legacy }} />);
    expect(screen.getByText(/sampled maximum \/ sampled minimum/)).toBeInTheDocument();
    expect(screen.getByText(/decimated timeline samples/)).toBeInTheDocument();
    expect(screen.queryByText(/Inputs: drive/)).not.toBeInTheDocument();
    expect(inputs.sample_count).toBe(50);
  });
});

describe('ReactionRateGovernancePanel rate_status (Review 03 P0-02)', () => {
  test('an unsupported channel is labelled not computed, not shown as a zero estimate', () => {
    const rate = {
      ...RATE,
      rate_per_m3_s: 0,
      rate_status: 'unsupported_channel',
      reaction: { reaction_id: 'p(p,e+nu)d' },
    };
    const uncertainty = { status: 'unavailable', reason: 'unsupported_channel', interval_kind: 'unavailable' };
    render(<ReactionRateGovernancePanel block={{ rate, uncertainty }} />);
    expect(screen.getByTestId('rate-not-computed')).toHaveTextContent(
      'Rate not computed: unsupported_channel for p(p,e+nu)d'
    );
    expect(screen.queryByText(/Point estimate/)).not.toBeInTheDocument();
    expect(screen.getByText('Uncertainty unavailable: unsupported_channel')).toBeInTheDocument();
    expect(screen.queryByText(/90% interval/)).not.toBeInTheDocument();
  });

  test('computed and legacy payloads keep the point estimate', () => {
    render(<ReactionRateGovernancePanel block={{ rate: { ...RATE, rate_status: 'computed' } }} />);
    expect(screen.getByText(/Point estimate/)).toBeInTheDocument();
    expect(screen.queryByTestId('rate-not-computed')).not.toBeInTheDocument();
  });
});

describe('ReactionRateGovernancePanel model identity (Review 03 P0-01)', () => {
  const POINT_ID = 'rate-model-v1|two_body|d(d,p)t|single_energy_kT_proxy|screening=none|factors=composed_enhancement';
  const SHIFT_ID = 'rate-model-v1|two_body|d(d,p)t|single_energy_kT_proxy|screening=constant_energy_shift|factors=none';
  const CI = { p05: 1, p25: 2, p50: 3, p75: 4, p95: 5 };
  const point = {
    ...RATE,
    rate_per_m3_s: 0,
    rate_status: 'computed',
    model_id: POINT_ID,
    model: { scenario_class: 'enhanced_scenario' },
    provenance: { log10_rate_per_m3_s: -2343.94, rate_value_status: 'underflow' },
  };

  test('an underflowing point shows its log10 rate, model ID and scenario class', () => {
    render(<ReactionRateGovernancePanel block={{ rate: point }} />);
    expect(screen.getByText(/\(enhanced scenario\)/)).toBeInTheDocument();
    expect(screen.getByTestId('rate-underflow')).toHaveTextContent('log₁₀ rate = -2343.9');
    expect(screen.getByText(POINT_ID)).toBeInTheDocument();
  });

  test('two-body default UQ explains that no case-specific priors exist', () => {
    const uncertainty = {
      status: 'unavailable',
      reason: 'no_case_specific_priors',
      interval_kind: 'unavailable',
      model_id: POINT_ID,
    };
    render(<ReactionRateGovernancePanel block={{ rate: point, uncertainty }} />);
    expect(
      screen.getByText('Uncertainty not run: no case-specific priors for this model')
    ).toBeInTheDocument();
    expect(screen.queryByText(/90% interval/)).not.toBeInTheDocument();
  });

  test('an interval with the point model ID renders under the point', () => {
    const uncertainty = {
      status: 'computed',
      interval_kind: 'prior_predictive',
      credible_interval: CI,
      log10_credible_interval: { p05: 0, p25: 0.3, p50: 0.5, p75: 0.6, p95: 0.7 },
      model_id: POINT_ID,
      n_samples: 64,
      seed: 7,
      scenario: { label: 'Composed enhancement band' },
      point_outside_prior_support: ['enhancement'],
    };
    render(<ReactionRateGovernancePanel block={{ rate: point, uncertainty }} />);
    expect(screen.getByText(/Composed enhancement band/)).toBeInTheDocument();
    expect(screen.getByText(/^90% interval/)).toBeInTheDocument();
    expect(screen.getByText(/log₁₀ 90% interval: 0\.0/)).toBeInTheDocument();
    expect(screen.getByTestId('point-outside-support')).toHaveTextContent(
      "The point's enhancement lies outside this scenario's prior support"
    );
    expect(screen.queryByTestId('interval-withheld')).not.toBeInTheDocument();
  });

  test('an interval for a different or unknown model is withheld', () => {
    const stale = { status: 'computed', interval_kind: 'prior_predictive', credible_interval: CI, model_id: SHIFT_ID };
    const { unmount } = render(<ReactionRateGovernancePanel block={{ rate: point, uncertainty: stale }} />);
    expect(screen.getByTestId('interval-withheld')).toBeInTheDocument();
    expect(screen.queryByText(/^90% interval/)).not.toBeInTheDocument();
    unmount();

    const legacy = { interval_kind: 'prior_predictive', credible_interval: CI };
    render(<ReactionRateGovernancePanel block={{ rate: RATE, uncertainty: legacy }} />);
    expect(screen.getByTestId('interval-withheld')).toBeInTheDocument();
  });

  test('an exploratory scenario is shown separately as a different model', () => {
    const uncertainty = {
      status: 'unavailable',
      reason: 'scenario_model_differs_from_point',
      interval_kind: 'unavailable',
      model_id: POINT_ID,
    };
    const exploratory = {
      status: 'computed',
      credible_interval: CI,
      model_id: SHIFT_ID,
      scenario_id: 'two_body_screening_shift_scan_v1',
      scenario: { label: 'Screening shift scan' },
      claim_tier: 'speculative_exploratory',
    };
    render(
      <ReactionRateGovernancePanel block={{ rate: point, uncertainty, exploratory_uncertainty: exploratory }} />
    );
    expect(screen.getByText(/requested scenario evaluates a different model/)).toBeInTheDocument();
    const section = screen.getByTestId('exploratory-uncertainty');
    expect(section).toHaveTextContent('different model from the point: Screening shift scan');
    expect(section).toHaveTextContent(SHIFT_ID);
  });

  test('a scenario with no valid draw shows no interval (Review 03 P1-07)', () => {
    const uncertainty = {
      status: 'unavailable',
      reason: 'no_valid_draws',
      interval_kind: 'unavailable',
      counts: { attempted: 64, valid: 0, excluded: 64 },
    };
    render(<ReactionRateGovernancePanel block={{ rate: point, uncertainty }} />);
    expect(screen.getByText('Uncertainty unavailable: no draw produced a valid rate')).toBeInTheDocument();
    expect(screen.queryByText(/90% interval/)).not.toBeInTheDocument();
  });

  test('a computed interval shows counts, prior-only beside weighted, ESS and correlation label', () => {
    const uncertainty = {
      status: 'computed',
      interval_kind: 'posterior_credible',
      credible_interval: CI,
      prior_credible_interval: { p05: 10, p25: 20, p50: 30, p75: 40, p95: 50 },
      prior_log10_credible_interval: { p05: 1, p25: 1.3, p50: 1.5, p75: 1.6, p95: 1.7 },
      model_id: POINT_ID,
      n_samples: 256,
      seed: 12345,
      counts: { attempted: 256, valid: 250, excluded: 6, out_of_domain: 12 },
      likelihood: { status: 'applied', effective_sample_size: 10.64, incompatible_data: false },
      log_rate_correlation: { scores: { fusion_probability: 0.7, cluster_lifetime_s: 0.3 } },
      sensitivity: { fusion_probability: 0.7, cluster_lifetime_s: 0.3 },
    };
    render(<ReactionRateGovernancePanel block={{ rate: point, uncertainty }} />);
    expect(screen.getByText(/^Posterior credible interval/)).toBeInTheDocument();
    expect(screen.getByTestId('uq-counts')).toHaveTextContent(
      'Draws: 250 valid of 256 attempted (6 excluded; 12 outside the declared domain (kept))'
    );
    const likelihood = screen.getByTestId('uq-likelihood');
    expect(likelihood).toHaveTextContent('Prior-only 90% interval: 1.00e+1 – 5.00e+1');
    expect(likelihood).toHaveTextContent('Effective sample size 10.6');
    expect(screen.getByTestId('uq-correlation')).toHaveTextContent(
      'Inputs most correlated with log₁₀ rate (not Sobol indices)'
    );
    expect(screen.queryByText(/Dominant uncertainty drivers/)).not.toBeInTheDocument();
  });

  test('an incompatible band is flagged and unchecked domains are said to be unchecked', () => {
    const uncertainty = {
      status: 'computed',
      interval_kind: 'predictive',
      credible_interval: CI,
      prior_credible_interval: CI,
      model_id: POINT_ID,
      counts: { attempted: 32, valid: 32, excluded: 0, out_of_domain: null },
      likelihood: { status: 'applied', effective_sample_size: 1.2, incompatible_data: true },
    };
    render(<ReactionRateGovernancePanel block={{ rate: point, uncertainty }} />);
    expect(screen.getByTestId('uq-counts')).toHaveTextContent('domain not checked for this model');
    expect(screen.getByTestId('uq-likelihood')).toHaveTextContent(
      'Band incompatible with the prior draws: the interval above is prior-only'
    );
    expect(screen.getByText(/^Prior predictive interval/)).toBeInTheDocument();
  });

  test('a scenario rejected by the rate-factor DAG shows no interval', () => {
    const uncertainty = { status: 'unavailable', reason: 'duplicated_factor', interval_kind: 'unavailable' };
    const exploratory = { status: 'rejected', reason: 'duplicated_factor', scenario_id: 'two_body_broad_scan_legacy_v1' };
    render(
      <ReactionRateGovernancePanel block={{ rate: point, uncertainty, exploratory_uncertainty: exploratory }} />
    );
    expect(screen.getByText(/counts the same mechanism twice/)).toBeInTheDocument();
    expect(screen.getByTestId('exploratory-uncertainty')).toHaveTextContent(
      'Exploratory scenario rejected (duplicated_factor): two_body_broad_scan_legacy_v1'
    );
    expect(screen.queryByText(/90% interval/)).not.toBeInTheDocument();
  });
});
