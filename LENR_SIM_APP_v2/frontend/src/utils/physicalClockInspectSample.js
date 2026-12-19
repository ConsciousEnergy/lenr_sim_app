import { PHYSICAL_CLOCK_ANCHORS } from './physicalClockSelector';
import { inspectRetainedGrid } from './metricReplayInspect';

/**
 * Map a shared physical-clock selection to the enriched retained-grid sample row.
 */
export function inspectSampleForPhysicalClock(simulationData, parameters, resolved) {
  if (!resolved?.ok || !simulationData) {
    return { ok: false, reason: resolved?.reason || 'No physical clock selection.' };
  }
  if (resolved.anchor === PHYSICAL_CLOCK_ANCHORS.summary_minimum || !resolved.on_retained_grid) {
    return {
      ok: true,
      summaryOnly: true,
      sample: {
        time_s: resolved.time_s,
        radius_um: resolved.radius_um,
        wall_velocity_m_s: resolved.wall_velocity_m_s,
        sample_index: null,
      },
    };
  }
  const inspected = inspectRetainedGrid(simulationData, parameters);
  if (!inspected.ok) {
    return { ok: false, reason: inspected.reason };
  }
  const index = resolved.sample_index;
  const sample = inspected.samples[index];
  if (!sample) {
    return { ok: false, reason: `Stored sample ${index} is missing from the retained grid.` };
  }
  return { ok: true, summaryOnly: false, sample, inspected };
}