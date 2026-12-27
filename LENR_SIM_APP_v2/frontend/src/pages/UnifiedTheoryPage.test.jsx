/**
 * UnifiedTheoryPage.test.jsx
 * Phase 4.3: Component tests for ENHANCEMENT_THRESHOLDS display.
 * Asserts: observable=1e5, measurable=1e3, screening=1e1 (via threshold display and status logic).
 */

import React from 'react';
import { MemoryRouter } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import { render as rtlRender } from '@testing-library/react';
import { render, screen, fireEvent, waitFor } from '../tests/test-utils';
import { PhysicsProvider } from '../contexts/PhysicsContext';
import UnifiedTheoryPage from './UnifiedTheoryPage';
import { apiClient } from '../api/client';

const mockSetSimulationResult = jest.fn();

jest.mock('../contexts/PhysicsContext', () => ({
  ...jest.requireActual('../contexts/PhysicsContext'),
  usePhysics: () => ({
    setSimulationResult: mockSetSimulationResult,
    theoryResult: null,
    setTheoryResult: jest.fn(),
  }),
}));

// Mock heavy visualization component
jest.mock('../components/visualizations/UnifiedBubbleLatticeVisualization', () => () => (
  <div data-testid="mock-unified-visualization">Mock Visualization</div>
));

// Mock TheoryTogglePanel
jest.mock('../components/physics/TheoryTogglePanel', () => () => (
  <div data-testid="mock-theory-toggle">Mock Toggle</div>
));

// Mock analytics API
jest.mock('../services/analyticsApi', () => ({
  analyticsApi: { saveExperiment: jest.fn().mockResolvedValue({ id: 'test-id' }), saveFailedRun: jest.fn().mockResolvedValue({ id: 'failed-id' }) },
}));

jest.mock('../api/client', () => ({
  apiClient: {
    get: jest.fn(),
    post: jest.fn(),
  },
}));

jest.mock('../analytics/events', () => ({
  track: {
    exportDownloaded: jest.fn(),
    simulationCompleted: jest.fn(),
    clientError: jest.fn(),
    simulationStarted: jest.fn(),
  },
}));

// Mock ErrorBoundary to render children
jest.mock('../components/ErrorBoundary', () => ({ children }) => children);

/** Prefer-engine may GET /api/health before POSTing bubble-lattice — pick the POST body. */
function lastBubbleLatticePayload() {
  const postCall = [...global.fetch.mock.calls]
    .reverse()
    .find(([, init]) => init && String(init.method || '').toUpperCase() === 'POST');
  expect(postCall).toBeTruthy();
  return JSON.parse(postCall[1].body);
}

