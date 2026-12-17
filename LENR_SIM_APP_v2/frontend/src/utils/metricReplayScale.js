/**
 * Orthographic scale for the Review 06 quantitative panel only.
 *
 * s = 2.6 R_max / min(W, H) with R_max in µm and W, H in CSS pixels.
 * The ruler and projected diameter share the same s. Glow and flashes
 * stay off this panel. The animated research-preview scene is unchanged.
 */
import { finiteNumber } from './pressureReportingLabels';

/** Extent multiplier from Review 06 §04. */
export const ORTHOGRAPHIC_EXTENT_FACTOR = 2.6;

/** Warn when projected diameter falls below one CSS pixel. */
export const SUBPIXEL_DIAMETER_PX = 1;

/**
 * Maximum stored radius in µm across retained samples.
 * @param {Array<{ radius_um?: number }>|null|undefined} samples
 * @returns {number|null}
 */
export function maxStoredRadiusUm(samples) {
  if (!Array.isArray(samples) || samples.length < 1) return null;
  let max = null;
  for (const sample of samples) {
    const radius = finiteNumber(sample?.radius_um);
    if (radius == null || radius < 0) continue;
    if (max == null || radius > max) max = radius;
  }
  return max;
}

/**
 * Orthographic scale in µm per CSS pixel.
 * Constant for a replay once R_max and panel size are known.
 *
 * @param {{ rMaxUm: number, widthPx: number, heightPx: number }} args
 * @returns {{ ok: true, scaleUmPerPx: number, rMaxUm: number, widthPx: number, heightPx: number }
 *   | { ok: false, reason: string }}
 */
export function orthographicScaleUmPerPx({ rMaxUm, widthPx, heightPx }) {
  const rMax = finiteNumber(rMaxUm);
  const width = finiteNumber(widthPx);
  const height = finiteNumber(heightPx);
  if (rMax == null || rMax <= 0) {
    return { ok: false, reason: 'Maximum stored radius is unavailable.' };
  }
  if (width == null || height == null || width <= 0 || height <= 0) {
    return { ok: false, reason: 'Panel CSS size is unavailable.' };
  }
  const minSide = Math.min(width, height);
  const scaleUmPerPx = (ORTHOGRAPHIC_EXTENT_FACTOR * rMax) / minSide;
  return {
    ok: true,
    scaleUmPerPx,
    rMaxUm: rMax,
    widthPx: width,
    heightPx: height,
    minSidePx: minSide,
  };
}

/**
 * Projected diameter in CSS pixels for a stored radius.
 * d_px = 2R / s. Shares the same s as the ruler.
 *
 * @param {number} radiusUm
 * @param {number} scaleUmPerPx
 * @returns {number|null}
 */
export function projectedDiameterPx(radiusUm, scaleUmPerPx) {
  const radius = finiteNumber(radiusUm);
  const scale = finiteNumber(scaleUmPerPx);
  if (radius == null || radius < 0 || scale == null || scale <= 0) return null;
  return (2 * radius) / scale;
}

/**
 * Physical length to CSS pixels using the shared orthographic scale.
 * L_px = L_physical / s.
 *
 * @param {number} lengthUm
 * @param {number} scaleUmPerPx
 * @returns {number|null}
 */
export function physicalLengthToPx(lengthUm, scaleUmPerPx) {
  const length = finiteNumber(lengthUm);
  const scale = finiteNumber(scaleUmPerPx);
  if (length == null || scale == null || scale <= 0) return null;
  return length / scale;
}

/**
 * Choose a readable ruler length in µm from the panel and R_max.
 * Prefers nice decades / halves that fit in roughly half the min side.
 *
 * @param {{ rMaxUm: number, scaleUmPerPx: number, minSidePx: number }} args
 * @returns {number|null} ruler length in µm
 */
export function chooseRulerLengthUm({ rMaxUm, scaleUmPerPx, minSidePx }) {
  const rMax = finiteNumber(rMaxUm);
  const scale = finiteNumber(scaleUmPerPx);
  const minSide = finiteNumber(minSidePx);
  if (rMax == null || rMax <= 0 || scale == null || scale <= 0 || minSide == null || minSide <= 0) {
    return null;
  }
  const targetPx = minSide * 0.4;
  const targetUm = targetPx * scale;
  const candidates = [
    0.01, 0.02, 0.05, 0.1, 0.2, 0.5,
    1, 2, 5, 10, 20, 50,
    100, 200, 500, 1000, 2000, 5000,
  ];
  let best = candidates[0];
  let bestDelta = Math.abs(Math.log(best / targetUm));
  for (const candidate of candidates) {
    const delta = Math.abs(Math.log(candidate / targetUm));
    if (delta < bestDelta) {
      best = candidate;
      bestDelta = delta;
    }
  }
  return best;
}

/**
 * Full orthographic readout for one sample on the quantitative panel.
 *
 * @param {{
 *   radiusUm: number,
 *   rMaxUm: number,
 *   widthPx: number,
 *   heightPx: number,
 * }} args
 * @returns {object}
 */
export function orthographicPanelMetrics({ radiusUm, rMaxUm, widthPx, heightPx }) {
  const scale = orthographicScaleUmPerPx({ rMaxUm, widthPx, heightPx });
  if (!scale.ok) {
    return {
      ok: false,
      reason: scale.reason,
      scaleUmPerPx: null,
      diameterPx: null,
      radiusPx: null,
      isSubpixel: false,
      rulerLengthUm: null,
      rulerLengthPx: null,
      radiusUm: finiteNumber(radiusUm),
      rMaxUm: finiteNumber(rMaxUm),
    };
  }

  const diameterPx = projectedDiameterPx(radiusUm, scale.scaleUmPerPx);
  const radiusPx = diameterPx == null ? null : diameterPx / 2;
  const isSubpixel = diameterPx != null && diameterPx < SUBPIXEL_DIAMETER_PX;
  const rulerLengthUm = chooseRulerLengthUm({
    rMaxUm: scale.rMaxUm,
    scaleUmPerPx: scale.scaleUmPerPx,
    minSidePx: scale.minSidePx,
  });
  const rulerLengthPx = rulerLengthUm == null
    ? null
    : physicalLengthToPx(rulerLengthUm, scale.scaleUmPerPx);

  return {
    ok: true,
    reason: null,
    scaleUmPerPx: scale.scaleUmPerPx,
    diameterPx,
    radiusPx,
    isSubpixel,
    rulerLengthUm,
    rulerLengthPx,
    radiusUm: finiteNumber(radiusUm),
    rMaxUm: scale.rMaxUm,
    widthPx: scale.widthPx,
    heightPx: scale.heightPx,
    minSidePx: scale.minSidePx,
  };
}

/**
 * Human-readable subpixel warning. Numeric radius stays visible separately.
 * @param {{ diameterPx: number|null, radiusUm: number|null }} args
 * @returns {string|null}
 */
export function subpixelWarningText({ diameterPx, radiusUm }) {
  const diameter = finiteNumber(diameterPx);
  if (diameter == null || diameter >= SUBPIXEL_DIAMETER_PX) return null;
  const radius = finiteNumber(radiusUm);
  const diameterLabel = diameter.toFixed(3);
  const radiusLabel = radius == null ? 'the stored radius' : `${radius.toFixed(6)} µm`;
  return (
    `Projected diameter is ${diameterLabel} CSS pixels (below one CSS pixel). `
    + `The numeric radius (${radiusLabel}) remains visible. `
    + 'Device pixel ratio affects raster detail; the ruler uses the same scale s.'
  );
}
