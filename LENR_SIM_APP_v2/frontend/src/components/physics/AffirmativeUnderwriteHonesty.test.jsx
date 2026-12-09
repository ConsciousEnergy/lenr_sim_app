/**
 * AFFIRM Eligible honesty — Eligible ≠ OPEN closed; caller assertion ≠ lab evidence (F13).
 */
import React from 'react';
import { render, screen } from '../../tests/test-utils';
import AffirmativeUnderwriteHonesty, {
  AFFIRM_ELIGIBLE_BANNER,
} from './AffirmativeUnderwriteHonesty';

const Q1_UNDERWRITE = {
  ir_id: 'EQ-OPEN-AFFIRM-01',
  legacy_numeric_half_alone_not_eligible: true,
  requires_still_missing_witnesses: true,
  remainder_zero_alone_not_eligible: true,
  lenr_proved: false,
  eligible_is_caller_assertion: true,
  eligible_not_lab_evidence: true,
  provenance_hash_units_unbound: true,
  note: 'Lean Q1AffirmativeUnderwrite: remainder=0 alone is not Eligible; Does not discharge. Eligible is a caller assertion ≠ lab evidence; provenance/hash/typed-units attestation remains unbound (FORM-IMPORT).',
};

describe('AffirmativeUnderwriteHonesty', () => {
  test('renders bookkeeping chips; Eligible ≠ OPEN closed; caller assertion ≠ lab evidence; lenr_proved false', () => {
    render(
      <AffirmativeUnderwriteHonesty
        underwrite={Q1_UNDERWRITE}
        questionId="EQ-OPEN-MEV-01"
      />,
    );
    expect(screen.getByTestId('affirm-underwrite-EQ-OPEN-MEV-01-bookkeeping'))
      .toHaveTextContent(/AFFIRM Eligible = bookkeeping/);
    expect(screen.getByTestId('affirm-underwrite-EQ-OPEN-MEV-01-ne-open'))
      .toHaveTextContent(/Eligible ≠ OPEN closed/);
    expect(screen.getByTestId('affirm-underwrite-EQ-OPEN-MEV-01-caller-assertion'))
      .toHaveTextContent(/Eligible = caller assertion ≠ lab evidence/);
    expect(screen.getByTestId('affirm-underwrite-EQ-OPEN-MEV-01-provenance-unbound'))
      .toHaveTextContent(/provenance\/hash\/units unbound/);
    expect(screen.getByTestId('affirm-underwrite-EQ-OPEN-MEV-01-still-missing'))
      .toHaveTextContent(/still_missing required/);
    expect(screen.getByTestId('affirm-underwrite-EQ-OPEN-MEV-01-lenr-proved'))
      .toHaveTextContent(/lenr_proved: false/);
    expect(screen.getByTestId('affirm-underwrite-EQ-OPEN-MEV-01-legacy-half'))
      .toHaveTextContent(/legacy half alone/);
    expect(screen.getByText(/remainder=0 alone ⇏ Eligible/)).toBeInTheDocument();
    expect(screen.getByTestId('affirm-underwrite-EQ-OPEN-MEV-01-note'))
      .toHaveTextContent(/Does not discharge/);
    expect(AFFIRM_ELIGIBLE_BANNER).toMatch(/Eligible ≠ OPEN closed/);
    expect(AFFIRM_ELIGIBLE_BANNER).toMatch(/caller assertion ≠ lab evidence/);
    expect(AFFIRM_ELIGIBLE_BANNER).toMatch(/provenance\/hash\/typed-units/);
    expect(AFFIRM_ELIGIBLE_BANNER).toMatch(/lenr_proved stays false/);
  });

  test('returns null without underwrite payload', () => {
    const { container } = render(<AffirmativeUnderwriteHonesty underwrite={null} />);
    expect(container).toBeEmptyDOMElement();
  });

  test('never implies lenr_proved when payload says false', () => {
    render(
      <AffirmativeUnderwriteHonesty
        underwrite={{ ...Q1_UNDERWRITE, lenr_proved: false }}
        questionId="EQ-OPEN-RAD-01"
      />,
    );
    expect(screen.getByTestId('affirm-underwrite-EQ-OPEN-RAD-01-lenr-proved'))
      .toHaveTextContent('lenr_proved: false');
    expect(screen.queryByText(/lenr_proved:\s*true/i)).not.toBeInTheDocument();
  });
});
