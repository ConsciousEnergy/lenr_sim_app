/**
 * HIP-03 Laboratory Experiments hub honesty + surface tests.
 */
import React from 'react';
import { render, screen } from '../tests/test-utils';
import LaboratoryExperimentsPage from './LaboratoryExperimentsPage';
import { NEXT_LAB_MOE_TARGETS, OPEN_EQ_IDS } from '../config/unifiedTheoryScienceEvidence';

jest.mock('../analytics/events', () => ({
  track: { docsViewed: jest.fn() },
}));

jest.mock('../api/client', () => ({
  apiClient: {
    get: jest.fn(() =>
      Promise.resolve({
        data: {
          lenr_proved: false,
          closes_eq_open: false,
          completeness: { complete: true },
          record_template: { schema: 'lab-protocol-freeze-v1' },
          rows: [
            {
              id: 'COV-HEHEAT',
              observable: 'q_mev_per_he4',
              status: 'partial',
              unit: 'MeV',
              assessment: {
                decision_rule: { kind: 'equivalence_band', boundary_operator: 'outside_closed_band' },
                model_uncertainty: { standard_uncertainty: null },
                measurement_uncertainty: { label: 'missing' },
                assumptions: ['retention caveat'],
                recommendation: {
                  threshold_value: { lo: 20, hi: 28 },
                  withheld_reason: null,
                  decision_rule: { kind: 'equivalence_band', boundary_operator: 'outside_closed_band' },
                },
              },
            },
          ],
        },
      }),
    ),
  },
}));

