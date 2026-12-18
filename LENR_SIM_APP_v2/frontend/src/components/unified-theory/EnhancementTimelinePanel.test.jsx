import React from 'react';
import { render, screen } from '../../tests/test-utils';
import EnhancementTimelinePanel from './EnhancementTimelinePanel';
import { PhysicalClockProvider } from '../../contexts/PhysicalClockContext';

const SATURATING = {
  collapse_results: {
    bubble_dynamics: { mode: 'keller_miksis', bounds_solver_used: 'keller_miksis' },
  },
  validation: { route_mode: 'bubble_lattice_legacy' },
  enhancement_timeline: Array.from({ length: 5 }, (_, index) => ({
    normalized_time: index / 4,
    phase: 'EXPANSION',
    enhancement: 10 ** index,
    enhancement_log10_raw: index,
    enhancement_is_saturated: false,
    radius_factor: 1,
    radius_um: 10,
    temperature_k: 300,
    pressure_bar: 1,
    electrolyte_multiplier: 1,
  })),
  collapse_trajectory: {
    time_s: [0, 1e-5, 2e-5],
    radius_um: [10, 6, 9],
    wall_velocity_m_s: [0, -1, 1],
    min_radius_sample_index: 1,
    sample_count: 3,
  },
};

describe('EnhancementTimelinePanel physical clock', () => {
  test('renders charts with shared physical clock chip', () => {
    render(
      <PhysicalClockProvider simulationData={SATURATING} parameters={{ frequency: 20 }}>
        <EnhancementTimelinePanel simulationData={SATURATING} parameters={{ frequency: 20 }} />
      </PhysicalClockProvider>,
    );
    expect(screen.getByTestId('timeline-summary-note')).toBeInTheDocument();
    expect(screen.getByTestId('trajectory-physical-clock-chip')).toHaveTextContent('Fitted minimum');
    expect(screen.getByTestId('collapse-trajectory-heading')).toHaveTextContent('Keller–Miksis');
    expect(screen.getByTestId('simulation-source-simulated-chip')).toHaveTextContent(
      /Simulated · model output/,
    );
  });
});