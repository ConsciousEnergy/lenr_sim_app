/**
 * Labels for the solver that ran, that solver's validity band, and the model
 * bubble fill. Compressibility labels are model bookkeeping, not laboratory
 * bubble measurements. Gas fill stays the reported model label.
 */

import { formatMach, formatRadiusUm, hasCollapseExtremaReadout } from './collapseExtremaReadout';

export const SOLVER_LABELS = {
  rayleigh_plesset: 'Rayleigh–Plesset',
  keller_miksis: 'Keller–Miksis',
};

export const SOLVER_VALIDITY_LABELS = {
  incompressible_valid: 'inside RP incompressible band',
  compressibility_marginal: 'RP compressibility marginal',
  rp_outside_validity: 'outside RP validity band',
  weakly_compressible_valid: 'inside KM weakly compressible band',
  km_marginal: 'KM marginal band',
  km_outside_validity: 'outside KM validity band',
};

export const GAS_FILL_HONESTY =
  'Bubble fill is a model gas label, not a laboratory measurement.';

export const VALIDITY_HONESTY =
  'This validity band applies to the solver that ran. It is model bookkeeping, not a laboratory bubble measurement.';

function dynamicsOf(simulationData) {
  return simulationData?.collapse_results?.bubble_dynamics || {};
}

export function resolveSolverThatRan(simulationData) {
  const dynamics = dynamicsOf(simulationData);
  const raw = dynamics.solver_that_ran || dynamics.bounds_solver_used || dynamics.mode;
  if (!raw) return null;
  const key = String(raw).toLowerCase();
  return {
    key,
    label: SOLVER_LABELS[key] || String(raw).replace(/_/g, ' '),
    kmAutoSelected: Boolean(dynamics.km_auto_selected),
  };
}

export function resolveSolverValidity(simulationData) {
  const dynamics = dynamicsOf(simulationData);
  const reported = dynamics.solver_validity;
  if (reported?.regime) return reported;
  const production = simulationData?.collapse_results?.collapse_extrema_readout?.production?.validity;
  if (production?.regime) return production;
  return null;
}

export function formatSolverValidityBand(validity) {
  if (!validity?.regime) return 'validity band not reported';
  const regime = SOLVER_VALIDITY_LABELS[validity.regime] || validity.regime;
  const band = validity.within_validity === false ? 'outside band' : 'within reported band';
  const mach = validity.peak_mach != null ? ` · production Mach ${formatMach(validity.peak_mach)}` : '';
  return `${regime} (${band})${mach}`;
}

export function resolveModelGasFill(simulationData) {
  const dynamics = dynamicsOf(simulationData);
  const fill = dynamics.gas_fill;
  const gasType = fill?.gas_type || dynamics.gas_type;
  if (!gasType) return null;
  const gamma = fill?.polytropic_index ?? dynamics.polytropic_index;
  return {
    gasType: String(gasType),
    polytropicIndex: gamma == null ? null : Number(gamma),
    kind: fill?.kind || 'model_label',
    laboratoryMeasurement: Boolean(fill?.laboratory_measurement),
    note: fill?.note || GAS_FILL_HONESTY,
  };
}

export function formatModelGasFill(fill) {
  if (!fill?.gasType) return 'model gas fill not reported';
  const gamma = Number.isFinite(fill.polytropicIndex)
    ? ` · γ ${fill.polytropicIndex.toFixed(3)}`
    : '';
  return `${fill.gasType}${gamma}`;
}

export function resolvedReadoutPointer(simulationData) {
  if (!hasCollapseExtremaReadout(simulationData)) return null;
  const resolved = simulationData.collapse_results.collapse_extrema_readout.resolved;
  const radiusUm = resolved.min_radius_m?.value_um
    ?? (resolved.min_radius_m?.value != null ? resolved.min_radius_m.value * 1e6 : null);
  return {
    resolvedRadiusUm: radiusUm,
    text:
      'This stored radius is the production fitted minimum on the retained grid. '
      + `The resolved-integrator readout is on Results`
      + (radiusUm != null ? ` (min ${formatRadiusUm(radiusUm)})` : '')
      + '. That resolved peak is model output, not a laboratory collapse.',
  };
}
