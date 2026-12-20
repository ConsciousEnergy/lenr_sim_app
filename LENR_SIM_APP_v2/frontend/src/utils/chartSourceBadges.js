/**
 * Review 07 PR C — collapse trajectory chart metadata and scene/source badges.
 * Simulated engine output must never read as laboratory observation.
 */

import {
  isPreviewRoute,
  previewProvenanceLabel,
  routeModeFromSimulation,
} from './previewBoundaries';
import { VIZ_PRESENTATION_MODES } from './vizPresentationMode';

const SOLVER_LABELS = {
  rayleigh_plesset: 'Rayleigh–Plesset',
  keller_miksis: 'Keller–Miksis',
  auto: 'Auto (RP/KM)',
};

function normalizeSolverKey(raw) {
  if (raw == null || raw === '') return null;
  const key = String(raw).toLowerCase().replace(/-/g, '_');
  if (key.includes('keller')) return 'keller_miksis';
  if (key.includes('rayleigh')) return 'rayleigh_plesset';
  if (key.includes('auto')) return 'auto';
  return key;
}

function humanizeSolverKey(key) {
  if (!key) return null;
  return SOLVER_LABELS[key] || key.replace(/_/g, ' ');
}

/**
 * Effective collapse solver label from API response (not a fixed chart heading).
 *
 * @param {object|null|undefined} simulationData
 * @returns {string|null}
 */
export function resolveEffectiveCollapseSolverLabel(simulationData) {
  const dynamics = simulationData?.collapse_results?.bubble_dynamics;
  const trajectorySource = simulationData?.collapse_trajectory?.source;
  const candidates = [
    dynamics?.bounds_solver_used,
    dynamics?.mode,
    trajectorySource,
  ];
  for (const raw of candidates) {
    const key = normalizeSolverKey(raw);
    const label = humanizeSolverKey(key);
    if (label) return label;
  }
  return null;
}

/**
 * @param {object|null|undefined} simulationData
 * @returns {string}
 */
export function collapseTrajectoryChartTitle(simulationData) {
  const solver = resolveEffectiveCollapseSolverLabel(simulationData);
  if (solver) {
    return `Integrated Collapse Trajectory (${solver})`;
  }
  return 'Integrated Collapse Trajectory (collapse ODE)';
}

/**
 * Signed velocity axis domain that always includes zero.
 *
 * @param {Array<{ wallVelocity?: number|null }>} trajectory
 * @returns {[number, number]}
 */
export function signedVelocityYAxisDomain(trajectory) {
  const values = (trajectory || [])
    .map((row) => Number(row.wallVelocity))
    .filter((n) => Number.isFinite(n));
  if (values.length === 0) return [-10, 10];
  let min = Math.min(0, ...values);
  let max = Math.max(0, ...values);
  if (min === max) {
    min -= 1;
    max += 1;
  }
  const span = max - min;
  const pad = span > 0 ? span * 0.08 : 1;
  return [min - pad, max + pad];
}

/**
 * Format stored seconds as a numeric µs tick label.
 *
 * @param {number} timeUs
 * @returns {string}
 */
export function formatTrajectoryTimeUsTick(timeUs) {
  const n = Number(timeUs);
  if (!Number.isFinite(n)) return '';
  if (Math.abs(n) >= 100) return n.toFixed(2);
  if (Math.abs(n) >= 10) return n.toFixed(3);
  return n.toFixed(4);
}

const SIMULATED_MODEL_OUTPUT = Object.freeze({
  id: 'simulated-model',
  label: 'Simulated · model output',
  testId: 'simulation-source-simulated-chip',
  tooltip:
    'Companion-software trajectory and HUD fields — not a laboratory observation or measured record.',
  color: 'default',
  variant: 'outlined',
});

/**
 * @param {object} opts
 * @param {object|null|undefined} opts.simulationData
 * @param {string} [opts.sampleSource] — solver | interpolated | local_fallback | schematic
 * @param {string} [opts.presentationMode] — illustration | inspect
 * @param {'chart'|'scene'} [opts.surface]
 * @returns {Array<object>}
 */
export function buildSimulationSourceBadges({
  simulationData,
  sampleSource,
  presentationMode,
  surface = 'chart',
}) {
  const routeMode = routeModeFromSimulation(simulationData);
  const previewLabel = previewProvenanceLabel(routeMode);
  const badges = [];

  if (previewLabel) {
    badges.push({
      id: 'preview-route',
      label: previewLabel,
      testId: 'simulation-source-preview-chip',
      tooltip: 'Schematic or stream preview — not an integrated scientific run.',
      color: 'warning',
      variant: 'outlined',
    });
    return badges;
  }

  badges.push({ ...SIMULATED_MODEL_OUTPUT });

  const solver = resolveEffectiveCollapseSolverLabel(simulationData);
  if (solver) {
    badges.push({
      id: 'solver',
      label: `Solver · ${solver}`,
      testId: 'simulation-source-solver-chip',
      tooltip: 'Effective collapse ODE solver reported by the engine response.',
      color: 'info',
      variant: 'outlined',
    });
  }

  if (surface === 'scene') {
    const isEngine = sampleSource === 'solver' || sampleSource === 'interpolated';
    if (isEngine) {
      badges.push({
        id: 'engine-samples',
        label: 'Retained-grid samples',
        testId: 'simulation-source-engine-samples-chip',
        tooltip: 'Playing engine timeline samples bound to the completed run.',
        color: 'success',
        variant: 'outlined',
      });
    } else if (sampleSource === 'local_fallback' || sampleSource === 'schematic') {
      badges.push({
        id: 'local-schematic',
        label: 'Local schematic',
        testId: 'simulation-source-local-schematic-chip',
        tooltip: 'Local RAF fallback without engine samples — illustrative only.',
        color: 'warning',
        variant: 'outlined',
      });
    }
  }

  if (
    surface === 'chart'
    && presentationMode === VIZ_PRESENTATION_MODES.inspect
  ) {
    badges.push({
      id: 'inspect-mode',
      label: 'Inspect samples',
      testId: 'simulation-source-inspect-chip',
      tooltip: 'Chart uses stored seconds on the retained grid; scene scrubber % stays non-physical.',
      color: 'primary',
      variant: 'outlined',
    });
  }

  if (
    surface === 'scene'
    && presentationMode === VIZ_PRESENTATION_MODES.illustration
  ) {
    badges.push({
      id: 'illustration-mode',
      label: 'Illustration · independent scales',
      testId: 'simulation-source-illustration-chip',
      tooltip: 'Animated bubble and lattice scales are decoupled for presentation.',
      color: 'secondary',
      variant: 'outlined',
    });
  }

  if (
    surface === 'scene'
    && presentationMode === VIZ_PRESENTATION_MODES.inspect
  ) {
    badges.push({
      id: 'inspect-nest-illustration',
      label: '3-D nest · illustration',
      testId: 'simulation-source-inspect-nest-chip',
      tooltip: 'Nested drawing is illustration. A micron bubble cannot be drawn to scale on a nanometre lattice.',
      color: 'warning',
      variant: 'outlined',
    });
  }

  if (isPreviewRoute(routeMode)) {
    return badges.filter((b) => b.id === 'preview-route');
  }

  return badges;
}