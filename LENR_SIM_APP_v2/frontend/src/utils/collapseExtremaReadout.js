/**
 * Dual production-grid / resolved-integrator collapse readout.
 * Production extrema stay the product values. Resolved peaks are model output.
 */

export const PRODUCTION_EXTREMUM_FOLLOW_LABEL =
  'Follows the production output-grid extremum the product uses.';

export function hasCollapseExtremaReadout(simulationData) {
  const readout = simulationData?.collapse_results?.collapse_extrema_readout;
  return Boolean(
    readout
      && readout.production?.min_radius_m
      && readout.resolved?.min_radius_m,
  );
}

export function formatRadiusUm(valueUm) {
  const value = Number(valueUm);
  if (!Number.isFinite(value)) return 'N/A';
  if (Math.abs(value) < 1) return `${value.toFixed(3)} μm`;
  return `${value.toFixed(3)} μm`;
}

export function formatTimeUs(timeS) {
  const value = Number(timeS);
  if (!Number.isFinite(value)) return 'N/A';
  return `${(value * 1e6).toFixed(3)} μs`;
}

export function formatSpeedMs(value) {
  const speed = Number(value);
  if (!Number.isFinite(speed)) return 'N/A';
  if (Math.abs(speed) >= 1e4) return `${speed.toExponential(3)} m/s`;
  return `${speed.toFixed(1)} m/s`;
}

export function formatMach(value) {
  const mach = Number(value);
  if (!Number.isFinite(mach)) return 'N/A';
  if (Math.abs(mach) >= 10) return mach.toFixed(1);
  return mach.toFixed(3);
}

export function productionFollowCaption(fieldLabel) {
  return `${fieldLabel} follows the production output-grid extremum.`;
}
