/**
 * Review 03 P0-02: Pd-D -> Ni-H -> Pd-D round trip through the Unified Theory page.
 * The displayed reaction identity follows the backend `reaction_spec` of each run.
 */

import React from 'react';
import { render, screen, fireEvent, waitFor } from '../tests/test-utils';
import UnifiedTheoryPage from './UnifiedTheoryPage';

jest.mock('../contexts/PhysicsContext', () => ({
  ...jest.requireActual('../contexts/PhysicsContext'),
  usePhysics: () => ({
    setSimulationResult: jest.fn(),
    theoryResult: null,
    setTheoryResult: jest.fn(),
  }),
}));
jest.mock('../components/visualizations/UnifiedBubbleLatticeVisualization', () => () => (
  <div data-testid="mock-unified-visualization">Mock Visualization</div>
));
jest.mock('../components/physics/TheoryTogglePanel', () => () => (
  <div data-testid="mock-theory-toggle">Mock Toggle</div>
));
jest.mock('../services/analyticsApi', () => ({
  analyticsApi: {
    saveExperiment: jest.fn().mockResolvedValue({ id: 'test-id' }),
    saveFailedRun: jest.fn().mockResolvedValue({ id: 'failed-id' }),
  },
}));
jest.mock('../api/client', () => ({ apiClient: { get: jest.fn(), post: jest.fn() } }));
jest.mock('../analytics/events', () => ({
  track: {
    exportDownloaded: jest.fn(),
    simulationCompleted: jest.fn(),
    clientError: jest.fn(),
    simulationStarted: jest.fn(),
  },
}));
jest.mock('../components/ErrorBoundary', () => ({ children }) => children);

const SPECS = {
  deuterium: { loaded_isotope: 'D', reaction_id: 'D(d,n)He3', rate_status: 'computed' },
  hydrogen: { loaded_isotope: 'H', reaction_id: 'p(p,e+nu)d', rate_status: 'unsupported_channel' },
};

function bubbleResponse(material) {
  const spec = SPECS[material.reactant];
  return {
    success: true,
    validation: { route_mode: 'api' },
    reaction_spec: {
      ...spec,
      host_material: material.host_material,
      requested_reactant: material.reactant,
      channel_selected_by: 'loaded_isotope',
    },
    collapse_results: { max_temperature_k: 300, compression_ratio: 2, min_radius_um: 1, max_pressure_bar: 100 },
    proton_phases: { FREE: 0.5, SCREENED: 0.3, CAPTURE_READY: 0.15, NUCLEAR: 0.05 },
    enhancement_timeline: [
      { normalized_time: 0, phase: 'EXPANSION', enhancement: 1, radius_factor: 1, temperature: 300, reaction_id: spec.reaction_id },
    ],
    peak_conditions: { enhancement_factor: 1 },
  };
}

function postedMaterials() {
  return global.fetch.mock.calls
    .filter(([, init]) => init && String(init.method || '').toUpperCase() === 'POST')
    .map(([, init]) => JSON.parse(init.body).material);
}

async function runAndExpect(systemName, host, reactant, text) {
  if (systemName) fireEvent.click(screen.getByText(systemName));
  fireEvent.click(screen.getByRole('button', { name: /Run Physics Simulation/i }));
  await waitFor(() => {
    expect(postedMaterials().some((m) => m.host_material === host && m.reactant === reactant)).toBe(true);
    expect(screen.getByTestId('reaction-identity')).toHaveTextContent(text);
  }, { timeout: 15000 });
}

describe('UnifiedTheoryPage reaction identity round trip (P0-02)', () => {
  const originalFetch = global.fetch;

  beforeEach(() => {
    global.fetch = jest.fn().mockImplementation((url, init) => {
      if (String(url).includes('/api/health')) {
        return Promise.resolve({ ok: true, json: async () => ({ status: 'ok' }) });
      }
      if (init?.method === 'POST') {
        const { material } = JSON.parse(init.body);
        return Promise.resolve({ ok: true, json: async () => bubbleResponse(material) });
      }
      return Promise.reject(new Error(`unexpected ${url}`));
    });
  });

  afterEach(() => {
    global.fetch = originalFetch;
  });

  test('Pd-D -> Ni-H -> Pd-D shows the loaded-isotope channel each time', async () => {
    render(<UnifiedTheoryPage />);
    await runAndExpect(null, 'palladium', 'deuterium', 'D(d,n)He3 · loaded D in palladium · rate computed');
    await runAndExpect(
      'Nickel-Hydrogen',
      'nickel',
      'hydrogen',
      'p(p,e+nu)d · loaded H in nickel · rate not computed (unsupported channel)'
    );
    await runAndExpect('Palladium-Deuterium', 'palladium', 'deuterium', 'D(d,n)He3 · loaded D in palladium · rate computed');
    expect(screen.getByTestId('reaction-identity')).not.toHaveTextContent(/p\(p|nickel/);
  }, 60000);
});
