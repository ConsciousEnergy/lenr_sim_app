/**
 * Chart adapters for Unified Theory tab panels.
 * Kept out of the page so tab panels stay presentational.
 */

import { finiteNumber } from './pressureReportingLabels';

export const PHASE_COLORS = {
  free: '#3498db',
  screened: '#00ffff',
  capture_ready: '#f1c40f',
  nuclear: '#ff4500',
};

export const ENHANCEMENT_THRESHOLDS = {
  observable: 1e5,
  measurable: 1e3,
  screening: 1e1,
};

export function getEnhancementChartData(simulationData, parameters) {
  if (!simulationData?.enhancement_timeline) return [];
  // Slider value is true micrometres; no rescale.
  const baseRadiusUm = parameters?.initialBubbleRadius || 10;
  return simulationData.enhancement_timeline.map((point) => {
    const cappedLog10 = Math.log10(Math.max(1, point.enhancement));
    const rawLog10 = typeof point.enhancement_log10_raw === 'number'
      && Number.isFinite(point.enhancement_log10_raw)
      ? point.enhancement_log10_raw
      : cappedLog10;
    return {
      time: `${(point.normalized_time * 100).toFixed(0)}%`,
      enhancement: rawLog10,
      enhancementCapped: cappedLog10,
      isSaturated: Boolean(point.enhancement_is_saturated),
      electrolyteMultiplier:
        point.electrolyte_multiplier
        || simulationData.electrolyte_diagnostics?.activity_multiplier
        || 1.0,
      temperature: point.temperature_k ?? point.temperature,
      pressureBar: point.pressure_bar ?? null,
      radius: point.radius_factor
        ? point.radius_factor * 100
        : point.radius_um
          ? (point.radius_um / Math.max(baseRadiusUm, 0.001)) * 100
          : 100,
    };
  });
}

export function getProtonPhaseChartData(simulationData) {
  if (!simulationData?.enhancement_timeline) return [];
  return simulationData.enhancement_timeline.map((point) => ({
    time: `${(point.normalized_time * 100).toFixed(0)}%`,
    ...point.proton_distribution,
  }));
}

const QUANTILE_KEYS = ['p05', 'p25', 'p50', 'p75', 'p95'];

export function classifyRangeValue(value) {
  if (value == null || value === '') return { status: 'missing', value: null };
  const number = Number(value);
  if (!Number.isFinite(number)) return { status: 'missing', value: null };
  if (number === 0) return { status: 'exact_zero', value: 0 };
  if (number < 0) return { status: 'missing', value: null };
  return { status: 'ok', value: number };
}

export function log10PreservingSmallValues(value) {
  const classified = classifyRangeValue(value);
  if (classified.status !== 'ok') return null;
  return Math.log10(classified.value);
}

function intervalIsCompleteAndOrdered(interval) {
  const values = QUANTILE_KEYS.map((key) => classifyRangeValue(interval?.[key]));
  if (values.some((row) => row.status === 'missing')) return false;
  const numeric = values.map((row) => (row.status === 'exact_zero' ? 0 : row.value));
  return numeric.every((value, index) => index === 0 || numeric[index - 1] <= value);
}

function fanRowFromSummary(name, summary, unit) {
  const interval = summary?.credible_interval || {};
  if (!intervalIsCompleteAndOrdered(interval)) {
    return { omitted: true, reason: 'incomplete_or_misordered', name };
  }
  const logs = {
    p05: log10PreservingSmallValues(interval.p05),
    p25: log10PreservingSmallValues(interval.p25),
    p50: log10PreservingSmallValues(interval.p50 ?? summary.median),
    p75: log10PreservingSmallValues(interval.p75),
    p95: log10PreservingSmallValues(interval.p95),
  };
  if (Object.values(logs).some((value) => value == null)) {
    const zeroish = QUANTILE_KEYS.some((key) => classifyRangeValue(interval[key]).status === 'exact_zero');
    return {
      omitted: true,
      reason: zeroish ? 'exact_zero' : 'incomplete_or_misordered',
      name,
    };
  }
  const censored = Boolean(summary?.is_saturated || summary?.censored);
  return {
    omitted: false,
    name,
    unit: unit || summary.unit || '',
    status: censored ? 'censored' : 'ok',
    endpoints: {
      p05: interval.p05,
      p50: interval.p50 ?? summary.median,
      p95: interval.p95,
      unit: unit || summary.unit || '',
    },
    median: logs.p50,
    lower: logs.p05,
    innerLowWidth: Math.max(0, logs.p25 - logs.p05),
    innerHighWidth: Math.max(0, logs.p75 - logs.p25),
    outerHighWidth: Math.max(0, logs.p95 - logs.p75),
  };
}

