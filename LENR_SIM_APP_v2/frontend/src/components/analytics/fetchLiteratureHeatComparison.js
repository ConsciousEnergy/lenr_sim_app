/**
 * Live Miles / Kasagi / McKubre literature heat comparison catalog.
 *
 * Fetches GET /api/analytics/literature-heat-comparison and validates honesty
 * locks. Callers keep the SPA freeze as fallback.
 */

import { apiClient } from '../../api/client';

export const LITERATURE_HEAT_COMPARISON_PATH = '/api/analytics/literature-heat-comparison';

/**
 * @param {unknown} payload
 * @returns {boolean}
 */
export function isHonestLiteratureHeatComparison(payload) {
  if (!payload || typeof payload !== 'object') return false;
  const row = /** @type {Record<string, unknown>} */ (payload);
  if (row.closes_eq_open !== false) return false;
  if (row.lenr_proved !== false) return false;
  if (row.claim_tier_raised !== false) return false;
  if (row.engine_fitted_to_literature_watts !== false) return false;
  if (row.is_experimental_proof !== false) return false;
  if (row.schema != null && row.schema !== 'lenr-literature-heat-comparison-v1') return false;
  if (row.n_rows !== 5) return false;
  if (!Array.isArray(row.rows) || row.rows.length !== 5) return false;
  const ids = row.rows.map((entry) => (
    entry && typeof entry === 'object' ? entry.literature_id : null
  ));
  return (
    ids.includes('miles-1993')
    && ids.includes('kasagi-nicu-radiant-2026')
    && ids.includes('kasagi-ni-radiant-2026')
    && ids.includes('mckubre-sri-p13-p14-1992')
    && ids.includes('mckubre-high-loading-1998')
  );
}

/**
 * @param {{ signal?: AbortSignal }} [opts]
 * @returns {Promise<object | null>}
 */
export async function fetchLiteratureHeatComparison(opts = {}) {
  try {
    const response = await apiClient.get(LITERATURE_HEAT_COMPARISON_PATH, {
      signal: opts.signal,
      suppressErrorLog: true,
    });
    const payload = response?.data;
    if (!isHonestLiteratureHeatComparison(payload)) return null;
    return payload;
  } catch {
    return null;
  }
}
