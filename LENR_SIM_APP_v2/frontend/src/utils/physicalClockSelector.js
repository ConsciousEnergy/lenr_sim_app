/**
 * Review 06 / 07 — one physical clock for the retained collapse grid.
 *
 * Returns stored sample index, time_s, source, radius, and signed wall velocity.
 * The animated scrubber cycle fraction stays non-physical; this module is for
 * engine samples on the retained grid and the separate 50-row summary timeline.
 */
import { normalizePhaseName } from './bubblePhaseSchedule';
import { alignRetainedGrid, frequencyHzFromRun } from './metricReplay';
import { finiteNumber } from './pressureReportingLabels';

export const RETENTION_SCHEMA = 'lenr-trajectory-retention-v1';

export const PHYSICAL_CLOCK_ANCHORS = {
  fitted_minimum: 'fitted_minimum',
  summary_minimum: 'summary_minimum',
  sample_index: 'sample_index',
};

export const PHYSICAL_CLOCK_LABELS = {
  fitted_minimum: 'Fitted minimum',
  summary_minimum: 'Minimum summary sample',
  stored_sample: 'Stored sample',
};

export function simulatedDurationS(simulationData, parameters) {
  const basis = simulationData?.collapse_results?.time_basis;
  const fromBasis = finiteNumber(basis?.simulated_duration_s);
  if (fromBasis != null && fromBasis > 0) return fromBasis;
  const freqHz = frequencyHzFromRun(simulationData, parameters);
  const cycles = finiteNumber(basis?.num_cycles) ?? finiteNumber(parameters?.numCycles);
  if (freqHz != null && freqHz > 0 && cycles != null && cycles > 0) {
    return cycles / freqHz;
  }
  return null;
}

function retainedTrajectory(simulationData) {
  return simulationData?.collapse_trajectory ?? null;
}

export function resolveSummaryMinimum(simulationData, parameters) {
  const timeline = simulationData?.enhancement_timeline;
  if (!Array.isArray(timeline) || timeline.length < 1) {
    return { ok: false, reason: 'No 50-row enhancement summary is available.' };
  }

  let minRow = timeline.find((row) => normalizePhaseName(row.phase) === 'MINIMUM');
  if (!minRow) {
    minRow = timeline.reduce((best, row) => {
      const r = finiteNumber(row.radius_um);
      const bestR = finiteNumber(best?.radius_um);
      if (r == null) return best;
      if (best == null || bestR == null || r < bestR) return row;
      return best;
    }, null);
  }
  if (!minRow) {
    return { ok: false, reason: 'The summary timeline has no minimum row.' };
  }

  const summaryRowIndex = timeline.indexOf(minRow);
  const durationS = simulatedDurationS(simulationData, parameters);
  const normalized = finiteNumber(minRow.normalized_time);
  const timeS = durationS != null && normalized != null ? normalized * durationS : null;
  const radiusUm = finiteNumber(minRow.radius_um);
  if (timeS == null && radiusUm == null) {
    return { ok: false, reason: 'The summary minimum row has no stored time or radius.' };
  }

  return {
    ok: true,
    anchor: PHYSICAL_CLOCK_ANCHORS.summary_minimum,
    label: PHYSICAL_CLOCK_LABELS.summary_minimum,
    source: 'enhancement_timeline_summary',
    sample_index: null,
    summary_row_index: summaryRowIndex,
    time_s: timeS,
    radius_um: radiusUm,
    wall_velocity_m_s: null,
    is_fitted_vertex: false,
    on_retained_grid: false,
  };
}

