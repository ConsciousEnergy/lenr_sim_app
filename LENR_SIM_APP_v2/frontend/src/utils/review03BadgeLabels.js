/**
 * Review 03 §3 / M08 — badge vocabulary tied to actual predicates.
 * @see uploads/LENR_SIM_Review_03_Development_Report_2026-12-12.md §3
 */

import { ENHANCEMENT_THRESHOLDS } from './unifiedTheoryCharts';
import { isRateIntervalForPoint } from './rateUncertainty';

export const OBSERVABLE_SCENARIO_REFERENCE = ENHANCEMENT_THRESHOLDS.observable;

export function isScreeningAccuracyLicensed(screening) {
  if (!screening) return false;
  if (screening.accuracy_licensed === true) return true;
  return screening.approximation_license === 'licensed';
}

export function hasComputedUncertainty(simulationData) {
  if (!simulationData) return false;
  const collapseObs = simulationData.collapse_uncertainty?.observables;
  if (collapseObs && Object.values(collapseObs).some((o) => o?.credible_interval)) {
    return true;
  }
  const block = simulationData.reaction_rate_engine;
  return isRateIntervalForPoint(block?.rate, block?.uncertainty)
    && block.uncertainty.credible_interval.p50 != null;
}

export function formatUncertaintyBandLabel(simulationData) {
  if (!hasComputedUncertainty(simulationData)) {
    return 'Uncertainty not run';
  }
  const collapseObs = simulationData.collapse_uncertainty?.observables;
  const block = simulationData.reaction_rate_engine;
  if (collapseObs && Object.keys(collapseObs).length > 0) {
    const used = simulationData.collapse_uncertainty?.inputs?.used_draws
      ?? simulationData.collapse_uncertainty?.inputs?.n_samples;
    return used
      ? `Conditional model ranges: collapse proxy (${used} draws)`
      : 'Conditional model ranges: collapse proxy quantiles';
  }
  if (isRateIntervalForPoint(block?.rate, block?.uncertainty)) {
    return 'Conditional model ranges: reaction-rate quantiles';
  }
  return 'Conditional model ranges (see panels)';
}

export function formatElectrolyteSupportChip(supportLevel, inValidatedWindow) {
  if (inValidatedWindow) {
    return 'Electrolyte concentration within configured range';
  }
  if (supportLevel === 'soft_extrapolation') {
    return 'Electrolyte: soft extrapolation window';
  }
  if (supportLevel === 'unsupported') {
    return 'Electrolyte: outside supported range';
  }
  return 'Electrolyte: configured range check';
}

export function formatElectrolyteRegimeChip(flags) {
  if (flags?.electrolyte_molarity_validated_window) {
    return 'Electrolyte concentration within configured range';
  }
  if (flags?.electrolyte_molarity_soft_window) {
    return 'Electrolyte: soft extrapolation (1.0–2.0 mol/L)';
  }
  return 'Electrolyte: outside configured range';
}

export function formatPreviewElectrolyteSupport(level) {
  const normalized = String(level || '').toLowerCase();
  if (normalized === 'validated') {
    return 'Electrolyte concentration within configured range';
  }
  if (normalized === 'soft extrapolation' || normalized === 'soft_extrapolation') {
    return 'Electrolyte: soft extrapolation window';
  }
  if (normalized === 'unsupported') {
    return 'Electrolyte: outside supported range';
  }
  return `Support: ${level}`;
}

export function formatPhysicsGovernedLabel(governedTotal, governedLog10) {
  if (typeof governedTotal === 'number' && Number.isFinite(governedTotal)) {
    return `Constrained scenario estimate: ${governedTotal.toExponential(2)}`;
  }
  if (typeof governedLog10 === 'number' && Number.isFinite(governedLog10)) {
    return `Constrained scenario estimate: 10^${governedLog10.toFixed(2)}`;
  }
  return 'Constrained scenario estimate';
}

export function formatTransmutationValidationChip(match, totalCandidates) {
  if (match === 'none' || !match) {
    return 'Exploratory table candidate: no match';
  }
  const n = totalCandidates || 0;
  return `Exploratory table candidate: ${n} ${match}`;
}

export function deriveEnhancementIndicatorMetrics(peakEnhancement, scenarioReference = OBSERVABLE_SCENARIO_REFERENCE) {
  const peak = Math.max(Number(peakEnhancement) || 1, 1);
  const ref = Math.max(Number(scenarioReference) || OBSERVABLE_SCENARIO_REFERENCE, 1);
  const log10Peak = Math.log10(peak);
  const log10Reference = Math.log10(ref);
  const linearFractionOfReference = (peak / ref) * 100;
  return {
    peak,
    ref,
    log10Peak,
    log10Reference,
    linearFractionOfReference,
    linearBarValue: Math.min(linearFractionOfReference, 100),
  };
}

/**
 * Status for the enhancement header chip — never label total enhancement as "screening enhanced"
 * when the Assenbaum accuracy license is absent.
 */
export function deriveEnhancementStatusKey(peakEnhancement, screeningLicensed) {
  const peak = Number(peakEnhancement) || 1;
  if (!screeningLicensed && peak >= ENHANCEMENT_THRESHOLDS.screening) {
    return 'screening-unavailable';
  }
  if (peak >= ENHANCEMENT_THRESHOLDS.observable) {
    return 'at-scenario-reference';
  }
  if (peak >= ENHANCEMENT_THRESHOLDS.measurable) {
    return 'below-scenario-reference';
  }
  if (screeningLicensed && peak >= ENHANCEMENT_THRESHOLDS.screening) {
    return 'licensed-screening-band';
  }
  return 'sub-threshold';
}

export function formatEnhancementStatusLabel(statusKey) {
  switch (statusKey) {
    case 'at-scenario-reference':
      return 'At log-scale scenario reference';
    case 'below-scenario-reference':
      return 'Below scenario reference band';
    case 'licensed-screening-band':
      return 'Licensed screening band (model)';
    case 'screening-unavailable':
      return 'Screening approximation unavailable';
    default:
      return 'Below model screening band';
  }
}

export function enhancementStatusColor(statusKey) {
  switch (statusKey) {
    case 'at-scenario-reference':
      return 'success';
    case 'below-scenario-reference':
      return 'warning';
    case 'licensed-screening-band':
      return 'info';
    case 'screening-unavailable':
      return 'warning';
    default:
      return 'error';
  }
}