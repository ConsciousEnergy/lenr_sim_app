/**
 * Live frozen holdout / typed residual board for Analytics Evidence.
 *
 * Fetches GET /api/analytics/holdout-status-board and validates honesty locks.
 * Callers keep the SPA freeze as fallback — never invent σ_Q, never treat
 * seed watts as measurements, never flip lenr_proved / EQ-OPEN.
 */

import { API_BASE_URL } from '../../config/api';

export const HOLDOUT_STATUS_BOARD_PATH = '/api/analytics/holdout-status-board';

const TYPED_STATUSES = new Set([
  'not_measured',
  'seed_scale_q_not_a_measurement',
  'missing_sigma_q',
  'computed',
]);

const PARTITIONS = new Set(['train', 'holdout', 'excluded']);

/**
 * @param {unknown} payload
 * @returns {boolean}
 */
export function isHonestHoldoutStatusBoard(payload) {
  if (!payload || typeof payload !== 'object') return false;
  const row = /** @type {Record<string, unknown>} */ (payload);
  if (row.closes_eq_open !== false) return false;
  if (row.lenr_proved !== false) return false;
  if (row.is_experimental_proof !== false) return false;
  if (row.schema != null && row.schema !== 'lenr-holdout-status-board-v1') return false;
  if (row.n_rows !== 19) return false;
  if (row.n_computable_holdout !== 0) return false;
  if (row.verdict !== 'insufficient_holdout_data') return false;
  if (!Array.isArray(row.rows) || row.rows.length !== 19) return false;
  return row.rows.every((entry) => {
    if (!entry || typeof entry !== 'object') return false;
    const item = /** @type {Record<string, unknown>} */ (entry);
    return (
      typeof item.literature_id === 'string' &&
      PARTITIONS.has(/** @type {string} */ (item.partition)) &&
      TYPED_STATUSES.has(/** @type {string} */ (item.residual_status))
    );
  });
}

/**
 * @param {{ signal?: AbortSignal, fetchImpl?: typeof fetch }} [opts]
 * @returns {Promise<object | null>}
 */
export async function fetchHoldoutStatusBoard(opts = {}) {
  let fetchImpl = opts.fetchImpl || null;
  if (!fetchImpl && typeof fetch === 'function') {
    fetchImpl = fetch;
  }
  if (!fetchImpl) return null;
  const url = `${API_BASE_URL}${HOLDOUT_STATUS_BOARD_PATH}`;
  try {
    const response = await fetchImpl(url, {
      method: 'GET',
      headers: { Accept: 'application/json' },
      signal: opts.signal,
    });
    if (!response.ok) return null;
    const payload = await response.json();
    if (!isHonestHoldoutStatusBoard(payload)) return null;
    return payload;
  } catch {
    return null;
  }
}
