/**
 * Opt-in Rayleigh–Plesset vs Keller–Miksis comparison readout.
 * Diagnostic only: disagreement, integral ratio, and a deeper resolved
 * collapse are not a nuclear-rate claim or a winning solver.
 */

import {
  formatMach,
  formatRadiusUm,
  formatSpeedMs,
} from './collapseExtremaReadout';
import { canCommitScientificRecord, routeModeFromSimulation } from './previewBoundaries';

export const RP_KM_COMPARISON_SCHEMA = 'rp-km-comparison-v1';

export const RP_KM_HONESTY =
  'Matched-input RP vs KM is a solver diagnostic. Disagreement, the KM/RP '
  + 'enhancement-integral ratio, and a deeper resolved collapse are model output. '
  + 'They are not a nuclear-rate claim, a winning solver, or a laboratory '
  + 'measurement. Production bubble dynamics stay the default. '
  + 'lenr_proved stays false. EQ-OPEN-* stay OPEN.';

const REGIME_LABELS = {
  incompressible_valid: 'inside RP incompressible band',
  compressibility_marginal: 'RP compressibility marginal',
  rp_outside_validity: 'outside RP validity band',
  weakly_compressible_valid: 'inside KM weakly compressible band',
  km_marginal: 'KM marginal band',
  km_outside_validity: 'outside KM validity band',
};

export function hasRpKmComparison(simulationData) {
  const comparison = simulationData?.dynamics_comparison;
  return Boolean(
    comparison
      && comparison.schema === RP_KM_COMPARISON_SCHEMA
      && comparison.models?.rayleigh_plesset
      && comparison.models?.keller_miksis,
  );
}

export function canRequestRpKmComparison(simulationData) {
  return canCommitScientificRecord(routeModeFromSimulation(simulationData));
}

export function finestResolvedExtrema(modelReport) {
  const levels = modelReport?.refinement;
  if (!Array.isArray(levels) || levels.length === 0) return null;
  return levels[levels.length - 1]?.extrema || null;
}

export function formatValidity(validity) {
  if (!validity) return 'validity not reported';
  const regime = REGIME_LABELS[validity.regime] || validity.regime || 'unclassified';
  const band = validity.within_validity === false ? 'outside band' : 'within reported band';
  const mach = validity.resolved_peak_mach != null
    ? ` · resolved Mach ${formatMach(validity.resolved_peak_mach)}`
    : '';
  return `${regime} (${band})${mach}`;
}

export function formatModelExtrema(modelReport) {
  const extrema = finestResolvedExtrema(modelReport);
  if (!extrema?.min_radius_m) return 'Resolved extrema not reported';
  const radiusM = extrema.min_radius_m.value;
  const radiusUm = Number.isFinite(radiusM) ? radiusM * 1e6 : null;
  const speed = extrema.peak_wall_speed_m_s?.value;
  const mach = extrema.peak_mach?.value;
  return [
    `min ${formatRadiusUm(radiusUm)}`,
    speed != null ? `peak wall speed ${formatSpeedMs(speed)}` : null,
    mach != null ? `Mach ${formatMach(mach)}` : null,
  ].filter(Boolean).join(' · ');
}

export function formatIntegralRatio(ratio) {
  const value = Number(ratio);
  if (!Number.isFinite(value)) return 'not reported';
  return value.toFixed(2);
}

export function withDynamicsComparison(simulationData, comparison) {
  if (!simulationData) return simulationData;
  return {
    ...simulationData,
    dynamics_comparison: comparison && typeof comparison === 'object' ? comparison : {},
  };
}

export function comparisonRequestPayload(requestPayload) {
  const payload = { ...(requestPayload || {}) };
  delete payload.include_km_wall_term_study;
  delete payload.include_zero_drive_diagnostic;
  payload.include_dynamics_comparison = true;
  return payload;
}
