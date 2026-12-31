/**
 * Display helpers for applied screening on Unified Theory chips.
 * Presentation ceiling (1e5) stays bookkeeping; chips show the product factor.
 */

import { isScreeningAccuracyLicensed } from './review03BadgeLabels';

/** Default F07 accuracy ceiling on U_e/E (model assumption for ≪ 1). */
export const SCREENING_LICENSE_MAX_UE_OVER_E = 0.1;

/** D13 wording. Shown only when the small-shift check is the omission reason. */
export const SCREENING_OMITTED_SMALL_SHIFT_LABEL =
  'Screening omitted — small-shift approximation outside its domain';
export const SCREENING_OMITTED_OVERFLOW_LABEL =
  'Screening omitted — licensed factor too large to represent';
export const SCREENING_STATUS_UNREPORTED_LABEL =
  'Screening status not reported for this preview';

const BREAKDOWN_SKIP_KEYS = new Set(['total', 'prediction', 'saturation']);

export function screeningProvenanceFromRun(simulationData) {
  return simulationData?.collapse_results?.mechanism_provenance?.screening || null;
}

export function screeningSaturationCell(simulationData) {
  return (
    simulationData?.peak_conditions?.enhancement_breakdown?.saturation?.mechanisms?.screening
    || null
  );
}

export function isScreeningPhysicalOmitted(simulationData) {
  const screening = screeningProvenanceFromRun(simulationData);
  const cell = screeningSaturationCell(simulationData);
  const status = cell?.physical_status || screening?.physical_status;
  if (typeof status === 'string' && status.startsWith('omitted')) return true;
  if (cell?.entered_product === false) return true;
  if (screening && !isScreeningAccuracyLicensed(screening)) return true;
  return false;
}

/**
 * Why physical screening was left out of the product, or null when it entered
 * or no screening record exists.
 * - small_shift_check: EQ-ASSEN-ACC-01 failed (U_e/E above the 0.1 ceiling)
 * - licensed_overflow: licensed but too large for float64
 * - unreported: screening omitted, but the record does not name the reason
 */
export function screeningOmissionReason(simulationData) {
  if (!isScreeningPhysicalOmitted(simulationData)) return null;
  const screening = screeningProvenanceFromRun(simulationData);
  const cell = screeningSaturationCell(simulationData);
  const status = cell?.physical_status || screening?.physical_status;
  if (status === 'omitted_overflow') return 'licensed_overflow';
  if (status === 'omitted_not_licensed') return 'small_shift_check';
  if (
    screening
    && (screening.accuracy_licensed === false
      || screening.approximation_license === 'approximation_not_licensed')
  ) {
    return 'small_shift_check';
  }
  return 'unreported';
}

export function screeningOmissionLabel(reason) {
  if (reason === 'small_shift_check') return SCREENING_OMITTED_SMALL_SHIFT_LABEL;
  if (reason === 'licensed_overflow') return SCREENING_OMITTED_OVERFLOW_LABEL;
  if (reason === 'unreported') return SCREENING_STATUS_UNREPORTED_LABEL;
  return null;
}

/**
 * Factor that entered the enhancement product.
 * Prefer saturation.applied_value; identity (1.0) when physical screening was omitted.
 * Presentation ceiling on enhancement_breakdown.screening is bookkeeping only.
 */
export function appliedScreeningFactor(simulationData) {
  const screening = screeningProvenanceFromRun(simulationData);
  const cell = screeningSaturationCell(simulationData);
  if (Number.isFinite(Number(cell?.applied_value))) {
    return Number(cell.applied_value);
  }
  if (isScreeningPhysicalOmitted(simulationData)) {
    return 1.0;
  }
  if (Number.isFinite(Number(screening?.physical_enhancement))) {
    return Number(screening.physical_enhancement);
  }
  const breakdownValue = simulationData?.peak_conditions?.enhancement_breakdown?.screening;
  if (Number.isFinite(Number(breakdownValue))) {
    return Number(breakdownValue);
  }
  return 1.0;
}

/**
 * Screening value a display surface should show for a run: the applied factor
 * and omission status. `hasRecord` is false when the run carries no screening
 * provenance or saturation cell, so callers keep their existing fallback.
 */
export function screeningDisplayStatus(simulationData) {
  const hasRecord = Boolean(
    screeningProvenanceFromRun(simulationData) || screeningSaturationCell(simulationData),
  );
  const reason = screeningOmissionReason(simulationData);
  return {
    hasRecord,
    omitted: reason != null,
    reason,
    label: screeningOmissionLabel(reason),
    applied: hasRecord ? appliedScreeningFactor(simulationData) : null,
  };
}

/**
 * Copy of a breakdown whose `screening` entry is the applied factor.
 * Display surfaces must not read the display-capped 1e5 bookkeeping value.
 */
export function breakdownWithAppliedScreening(breakdown, simulationData) {
  if (!breakdown || typeof breakdown !== 'object') return breakdown;
  const status = screeningDisplayStatus(simulationData);
  if (!status.hasRecord) return breakdown;
  return { ...breakdown, screening: status.applied };
}

export function formatAppliedMechanismValue(value) {
  const numeric = Number(value);
  if (!Number.isFinite(numeric)) return '—';
  if (numeric === 1) return '1.0';
  return numeric.toExponential(1);
}

