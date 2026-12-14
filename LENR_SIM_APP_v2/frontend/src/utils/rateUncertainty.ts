/**
 * Review 03 P0-01 — a reaction-rate interval belongs to the point only when both
 * carry the same model ID. Payloads without model IDs (pre-P0-01) cannot show
 * that, so their interval is withheld rather than displayed under the point.
 */

export interface RateModelRef {
  model_id?: string;
}

export interface RateIntervalRef {
  model_id?: string;
  status?: string;
  credible_interval?: unknown;
}

export function isRateIntervalForPoint(
  rate?: RateModelRef | null,
  uncertainty?: RateIntervalRef | null
): boolean {
  if (!rate?.model_id || !uncertainty?.model_id || !uncertainty.credible_interval) return false;
  if (uncertainty.status && uncertainty.status !== 'computed') return false;
  return uncertainty.model_id === rate.model_id;
}

const UNAVAILABLE_TEXT: Record<string, string> = {
  no_case_specific_priors: 'Uncertainty not run: no case-specific priors for this model',
  scenario_model_differs_from_point:
    'No interval for this point: the requested scenario evaluates a different model',
  duplicated_factor: 'Scenario rejected: it counts the same mechanism twice (rate-factor DAG)',
  unknown_scenario: 'Uncertainty not run: unknown scenario',
};

export function describeUncertaintyUnavailable(reason?: string): string {
  if (reason && UNAVAILABLE_TEXT[reason]) return UNAVAILABLE_TEXT[reason];
  return `Uncertainty unavailable: ${reason ?? 'unknown'}`;
}
