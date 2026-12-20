/**
 * Researcher-facing labels for simulation route_mode values.
 * Raw IDs stay in export files, analytics payloads, and Developer detail.
 */

const ROUTE_MODE_LABELS = Object.freeze({
  bubble_lattice_legacy: 'Bubble–lattice model',
  bubble_lattice_stream: 'Bubble–lattice preview',
  local_fallback: 'Schematic preview',
  api: 'Integrated model',
  legacy_unified_model: 'Unified model',
  theory_pipeline: 'Theory pipeline',
  server_export: 'Model run export',
});

/**
 * @param {string|null|undefined} routeMode
 * @returns {string}
 */
export function formatRouteModeLabel(routeMode) {
  if (!routeMode) return 'Unknown';
  const key = String(routeMode);
  if (ROUTE_MODE_LABELS[key]) return ROUTE_MODE_LABELS[key];
  return key.replaceAll('_', ' ');
}

const PRESSURE_CHOICE_LABELS = Object.freeze({
  reporting_proxy: 'Reporting-proxy pressure',
  gas_law: 'Solver gas-law pressure',
});

/**
 * @param {string|null|undefined} choice
 * @returns {string}
 */
export function formatEnhancementPressureChoiceLabel(choice) {
  if (!choice) return PRESSURE_CHOICE_LABELS.reporting_proxy;
  const key = String(choice);
  return PRESSURE_CHOICE_LABELS[key] || key.replaceAll('_', ' ');
}
