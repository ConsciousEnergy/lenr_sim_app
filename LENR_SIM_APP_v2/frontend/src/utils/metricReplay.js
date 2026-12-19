/**
 * Align the retained collapse grid and export a trajectory CSV.
 *
 * Review 06 item 3. This file is the retained collapse_trajectory, not the
 * 50-row enhancement-timeline summary. Misaligned arrays refuse the export.
 * Phase names are presentation cues. Pressure cells follow pressure_trace;
 * a blank carries no numerical value. Enhancement inputs are unchanged.
 */
import {
  anchorCycleFraction,
  phaseFromCycleFraction,
} from './bubblePhaseSchedule';
import { finiteNumber } from './pressureReportingLabels';
import {
  RETENTION_SCHEMA,
  resolveFittedMinimum,
  resolvePhysicalClock,
} from './physicalClockSelector';

export const PRESSURE_TRACE_SERIES = [
  'gas_law_pa',
  'reporting_proxy_raw_pa',
  'reporting_proxy_pa',
  'far_field_pa',
  'surface_pa',
  'viscous_pa',
  'electric_pa',
  'net_drive_pa',
  'gas_over_proxy_raw',
];

export const TRAJECTORY_CSV_HEADERS = [
  'time_s',
  'sample_index',
  'radius_um',
  'wall_velocity_m_s',
  'phase',
  ...PRESSURE_TRACE_SERIES,
];

export const TRAJECTORY_CSV_NOTE =
  'Retained collapse trajectory, not the 50-row enhancement-timeline summary. '
  + 'Columns are stored seconds, sample index, radius, signed wall velocity, '
  + 'phase as a presentation cue, and the aligned pressure terms.';

function seriesLength(series) {
  return Array.isArray(series) ? series.length : -1;
}

function sameFiniteSeries(left, right) {
  if (!Array.isArray(left) || !Array.isArray(right) || left.length !== right.length) {
    return false;
  }
  return left.every((value, index) => finiteNumber(value) === finiteNumber(right[index]));
}

export function frequencyHzFromRun(simulationData, parameters) {
  const scheduled = finiteNumber(simulationData?.schedule_provenance?.frequency_hz);
  if (scheduled != null && scheduled > 0) return scheduled;
  const khz = finiteNumber(parameters?.frequency);
  if (khz != null && khz > 0) return khz * 1000;
  return null;
}

export function presentationPhaseAtTime({ timeS, minTimeS, frequencyHz }) {
  const time = finiteNumber(timeS);
  const minTime = finiteNumber(minTimeS);
  const frequency = finiteNumber(frequencyHz);
  if (time == null || minTime == null || frequency == null || frequency <= 0) {
    return '';
  }
  const period = 1 / frequency;
  const cycleFraction = ((time / period) % 1 + 1) % 1;
  const minimumFraction = ((minTime / period) % 1 + 1) % 1;
  return phaseFromCycleFraction(anchorCycleFraction(cycleFraction, minimumFraction));
}

function fail(reason) {
  return { ok: false, reason, samples: [] };
}

export function alignRetainedGrid(simulationData) {
  const trajectory = simulationData?.collapse_trajectory;
  if (!trajectory || !Array.isArray(trajectory.time_s) || trajectory.time_s.length < 1) {
    return fail('No retained collapse trajectory is available.');
  }

  const times = trajectory.time_s;
  const radii = trajectory.radius_um;
  const velocities = trajectory.wall_velocity_m_s;
  const n = times.length;
  if (seriesLength(radii) !== n) {
    return fail('Retained trajectory is misaligned: radius_um length does not match time_s.');
  }
  if (velocities != null && seriesLength(velocities) !== n) {
    return fail('Retained trajectory is misaligned: wall_velocity_m_s length does not match time_s.');
  }

  const minIndex = trajectory.min_radius_sample_index;
  if (minIndex != null && (!Number.isInteger(minIndex) || minIndex < 0 || minIndex >= n)) {
    return fail('Retained trajectory is misaligned: min_radius_sample_index is outside the grid.');
  }

  const trace = simulationData?.pressure_trace;
  const hasTrace = trace && typeof trace === 'object' && Object.keys(trace).length > 0;
  if (hasTrace) {
    if (trace.sample_count != null && Number(trace.sample_count) !== n) {
      return fail('Pressure trace is misaligned: sample_count does not match the retained trajectory.');
    }
    if (trace.time_s != null && !sameFiniteSeries(trace.time_s, times)) {
      return fail('Pressure trace is misaligned: time_s does not match the retained trajectory.');
    }
    if (trace.radius_um != null && !sameFiniteSeries(trace.radius_um, radii)) {
      return fail('Pressure trace is misaligned: radius_um does not match the retained trajectory.');
    }
    if (
      trace.min_radius_sample_index != null
      && minIndex != null
      && trace.min_radius_sample_index !== minIndex
    ) {
      return fail('Pressure trace is misaligned: fitted-vertex index does not match the trajectory.');
    }
    for (const name of PRESSURE_TRACE_SERIES) {
      if (trace[name] != null && seriesLength(trace[name]) !== n) {
        return fail(`Pressure trace is misaligned: ${name} length does not match the retained trajectory.`);
      }
    }
  }

  const samples = [];
  for (let index = 0; index < n; index += 1) {
    const time = finiteNumber(times[index]);
    const radius = finiteNumber(radii[index]);
    if (time == null || radius == null) {
      return fail(`Retained trajectory is misaligned: sample ${index} has a non-finite time or radius.`);
    }
    const velocity = Array.isArray(velocities) ? finiteNumber(velocities[index]) : null;
    const row = {
      sample_index: index,
      time_s: time,
      radius_um: radius,
      wall_velocity_m_s: velocity,
    };
    for (const name of PRESSURE_TRACE_SERIES) {
      row[name] = hasTrace ? finiteNumber(trace[name]?.[index]) : null;
    }
    samples.push(row);
  }
  return { ok: true, reason: null, samples, minIndex: Number.isInteger(minIndex) ? minIndex : null };
}