describe('UnifiedTheoryPage', () => {
  const originalFetch = global.fetch;

  beforeEach(() => {
    jest.clearAllMocks();
    // Mock fetch to reject so generateLocalResults fallback runs (pd_d preset has loadingRatio 0.9 -> baseEnhancement 1e5)
    // Health probe also fails → prefer-engine bootstrap stays quiet (Local Calc).
    global.fetch = jest.fn().mockRejectedValue(new Error('Network error'));
  });

  afterEach(() => {
    global.fetch = originalFetch;
  });

  test('renders page with main header and named case first', () => {
    render(<UnifiedTheoryPage />);
    expect(screen.getByText('Unified Bubble-Lattice LENR Simulation')).toBeInTheDocument();
    expect(screen.getByText('Named case')).toBeInTheDocument();
    expect(screen.getByText('Palladium-Deuterium')).toBeInTheDocument();
    expect(screen.getByTestId('run-physics-simulation')).toBeInTheDocument();
    expect(screen.getByTestId('first-result-empty')).toHaveTextContent(/not a laboratory measurement/i);
    const named = screen.getByTestId('unified-named-case');
    const empty = screen.getByTestId('first-result-empty');
    const details = screen.getByTestId('unified-case-details');
    expect(named.compareDocumentPosition(empty) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(empty.compareDocumentPosition(details) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(screen.getByRole('button', { name: /case details/i })).toHaveAttribute('aria-expanded', 'false');
  });

  test('folds engine legend, electrolyte, and sliders under Case details', () => {
    render(<UnifiedTheoryPage />);
    fireEvent.click(screen.getByRole('button', { name: /case details/i }));
    expect(screen.getByTestId('engine-maturity-legend')).toBeInTheDocument();
    expect(screen.getByText('Electrolyte System')).toBeInTheDocument();
    expect(screen.getAllByText(/50 μs/).length).toBeGreaterThan(0);
    expect(screen.getByText(/Loading Ratio:/)).toBeInTheDocument();
  });

  test('shows compact What to do next wayfinding (Theme C / NAV-02)', () => {
    render(<UnifiedTheoryPage />);
    expect(screen.getByTestId('unified-wayfinding')).toBeInTheDocument();
    expect(screen.getByText(/Named case → Run → result → literature → Open Q/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/Open Q:/i)).toBeInTheDocument();
  });

  test('Open Questions landing shows five OPEN rows before a run', () => {
    rtlRender(
      <ThemeProvider theme={createTheme()}>
        <PhysicsProvider>
          <MemoryRouter initialEntries={['/unified-theory?tab=open-questions']}>
            <UnifiedTheoryPage />
          </MemoryRouter>
        </PhysicsProvider>
      </ThemeProvider>,
    );
    expect(screen.getByRole('tab', { name: /^results$/i })).toHaveAttribute('aria-selected', 'true');
    expect(screen.getByTestId('open-questions-landing')).toBeInTheDocument();
    expect(screen.getByTestId('open-questions-short-row-EQ-OPEN-RATE-01')).toHaveTextContent('OPEN');
    expect(screen.getByTestId('unified-named-case')).toBeInTheDocument();
    expect(screen.getByTestId('run-physics-simulation')).toBeInTheDocument();
  });

  test('includes electrolyte_species in bubble-lattice payload', async () => {
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        success: true,
        collapse_results: { max_temperature_k: 300, compression_ratio: 2, min_radius_um: 1, max_pressure_bar: 100 },
        proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
        enhancement_timeline: [{ normalized_time: 0, phase: 'EXPANSION', enhancement: 1, radius_factor: 1, temperature: 300 }],
        peak_conditions: { enhancement_factor: 1 },
      }),
    });
    render(<UnifiedTheoryPage />);
    // Wait for prefer-engine health+optional auto-Run to settle, then explicit Run.
    await waitFor(() => {
      expect(global.fetch.mock.calls.some(([url]) => String(url).includes('/api/health'))).toBe(true);
    });
    fireEvent.click(screen.getByRole('button', { name: /Run Physics Simulation/i }));
    await waitFor(() => {
      expect(global.fetch.mock.calls.some(([, init]) => init?.method === 'POST')).toBe(true);
    });
    const payload = lastBubbleLatticePayload();
    expect(payload.lattice.electrolyte_family).toBeDefined();
    expect(payload.lattice.electrolyte_species).toBeDefined();
    expect(payload.lattice.electrolyte_molarity_mol_l).toBeDefined();
    expect(payload.include_uncertainty).toBe(false);
  });

  test('graphite host chip sends graphite without rewriting Pd-D defaults', async () => {
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        success: true,
        collapse_results: { max_temperature_k: 300, compression_ratio: 2, min_radius_um: 1, max_pressure_bar: 100 },
        proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
        enhancement_timeline: [{ normalized_time: 0, phase: 'EXPANSION', enhancement: 1, radius_factor: 1, temperature: 300 }],
        peak_conditions: { enhancement_factor: 1 },
      }),
    });
    render(<UnifiedTheoryPage />);
    fireEvent.click(screen.getByText('Graphite-Hydrogen'));
    // Prefer-engine may already have POSTed Pd-D; wait then Run with graphite params.
    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalled();
    });
    fireEvent.click(screen.getByRole('button', { name: /Run Physics Simulation/i }));
    await waitFor(() => {
      const graphitePost = global.fetch.mock.calls.find(([, init]) => {
        if (!init || init.method !== 'POST') return false;
        try {
          return JSON.parse(init.body).material?.host_material === 'graphite';
        } catch {
          return false;
        }
      });
      expect(graphitePost).toBeTruthy();
    });
    const payload = lastBubbleLatticePayload();
    expect(payload.material.host_material).toBe('graphite');
    expect(payload.material.reactant).toBe('hydrogen');
    expect(payload.lattice.radiant_calorimetry).toBe(true);
    expect(payload.include_uncertainty).toBe(true);
    expect(payload.uncertainty_samples).toBe(64);
  });

  test('prefer-engine auto-Runs once when /api/health is OK', async () => {
    global.fetch = jest.fn().mockImplementation((url, init) => {
      if (String(url).includes('/api/health')) {
        return Promise.resolve({ ok: true, json: async () => ({ status: 'ok' }) });
      }
      if (init?.method === 'POST') {
        return Promise.resolve({
          ok: true,
          json: async () => ({
            success: true,
            validation: { route_mode: 'api' },
            collapse_results: { max_temperature_k: 300, compression_ratio: 2, min_radius_um: 1, max_pressure_bar: 100 },
            proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
            enhancement_timeline: [{ normalized_time: 0, phase: 'EXPANSION', enhancement: 1, radius_factor: 1, temperature: 300 }],
            peak_conditions: { enhancement_factor: 1 },
          }),
        });
      }
      return Promise.reject(new Error(`unexpected ${url}`));
    });
    render(<UnifiedTheoryPage />);
    await waitFor(() => {
      expect(global.fetch.mock.calls.some(([, init]) => init?.method === 'POST')).toBe(true);
    });
    expect(screen.getByText(/Prefer-engine: HUD bound to engine samples/i)).toBeInTheDocument();
  });

  test('keeps modelled-scenario honesty and literature heat on the first result after Run', async () => {
    render(<UnifiedTheoryPage />);
    fireEvent.click(screen.getByRole('button', { name: /Run Physics Simulation/i }));
    await waitFor(() => {
      expect(screen.getByTestId('first-result-card')).toBeInTheDocument();
    });
    expect(screen.getByTestId('first-result-card')).toHaveTextContent(
      'Modelled scenario estimate. This is not a laboratory measurement.',
    );
    expect(screen.getByTestId('first-result-claim-tier')).toBeInTheDocument();
    expect(screen.getByTestId('first-result-literature-heat')).toBeInTheDocument();
    const named = screen.getByTestId('unified-named-case');
    const result = screen.getByTestId('first-result-card');
    expect(named.compareDocumentPosition(result) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(screen.getByText(/Mode: Schematic preview/)).toBeInTheDocument();
    expect(screen.queryByText(/bubble_lattice_legacy/)).not.toBeInTheDocument();
    expect(screen.queryByText(/lenr-run-export-v1/)).not.toBeInTheDocument();
    expect(screen.getByText(/Save this bubble run freezes/i)).toBeInTheDocument();
    expect(screen.getByText(/not an archive/i)).toBeInTheDocument();
  });

  test('shows log-scale scenario reference (1e5) after simulation completes', async () => {
    render(<UnifiedTheoryPage />);

    const runButton = screen.getByRole('button', { name: /Run Physics Simulation/i });
    fireEvent.click(runButton);

    await waitFor(
      () => {
        const panel = screen.getByTestId('enhancement-scenario-reference');
        expect(panel).toHaveTextContent(/not fusion progress/i);
        expect(panel).toHaveTextContent(/Scenario reference:/i);
        expect(panel).toHaveTextContent(/1e\+5/);
      },
      { timeout: 12000 }
    );
  }, 20000);

  test('uncertainty chip reads Uncertainty not run without UQ payload', async () => {
    render(<UnifiedTheoryPage />);
    fireEvent.click(screen.getByRole('button', { name: /Run Physics Simulation/i }));
    await waitFor(() => {
      expect(screen.getByTestId('uncertainty-band-chip')).toHaveTextContent(/Uncertainty not run/i);
    });
  });
});

