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
  expansion_parameter: null,
  physical_enhancement: null,
  physical_log10_enhancement: null,
  physical_status: 'omitted_not_licensed',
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
    expect(screen.getByTestId('screening-omission-note')).toHaveTextContent(
      /omitted, not a\s+measured absence/i,
    );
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
          expansion_parameter: null,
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

  it('shows the expansion parameter, not an error bound, when accuracy-licensed', () => {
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
          physical_log10_enhancement: 0.0792,
          physical_status: 'computed',
          expansion_parameter: 0.05,
          exceeds_adiabatic_limit: false,
          is_saturated: false,
        }}
      />,
    );
    const alert = screen.getByTestId('assenbaum-accuracy-licensed-alert');
    expect(screen.getByTestId('assenbaum-domain-chip')).toHaveTextContent(
      /accuracy-licensed/i,
    );
    expect(alert).toHaveTextContent(/expansion parameter/i);
    expect(alert).toHaveTextContent(/0\.050/);
    expect(alert).toHaveTextContent(/not an\s+error bound/i);
    expect(alert).not.toHaveTextContent(/declared relative approximation error/i);
    expect(alert).toHaveTextContent(/Physical log₁₀ f = 0\.08/);
    expect(screen.queryByTestId('screening-omission-note')).not.toBeInTheDocument();
  });

  it('reports a licensed physical value above the scenario constraint without capping it', () => {
    render(
      <ScreeningProvenancePanel
        screening={{
          ...SAMPLE_SCREENING,
          screening_potential_ev: 0.95,
          thermal_energy_ev: 10,
          ue_over_e: 0.095,
          assenbaum_applicable: true,
          formula_claimed: true,
          accuracy_licensed: true,
          approximation_license: 'licensed',
          physical_enhancement: 3.0032e6,
          physical_log10_enhancement: 6.4776,
          physical_status: 'computed',
          expansion_parameter: 0.095,
          scenario_max_enhancement: 1e5,
          physical_exceeds_scenario_max: true,
          exceeds_adiabatic_limit: false,
        }}
      />,
    );
    const alert = screen.getByTestId('assenbaum-accuracy-licensed-alert');
    expect(alert).toHaveTextContent(/Physical log₁₀ f = 6\.48/);
    expect(alert).toHaveTextContent(/scenario\s+constraint, which is reported here and not applied/i);
  });

  it('renders the cited range from the backend UQ prior object', () => {
    render(
      <ScreeningProvenancePanel
        screening={{
          ...SAMPLE_SCREENING,
          screening_potential_range_ev: {
            min_eV: 250,
            typical_eV: 800,
            max_eV: 18000,
            adiabatic_limit_eV: 25,
          },
        }}
      />,
    );
    expect(screen.getByTestId('screening-cited-range-chip')).toHaveTextContent(
      'cited range 250–2e+4 eV',
    );
  });

  it('does not claim the display ceiling hides a true physical magnitude', () => {
    render(<ScreeningProvenancePanel screening={SAMPLE_SCREENING} />);
    expect(screen.queryByText(/may hide the true magnitude/i)).not.toBeInTheDocument();
    expect(screen.getByText(/not a physical screening factor outside the license/i)).toBeInTheDocument();
  });

  it('returns null when screening is absent', () => {
    const { container } = render(<ScreeningProvenancePanel screening={null} />);
    expect(container).toBeEmptyDOMElement();
  });
});