function collectFanRows(entries) {
  const rows = [];
  const omitted = [];
  entries.forEach(([name, summary, unit]) => {
    const row = fanRowFromSummary(name, summary, unit);
    if (row.omitted) omitted.push(row);
    else rows.push(row);
  });
  rows.omittedCount = omitted.length;
  rows.omitted = omitted;
  return rows;
}

export function getUncertaintyFanData(simulationData) {
  const observables = simulationData?.collapse_uncertainty?.observables;
  if (!observables) return [];
  const labels = {
    peak_temperature_k: 'Peak temperature',
    peak_pressure_pa: 'Peak pressure',
    min_radius_um: 'Min radius',
    peak_field_v_m: 'Peak field',
  };
  return collectFanRows(
    Object.entries(observables).map(([key, summary]) => [
      labels[key] || key,
      summary,
      summary?.unit,
    ]),
  );
}

/** Mechanism-level credible intervals from collapse_uncertainty.mechanisms. */
export function getMechanismUncertaintyFanData(simulationData) {
  const mechanisms = simulationData?.collapse_uncertainty?.mechanisms;
  if (!mechanisms) return [];
  const rows = collectFanRows(
    Object.entries(mechanisms)
      .filter(([key]) => key !== 'total')
      .map(([key, summary]) => [
        key.charAt(0).toUpperCase() + key.slice(1),
        summary,
        summary?.unit || 'dimensionless',
      ]),
  );
  return rows.sort((a, b) => b.median - a.median);
}

export function getCollapseTrajectoryData(simulationData) {
  const trajectory = simulationData?.collapse_trajectory;
  if (!trajectory?.time_s?.length) return [];
  const velocities = trajectory.wall_velocity_m_s;
  return trajectory.time_s.map((timeS, index) => {
    const timeSeconds = Number(timeS);
    const timeUs = Number.isFinite(timeSeconds) ? timeSeconds * 1e6 : null;
    return {
      timeS: timeSeconds,
      timeUs,
      radiusUm: trajectory.radius_um[index],
      wallVelocity: velocities ? velocities[index] : null,
    };
  }).filter((row) => row.timeUs != null);
}

const WATERFALL_GROUP_ORDER = [
  'barrier_screening',
  'collapse_geometry',
  'field_coupling',
  'lattice_coupling',
  'material_loading',
  'electrolyte',
];

const WATERFALL_GROUP_LABELS = {
  barrier_screening: 'Screening',
  collapse_geometry: 'Collapse geometry',
  field_coupling: 'Field coupling',
  lattice_coupling: 'Phonon',
  material_loading: 'Loading',
  electrolyte: 'Electrolyte',
};

/** Waterfall segments from enhancement_breakdown.prediction + saturation. */
export function getEnhancementWaterfallData(breakdown) {
  if (!breakdown) {
    return {
      segments: [],
      governedLog10: null,
      sensitivityLog10: null,
      claimTierTotal: 1,
      claimTierLog10: 0,
    };
  }

  const prediction = breakdown.prediction || {};
  const saturation = breakdown.saturation || {};
  const governedGroups = prediction.physics_governed?.groups || [];
  // Missing stays null (shown as "—"), not 10^0
  const governedLog10 = finiteNumber(prediction.physics_governed?.total_log10);
  const sensitivityLog10 = finiteNumber(prediction.sensitivity_model?.total_log10);
  const claimTierTotal = Number(
    prediction.claim_tier_display?.total ?? breakdown.total ?? 1,
  );
  const claimTierLog10 = Math.log10(Math.max(claimTierTotal, 1));

  let cursor = 0;
  const segments = WATERFALL_GROUP_ORDER.flatMap((groupName) => {
    const group = governedGroups.find((row) => row.group === groupName);
    if (!group) return [];
    const log10Value = finiteNumber(group.log10_value);
    if (log10Value == null) return [];
    const selectedId = group.selected;
    const isSaturated = Boolean(saturation?.mechanisms?.[selectedId]?.is_saturated);
    const segment = {
      id: groupName,
      group: groupName,
      label: WATERFALL_GROUP_LABELS[groupName] || groupName,
      log10Value,
      startLog10: cursor,
      endLog10: cursor + log10Value,
      isSaturated,
    };
    cursor += log10Value;
    return [segment];
  });

  return {
    segments,
    governedLog10,
    sensitivityLog10,
    claimTierTotal,
    claimTierLog10,
  };
}