/**
 * Saturation-aware timeline and reporting limits.
 *
 * The timeline plotted log10 of the *clamped* enhancement, so it drew a flat
 * line at 5.0 through the entire collapse. The backend also emits
 * enhancement_log10_raw / enhancement_is_saturated, which the frontend ignored
 * entirely, and the page hardcoded a 1e4 K ceiling against a backend value of
 * 2e6 K.
 */
describe('UnifiedTheoryPage saturation and limits reporting', () => {
  const originalFetch = global.fetch;

  const SATURATED_RESPONSE = {
    success: true,
    collapse_results: {
      max_temperature_k: 2.0e6,
      compression_ratio: 1000,
      min_radius_um: 0.01,
      max_pressure_bar: 100000,
      limits: {
        temperature_k: {
          value: 2.0e6,
          value_raw: 4.7e6,
          ceiling: 2.0e6,
          is_saturated: true,
          basis: 'literature-anchored bound',
          citation: 'doi:10.1121/1.416948',
        },
      },
    },
    proton_phases: { FREE: 0.0127, SCREENED: 0.5145, CAPTURE_READY: 0.3546, NUCLEAR: 0.1182 },
    enhancement_timeline: [
      {
        normalized_time: 0,
        phase: 'EXPANSION',
        enhancement: 1,
        enhancement_log10_raw: 0,
        enhancement_is_saturated: false,
        radius_factor: 1,
        temperature_k: 300,
        pressure_bar: 1,
      },
      {
        normalized_time: 0.5,
        phase: 'MINIMUM',
        enhancement: 1e5,
        enhancement_log10_raw: 38.83,
        enhancement_is_saturated: true,
        radius_factor: 0.001,
        temperature_k: 2.0e6,
        pressure_bar: 100000,
      },
    ],
    peak_conditions: { enhancement_factor: 1e5 },
    collapse_trajectory: {
      time_s: [0, 2.5e-5, 5e-5],
      radius_um: [10, 0.01, 9.4],
      wall_velocity_m_s: [0, -1200, 300],
      min_radius_sample_index: 1,
      sample_count: 3,
      downsample_step: 1,
      source: 'rayleigh_plesset_trajectory',
    },
  };

  beforeEach(() => {
    jest.clearAllMocks();
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: async () => SATURATED_RESPONSE,
    });
  });

  afterEach(() => {
    global.fetch = originalFetch;
  });

  const runAndOpenTab = async (tabName) => {
    render(<UnifiedTheoryPage />);
    fireEvent.click(screen.getByRole('button', { name: /Run Physics Simulation/i }));
    await waitFor(() => expect(global.fetch).toHaveBeenCalled());
    await waitFor(() => {
      expect(screen.getByRole('tab', { name: tabName })).toBeInTheDocument();
    });
    if (String(tabName).includes('results')) {
      await waitFor(() => {
        expect(screen.getByTestId('first-result-card')).toBeInTheDocument();
      });
      fireEvent.click(screen.getByRole('button', { name: /^Researcher$/i }));
    }
    fireEvent.click(screen.getByRole('tab', { name: tabName }));
  };

  test('timeline warns that saturated samples are clamped', async () => {
    await runAndOpenTab(/enhancement timeline/i);
    await waitFor(() => {
      expect(screen.getByText(/exceed the/i)).toBeInTheDocument();
      expect(screen.getByText(/uncapped model magnitude/i)).toBeInTheDocument();
    });
  });

  test('timeline plots the integrated collapse trajectory', async () => {
    await runAndOpenTab(/enhancement timeline/i);
    await waitFor(() => {
      expect(
        screen.getByText(/integrated collapse trajectory/i),
      ).toBeInTheDocument();
    });
  });

  test('flags the temperature ceiling using the backend limit, not a hardcoded 1e4', async () => {
    await runAndOpenTab(/results/i);
    await waitFor(() => {
      expect(screen.getByText('AT CEILING')).toBeInTheDocument();
    });
    // The reported 2e6 K comes from the response, not the old 1e4 constant.
    // The value and its unit are separate text nodes, so match on textContent.
    expect(
      screen.getByText(
        (_content, element) => element?.tagName === 'STRONG'
          && element.textContent.replace(/\s+/g, ' ').trim() === '2000000 K',
      ),
    ).toBeInTheDocument();
  });

  test('proton phase shares keep one decimal so small nuclear fractions survive', async () => {
    await runAndOpenTab(/results/i);
    await waitFor(() => {
      expect(screen.getByText(/NUCLEAR: 11\.8%/)).toBeInTheDocument();
      expect(screen.getByText(/FREE: 1\.3%/)).toBeInTheDocument();
    });
  });
});

