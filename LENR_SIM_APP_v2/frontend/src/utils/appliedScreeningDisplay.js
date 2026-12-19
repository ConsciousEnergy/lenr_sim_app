/**
 * Display helpers for applied screening on Unified Theory chips.
 * Presentation ceiling (1e5) stays bookkeeping; chips show the product factor.
 */

import { isScreeningAccuracyLicensed } from './review03BadgeLabels';

/** Default F07 accuracy ceiling on U_e/E (model assumption for ≪ 1). */
export const SCREENING_LICENSE_MAX_UE_OVER_E = 0.1;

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

export function formatScreeningLicenseBrief(simulationData) {
  const screening = screeningProvenanceFromRun(simulationData);
  if (!screening || isScreeningAccuracyLicensed(screening)) return null;

  const ueOverE = Number(screening.ue_over_e);
  const licenseCeiling = Number(screening.accuracy_max_ue_over_e);
  const epsilon = Number.isFinite(licenseCeiling)
    ? licenseCeiling
    : SCREENING_LICENSE_MAX_UE_OVER_E;
  const status =
    screening.physical_status
    || screeningSaturationCell(simulationData)?.physical_status
    || 'omitted_not_licensed';
  const ueText = Number.isFinite(ueOverE) ? ueOverE.toExponential(2) : 'unreported';
  const applied = formatAppliedMechanismValue(appliedScreeningFactor(simulationData));

  return (
    `Ue/E ${ueText} vs license ${epsilon}; `
    + `physical screening ${status} (applied ${applied}).`
  );
}
