/**
 * Review 07 R07-03/04 — preview vs integrated-run boundaries.
 *
 * local_fallback and bubble_lattice_stream are presentation-only records.
 * Scientific save, CSV, Analytics, and share links require an integrated run.
 */

export const SCHEMATIC_PREVIEW_LABEL = 'Schematic preview · API unavailable';
export const STREAM_ANALYTIC_ENVELOPE_LABEL = 'Analytic envelope · live stream preview';

/** Reporting-proxy ceiling: min(p0 * (R0/R)^(3*gamma), 1e10 Pa) → 100_000 bar at 1 bar ambient. */
export const REPORTING_PROXY_CEILING_BAR = 1e10 / 1e5;

const INTEGRATED_ROUTE_MODES = new Set([
  'api',
  'bubble_lattice_legacy',
  'legacy_unified_model',
  'theory_pipeline',
]);

/**
 * @param {object|null|undefined} simulationData
 * @returns {string}
 */
export function routeModeFromSimulation(simulationData) {
  return simulationData?.validation?.route_mode
    || simulationData?.source
    || 'unknown';
}

/**
 * @param {string|null|undefined} routeMode
 * @returns {boolean}
 */
export function isLocalFallbackRoute(routeMode) {
  return routeMode === 'local_fallback';
}

/**
 * @param {string|null|undefined} routeMode
 * @returns {boolean}
 */
export function isStreamPreviewRoute(routeMode) {
  return routeMode === 'bubble_lattice_stream';
}

/**
 * @param {string|null|undefined} routeMode
 * @returns {boolean}
 */
export function isPreviewRoute(routeMode) {
  return isLocalFallbackRoute(routeMode) || isStreamPreviewRoute(routeMode);
}

/**
 * Integrated HTTP / theory runs that may back scientific exports.
 *
 * @param {string|null|undefined} routeMode
 * @returns {boolean}
 */
export function isIntegratedScientificRoute(routeMode) {
  if (!routeMode || routeMode === 'unknown') return false;
  if (isPreviewRoute(routeMode)) return false;
  if (INTEGRATED_ROUTE_MODES.has(routeMode)) return true;
  // Unknown future integrated modes are allowed unless explicitly preview.
  return !isPreviewRoute(routeMode);
}

/**
 * @param {string|null|undefined} routeMode
 * @returns {boolean}
 */
export function canCommitScientificRecord(routeMode) {
  return isIntegratedScientificRoute(routeMode);
}

/**
 * @param {object|null|undefined} committedRun
 * @returns {object|null}
 */
export function scientificCommittedRun(committedRun) {
  if (!committedRun?.response) return null;
  const route = committedRun.route_mode || routeModeFromSimulation(committedRun.response);
  if (!isIntegratedScientificRoute(route)) return null;
  return committedRun;
}

/**
 * @param {string|null|undefined} routeMode
 * @returns {string|null}
 */
export function previewProvenanceLabel(routeMode) {
  if (isLocalFallbackRoute(routeMode)) return SCHEMATIC_PREVIEW_LABEL;
  if (isStreamPreviewRoute(routeMode)) return STREAM_ANALYTIC_ENVELOPE_LABEL;
  return null;
}

/**
 * @param {object|null|undefined} simulationData
 * @returns {boolean}
 */
export function showQuantitativeReportingProxy(simulationData) {
  return !isLocalFallbackRoute(routeModeFromSimulation(simulationData));
}

/**
 * Sanitize fallback collapse summary so schematic coefficients cannot exceed
 * the reporting-proxy ceiling or contradict radius-implied compression.
 *
 * @param {object} collapseResults
 * @returns {object}
 */
export function sanitizeFallbackCollapseResults(collapseResults) {
  if (!collapseResults || typeof collapseResults !== 'object') {
    return collapseResults;
  }
  return {
    ...collapseResults,
    max_pressure_bar: null,
    max_pressure_bar_quantitative: false,
    pressure_note:
      'Reporting-proxy pressure withheld on schematic preview until units and law match the integrated solver.',
  };
}

/**
 * @param {object} headerLines string lines for CSV / preview file headers
 * @param {string|null|undefined} routeMode
 * @returns {string[]}
 */
export function appendPreviewProvenanceHeaderLines(headerLines, routeMode) {
  const label = previewProvenanceLabel(routeMode);
  if (!label) return headerLines;
  return [
    ...headerLines,
    `# Preview provenance: ${label}`,
    '# Scientific save and analytics export are disabled for this route.',
  ];
}

/**
 * Locate frame index with maximum finite numeric field.
 *
 * @param {object[]} frames
 * @param {(frame: object) => number|null|undefined} pick
 * @returns {{ index: number, frame: object, value: number }|null}
 */
export function frameExtremum(frames, pick) {
  if (!Array.isArray(frames) || frames.length === 0) return null;
  let best = null;
  for (let index = 0; index < frames.length; index += 1) {
    const raw = pick(frames[index]);
    const value = typeof raw === 'number' && Number.isFinite(raw) ? raw : null;
    if (value == null) continue;
    if (!best || value > best.value) {
      best = { index, frame: frames[index], value };
    }
  }
  return best;
}

/**
 * Attach normalized_time to an extremum record for stream previews.
 *
 * @param {{ index: number, frame: object, value: number }|null} ext
 * @returns {object|null}
 */
export function extremaWithTime(ext) {
  if (!ext) return null;
  const t = ext.frame?.normalized_time;
  return {
    frame_index: ext.index,
    normalized_time: typeof t === 'number' && Number.isFinite(t) ? t : null,
    value: ext.value,
  };
}