/**
 * Collapse uncertainty.
 *
 * The page advertised an uncertainty-interval chip with no interval rendered
 * anywhere, and only the reaction rate carried a real physics interval.
 */
describe('UnifiedTheoryPage collapse uncertainty', () => {
  const originalFetch = global.fetch;

  const withUncertainty = {
    success: true,
    collapse_results: {
      max_temperature_k: 1.16e6,
      compression_ratio: 1000,
      min_radius_um: 0.01,
      max_pressure_bar: 100000,
    },
    proton_phases: { FREE: 0.1, SCREENED: 0.5, CAPTURE_READY: 0.3, NUCLEAR: 0.1 },
    enhancement_timeline: [
      {
        normalized_time: 0,
        phase: 'EXPANSION',
        enhancement: 1,
        enhancement_log10_raw: 0,
        radius_factor: 1,
        temperature_k: 300,
      },
    ],
    peak_conditions: { enhancement_factor: 1e5 },
    collapse_uncertainty: {
      observables: {
        peak_temperature_k: {
          unit: 'K',
          median: 9.891e4,
          mean: 1.1e5,
          credible_interval: {
            p05: 3.975e4, p25: 6.5e4, p50: 9.891e4, p75: 1.5e5, p95: 2.504e5,
          },
          interval_kind: 'conditional_proxy',
        },
        peak_pressure_pa: {
          unit: 'Pa',
          median: 1e10,
          mean: 1e10,
          credible_interval: {
            p05: 8e9, p25: 9e9, p50: 1e10, p75: 1e10, p95: 1e10,
          },
          interval_kind: 'conditional_proxy',
        },
      },
      mechanisms: {},
      log10_total_enhancement_raw: {
        unit: 'log10',
        median: 11.64,
        credible_interval: { p05: 11.48, p25: 11.55, p50: 11.64, p75: 11.72, p95: 11.79 },
      },
      sensitivity: {
        log10_total_enhancement_raw: {
          compression_ratio: 0.999,
          screening_potential_ev: 0.0,
          polytropic_index: 0.001,
        },
      },
      inputs: { n_samples: 64, seed: 7 },
      provenance: {
        claim_tier: 'speculative_exploratory',
        note: 'Intervals propagate input ranges and do not include model-form error.',
      },
    },
  };

  beforeEach(() => {
    jest.clearAllMocks();
    global.fetch = jest.fn().mockResolvedValue({ ok: true, json: async () => withUncertainty });
  });

  afterEach(() => {
    global.fetch = originalFetch;
  });

  const openResults = async () => {
    render(<UnifiedTheoryPage />);
    fireEvent.click(screen.getByRole('button', { name: /Run Physics Simulation/i }));
    await waitFor(() => expect(global.fetch).toHaveBeenCalled());
    await waitFor(() => {
      expect(screen.getByRole('tab', { name: /results/i })).toBeInTheDocument();
    });
    await waitFor(() => {
      expect(screen.getByTestId('first-result-card')).toBeInTheDocument();
    });
    fireEvent.click(screen.getByRole('button', { name: /^Researcher$/i }));
    fireEvent.click(screen.getByRole('tab', { name: /results/i }));
  };

  test('renders the collapse uncertainty panel when intervals are present', async () => {
    await openResults();
    await waitFor(() => {
      expect(screen.getByText('Conditional model ranges')).toBeInTheDocument();
    });
  });

  test('states the sample count and seed for reproducibility', async () => {
    await openResults();
    await waitFor(
      () => {
        expect(screen.getByText(/over 64 draws/i)).toBeInTheDocument();
        expect(screen.getByText(/\(seed 7\)/i)).toBeInTheDocument();
      },
      { timeout: 10000 },
    );
  }, 30000);

  test('ranks the dominant contributor to the spread', async () => {
    await openResults();
    await waitFor(() => {
      expect(screen.getByText(/compression ratio 100%/i)).toBeInTheDocument();
    });
  });

  test('carries the model-form caveat', async () => {
    await openResults();
    await waitFor(() => {
      expect(screen.getByText(/do not include model-form error/i)).toBeInTheDocument();
    });
  });

  test('summary uncertainty chip names collapse quantiles when UQ is present', async () => {
    render(<UnifiedTheoryPage />);
    fireEvent.click(screen.getByRole('button', { name: /Run Physics Simulation/i }));
    await waitFor(() => {
      expect(screen.getByTestId('uncertainty-band-chip')).toHaveTextContent(/Conditional model ranges: collapse proxy/i);
    });
  });

  test('omits the panel entirely when uncertainty was not requested', async () => {
    const noUq = { ...withUncertainty };
    delete noUq.collapse_uncertainty;
    global.fetch = jest.fn().mockResolvedValue({ ok: true, json: async () => noUq });

    await openResults();
    await waitFor(() => {
      expect(screen.getByText(/Collapse Results/i)).toBeInTheDocument();
    });
    expect(screen.queryByText('Conditional model ranges')).not.toBeInTheDocument();
  });

  test('results name the collapse peak as the reporting proxy', async () => {
    await openResults();
    await waitFor(() => {
      expect(screen.getByTestId('max-reporting-proxy-pressure')).toHaveTextContent(
        /Max reporting-proxy pressure: 100000 bar/,
      );
    });
    expect(screen.getByTestId('reporting-proxy-explanation')).toHaveTextContent(
      /not the solver gas-law pressure/i,
    );
  });
});

