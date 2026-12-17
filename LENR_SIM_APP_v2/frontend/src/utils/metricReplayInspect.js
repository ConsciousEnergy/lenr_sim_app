/** Review 06 item 4 helpers: unwarped stored samples, index steps, labelled interpolation. */
import {
  PRESSURE_TRACE_SERIES,
  alignRetainedGrid,
  frequencyHzFromRun,
  presentationPhaseAtTime,
} from './metricReplay';
import { finiteNumber, formatPa } from './pressureReportingLabels';

export const INSPECTOR_TIME_EPS_S = 1e-15;

export const PRESSURE_INSPECTOR_LABELS = {
  gas_law_pa: 'Solver gas-law pressure',
  reporting_proxy_raw_pa: 'Reporting-proxy pressure (raw)',
  reporting_proxy_pa: 'Reporting-proxy pressure',
  far_field_pa: 'Far-field pressure',
  surface_pa: 'Surface pressure',
  viscous_pa: 'Signed viscous contribution',
  electric_pa: 'Electric contribution',
  net_drive_pa: 'Net wall drive',
  gas_over_proxy_raw: 'Gas-law / raw-proxy ratio',
};

export function formatStoredSeconds(timeS) {
  const time = finiteNumber(timeS);
  if (time == null) return 'not reported';
  return `${time.toExponential(9)} s (${(time * 1e6).toFixed(6)} µs)`;
}

export function formatRadiusUm(radiusUm) {
  const radius = finiteNumber(radiusUm);
  return radius == null ? 'not reported' : `${radius.toFixed(6)} µm`;
}

export function formatSignedVelocity(velocity) {
  const u = finiteNumber(velocity);
  return u == null ? 'not reported' : `${u.toFixed(6)} m/s`;
}

export function motionDirection(velocity) {
  const u = finiteNumber(velocity);
  if (u == null) return 'unknown';
  if (u > 0) return 'outward';
  if (u < 0) return 'inward';
  return 'stationary';
}

export function adjacentSignChange(prevVelocity, nextVelocity) {
  const prev = finiteNumber(prevVelocity);
  const next = finiteNumber(nextVelocity);
  if (prev == null || next == null) return false;
  return (prev < 0 && next > 0) || (prev > 0 && next < 0);
}

export function phaseVelocityCheck({
  phase,
  velocity,
  prevVelocity,
  nextVelocity,
  isFittedMinimum,
}) {
  const u = finiteNumber(velocity);
  const name = String(phase || '').toUpperCase();
  if (u == null) {
    return {
      disagrees: false,
      fittedZeroAssumption: false,
      reason: 'Signed wall velocity is unavailable on this sample.',
    };
  }

  const fittedZeroAssumption = u === 0 && (isFittedMinimum || name === 'MINIMUM');
  const bracketed = adjacentSignChange(prevVelocity, nextVelocity);

  if (name === 'EXPANSION' && u < 0) {
    return {
      disagrees: true,
      fittedZeroAssumption,
      reason:
        'EXPANSION is a presentation cue. Signed wall velocity is negative, so the wall is moving inward.',
    };
  }
  if (name === 'COLLAPSE' && u > 0) {
    return {
      disagrees: true,
      fittedZeroAssumption,
      reason:
        'COLLAPSE is a presentation cue. Signed wall velocity is positive, so the wall is moving outward.',
    };
  }
  if (name === 'REBOUND' && u < 0) {
    return {
      disagrees: true,
      fittedZeroAssumption,
      reason:
        'REBOUND is a presentation cue. Signed wall velocity is negative, so the wall is moving inward.',
    };
  }
  if (name === 'MINIMUM' && u !== 0 && !bracketed) {
    return {
      disagrees: true,
      fittedZeroAssumption,
      reason:
        'MINIMUM is a presentation cue. Adjacent stored samples do not change sign, and this sample is not a fitted zero.',
    };
  }

  return {
    disagrees: false,
    fittedZeroAssumption,
    reason: fittedZeroAssumption
      ? 'A fitted zero wall velocity at an extremum is an assumption. Adjacent samples should change sign or bracket a root.'
      : (isFittedMinimum && !bracketed
        ? 'Fitted minimum sample. Adjacent stored samples do not change sign.'
        : null),
  };
}

function blankReasonAt(simulationData, index) {
  const reasons = simulationData?.pressure_trace?.blank_reason;
  if (!Array.isArray(reasons) || index < 0 || index >= reasons.length) return null;
  const reason = reasons[index];
  return reason == null || reason === '' ? null : String(reason);
}

function withPresentation(sample, { minTimeS, frequencyHz, samples, minIndex, simulationData }) {
  const phase = presentationPhaseAtTime({
    timeS: sample.time_s,
    minTimeS,
    frequencyHz,
  });
  const prev = samples[sample.sample_index - 1];
  const next = samples[sample.sample_index + 1];
  const check = phaseVelocityCheck({
    phase,
    velocity: sample.wall_velocity_m_s,
    prevVelocity: prev?.wall_velocity_m_s,
    nextVelocity: next?.wall_velocity_m_s,
    isFittedMinimum: minIndex === sample.sample_index,
  });
  return {
    ...sample,
    phase,
    direction: motionDirection(sample.wall_velocity_m_s),
    prev_gap_s: prev ? sample.time_s - prev.time_s : null,
    next_gap_s: next ? next.time_s - sample.time_s : null,
    is_fitted_minimum: minIndex === sample.sample_index,
    blank_reason: blankReasonAt(simulationData, sample.sample_index),
    phase_velocity: check,
    interpolated: false,
    interpolation: null,
  };
}

