import { buildTimelineCsv } from './timelineCsvExport';
import {
  TRAJECTORY_CSV_HEADERS,
  alignRetainedGrid,
  buildTrajectoryCsv,
  presentationPhaseAtTime,
} from './metricReplay';

const PARAMS = {
  hostMaterial: 'palladium',
  reactant: 'deuterium',
  loadingRatio: 0.9,
  temperature: 300,
  drivingPressure: 1.5,
  frequency: 20,
  initialBubbleRadius: 10,
};

function alignedRun(overrides = {}) {
  const trajectory = {
    time_s: [0, 1.2064007e-5, 2.5e-5],
    radius_um: [10, 8.205203, 11.2],
    wall_velocity_m_s: [0, 0, 4.1],
    min_radius_sample_index: 1,
    sample_count: 3,
  };
  const pressure_trace = {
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
  };
  return {
    collapse_trajectory: trajectory,
    pressure_trace,
    schedule_provenance: {
      schema: 'lenr-schedule-provenance-v1',
      phase_names_are_motion_labels: false,
      frequency_hz: 20000,
    },
    collapse_results: { min_radius_um: 8.205203, max_temperature_k: 300, max_pressure_bar: 2324 },
    enhancement_timeline: Array.from({ length: 50 }, (_, index) => ({
      normalized_time: index / 49,
      phase: 'EXPANSION',
      enhancement: 1,
      radius_um: 10,
      pressure_bar: 1.0,
    })),
    ...overrides,
  };
}

function csvRows(csv) {
  const lines = csv.split('\n').filter((line) => line && !line.startsWith('#'));
  return { headers: lines[0].split(','), rows: lines.slice(1).map((line) => line.split(',')) };
}

describe('metricReplay alignment', () => {
  test('keeps the fitted vertex and matching pressure samples on the retained grid', () => {
    const aligned = alignRetainedGrid(alignedRun());
    expect(aligned.ok).toBe(true);
    expect(aligned.samples).toHaveLength(3);
    expect(aligned.samples[1].sample_index).toBe(1);
    expect(aligned.samples[1].radius_um).toBe(8.205203);
    expect(aligned.samples[1].wall_velocity_m_s).toBe(0);
    expect(aligned.samples[1].gas_law_pa).toBe(265824.05);
    expect(aligned.samples[1].reporting_proxy_pa).toBe(232425.44);
    expect(aligned.samples[2].gas_law_pa).toBeNull();
  });

  test('rejects a pressure series whose length does not match the trajectory', () => {
    const run = alignedRun();
    run.pressure_trace.gas_law_pa = [115885, 265824.05];
    const aligned = alignRetainedGrid(run);
    expect(aligned.ok).toBe(false);
    expect(aligned.reason).toMatch(/misaligned/i);
    expect(buildTrajectoryCsv({ simulationData: run, parameters: PARAMS, systemName: 'pd_d', generatedAt: 'now' })).toBeNull();
  });

  test('rejects trajectory times that disagree with pressure_trace times', () => {
    const run = alignedRun();
    run.pressure_trace.time_s = [0, 1.2e-5, 2.5e-5];
    const aligned = alignRetainedGrid(run);
    expect(aligned.ok).toBe(false);
    expect(aligned.reason).toMatch(/time/i);
  });

  test('rejects a fitted-vertex index that disagrees with the trajectory', () => {
    const run = alignedRun();
    run.pressure_trace.min_radius_sample_index = 0;
    expect(alignRetainedGrid(run).ok).toBe(false);
  });

  test('rejects a radius series shorter than the stored times', () => {
    const run = alignedRun();
    run.collapse_trajectory.radius_um = [10, 8.205203];
    expect(alignRetainedGrid(run).ok).toBe(false);
  });
});

describe('presentation phase on the retained grid', () => {
  test('labels the fitted minimum as MINIMUM and treats the name as a cue', () => {
    const phase = presentationPhaseAtTime({
      timeS: 1.2064007e-5,
      minTimeS: 1.2064007e-5,
      frequencyHz: 20000,
    });
    expect(phase).toBe('MINIMUM');
  });
});

describe('trajectory CSV export', () => {
  test('writes 14 retained-grid columns and keeps the 50-row summary CSV separate', () => {
    const run = alignedRun();
    const csv = buildTrajectoryCsv({
      simulationData: run,
      parameters: PARAMS,
      systemName: 'pd_d',
      generatedAt: '2026-12-16T00:00:00.000Z',
    });
    expect(csv).toContain('# Retained collapse trajectory');
    expect(csv).toContain('not the 50-row enhancement-timeline summary');
    expect(csv).toContain('Phase names are presentation cues');
    expect(csv).toContain('Fitted minimum sample index: 1');
    expect(csv).toContain('gas_law_pa');
    expect(csv).toContain('reporting_proxy_pa');

    const { headers, rows } = csvRows(csv);
    expect(headers).toEqual(TRAJECTORY_CSV_HEADERS);
    expect(headers).toHaveLength(14);
    expect(rows).toHaveLength(3);
    expect(rows[1][0]).toBe(String(1.2064007e-5));
    expect(rows[1][1]).toBe('1');
    expect(rows[1][2]).toBe('8.205203');
    expect(rows[1][3]).toBe('0');
    expect(rows[1][4]).toBe('MINIMUM');
    expect(rows[1][5]).toBe('265824.05');
    expect(rows[2][5]).toBe('');

    const summary = buildTimelineCsv({
      simulationData: run,
      parameters: PARAMS,
      systemName: 'pd_d',
      generatedAt: 'now',
    });
    const summaryRows = summary.split('\n').filter((line) => line && !line.startsWith('#'));
    expect(summaryRows).toHaveLength(51);
    expect(summaryRows[0]).toContain('pressure_bar');
    expect(summary).toContain('# Timeline summary: 50-row enhancement-timeline summary');
  });

  test('returns null when the retained grid is missing', () => {
    expect(buildTrajectoryCsv({
      simulationData: { enhancement_timeline: [{ normalized_time: 0 }] },
      parameters: PARAMS,
      systemName: 'x',
      generatedAt: 'now',
    })).toBeNull();
  });
});