export function formatScreeningMechanismChipLabel(simulationData) {
  const applied = appliedScreeningFactor(simulationData);
  const formatted = formatAppliedMechanismValue(applied);
  if (isScreeningPhysicalOmitted(simulationData)) {
    return `screening: ${formatted} omitted`;
  }
  return `screening: ${formatted}`;
}

/**
 * Rank top-mechanism chips from applied factors.
 * Omitted screening is listed as 1.0 / omitted and is not ranked by the 1e5 ceiling.
 */
export function deriveTopMechanismChips(simulationData, { limit = 3 } = {}) {
  const breakdown = simulationData?.peak_conditions?.enhancement_breakdown || {};
  const screening = screeningProvenanceFromRun(simulationData);
  const cell = screeningSaturationCell(simulationData);
  const hasScreeningTruth = Boolean(screening || cell);
  const omitted = isScreeningPhysicalOmitted(simulationData);
  const applied = hasScreeningTruth
    ? appliedScreeningFactor(simulationData)
    : breakdown.screening;

  const ranked = Object.entries(breakdown)
    .filter(
      ([key, value]) =>
        !BREAKDOWN_SKIP_KEYS.has(key)
        && typeof value === 'number'
        && Number.isFinite(value),
    )
    .map(([name, value]) => {
      if (name === 'screening' && hasScreeningTruth) {
        return { name, value: applied };
      }
      return { name, value };
    })
    .filter(({ name, value }) => {
      if (name === 'screening' && omitted) return false;
      return value > 1;
    })
    .sort((a, b) => b.value - a.value)
    .slice(0, limit)
    .map(({ name, value }) => ({
      name,
      value,
      label:
        name === 'screening'
          ? formatScreeningMechanismChipLabel(simulationData)
          : `${name}: ${formatAppliedMechanismValue(value)}`,
    }));

  if (!omitted) return ranked;

  return [
    {
      name: 'screening',
      value: Number.isFinite(Number(applied)) ? Number(applied) : 1.0,
      label: formatScreeningMechanismChipLabel(simulationData),
    },
    ...ranked,
  ];
}

function finiteOrNull(value) {
  if (value == null || value === '') return null;
  const numeric = Number(value);
  return Number.isFinite(numeric) ? numeric : null;
}

function formatEv(value) {
  if (value >= 100) return value.toFixed(0);
  if (value >= 1) return value.toFixed(2);
  return value.toPrecision(2);
}

function formatRatio(value) {
  return String(Math.round(value)).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

/**
 * Plain-language explanation of an omitted screening factor.
 * Returns null when screening was licensed or no screening record exists.
 */
export function formatScreeningLicenseBrief(simulationData) {
  const reason = screeningOmissionReason(simulationData);
  if (!reason) return null;
  const applied = formatAppliedMechanismValue(appliedScreeningFactor(simulationData));
  const omittedTail =
    `Screening is left out of this result (applied factor ${applied}). `
    + 'That does not show screening is absent in a real material.';

  if (reason === 'licensed_overflow') {
    return `The licensed screening factor is too large to represent as a number. ${omittedTail}`;
  }
  if (reason === 'unreported') {
    return `This preview does not report why screening was left out. ${omittedTail}`;
  }

  const screening = screeningProvenanceFromRun(simulationData) || {};
  const ue = finiteOrNull(screening.screening_potential_ev);
  const energy = finiteOrNull(screening.thermal_energy_ev);
  const ratio = finiteOrNull(screening.ue_over_e)
    ?? (ue != null && energy ? ue / energy : null);
  const ceiling = finiteOrNull(screening.accuracy_max_ue_over_e)
    ?? SCREENING_LICENSE_MAX_UE_OVER_E;

  if (ue == null || energy == null || ratio == null) {
    return (
      'The Assenbaum small-shift check failed: the screening potential is too large '
      + `compared with the collision energy for this formula (used only up to a ratio of ${ceiling}). `
      + omittedTail
    );
  }
  const comparison = ratio > ceiling ? 'far larger than' : 'compared with';
  return (
    `Screening potential ${formatEv(ue)} eV is ${comparison} the ${formatEv(energy)} eV `
    + `collision energy (ratio ${formatRatio(ratio)}; this formula is used `
    + `only up to ${ceiling}). ${omittedTail}`
  );
}

/**
 * "Free-particle reference · S-factor extrapolated · collapse-peak input" for
 * the two-body rate, from fields the backend already reports. Null when the
 * run carries no rate engine block.
 */
export function formatRateInputHonestyLabel(simulationData) {
  const engine = simulationData?.reaction_rate_engine;
  const rate = engine?.rate;
  if (!rate) return null;
  const parts = [];
  const mode = String(rate.mode || 'two_body');
  if (mode === 'two_body') parts.push('Free-particle reference');
  const extrapolated = rate.s_factor_extrapolated ?? rate.provenance?.s_factor_extrapolated;
  const rangeStatus = rate.s_factor_range_status ?? rate.provenance?.s_factor_range_status;
  if (extrapolated === true) {
    parts.push(
      rangeStatus === 'straddles_declared_range_edge'
        ? 'S-factor partly extrapolated'
        : 'S-factor extrapolated',
    );
  }
  const inputs = engine.inputs || {};
  if (inputs.evaluated_at === 'collapse_peak') {
    const temperature = finiteOrNull(inputs.temperature_k);
    parts.push(
      temperature != null
        ? `collapse-peak input (${temperature.toFixed(1)} K)`
        : 'collapse-peak input',
    );
  }
  return parts.length ? parts.join(' · ') : null;
}
