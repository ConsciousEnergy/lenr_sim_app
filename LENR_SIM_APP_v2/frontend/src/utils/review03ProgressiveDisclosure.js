/**
 * Review 03 §3 / M09 — scientific conclusion first, with status-gated copy.
 * AFFIRM, EQ-OPEN, formal IDs, provenance and schema diagnostics stay out of
 * the lead sentence. Copy appears only when the matching statuses apply.
 */

import { isScreeningAccuracyLicensed } from './review03BadgeLabels';
import { reactionIdentityFromRun } from './reactionIdentity';

export const DETAIL_LEVELS = ['explorer', 'researcher', 'developer'];
export const DEFAULT_DETAIL_LEVEL = 'explorer';

export const TWO_BODY_BELOW_DISPLAY =
  'The selected two-body calculation is below the numerical display range.';
export const SCREENING_OUTSIDE_RANGE =
  'Screening omitted — small-shift approximation outside its domain.';
export const PAPER_BENCHMARK_FIXED_EXPOSURE =
  'The separate paper benchmark assumes a fixed exposure.';
export const PAPER_BENCHMARK_SUPPLY_BASIS =
  'Supply active volume and duty. Drive cycles set the simulated duration.';
export const NI_H_UNSUPPORTED_FIRST_RESULT =
  'The selected proton–proton channel has no rate model in this release. Event count and heat comparison are unavailable. You can still compare bubble dynamics. The bubble gas in this preset is deuterium.';

export function normalizeDetailLevel(value) {
  const key = String(value || '').trim().toLowerCase();
  return DETAIL_LEVELS.includes(key) ? key : DEFAULT_DETAIL_LEVEL;
}

export function missingReactantName(simulationData, parameters) {
  const spec = simulationData?.reaction_spec || {};
  const rateStatus = spec.rate_status
    || simulationData?.reaction_rate_engine?.rate?.rate_status
    || null;
  const requested = spec.requested_reactant ?? parameters?.reactant;
  const label = String(requested ?? '').trim();
  const identity = reactionIdentityFromRun(simulationData, parameters);

  if (!label) {
    return 'reactant (none selected)';
  }
  if (
    rateStatus === 'loaded_isotope_unknown'
    || spec.reaction_id === 'unresolved'
    || (!identity.loadedIsotope && (rateStatus || spec.reaction_id))
  ) {
    return label;
  }
  return null;
}

export function rateStatusOf(simulationData) {
  return simulationData?.reaction_rate_engine?.rate?.rate_status
    || simulationData?.reaction_spec?.rate_status
    || null;
}

export function twoBodyBelowDisplayRange(simulationData) {
  const rate = simulationData?.reaction_rate_engine?.rate;
  if (!rate) return false;
  const mode = String(rate.mode || 'two_body');
  if (mode !== 'two_body') return false;
  if (rate.rate_status && rate.rate_status !== 'computed') return false;
  const valueStatus = rate.provenance?.rate_value_status;
  if (valueStatus === 'exact_zero') return false;
  if (rate.rate_per_m3_s == null || rate.rate_per_m3_s === '') return false;
  if (valueStatus === 'underflow') return true;
  const numeric = Number(rate.rate_per_m3_s);
  return Number.isFinite(numeric) && numeric === 0 && valueStatus === 'underflow';
}

export function screeningOutsideSupportedRange(simulationData) {
  const screening = simulationData?.collapse_results?.mechanism_provenance?.screening;
  if (!screening) return false;
  if (isScreeningAccuracyLicensed(screening)) return false;
  return screening.accuracy_licensed === false
    || screening.approximation_license === 'approximation_not_licensed'
    || screening.approximation_license === 'outside_supported_range';
}

function eventBasisComplete(eventBasis) {
  if (!eventBasis) return false;
  const volume = eventBasis.volumeM3 ?? eventBasis.active_volume_m3;
  const exposure = eventBasis.dutyFraction ?? eventBasis.exposure;
  const duration = eventBasis.duration;
  const hasNumber = (value) => value !== '' && value != null && Number.isFinite(Number(value));
  return hasNumber(volume) && hasNumber(exposure) && hasNumber(duration);
}

export function paperBenchmarkNeedsExposure(simulationData, eventBasis) {
  const rateStatus = rateStatusOf(simulationData);
  if (rateStatus && rateStatus !== 'computed') return false;
  const oq = simulationData?.open_questions;
  if (!oq) return false;
  const events = oq.when?.active_expected_events;
  if (events?.status === 'computed' && (events.n_events != null || events.log10_n_events != null)) {
    return false;
  }
  if (eventBasisComplete(eventBasis) && events?.status === 'computed') return false;
  const hasPaper = Boolean(
    oq.when?.paper_benchmark
    || oq.q_statistical?.paper_benchmark
    || oq.q_statistical?.n_events_log10_two_body != null
    || oq.determination?.status === 'RATE_BUDGET_DOES_NOT_CLOSE',
  );
  return hasPaper;
}

export function channelNotComputedSentence(simulationData, parameters) {
  const rateStatus = rateStatusOf(simulationData);
  if (!rateStatus || rateStatus === 'computed') return null;
  const identity = reactionIdentityFromRun(simulationData, parameters);
  if (
    rateStatus === 'unsupported_channel'
    && identity.reactionId === 'p(p,e+nu)d'
  ) {
    return NI_H_UNSUPPORTED_FIRST_RESULT;
  }
  const reactionPart = identity.reactionId ? ` ${identity.reactionId}` : '';
  return `The selected channel${reactionPart} is not computed (${String(rateStatus)}). Event count and heat comparison are unavailable.`;
}

export function deriveFirstResultConclusion(simulationData, parameters, eventBasis) {
  const missing = missingReactantName(simulationData, parameters);
  if (missing) {
    return {
      kind: 'missing_reactant',
      missingReactant: missing,
      sentences: [
        `Missing reactant: ${missing}. Identify the loaded isotope before any rate is shown.`,
      ],
      showRate: false,
    };
  }

  const sentences = [];
  const rateStatus = rateStatusOf(simulationData);
  const channelSentence = channelNotComputedSentence(simulationData, parameters);
  if (channelSentence) {
    sentences.push(channelSentence);
  }
  if (twoBodyBelowDisplayRange(simulationData)) {
    sentences.push(TWO_BODY_BELOW_DISPLAY);
  }
  if (screeningOutsideSupportedRange(simulationData)) {
    sentences.push(SCREENING_OUTSIDE_RANGE);
  }
  if (paperBenchmarkNeedsExposure(simulationData, eventBasis)) {
    sentences.push(PAPER_BENCHMARK_FIXED_EXPOSURE);
    sentences.push(PAPER_BENCHMARK_SUPPLY_BASIS);
  }

  if (!channelSentence && sentences.length === 0) {
    sentences.push(
      'This run reports modelled collapse and rate outputs. They are scenario estimates, not a laboratory measurement.',
    );
  }

  return {
    kind: 'status_gated',
    missingReactant: null,
    sentences,
    showRate: rateStatus === 'computed' || rateStatus == null,
  };
}

export function firstResultPlainText(conclusion) {
  return (conclusion?.sentences || []).join(' ');
}
