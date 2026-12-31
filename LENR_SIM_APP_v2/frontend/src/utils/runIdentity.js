/**
 * Review 07 — draft vs committed run identity for Unified Theory.
 *
 * A completed integrated run is frozen under a run ID. Summary CSV, trajectory
 * CSV, Analytics save, share links, and "Save this run" use that snapshot so
 * control edits cannot relabel stored results.
 */
import { resolvePhysicalClock, simulatedDurationS } from './physicalClockSelector';
import { parseNumCycles } from './bubbleLatticePayload';
import { APP_VERSION, FRONTEND_BUILD_ID } from '../config/version';

export const RUN_SNAPSHOT_SCHEMA = 'lenr-unified-run-snapshot-v1';

export const SUPPORTED_SHARE_QUERY_KEYS = [
  'system',
  'temp',
  'loading',
  'pressure',
  'freq',
  'radius',
  'cycles',
  'rate',
  'tab',
  'focus',
  'detail',
];

function stableStringify(value) {
  return JSON.stringify(value);
}

/**
 * @returns {string}
 */
export function createRunId() {
  if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
    return crypto.randomUUID();
  }
  return `run-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}

/**
 * @param {object} draft
 * @param {object} committed
 * @returns {boolean}
 */
export function draftDiffersFromCommitted(draft, committed) {
  if (!draft || !committed) return false;
  return stableStringify(draft) !== stableStringify(committed);
}

/**
 * @param {object} params
 * @param {object} [extras]
 * @returns {object}
 */
export function buildDraftFingerprint({
  uiParameters,
  selectedSystem,
  rateMode,
  includeUncertainty,
  uncertaintySamples,
  randomSeed,
  eventBasis,
}) {
  return {
    uiParameters,
    selectedSystem,
    rateMode,
    includeUncertainty,
    uncertaintySamples,
    randomSeed: randomSeed === '' ? null : randomSeed,
    eventBasis,
  };
}

/**
 * @param {object} committedRun
 * @returns {string|null}
 */
export function formatLastRunFrequencyKhz(committedRun) {
  const khz = committedRun?.ui_parameters?.frequency;
  if (khz == null || !Number.isFinite(Number(khz))) return null;
  return `${khz} kHz`;
}

/**
 * Analytics / export duration — never timeline.length × 0.001.
 *
 * @param {object} simulationData
 * @param {object} [uiParameters]
 * @returns {number|null}
 */
export function analyticsDurationSeconds(simulationData, uiParameters) {
  const duration = simulatedDurationS(simulationData, uiParameters);
  if (duration == null || !Number.isFinite(duration) || duration <= 0) {
    return null;
  }
  return duration;
}

/**
 * @param {object} input
 * @returns {object}
 */
export function buildCommittedRunSnapshot({
  runId,
  committedAt,
  requestPayload,
  uiParameters,
  selectedSystem,
  rateMode,
  includeUncertainty,
  uncertaintySamples,
  randomSeed,
  eventBasis,
  simulationData,
  physicalClockSelection,
  routeMode,
  backendGitSha,
}) {
  return {
    schema: RUN_SNAPSHOT_SCHEMA,
    run_id: runId,
    committed_at: committedAt,
    route_mode: routeMode || simulationData?.validation?.route_mode || 'api',
    request_payload: requestPayload,
    ui_parameters: uiParameters,
    selected_system: selectedSystem,
    rate_mode: rateMode,
    include_uncertainty: includeUncertainty,
    uncertainty_samples: uncertaintySamples,
    random_seed: randomSeed === '' ? null : randomSeed,
    event_basis: eventBasis,
    response: simulationData,
    physical_clock_selection: physicalClockSelection,
    draft_fingerprint: buildDraftFingerprint({
      uiParameters,
      selectedSystem,
      rateMode,
      includeUncertainty,
      uncertaintySamples,
      randomSeed,
      eventBasis,
    }),
    model_revision: {
      app_version: APP_VERSION,
      frontend_build_id: FRONTEND_BUILD_ID,
      contract_version: simulationData?.contract_version || null,
      backend_git_sha: backendGitSha || null,
    },
  };
}

/**
 * @param {object} committedRun
 * @returns {object|null} Selected physical-clock sample for exports.
 */
export function selectedSampleFromCommittedRun(committedRun) {
  if (!committedRun?.response) return null;
  const selection = committedRun.physical_clock_selection;
  const resolved = resolvePhysicalClock({
    simulationData: committedRun.response,
    parameters: committedRun.ui_parameters,
    selection,
  });
  return resolved.ok ? resolved : null;
}

/**
 * @param {object} committedRun
 * @returns {object}
 */
export function buildSaveThisRunArtifact(committedRun) {
  const durationS = analyticsDurationSeconds(
    committedRun.response,
    committedRun.ui_parameters,
  );
  return {
    schema: RUN_SNAPSHOT_SCHEMA,
    saved_at: new Date().toISOString(),
    run_id: committedRun.run_id,
    committed_at: committedRun.committed_at,
    route_mode: committedRun.route_mode,
    simulated_duration_s: durationS,
    request: committedRun.request_payload,
    response: committedRun.response,
    ui_parameters: committedRun.ui_parameters,
    selected_system: committedRun.selected_system,
    rate_mode: committedRun.rate_mode,
    include_uncertainty: committedRun.include_uncertainty,
    uncertainty_samples: committedRun.uncertainty_samples,
    random_seed: committedRun.random_seed,
    event_basis: committedRun.event_basis,
    selected_sample: selectedSampleFromCommittedRun(committedRun),
    physical_clock_selection: committedRun.physical_clock_selection,
    model_revision: committedRun.model_revision || {
      app_version: APP_VERSION,
      frontend_build_id: FRONTEND_BUILD_ID,
      contract_version: committedRun.response?.contract_version || null,
      backend_git_sha: committedRun.model_revision?.backend_git_sha || null,
    },
  };
}

/**
 * @param {object} committedRun
 * @param {string} [origin]
 * @returns {string}
 */
export function buildShareableRunUrl(committedRun, origin = typeof window !== 'undefined' ? window.location.origin : '') {
  const params = searchParamsFromCommittedRun(committedRun);
  return `${origin}/unified-theory?${params.toString()}`;
}

/**
 * @param {object} committedRun
 * @returns {URLSearchParams}
 */
export function searchParamsFromCommittedRun(committedRun) {
  const p = committedRun?.ui_parameters || {};
  const params = new URLSearchParams();
  if (committedRun?.selected_system) {
    params.set('system', committedRun.selected_system);
  }
  if (p.temperature != null) params.set('temp', String(p.temperature));
  if (p.loadingRatio != null) params.set('loading', String(p.loadingRatio));
  if (p.drivingPressure != null) params.set('pressure', String(p.drivingPressure));
  if (p.frequency != null) params.set('freq', String(p.frequency));
  if (p.initialBubbleRadius != null) params.set('radius', String(p.initialBubbleRadius));
  if (p.numCycles != null) params.set('cycles', String(p.numCycles));
  if (committedRun?.rate_mode) params.set('rate', committedRun.rate_mode);
  if (committedRun?.run_id) params.set('run', committedRun.run_id);
  return params;
}

/**
 * Apply supported query fields onto a parameter bag (preset or prior state).
 *
 * @param {URLSearchParams} searchParams
 * @param {object} baseParameters
 * @returns {{ parameters: object, selectedSystem: string|null, rateMode: string|null, restoredFields: string[] }}
 */
export function restoreDraftFromSearchParams(searchParams, baseParameters) {
  const parameters = { ...baseParameters };
  const restoredFields = [];
  let selectedSystem = null;
  let rateMode = null;

  const systemParam = searchParams.get('system');
  if (systemParam) {
    selectedSystem = systemParam;
    restoredFields.push('system');
  }

  const numericMap = [
    ['temp', 'temperature'],
    ['loading', 'loadingRatio'],
    ['pressure', 'drivingPressure'],
    ['freq', 'frequency'],
    ['radius', 'initialBubbleRadius'],
    ['cycles', 'numCycles'],
  ];

  numericMap.forEach(([key, field]) => {
    const raw = searchParams.get(key);
    if (raw == null || raw === '') return;
    const value = Number(raw);
    if (!Number.isFinite(value)) return;
    // num_cycles is int 1–10 on the backend; ignore anything else
    if (field === 'numCycles' && parseNumCycles(raw) == null) return;
    parameters[field] = value;
    restoredFields.push(key);
  });

  const rate = searchParams.get('rate');
  if (rate) {
    rateMode = rate;
    restoredFields.push('rate');
  }

  return { parameters, selectedSystem, rateMode, restoredFields };
}

/**
 * @param {object} currentFingerprint
 * @param {object} committedRun
 * @returns {boolean}
 */
export function inputsChangedSinceCommit(currentFingerprint, committedRun) {
  if (!committedRun?.draft_fingerprint) return false;
  return draftDiffersFromCommitted(currentFingerprint, committedRun.draft_fingerprint);
}