describe('LaboratoryExperimentsPage (HIP-03)', () => {
  test('renders first-class hub with honesty locks', () => {
    render(<LaboratoryExperimentsPage />);
    expect(screen.getByTestId('lab-experiments-page')).toBeInTheDocument();
    expect(screen.getByTestId('lab-experiments-title')).toHaveTextContent(
      /Laboratory Experiments/i,
    );
    const chips = screen.getByTestId('lab-experiments-honesty-chips');
    OPEN_EQ_IDS.forEach((id) => {
      expect(chips).toHaveTextContent(new RegExp(`${id}: OPEN`));
    });
    const details = screen.getByTestId('lab-experiments-header-details');
    expect(details).toHaveTextContent(/lenr_proved: false/i);
    expect(details).toHaveTextContent(/ask met ≠ discharge/i);
    expect(details).toHaveTextContent(/refuse fabricated σ_Q/i);
    expect(screen.getAllByText(/not laboratory measurements/i).length).toBeGreaterThan(0);
    expect(screen.queryByText(/lenr_proved:\s*true/i)).not.toBeInTheDocument();
    expect(screen.queryByText(/EQ-OPEN-[A-Z]+-01: CLOSED/)).not.toBeInTheDocument();
  });

  test('leads the corpus hub in plain language while keeping counts and OPEN', () => {
    render(<LaboratoryExperimentsPage />);
    const hub = screen.getByTestId('lab-experiments-corpus-hub');
    const lead = screen.getByTestId('lab-experiments-corpus-lead');
    expect(lead).toHaveTextContent(
      /2 of 26 calorimetry records currently pair a published heat measurement/i,
    );
    expect(lead).toHaveTextContent(/Kasagi NiCu and the Kasagi nickel control/i);
    expect(lead).toHaveTextContent(/Miles, Celani, and De Ninno remain exploratory/i);
    expect(lead).toHaveTextContent(
      /does not invent a discovery-grade uncertainty for Iwamura, Mizuno, Arata, or Celani/i,
    );
    expect(lead).toHaveTextContent(/All five open questions remain OPEN/i);
    expect(lead).not.toHaveTextContent(/Cite-gated discovery/i);
    expect(lead).not.toHaveTextContent(/EQ_OPEN_RUNWAY/);
    expect(screen.getByTestId('lab-experiments-corpus-count')).toHaveTextContent(
      'Pairing count: 2/26',
    );
    expect(screen.getByTestId('lab-experiments-corpus-status')).toHaveTextContent(
      'Status: OPEN',
    );
    expect(hub).toHaveTextContent(/not laboratory measurements/i);
  });

  test('surfaces NEXT_LAB checklist for all five asks', () => {
    render(<LaboratoryExperimentsPage />);
    expect(screen.getByTestId('lab-hub-next-lab-panel')).toBeInTheDocument();
    NEXT_LAB_MOE_TARGETS.forEach((row) => {
      expect(screen.getByTestId(`lab-hub-next-lab-row-${row.id}`)).toBeInTheDocument();
      expect(screen.getByTestId(`lab-hub-next-lab-status-${row.id}`)).toHaveTextContent(
        'blocked_awaiting_lab',
      );
      expect(screen.getByTestId(`lab-hub-next-lab-acceptance-${row.id}`)).toBeInTheDocument();
      expect(screen.getByTestId(`lab-hub-next-lab-still-open-${row.id}`)).toBeInTheDocument();
    });
  });

  test('includes discharge walkthrough Affirmative / Falsification / Does-not-count', () => {
    render(<LaboratoryExperimentsPage />);
    expect(screen.getByTestId('lab-hub-discharge-panel')).toBeInTheDocument();
    expect(screen.getByTestId('lab-hub-discharge-affirmative-EQ-OPEN-YIELD-01')).toHaveTextContent(
      /Affirmative:/i,
    );
    expect(
      screen.getByTestId('lab-hub-discharge-falsification-EQ-OPEN-YIELD-01'),
    ).toHaveTextContent(/Falsification:/i);
    expect(
      screen.getByTestId('lab-hub-discharge-does-not-count-EQ-OPEN-YIELD-01'),
    ).toHaveTextContent(/Does not count:/i);
    expect(screen.getByTestId('lab-hub-discharge-ask-met-still-open')).toBeInTheDocument();
  });

  test('includes positive-results operator path without inventing σ_Q', () => {
    render(<LaboratoryExperimentsPage />);
    expect(screen.getByTestId('lab-hub-positive-panel')).toBeInTheDocument();
    expect(screen.getByTestId('lab-hub-positive-refuse-chip')).toBeInTheDocument();
    expect(screen.getByTestId('lab-hub-positive-step-heat_he_governed')).toBeInTheDocument();
    expect(
      screen.getByTestId('lab-hub-positive-step-calorimetry_beyond_kasagi'),
    ).toBeInTheDocument();
    expect(screen.getByTestId('lab-hub-positive-step-gamma_ul_efficiency')).toBeInTheDocument();
    expect(screen.getByTestId('lab-hub-positive-do-not-heat_he_governed')).toHaveTextContent(
      /Do not invent σ_Q/i,
    );
  });

  test('cross-links Virtual Lab, Analytics, and runway', () => {
    render(<LaboratoryExperimentsPage />);
    expect(screen.getByTestId('lab-experiments-virtual-lab-link')).toHaveAttribute(
      'href',
      '/unified-theory?tab=open-questions',
    );
    expect(screen.getByTestId('lab-experiments-analytics-link')).toHaveAttribute(
      'href',
      '/analytics',
    );
    expect(screen.getByTestId('lab-experiments-runway-link')).toHaveAttribute(
      'href',
      '/docs/eq-open-closure-runway',
    );
    expect(screen.getByTestId('lab-experiments-calculator-link')).toHaveAttribute(
      'href',
      '/consistency-calculator',
    );
    expect(screen.getByTestId('lab-experiments-tsc-benchmark-link')).toHaveAttribute(
      'href',
      '/paper-benchmark-tsc',
    );
  });

  test('shows the coverage matrix with provisional thresholds', async () => {
    render(<LaboratoryExperimentsPage />);
    expect(await screen.findByTestId('lab-coverage-matrix')).toBeInTheDocument();
    expect(screen.getByTestId('lab-coverage-provisional-chip')).toHaveTextContent(
      /Recommended, provisional/i,
    );
    expect(await screen.findByTestId('lab-coverage-row-COV-HEHEAT')).toBeInTheDocument();
    expect(screen.getByTestId('lab-coverage-assessment-COV-HEHEAT')).toHaveTextContent(
      /Decision rule: equivalence_band/i,
    );
    expect(screen.getByTestId('lab-coverage-row-COV-HEHEAT')).toHaveTextContent(/20–28 MeV/);
    expect(screen.getByTestId('lab-coverage-download-template')).toBeInTheDocument();
  });
});