export function inspectRetainedGrid(simulationData, parameters) {
  const aligned = alignRetainedGrid(simulationData);
  if (!aligned.ok) {
    return { ok: false, reason: aligned.reason, samples: [], minIndex: null };
  }
  const frequencyHz = frequencyHzFromRun(simulationData, parameters);
  const minIndex = aligned.minIndex;
  const minTimeS = minIndex == null ? null : aligned.samples[minIndex]?.time_s;
  const samples = aligned.samples.map((sample) => withPresentation(sample, {
    minTimeS,
    frequencyHz,
    samples: aligned.samples,
    minIndex,
    simulationData,
  }));
  const disagreements = samples.filter((sample) => sample.phase_velocity.disagrees);
  return {
    ok: true,
    reason: null,
    samples,
    minIndex,
    frequencyHz,
    disagreements,
    timeStartS: samples[0].time_s,
    timeEndS: samples[samples.length - 1].time_s,
  };
}

function lerp(left, right, fraction) {
  const a = finiteNumber(left);
  const b = finiteNumber(right);
  if (a == null || b == null) return null;
  return a + (b - a) * fraction;
}

export function locateBracketingSamples(samples, timeS) {
  const time = finiteNumber(timeS);
  if (!Array.isArray(samples) || samples.length < 1 || time == null) return null;
  const last = samples.length - 1;
  if (time <= samples[0].time_s + INSPECTOR_TIME_EPS_S) {
    return { leftIndex: 0, rightIndex: 0, fraction: 0, exact: Math.abs(time - samples[0].time_s) <= INSPECTOR_TIME_EPS_S };
  }
  if (time >= samples[last].time_s - INSPECTOR_TIME_EPS_S) {
    return { leftIndex: last, rightIndex: last, fraction: 0, exact: Math.abs(time - samples[last].time_s) <= INSPECTOR_TIME_EPS_S };
  }
  for (let index = 0; index < last; index += 1) {
    const t0 = samples[index].time_s;
    const t1 = samples[index + 1].time_s;
    if (time + INSPECTOR_TIME_EPS_S < t0 || time - INSPECTOR_TIME_EPS_S > t1) continue;
    if (Math.abs(time - t0) <= INSPECTOR_TIME_EPS_S) {
      return { leftIndex: index, rightIndex: index, fraction: 0, exact: true };
    }
    if (Math.abs(time - t1) <= INSPECTOR_TIME_EPS_S) {
      return { leftIndex: index + 1, rightIndex: index + 1, fraction: 0, exact: true };
    }
    const span = t1 - t0;
    return {
      leftIndex: index,
      rightIndex: index + 1,
      fraction: span > 0 ? (time - t0) / span : 0,
      exact: false,
    };
  }
  return { leftIndex: last, rightIndex: last, fraction: 0, exact: true };
}

export function interpolateRetainedAtTime(inspected, timeS) {
  if (!inspected?.ok) {
    return { ok: false, reason: inspected?.reason || 'No retained collapse trajectory is available.' };
  }
  const bracket = locateBracketingSamples(inspected.samples, timeS);
  if (!bracket) {
    return { ok: false, reason: 'Requested time is not finite.' };
  }
  if (bracket.exact) {
    return {
      ok: true,
      interpolated: false,
      sample: inspected.samples[bracket.leftIndex],
      bracket,
    };
  }

  const left = inspected.samples[bracket.leftIndex];
  const right = inspected.samples[bracket.rightIndex];
  const fraction = bracket.fraction;
  const mixed = {
    sample_index: null,
    time_s: finiteNumber(timeS),
    radius_um: lerp(left.radius_um, right.radius_um, fraction),
    wall_velocity_m_s: lerp(left.wall_velocity_m_s, right.wall_velocity_m_s, fraction),
    interpolated: true,
    interpolation: {
      leftIndex: left.sample_index,
      rightIndex: right.sample_index,
      leftTimeS: left.time_s,
      rightTimeS: right.time_s,
      fraction,
      label:
        `Time-uniform interpolation between stored samples ${left.sample_index} and ${right.sample_index}. `
        + 'Adjacent stored time gaps vary.',
    },
    prev_gap_s: right.time_s - left.time_s,
    next_gap_s: right.time_s - left.time_s,
    is_fitted_minimum: false,
    blank_reason: null,
  };
  for (const name of PRESSURE_TRACE_SERIES) {
    mixed[name] = lerp(left[name], right[name], fraction);
  }
  if (left.blank_reason || right.blank_reason) {
    mixed.blank_reason = [left.blank_reason, right.blank_reason].filter(Boolean).join('; ');
  }
  mixed.phase = presentationPhaseAtTime({
    timeS: mixed.time_s,
    minTimeS: inspected.minIndex == null ? null : inspected.samples[inspected.minIndex].time_s,
    frequencyHz: inspected.frequencyHz,
  });
  mixed.direction = motionDirection(mixed.wall_velocity_m_s);
  mixed.phase_velocity = phaseVelocityCheck({
    phase: mixed.phase,
    velocity: mixed.wall_velocity_m_s,
    prevVelocity: left.wall_velocity_m_s,
    nextVelocity: right.wall_velocity_m_s,
    isFittedMinimum: false,
  });
  return { ok: true, interpolated: true, sample: mixed, bracket };
}

export function inspectorPressureLines(sample) {
  return PRESSURE_TRACE_SERIES.map((name) => {
    const value = sample?.[name];
    const display = name === 'gas_over_proxy_raw'
      ? (finiteNumber(value) == null ? 'blank' : Number(value).toFixed(6))
      : (finiteNumber(value) == null ? 'blank' : formatPa(value));
    return { name, label: PRESSURE_INSPECTOR_LABELS[name], display };
  });
}