function csvNumber(value) {
  const n = finiteNumber(value);
  return n == null ? '' : String(n);
}

export function buildTrajectoryCsv({
  simulationData,
  parameters,
  systemName,
  generatedAt,
  physicalClockSelection,
  runId = null,
}) {
  const aligned = alignRetainedGrid(simulationData);
  if (!aligned.ok) return null;

  const frequencyHz = frequencyHzFromRun(simulationData, parameters);
  const fitted = resolveFittedMinimum(simulationData, parameters);
  const minIndex = fitted.ok ? fitted.sample_index : aligned.minIndex;
  const minTime = fitted.ok ? fitted.time_s : (minIndex == null ? null : aligned.samples[minIndex]?.time_s);
  const minRadius = fitted.ok ? fitted.radius_um : null;
  const selected = physicalClockSelection
    ? resolvePhysicalClock({ simulationData, parameters, selection: physicalClockSelection })
  : fitted;
  const hasTrace = Boolean(simulationData?.pressure_trace?.schema);
  const retentionSchema = simulationData?.collapse_trajectory?.retention?.schema ?? RETENTION_SCHEMA;

  const header = [
    '# LENR Unified Theory Trajectory Export',
    runId ? `# Run ID: ${runId}` : '# Run ID: uncommitted',
    `# Generated: ${generatedAt}`,
    `# System: ${systemName}`,
    `# ${TRAJECTORY_CSV_NOTE}`,
    '# Phase names are presentation cues. Signed wall velocity is the motion direction.',
    `# Retention schema: ${retentionSchema}`,
    `# Fitted minimum sample index: ${minIndex == null ? 'unresolved' : minIndex}`,
    minTime == null
      ? '# Fitted minimum stored time: unresolved'
      : `# Fitted minimum stored time_s: ${minTime} (${(minTime * 1e6).toFixed(6)} µs)`,
    minRadius == null
      ? '# Fitted minimum radius_um: unresolved'
      : `# Fitted minimum radius_um: ${minRadius}`,
    selected?.ok
      ? `# Physical clock selection: ${selected.label} · sample ${selected.sample_index == null ? 'summary row' : selected.sample_index} · ${selected.time_s == null ? 'time n/a' : `${(selected.time_s * 1e6).toFixed(6)} µs`}`
      : '# Physical clock selection: unresolved',
    `# Frequency: ${frequencyHz == null ? 'unresolved' : `${frequencyHz} Hz`}`,
    hasTrace
      ? '# Pressure terms: solver gas-law pressure, reporting proxy (raw and ceiling), far-field, surface, signed viscous, electric, net drive, and gas/proxy ratio.'
      : '# Pressure terms: pressure_trace was absent; pressure cells are blank.',
    '# Blank pressure cells carry no numerical value.',
    '# Enhancement still consumes the reporting proxy; this file does not change that input.',
    '#',
  ].join('\n');

  const rows = aligned.samples.map((sample) => {
    const phase = presentationPhaseAtTime({
      timeS: sample.time_s,
      minTimeS: minTime,
      frequencyHz,
    });
    return [
      csvNumber(sample.time_s),
      String(sample.sample_index),
      csvNumber(sample.radius_um),
      csvNumber(sample.wall_velocity_m_s),
      phase,
      ...PRESSURE_TRACE_SERIES.map((name) => csvNumber(sample[name])),
    ].join(',');
  });

  return [header, TRAJECTORY_CSV_HEADERS.join(','), ...rows].join('\n');
}
