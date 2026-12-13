/**
 * M10 — synchronized 2-D plot series when WebGL is unavailable.
 * Pure helpers (no three / canvas) for unit tests and chart adapters.
 */

function finiteNumber(value) {
  const n = Number(value);
  return Number.isFinite(n) ? n : null;
}

function interpolateSeries(xSeries, ySeries, xTarget) {
  if (!xSeries?.length || !ySeries?.length || xSeries.length !== ySeries.length) {
    return null;
  }
  const x = finiteNumber(xTarget);
  if (x == null) return null;
  if (x <= xSeries[0]) return ySeries[0];
  const last = xSeries.length - 1;
  if (x >= xSeries[last]) return ySeries[last];
  for (let i = 0; i < last; i += 1) {
    const x0 = xSeries[i];
    const x1 = xSeries[i + 1];
    if (x >= x0 && x <= x1) {
      const t = x1 === x0 ? 0 : (x - x0) / (x1 - x0);
      const y0 = ySeries[i];
      const y1 = ySeries[i + 1];
      if (y0 == null || y1 == null) return y0 ?? y1;
      return y0 + t * (y1 - y0);
    }
  }
  return null;
}

/** Map collapse_trajectory wall speeds onto normalized cycle time (0–1). */
export function attachWallSpeedToTimeline(timeline, trajectory) {
  const times = trajectory?.time_s;
  const velocities = trajectory?.wall_velocity_m_s;
  if (!times?.length || !velocities?.length) {
    return timeline.map((row) => ({ ...row, wallSpeedMs: null }));
  }
  const maxT = finiteNumber(times[times.length - 1]) || 1;
  const normTimes = times.map((t) => (finiteNumber(t) ?? 0) / maxT);
  return timeline.map((row) => ({
    ...row,
    wallSpeedMs: interpolateSeries(normTimes, velocities, row.normalizedTime),
  }));
}

/**
 * Build chart rows for synchronized M10 panels (shared normalized-time x-axis).
 *
 * @returns {{ rows: object[], meta: object }}
 */
export function buildSynchronizedCollapse2DData(simulationData, parameters = {}) {
  const timeline = simulationData?.enhancement_timeline;
  if (!Array.isArray(timeline) || timeline.length === 0) {
    return {
      rows: [],
      meta: {
        hasTrajectory: false,
        casimirDomainValidPeak:
          simulationData?.collapse_results?.mechanism_provenance?.casimir?.domain_valid,
        logRateScalar: pickScalarLogRate(simulationData),
      },
    };
  }

  const baseRadiusUm = finiteNumber(parameters.initialBubbleRadius) || 10;
  const peakCasimir =
    simulationData?.collapse_results?.mechanism_provenance?.casimir?.domain_valid;

  let rows = timeline.map((point) => {
    const normalizedTime = finiteNumber(point.normalized_time) ?? 0;
    const radiusUm =
      finiteNumber(point.radius_um)
      ?? (finiteNumber(point.radius_factor) != null
        ? finiteNumber(point.radius_factor) * baseRadiusUm
        : null);
    const temperatureK =
      finiteNumber(point.temperature_k) ?? finiteNumber(point.temperature);
    const pressureBar = finiteNumber(point.pressure_bar);
    const logRate =
      finiteNumber(point.enhancement_log10_raw)
      ?? (finiteNumber(point.enhancement) != null
        ? Math.log10(Math.max(finiteNumber(point.enhancement), 1e-30))
        : null);
    const domainValid =
      typeof peakCasimir === 'boolean' ? (peakCasimir ? 1 : 0) : null;

    return {
      normalizedTime,
      cycleLabel: `${Math.round(normalizedTime * 100)}%`,
      radiusUm,
      temperatureK,
      pressureBar,
      logRate,
      domainValid,
      phase: point.phase,
    };
  });

  rows = attachWallSpeedToTimeline(rows, simulationData?.collapse_trajectory);

  return {
    rows,
    meta: {
      hasTrajectory: Boolean(simulationData?.collapse_trajectory?.time_s?.length),
      casimirDomainValidPeak: peakCasimir,
      logRateScalar: pickScalarLogRate(simulationData),
    },
  };
}

function pickScalarLogRate(simulationData) {
  const block = simulationData?.reaction_rate_engine;
  const candidates = [
    block?.rate?.log10_reaction_rate,
    block?.two_body_reference?.log10_reaction_rate,
    block?.log10_reaction_rate,
    simulationData?.open_questions?.q_statistical?.n_events_log10_two_body,
  ];
  for (const value of candidates) {
    const n = finiteNumber(value);
    if (n != null) return n;
  }
  return null;
}

export function nearestRowForFraction(rows, cycleFraction) {
  if (!rows?.length) return null;
  const t = Math.min(1, Math.max(0, Number(cycleFraction) || 0));
  let best = rows[0];
  let bestDist = Math.abs(best.normalizedTime - t);
  for (const row of rows) {
    const dist = Math.abs(row.normalizedTime - t);
    if (dist < bestDist) {
      best = row;
      bestDist = dist;
    }
  }
  return best;
}