function sampleFromRetained(aligned, trajectory, index, { label, anchor }) {
  const sample = aligned.samples[index];
  if (!sample) {
    return { ok: false, reason: `Stored sample ${index} is outside the retained grid.` };
  }
  const isFitted = aligned.minIndex === index;
  return {
    ok: true,
    anchor,
    label: label ?? (isFitted
      ? PHYSICAL_CLOCK_LABELS.fitted_minimum
      : `${PHYSICAL_CLOCK_LABELS.stored_sample} ${index}`),
    source: trajectory?.source || 'retained_grid',
    sample_index: index,
    summary_row_index: null,
    time_s: sample.time_s,
    radius_um: sample.radius_um,
    wall_velocity_m_s: sample.wall_velocity_m_s,
    is_fitted_vertex: Boolean(trajectory?.is_fitted_vertex?.[index]),
    full_output_sample_index: trajectory?.full_output_sample_index?.[index] ?? null,
    on_retained_grid: true,
    retention_schema: trajectory?.retention?.schema ?? null,
    is_fitted_minimum: isFitted,
  };
}

export function resolveFittedMinimum(simulationData, parameters) {
  const aligned = alignRetainedGrid(simulationData);
  if (!aligned.ok) return { ok: false, reason: aligned.reason };
  if (aligned.minIndex == null) {
    return { ok: false, reason: 'No fitted minimum index is reported on the retained grid.' };
  }
  const resolved = sampleFromRetained(
    aligned,
    retainedTrajectory(simulationData),
    aligned.minIndex,
    {
      anchor: PHYSICAL_CLOCK_ANCHORS.fitted_minimum,
      label: PHYSICAL_CLOCK_LABELS.fitted_minimum,
    },
  );
  if (!resolved.ok) return resolved;
  return {
    ...resolved,
    parameters,
    trajectory_sample_count: aligned.samples.length,
  };
}

export function resolvePhysicalClock({ simulationData, parameters, selection }) {
  if (!simulationData) {
    return { ok: false, reason: 'No simulation data is loaded.' };
  }

  const anchor = selection?.anchor ?? PHYSICAL_CLOCK_ANCHORS.fitted_minimum;
  if (anchor === PHYSICAL_CLOCK_ANCHORS.summary_minimum) {
    return resolveSummaryMinimum(simulationData, parameters);
  }

  const aligned = alignRetainedGrid(simulationData);
  if (!aligned.ok) return { ok: false, reason: aligned.reason };

  const trajectory = retainedTrajectory(simulationData);
  let index = aligned.minIndex;
  if (anchor === PHYSICAL_CLOCK_ANCHORS.sample_index) {
    const requested = selection?.sampleIndex;
    if (!Number.isInteger(requested) || requested < 0 || requested >= aligned.samples.length) {
      return { ok: false, reason: 'The requested stored sample index is outside the retained grid.' };
    }
    index = requested;
  } else if (aligned.minIndex == null) {
    return { ok: false, reason: 'No fitted minimum index is reported on the retained grid.' };
  }

  const resolved = sampleFromRetained(aligned, trajectory, index, {
    anchor: anchor === PHYSICAL_CLOCK_ANCHORS.fitted_minimum
      ? PHYSICAL_CLOCK_ANCHORS.fitted_minimum
      : PHYSICAL_CLOCK_ANCHORS.sample_index,
    label: undefined,
  });
  if (!resolved.ok) return resolved;
  return {
    ...resolved,
    retention_schema: trajectory?.retention?.schema ?? resolved.retention_schema ?? null,
    trajectory_sample_count: aligned.samples.length,
  };
}

export function formatPhysicalClockChip(resolved) {
  if (!resolved?.ok) return null;
  const time = finiteNumber(resolved.time_s);
  const radius = finiteNumber(resolved.radius_um);
  const timeLabel = time == null
    ? 'time n/a'
    : `${(time * 1e6).toFixed(3)} µs stored`;
  const radiusLabel = radius == null
    ? 'R n/a'
    : `R ${radius.toFixed(3)} µm`;
  return `${resolved.label}: ${timeLabel} · ${radiusLabel}`;
}

export function timeUsFromResolved(resolved) {
  const time = finiteNumber(resolved?.time_s);
  return time == null ? null : Number((time * 1e6).toFixed(6));
}