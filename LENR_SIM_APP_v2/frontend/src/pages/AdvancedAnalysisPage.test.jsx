/**
 * Advanced Analysis Page - data-source coherence
 *
 * Covers the navigation/state loop: a persisted bubble-lattice simulation used to
 * satisfy a combined `hasData` gate, so the page rendered as ready while the
 * theory-dependent tabs stayed permanently empty and every empty-state CTA sent the
 * user back to a page whose dominant action refilled the wrong data source.
 */

import React from 'react';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import '@testing-library/jest-dom';

const mockUsePhysics = jest.fn();

jest.mock('../contexts/PhysicsContext', () => ({
  usePhysics: () => mockUsePhysics(),
}));

jest.mock('../components/layout/AppLayout', () => ({
  __esModule: true,
  default: ({ children }) => <div>{children}</div>,
}));

// eslint-disable-next-line import/first
import AdvancedAnalysisPage from './AdvancedAnalysisPage';

const SIMULATION_ONLY = {
  simulationResult: {
    collapse_results: {
      min_radius_um: 0.01,
      max_temperature_k: 10000,
      max_pressure_bar: 100000,
      compression_ratio: 1000,
      collapse_time_us: 56.578,
      peak_enhancement: 1e5,
      mechanism_provenance: {
        screening: {
          screening_potential_ev: 800,
          thermal_energy_ev: 0.05,
          log10_enhancement_raw: 7.2,
          is_saturated: true,
        },
      },
    },
    peak_conditions: {
      temperature_k: 10000,
      pressure_gpa: 10,
      enhancement_factor: 1e5,
      enhancement_breakdown: {
        total: 1e5,
        screening: 9897.13,
        phonon: 55.11,
        qed: 1e5,
        casimir: 1e5,
        rydberg: 1e5,
        compression: 1e5,
        loading: 2.4621,
        saturation: {
          ceiling: 1e5,
          any_saturated: true,
          saturated_mechanisms: ['casimir', 'compression', 'qed', 'rydberg', 'total'],
          mechanisms: {
            total: { value: 1e5, log10_value_raw: 38.83, is_saturated: true, ceiling: 1e5 },
            screening: { value: 9897.13, log10_value_raw: 4.0, is_saturated: false, ceiling: 1e5 },
            phonon: { value: 55.11, log10_value_raw: 1.74, is_saturated: false, ceiling: 1e5 },
            qed: { value: 1e5, log10_value_raw: 12.0, is_saturated: true, ceiling: 1e5 },
            casimir: { value: 1e5, log10_value_raw: 6.0, is_saturated: true, ceiling: 1e5 },
            rydberg: { value: 1e5, log10_value_raw: 8.7, is_saturated: true, ceiling: 1e5 },
            compression: { value: 1e5, log10_value_raw: 6.0, is_saturated: true, ceiling: 1e5 },
            loading: { value: 2.4621, log10_value_raw: 0.39, is_saturated: false, ceiling: 1e5 },
          },
        },
        prediction: {
          physics_governed: {
            total_log10: 7.5,
            groups: [
              { group: 'barrier_screening', selected: 'screening', log10_value: 4.0, value: 9897 },
              { group: 'collapse_geometry', selected: 'compression', log10_value: 6.0, value: 1e6 },
              { group: 'field_coupling', selected: 'rydberg', log10_value: 1.0, value: 10 },
              { group: 'lattice_coupling', selected: 'phonon', log10_value: 1.74, value: 55 },
              { group: 'material_loading', selected: 'loading', log10_value: 0.39, value: 2.5 },
            ],
          },
          sensitivity_model: { total_log10: 38.83 },
          claim_tier_display: { total: 1e5, ceiling: 1e5 },
        },
      },
    },
    proton_phases: { FREE: 0.0127, SCREENED: 0.5145, CAPTURE_READY: 0.3546, NUCLEAR: 0.1182 },
  },
  theoryResult: null,
};

const THEORY_ONLY = {
  simulationResult: null,
  theoryResult: {
    combined_enhancement: 1234,
    total_energy_watts: 0.5,
    per_theory: [
      {
        theory_id: 'electron_screening',
        theory_name: 'Electron Screening',
        enhancement_factor: 9897,
        confidence: 0.8,
        observables: { U_screen_eV: 800, lambda_D_nm: 0.1 },
      },
    ],
  },
};

function renderPage(contextValue) {
  mockUsePhysics.mockReturnValue(contextValue);
  return render(
    <MemoryRouter>
      <AdvancedAnalysisPage />
    </MemoryRouter>,
  );
}

describe('AdvancedAnalysisPage data-source coherence', () => {
  afterEach(() => {
    mockUsePhysics.mockReset();
  });

  it('warns that theory data is missing when only simulation data is present', () => {
    renderPage(SIMULATION_ONLY);
    expect(
      screen.getByText(/Theory Summary and the per-theory observables stay/i),
    ).toBeInTheDocument();
  });

  it('warns that simulation data is missing when only theory data is present', () => {
    renderPage(THEORY_ONLY);
    expect(screen.getByText(/Bubble Collapse stays empty/i)).toBeInTheDocument();
  });

  it('routes users to the testbed tab, not the bare unified-theory page', () => {
    renderPage(SIMULATION_ONLY);
    const links = screen
      .getAllByRole('link')
      .map((link) => link.getAttribute('href'))
      .filter((href) => href && href.includes('unified-theory'));

    expect(links.length).toBeGreaterThan(0);
    links.forEach((href) => {
      expect(href).toContain('tab=testbed');
    });
  });

  it('shows an empty state naming both data sources when nothing has been run', () => {
    renderPage({ simulationResult: null, theoryResult: null });
    expect(screen.getByText(/No Analysis Data Available/i)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Theory Testbed/i })).toBeInTheDocument();
  });

  it('treats an empty per_theory array as no theory data', () => {
    renderPage({
      simulationResult: SIMULATION_ONLY.simulationResult,
      theoryResult: { per_theory: [] },
    });
    expect(
      screen.getByText(/Theory Summary and the per-theory observables stay/i),
    ).toBeInTheDocument();
  });
});

