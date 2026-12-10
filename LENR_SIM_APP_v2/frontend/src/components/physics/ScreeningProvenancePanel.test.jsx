import React from 'react';
import { render, screen } from '@testing-library/react';
import ScreeningProvenancePanel from './ScreeningProvenancePanel';

const SAMPLE_SCREENING = {
  model: 'assenbaum_rolfs_gamow_cited_range_v1',
  screening_potential_ev: 800,
  screening_potential_range_ev: [250, 18000],
  thermal_energy_ev: 0.049,
  sommerfeld_parameter: 12.4,
  log10_enhancement_raw: 7.2,
  is_saturated: true,
  assenbaum_applicable: false,
  formula_claimed: false,
  domain_equation_id: 'EQ-ASSEN-DOM-01',
  ue_over_e: 800 / 0.049,
  accuracy_licensed: false,
  accuracy_max_ue_over_e: 0.1,
  approximation_license: 'approximation_not_licensed',
  declared_approximation_relative_error: null,
  physical_enhancement: null,
  accuracy_equation_id: 'EQ-ASSEN-ACC-01',
  exceeds_adiabatic_limit: true,
  citations: ['Assenbaum, Langanke & Rolfs (1987)'],
};

describe('ScreeningProvenancePanel', () => {
  it('renders U_e and log10 raw', () => {
    render(<ScreeningProvenancePanel screening={SAMPLE_SCREENING} />);
    expect(screen.getByTestId('screening-provenance-panel')).toBeInTheDocument();
    expect(screen.getByText(/800/)).toBeInTheDocument();
    expect(screen.getByText(/7\.20/)).toBeInTheDocument();
    expect(screen.getByText(/SATURATED DISPLAY CEILING/)).toBeInTheDocument();
  });

  it('surfaces Assenbaum out-of-domain separately from adiabatic floor', () => {
    render(<ScreeningProvenancePanel screening={SAMPLE_SCREENING} />);
    expect(screen.getByTestId('assenbaum-domain-chip')).toHaveTextContent(/out-of-domain/i);
    expect(screen.getByTestId('assenbaum-domain-alert')).toHaveTextContent(
      /approximation-not-licensed/i,
    );
    expect(screen.getByTestId('assenbaum-domain-alert')).toHaveTextContent(
      /EQ-ASSEN-DOM-01/,
    );
    expect(screen.getByTestId('assenbaum-domain-alert')).toHaveTextContent(
      /no physical Assenbaum/i,
    );
    expect(screen.getByTestId('adiabatic-limit-alert')).toHaveTextContent(
      /adiabatic gas-target floor/i,
    );
    expect(screen.getByTestId('adiabatic-limit-alert')).toHaveTextContent(
      /separate from Assenbaum/i,
    );
    // Must not conflate adiabatic exceedance with Salpeter / Uₑ ≫ E wording.
    expect(screen.queryByText(/Salpeter/i)).not.toBeInTheDocument();
  });

  it('marks algebraic U_e < E without accuracy license as approx not licensed', () => {
    render(
      <ScreeningProvenancePanel
        screening={{
          ...SAMPLE_SCREENING,
          screening_potential_ev: 20,
          thermal_energy_ev: 100,
          ue_over_e: 0.2,
          assenbaum_applicable: true,
          formula_claimed: true,
          accuracy_licensed: false,
          approximation_license: 'approximation_not_licensed',
          physical_enhancement: null,
          declared_approximation_relative_error: null,
          exceeds_adiabatic_limit: false,
          is_saturated: false,
        }}
      />,
    );
    expect(screen.getByTestId('assenbaum-domain-chip')).toHaveTextContent(
      /approx not licensed/i,
    );
    expect(screen.queryByTestId('assenbaum-domain-alert')).not.toBeInTheDocument();
    expect(screen.getByTestId('assenbaum-accuracy-domain-alert')).toHaveTextContent(
      /approximation-not-licensed|EQ-ASSEN-ACC-01/i,
    );
    expect(screen.queryByTestId('adiabatic-limit-alert')).not.toBeInTheDocument();
  });

  it('shows declared approximation error when accuracy-licensed', () => {
    render(
      <ScreeningProvenancePanel
        screening={{
          ...SAMPLE_SCREENING,
          screening_potential_ev: 5,
          thermal_energy_ev: 100,
          ue_over_e: 0.05,
          assenbaum_applicable: true,
          formula_claimed: true,
          accuracy_licensed: true,
          approximation_license: 'licensed',
          physical_enhancement: 1.2,
          declared_approximation_relative_error: 0.05,
          exceeds_adiabatic_limit: false,
          is_saturated: false,
        }}
      />,
    );
    expect(screen.getByTestId('assenbaum-domain-chip')).toHaveTextContent(
      /accuracy-licensed/i,
    );
    expect(screen.getByTestId('assenbaum-accuracy-licensed-alert')).toHaveTextContent(
      /declared relative approximation error/i,
    );
    expect(screen.getByTestId('assenbaum-accuracy-licensed-alert')).toHaveTextContent(
      /0\.050/,
    );
  });

  it('returns null when screening is absent', () => {
    const { container } = render(<ScreeningProvenancePanel screening={null} />);
    expect(container).toBeEmptyDOMElement();
  });
});