describe('UnifiedTheoryPage server export honesty gate', () => {
  const originalFetch = global.fetch;

  beforeEach(() => {
    jest.clearAllMocks();
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        success: true,
        collapse_results: {
          max_temperature_k: 300,
          compression_ratio: 2,
          min_radius_um: 1,
          max_pressure_bar: 100,
        },
        proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
        enhancement_timeline: [
          { normalized_time: 0, phase: 'EXPANSION', enhancement: 1, radius_factor: 1, temperature: 300 },
        ],
        peak_conditions: { enhancement_factor: 1 },
      }),
    });
  });

  afterEach(() => {
    global.fetch = originalFetch;
  });

  test('Unified model JSON export opens honesty modal instead of inventing client schema', async () => {
    render(<UnifiedTheoryPage />);
    fireEvent.click(screen.getByRole('button', { name: /Run Physics Simulation/i }));
    await waitFor(() => expect(global.fetch).toHaveBeenCalled());
    await waitFor(() => {
      expect(screen.getByTestId('unified-export-menu-button')).not.toBeDisabled();
    });
    fireEvent.click(screen.getByTestId('unified-export-menu-button'));
    fireEvent.click(screen.getByTestId('unified-export-model-json'));
    expect(screen.getByTestId('unified-export-honesty-dialog')).toBeInTheDocument();
    expect(screen.getByTestId('unified-export-honesty-confirm')).toBeDisabled();
  });

  test('benchmark pack button opens honesty modal', async () => {
    render(<UnifiedTheoryPage />);
    fireEvent.click(screen.getByTestId('unified-export-menu-button'));
    fireEvent.click(screen.getByTestId('unified-export-benchmark-pack'));
    expect(screen.getByTestId('unified-export-honesty-dialog')).toBeInTheDocument();
  });

  test('trajectory CSV button appears with the 50-row summary CSV after a run', async () => {
    render(<UnifiedTheoryPage />);
    fireEvent.click(screen.getByRole('button', { name: /Run Physics Simulation/i }));
    await waitFor(() => expect(global.fetch).toHaveBeenCalled());
    await waitFor(() => {
      expect(screen.getByTestId('unified-export-menu-button')).not.toBeDisabled();
    });
    fireEvent.click(screen.getByTestId('unified-export-menu-button'));
    expect(screen.getByTestId('unified-export-model-json')).not.toHaveAttribute('aria-disabled', 'true');
    expect(screen.getByTestId('unified-export-summary-csv')).not.toHaveAttribute('aria-disabled', 'true');
    expect(screen.getByTestId('unified-export-trajectory-csv')).not.toHaveAttribute('aria-disabled', 'true');
  });
});

