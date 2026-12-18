import {
  PHYSICAL_CLOCK_ANCHORS,
  PHYSICAL_CLOCK_LABELS,
  resolveFittedMinimum,
  resolvePhysicalClock,
  resolveSummaryMinimum,
  formatPhysicalClockChip,
  timeUsFromResolved,
} from './physicalClockSelector';

const PARAMS = { frequency: 20, numCycles: 2 };

function retainedRun() {
  const trajectory = {
    time_s: [0, 1.2064007e-5, 5e-5, 1e-4],
    radius_um: [10, 8.205203, 11.2, 12],
    wall_velocity_m_s: [0, 0, 4.1, -2.2],
    min_radius_sample_index: 1,
    sample_count: 4,
    source: 'rayleigh_plesset_trajectory',
    is_fitted_vertex: [false, true, false, false],
    fitted_vertex_sample_indices: [1],
    full_output_sample_index: [0, 412, 825, 1999],
    retention: { schema: 'lenr-trajectory-retention-v1' },
  };
  return {
    collapse_trajectory: trajectory,
    collapse_results: {
      time_basis: { simulated_duration_s: 1e-4, num_cycles: 2 },
    },
    schedule_provenance: { frequency_hz: 20000 },
    enhancement_timeline: [
      { normalized_time: 0, phase: 'EXPANSION', radius_um: 10 },
      { normalized_time: 0.48, phase: 'MINIMUM', radius_um: 9.5 },
      { normalized_time: 1, phase: 'REBOUND', radius_um: 11 },
    ],
  };
}

describe('physicalClockSelector', () => {
  test('resolves the fitted minimum at stored seconds on the retained grid', () => {
    const fitted = resolveFittedMinimum(retainedRun(), PARAMS);
    expect(fitted.ok).toBe(true);
    expect(fitted.label).toBe(PHYSICAL_CLOCK_LABELS.fitted_minimum);
    expect(fitted.sample_index).toBe(1);
    expect(fitted.time_s).toBeCloseTo(1.2064007e-5, 12);
    expect(fitted.radius_um).toBeCloseTo(8.205203, 6);
    expect(fitted.is_fitted_vertex).toBe(true);
    expect(timeUsFromResolved(fitted)).toBeCloseTo(12.064007, 4);
  });

  test('summary minimum uses the 50-row timeline and can differ from fitted minimum', () => {
    const summary = resolveSummaryMinimum(retainedRun(), PARAMS);
    expect(summary.ok).toBe(true);
    expect(summary.label).toBe(PHYSICAL_CLOCK_LABELS.summary_minimum);
    expect(summary.on_retained_grid).toBe(false);
    expect(summary.time_s).toBeCloseTo(0.48 * 1e-4, 12);
    expect(summary.time_s).not.toBeCloseTo(1.2064007e-5, 12);
  });

  test('selecting fitted minimum matches across resolvePhysicalClock', () => {
    const resolved = resolvePhysicalClock({
      simulationData: retainedRun(),
      parameters: PARAMS,
      selection: { anchor: PHYSICAL_CLOCK_ANCHORS.fitted_minimum, sampleIndex: 0 },
    });
    expect(resolved.ok).toBe(true);
    expect(resolved.wall_velocity_m_s).toBe(0);
    expect(formatPhysicalClockChip(resolved)).toMatch(/12\.064/);
    expect(formatPhysicalClockChip(resolved)).toMatch(/8\.205/);
  });
});