describe('AdvancedAnalysisPage saturation reporting', () => {
  afterEach(() => {
    mockUsePhysics.mockReset();
  });

  it('flags that saturated mechanisms are a display ceiling', () => {
    renderPage(SIMULATION_ONLY);
    expect(screen.getAllByText(/claim-tier display ceiling/i).length).toBeGreaterThan(0);
  });

  it('shows the waterfall chart with governed and sensitivity tiers', () => {
    renderPage(SIMULATION_ONLY);
    expect(screen.getByTestId('enhancement-waterfall')).toBeInTheDocument();
    expect(screen.getByTestId('prediction-readout-panel')).toBeInTheDocument();
  });

  it('does not render the saturation metadata block as a mechanism card', () => {
    renderPage(SIMULATION_ONLY);
    expect(screen.queryByText(/^saturation$/i)).not.toBeInTheDocument();
  });

  it('renders screening provenance panel from collapse results', () => {
    renderPage(SIMULATION_ONLY);
    expect(screen.getByTestId('screening-provenance-panel')).toBeInTheDocument();
    expect(screen.getByText(/800/)).toBeInTheDocument();
  });

  it('shows the applied screening factor when the run omitted screening', () => {
    renderPage({
      theoryResult: null,
      simulationResult: {
        ...SIMULATION_ONLY.simulationResult,
        collapse_results: {
          ...SIMULATION_ONLY.simulationResult.collapse_results,
          mechanism_provenance: {
            screening: {
              ...SIMULATION_ONLY.simulationResult.collapse_results.mechanism_provenance.screening,
              ue_over_e: 16280.57,
              accuracy_max_ue_over_e: 0.1,
              accuracy_licensed: false,
              approximation_license: 'approximation_not_licensed',
              physical_status: 'omitted_not_licensed',
              screening_potential_ev: 800,
              thermal_energy_ev: 0.049,
            },
          },
        },
        peak_conditions: {
          ...SIMULATION_ONLY.simulationResult.peak_conditions,
          enhancement_breakdown: {
            ...SIMULATION_ONLY.simulationResult.peak_conditions.enhancement_breakdown,
            screening: 1e5,
            saturation: {
              ...SIMULATION_ONLY.simulationResult.peak_conditions.enhancement_breakdown.saturation,
              mechanisms: {
                ...SIMULATION_ONLY.simulationResult.peak_conditions.enhancement_breakdown.saturation.mechanisms,
                screening: {
                  value: 1e5,
                  applied_value: 1.0,
                  entered_product: false,
                  physical_status: 'omitted_not_licensed',
                },
              },
            },
          },
        },
      },
    });
    fireEvent.click(screen.getByRole('tab', { name: /Quantum Tunneling/i }));
    expect(screen.getByTestId('advanced-screening-omitted-chip')).toBeInTheDocument();
    expect(screen.getByText(/Enhancement Factor: 1\.0000e\+0/)).toBeInTheDocument();
    expect(screen.getByTestId('advanced-screening-omission-brief')).toHaveTextContent(
      /Screening potential 800 eV/,
    );
    expect(screen.queryByText(/Enhancement Factor: 1\.0000e\+5/)).not.toBeInTheDocument();
  });
});

describe('AdvancedAnalysisPage theory fidelity honesty', () => {
  afterEach(() => {
    mockUsePhysics.mockReset();
  });

  it('replaces hardcoded Hagelstein marketing copy with fidelity axes', () => {
    renderPage({
      simulationResult: null,
      theoryResult: {
        combined_enhancement: 55,
        composition_provenance: {
          multiplier_stack_warning: 'Multiple composition groups multiply',
        },
        per_theory: [
          {
            theory_id: 'hagelstein_phonon',
            theory_name: 'Hagelstein Phonon',
            enhancement_factor: 55,
            model_fidelity: 'approximate',
            empirical_support: 'speculative',
            claim_tier: 'speculative_exploratory',
            free_or_fitted_parameters: [{ name: 'coupling_strength', kind: 'free' }],
            author_equations_vs_simulator_approximations: {
              coupling_matrix_element: 'simulator_approximation',
            },
            observables: {
              phonon_number: 1e8,
              coupling_matrix_element: 1e-6,
            },
          },
        ],
      },
    });
    expect(screen.getByTestId('theory-summary-honesty')).toBeInTheDocument();
    expect(screen.getByText(/fidelity: approximate/i)).toBeInTheDocument();
    expect(screen.getByText(/empirical: speculative/i)).toBeInTheDocument();
    expect(screen.getAllByText(/coupling_strength:free/i).length).toBeGreaterThan(0);
    expect(screen.queryByText(/avoiding gamma emission/i)).not.toBeInTheDocument();
    expect(screen.getByTestId('theory-fidelity-honesty-summary')).toBeInTheDocument();
  });
});
