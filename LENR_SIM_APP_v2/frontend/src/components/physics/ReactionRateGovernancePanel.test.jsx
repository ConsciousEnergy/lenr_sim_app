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
    expect(screen.getByText(/from 50 timeline samples/)).toBeInTheDocument();
    expect(screen.getByText(/drive 20\.0 kHz over 100\.0 µs simulated, c = 1481 m\/s/)).toBeInTheDocument();
  });

  test('older payloads without inputs still render without the inputs line', () => {
    const { inputs, ...legacy } = KGRP;
    render(<ReactionRateGovernancePanel block={{ rate: RATE, kgrp: legacy }} />);
    expect(screen.getByText(/from decimated timeline samples/)).toBeInTheDocument();
    expect(screen.queryByText(/Inputs: drive/)).not.toBeInTheDocument();
    expect(inputs.sample_count).toBe(50);
  });
});
