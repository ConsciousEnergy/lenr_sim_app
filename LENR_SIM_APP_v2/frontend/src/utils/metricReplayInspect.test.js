import {
  inspectRetainedGrid,
  interpolateRetainedAtTime,
  phaseVelocityCheck,
} from './metricReplayInspect';

const PARAMS = { frequency: 20 };

function alignedRun(overrides = {}) {
  const trajectory = {
    time_s: [0, 1.2064007e-5, 2.5e-5],
    radius_um: [10, 8.205203, 11.2],
    wall_velocity_m_s: [0, 0, 4.1],
    min_radius_sample_index: 1,
    sample_count: 3,
  };
  return {
    collapse_trajectory: trajectory,
    pressure_trace: {
      schema: 'lenr-pressure-trace-v1',
      sample_count: 3,
      min_radius_sample_index: 1,
      time_s: [...trajectory.time_s],
      radius_um: [...trajectory.radius_um],
      gas_law_pa: [115885, 265824.05, null],
      reporting_proxy_raw_pa: [101325, 232425.44, 90000],
      reporting_proxy_pa: [101325, 232425.44, 90000],
      far_field_pa: [101325, 251325, 80000],
      surface_pa: [14560, 17744, 13000],
      viscous_pa: [0, 0, -12.3],
      electric_pa: [44270.94, 97780, 30000],
      net_drive_pa: [44270.94, 94649.34, null],
      gas_over_proxy_raw: [1.1437, 1.1437, null],
      blank_reason: [null, null, 'hard_core_guard'],
    },
    schedule_provenance: {
      schema: 'lenr-schedule-provenance-v1',
      phase_names_are_motion_labels: false,
      frequency_hz: 20000,
    },
    ...overrides,
  };
}

describe('physical inspector retained samples', () => {
  test('keeps stored radius, absolute seconds, signed velocity, and aligned pressures', () => {
    const inspected = inspectRetainedGrid(alignedRun(), PARAMS);
    expect(inspected.ok).toBe(true);
    expect(inspected.samples).toHaveLength(3);
    const min = inspected.samples[1];
    expect(min.time_s).toBe(1.2064007e-5);
    expect(min.radius_um).toBe(8.205203);
    expect(min.wall_velocity_m_s).toBe(0);
    expect(min.phase).toBe('MINIMUM');
    expect(min.gas_law_pa).toBe(265824.05);
    expect(min.reporting_proxy_pa).toBe(232425.44);
    expect(min.is_fitted_minimum).toBe(true);
    expect(min.phase_velocity.fittedZeroAssumption).toBe(true);
    expect(inspected.samples[2].gas_law_pa).toBeNull();
    expect(inspected.samples[2].blank_reason).toBe('hard_core_guard');
  });

  test('flags EXPANSION when signed wall velocity is inward', () => {
    const run = alignedRun();
    run.collapse_trajectory.wall_velocity_m_s = [-1.2, 0, 4.1];
    const inspected = inspectRetainedGrid(run, PARAMS);
    expect(inspected.samples[0].phase).toBe('EXPANSION');
    expect(inspected.samples[0].direction).toBe('inward');
    expect(inspected.samples[0].phase_velocity.disagrees).toBe(true);
    expect(inspected.disagreements).toHaveLength(1);
  });

  test('treats a fitted zero as an assumption rather than a motion label', () => {
    const check = phaseVelocityCheck({
      phase: 'MINIMUM',
      velocity: 0,
      prevVelocity: -3,
      nextVelocity: 4,
      isFittedMinimum: true,
    });
    expect(check.disagrees).toBe(false);
    expect(check.fittedZeroAssumption).toBe(true);
    expect(check.reason).toMatch(/assumption/i);
  });

  test('rejects a misaligned retained grid', () => {
    const run = alignedRun();
    run.pressure_trace.gas_law_pa = [115885];
    const inspected = inspectRetainedGrid(run, PARAMS);
    expect(inspected.ok).toBe(false);
    expect(inspected.reason).toMatch(/misaligned/i);
  });
});

describe('time-uniform interpolation', () => {
  test('returns the stored sample when the requested time is exact', () => {
    const inspected = inspectRetainedGrid(alignedRun(), PARAMS);
    const exact = interpolateRetainedAtTime(inspected, 1.2064007e-5);
    expect(exact.ok).toBe(true);
    expect(exact.interpolated).toBe(false);
    expect(exact.sample.sample_index).toBe(1);
    expect(exact.sample.radius_um).toBe(8.205203);
  });

  test('interpolates between the bracketing stored samples and labels it', () => {
    const inspected = inspectRetainedGrid(alignedRun(), PARAMS);
    const midTime = (0 + 1.2064007e-5) / 2;
    const mixed = interpolateRetainedAtTime(inspected, midTime);
    expect(mixed.ok).toBe(true);
    expect(mixed.interpolated).toBe(true);
    expect(mixed.sample.sample_index).toBeNull();
    expect(mixed.sample.interpolation.leftIndex).toBe(0);
    expect(mixed.sample.interpolation.rightIndex).toBe(1);
    expect(mixed.sample.interpolation.label).toMatch(/Time-uniform interpolation/);
    expect(mixed.sample.radius_um).toBeCloseTo((10 + 8.205203) / 2, 6);
    expect(mixed.sample.gas_law_pa).toBeCloseTo((115885 + 265824.05) / 2, 4);
  });

  test('leaves interpolated pressure blank when either stored cell is blank', () => {
    const inspected = inspectRetainedGrid(alignedRun(), PARAMS);
    const midTime = (1.2064007e-5 + 2.5e-5) / 2;
    const mixed = interpolateRetainedAtTime(inspected, midTime);
    expect(mixed.sample.gas_law_pa).toBeNull();
    expect(mixed.sample.net_drive_pa).toBeNull();
  });
});
