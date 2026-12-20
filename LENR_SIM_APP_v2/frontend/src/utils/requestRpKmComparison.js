/**
 * Opt-in RP/KM comparison request. Named-case Run stays production-only.
 */

import { apiClient } from '../api/client';
import { comparisonRequestPayload } from './rpKmComparison';

const BUBBLE_LATTICE_ENDPOINT = '/api/unified/bubble-lattice';
const COMPARISON_TIMEOUT_MS = 60000;

/**
 * @param {object} requestPayload Committed bubble-lattice request body.
 * @returns {Promise<object>} dynamics_comparison block, or {} if absent.
 */
export async function requestRpKmComparison(requestPayload) {
  const payload = comparisonRequestPayload(requestPayload);
  const response = await apiClient.post(BUBBLE_LATTICE_ENDPOINT, payload, {
    timeout: COMPARISON_TIMEOUT_MS,
  });
  const comparison = response?.data?.dynamics_comparison;
  if (!comparison || typeof comparison !== 'object' || Array.isArray(comparison)) {
    return {};
  }
  return comparison;
}