describe('UnifiedTheoryPage run identity (Review 07)', () => {
  const originalFetch = global.fetch;
  const runResponse = {
    success: true,
    collapse_results: {
      max_temperature_k: 300,
      compression_ratio: 2,
      min_radius_um: 1,
      max_pressure_bar: 100,
      time_basis: { simulated_duration_s: 1e-4, num_cycles: 2 },
    },
    schedule_provenance: { frequency_hz: 20000 },
    proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
    enhancement_timeline: [
      { normalized_time: 0, phase: 'EXPANSION', enhancement: 1, radius_factor: 1, temperature: 300 },
    ],
    peak_conditions: { enhancement_factor: 1 },
    validation: { route_mode: 'bubble_lattice_legacy' },
  };

  beforeEach(() => {
    jest.clearAllMocks();
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: async () => runResponse,
    });
  });

  afterEach(() => {
    global.fetch = originalFetch;
  });

  test('shows run id and save-this-run after integrated run', async () => {
    render(<UnifiedTheoryPage />);
    fireEvent.click(screen.getByRole('button', { name: /Run Physics Simulation/i }));
    await waitFor(() => expect(global.fetch).toHaveBeenCalled());
    await waitFor(() => expect(screen.getByTestId('run-identity-id')).toBeInTheDocument());
    fireEvent.click(screen.getByTestId('unified-export-menu-button'));
    expect(screen.getByTestId('unified-export-save-run')).toBeInTheDocument();
    expect(screen.getByTestId('unified-export-model-json')).toBeInTheDocument();
    expect(screen.getByTestId('save-this-bubble-run')).toBeInTheDocument();
    expect(screen.getByTestId('saved-bubble-run-summary')).toHaveTextContent(/Run ID:/);
    expect(screen.getByTestId('saved-bubble-run-summary')).toHaveTextContent(/Model revision:/);
  });
});

