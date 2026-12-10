/**
 * Application Version Configuration
 * Centralized version information for the LENR Simulation Platform
 *
 * R2-12: FE also exposes a build artifact id and compares against GET /api/version.
 * Markers stay in lockstep with backend APP_VERSION — do not bump here without
 * the four-marker release process.
 */

function readMetaEnv() {
  try {
    // Avoid direct import.meta syntax so Jest/CommonJS can parse this file.
    return Function(
      'try { return (typeof import !== "undefined" && import.meta && import.meta.env) ? import.meta.env : {}; } catch (_) { return {}; }'
    )();
  } catch (_) {
    return {};
  }
}

const metaEnv = readMetaEnv();

export const APP_VERSION = '0.4.3-beta';
export const APP_NAME = 'LENR Simulation Platform';

/** Engine schema id mirrored from backend runtime manifest. */
export const ENGINE_SCHEMA = 'lenr-engine-schema-v1';

/** Run-export schema lock (lenr-run-export-v1). */
export const RUN_EXPORT_SCHEMA = 'lenr-run-export-v1';

/**
 * Frontend artifact / build id.
 * Prefer Vite/CI inject (VITE_BUILD_ID); fall back to the release marker so
 * local/dev still has a stable identity without inventing a git SHA.
 */
export const FRONTEND_BUILD_ID = (
  process.env.REACT_APP_BUILD_ID ||
  metaEnv.VITE_BUILD_ID ||
  process.env.VITE_BUILD_ID ||
  APP_VERSION
).toString();

/**
 * Detect FE↔BE release marker mismatch (R2-12).
 * Empty/missing backend version is treated as unreachable, not a mismatch.
 */
export function detectVersionMismatch({
  frontendVersion = APP_VERSION,
  backendVersion,
} = {}) {
  const fe = (frontendVersion || '').trim();
  const be = (backendVersion || '').trim();
  if (!fe || !be) {
    return {
      mismatched: false,
      reason: !be ? 'backend_unavailable' : 'frontend_unavailable',
      frontendVersion: fe || null,
      backendVersion: be || null,
    };
  }
  if (fe === be) {
    return {
      mismatched: false,
      reason: null,
      frontendVersion: fe,
      backendVersion: be,
    };
  }
  return {
    mismatched: true,
    reason: 'version_mismatch',
    frontendVersion: fe,
    backendVersion: be,
  };
}
