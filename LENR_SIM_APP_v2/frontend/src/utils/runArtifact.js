/**
 * Offline restore of a frozen bubble-run artifact.
 * A fresh /api/unified/export file is not an archive of that run.
 */
import { RUN_SNAPSHOT_SCHEMA, buildCommittedRunSnapshot } from './runIdentity';

export const UNIFIED_EXPORT_SCHEMA = 'lenr-run-export-v1';

/**
 * @param {unknown} raw
 * @returns {{ ok: true, snapshot: object } | { ok: false, reason: string }}
 */
export function restoreCommittedRunFromArtifact(raw) {
  let artifact = raw;
  if (typeof raw === 'string') {
    try {
      artifact = JSON.parse(raw);
    } catch {
      return { ok: false, reason: 'Saved run file is not valid JSON.' };
    }
  }
  if (!artifact || typeof artifact !== 'object') {
    return { ok: false, reason: 'Saved run file is empty.' };
  }
  if (artifact.schema_version === UNIFIED_EXPORT_SCHEMA) {
    return {
      ok: false,
      reason: 'A fresh unified-model export is a new calculation, not a frozen bubble-run archive.',
    };
  }
  if (artifact.schema !== RUN_SNAPSHOT_SCHEMA) {
    return { ok: false, reason: 'File is not a saved bubble-run archive.' };
  }
  if (!artifact.run_id || !artifact.response || !artifact.ui_parameters) {
    return { ok: false, reason: 'Saved bubble run is missing run ID, inputs, or response.' };
  }

  const snapshot = buildCommittedRunSnapshot({
    runId: artifact.run_id,
    committedAt: artifact.committed_at || artifact.saved_at || null,
    requestPayload: artifact.request || artifact.request_payload || {},
    uiParameters: artifact.ui_parameters,
    selectedSystem: artifact.selected_system,
    rateMode: artifact.rate_mode,
    includeUncertainty: artifact.include_uncertainty,
    uncertaintySamples: artifact.uncertainty_samples,
    randomSeed: artifact.random_seed,
    eventBasis: artifact.event_basis,
    simulationData: artifact.response,
    physicalClockSelection: artifact.physical_clock_selection,
    routeMode: artifact.route_mode,
    backendGitSha: artifact.model_revision?.backend_git_sha,
  });
  snapshot.model_revision = artifact.model_revision || null;
  snapshot.saved_at = artifact.saved_at || null;
  return { ok: true, snapshot };
}