describe('UnifiedTheoryPage RP/KM comparison', () => {
  const originalFetch = global.fetch;
  const runResponse = {
    success: true,
    collapse_results: {
      max_temperature_k: 300,
      compression_ratio: 2,
      min_radius_um: 8.205,
      max_pressure_bar: 100,
    },
    peak_conditions: { enhancement_factor: 1 },
    enhancement_timeline: [
      { normalized_time: 0, phase: 'EXPANSION', enhancement: 1, radius_factor: 1, temperature: 300 },
    ],
    proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
    validation: { route_mode: 'bubble_lattice_legacy' },
  };
  const comparison = {
    schema: 'rp-km-comparison-v1',
    inputs_identical: true,
    models: {
      rayleigh_plesset: {
        refinement: [{
          extrema: {
            min_radius_m: { value: 7.653e-8 },
            peak_wall_speed_m_s: { value: 1.446e5 },
            peak_mach: { value: 97.67 },
          },
        }],
        validity: {
          resolved_peak_mach: 97.67,
          regime: 'rp_outside_validity',
          within_validity: false,
        },
      },
      keller_miksis: {
        refinement: [{
          extrema: {
            min_radius_m: { value: 6.466e-7 },
            peak_wall_speed_m_s: { value: 2500 },
            peak_mach: { value: 1.69 },
          },
        }],
        validity: {
          resolved_peak_mach: 1.69,
          regime: 'km_outside_validity',
          within_validity: false,
        },
      },
    },
    solver_switch: {
      threshold_peak_mach: 0.3,
      rp_engine_peak_mach: 0.219,
      rp_resolved_peak_mach: 97.67,
      switches_on_engine_value: false,
      switches_on_resolved_value: true,
      decision_stable: false,
    },
    synchronized_rate_timeline: { km_over_rp_integral_ratio: 1.47 },
  };

  beforeEach(() => {
    jest.clearAllMocks();
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: async () => runResponse,
    });
    apiClient.post.mockResolvedValue({ data: { dynamics_comparison: comparison } });
  });

  afterEach(() => {
    global.fetch = originalFetch;
  });

  test('named-case Run stays production-only until the researcher asks for RP/KM', async () => {
    render(<UnifiedTheoryPage />);
    await waitFor(() => {
      expect(global.fetch.mock.calls.some(([url]) => String(url).includes('/api/health'))).toBe(true);
    });
    fireEvent.click(screen.getByRole('button', { name: /Run Physics Simulation/i }));
    await waitFor(() => expect(screen.getByTestId('first-result-card')).toBeInTheDocument());
    const runPayload = lastBubbleLatticePayload();
    expect(runPayload.include_dynamics_comparison).toBeUndefined();
    expect(screen.getByTestId('first-result-rp-km-compare-button')).toBeInTheDocument();
    expect(screen.queryByTestId('first-result-rp-km-rp-extrema')).not.toBeInTheDocument();

    fireEvent.click(screen.getByTestId('first-result-rp-km-compare-button'));
    await waitFor(() => {
      expect(apiClient.post).toHaveBeenCalled();
    });
    const comparisonPayload = apiClient.post.mock.calls[0][1];
    expect(comparisonPayload.include_dynamics_comparison).toBe(true);
    await waitFor(() => {
      expect(screen.getByTestId('first-result-rp-km-rp-extrema')).toHaveTextContent('0.077 μm');
    });
    expect(screen.getByTestId('first-result-rp-km-km-extrema')).toHaveTextContent('0.647 μm');
    expect(screen.getByTestId('first-result-rp-km-auto-switch')).toHaveTextContent('Decision stable: no');
    expect(screen.getByTestId('first-result-rp-km-integral-ratio')).toHaveTextContent('1.47');
    await waitFor(() => {
      expect(screen.queryByTestId('first-result-rp-km-compare-button')).not.toBeInTheDocument();
    });
  }, 15000);
});

