/**
 * Static geometric FCC reference helpers (Review 06 item 6).
 *
 * Spacing only, in nm. No simulated occupancy and no atomic motion.
 * This is not the animated bubble–lattice scene.
 */
import { getMaterialScale } from './materialScale';

const M_TO_NM = 1e9;
const SQRT3_OVER_2 = Math.sqrt(3) / 2;

/** Ideal FCC conventional-cell corner and face-center sites (unit cell). */
export const FCC_CONVENTIONAL_SITES = Object.freeze([
  { id: 'c000', frac: [0, 0, 0], role: 'corner' },
  { id: 'c100', frac: [1, 0, 0], role: 'corner' },
  { id: 'c010', frac: [0, 1, 0], role: 'corner' },
  { id: 'c001', frac: [0, 0, 1], role: 'corner' },
  { id: 'c110', frac: [1, 1, 0], role: 'corner' },
  { id: 'c101', frac: [1, 0, 1], role: 'corner' },
  { id: 'c011', frac: [0, 1, 1], role: 'corner' },
  { id: 'c111', frac: [1, 1, 1], role: 'corner' },
  { id: 'fxy0', frac: [0.5, 0.5, 0], role: 'face' },
  { id: 'fxy1', frac: [0.5, 0.5, 1], role: 'face' },
  { id: 'fx0z', frac: [0.5, 0, 0.5], role: 'face' },
  { id: 'fx1z', frac: [0.5, 1, 0.5], role: 'face' },
  { id: 'f0yz', frac: [0, 0.5, 0.5], role: 'face' },
  { id: 'f1yz', frac: [1, 0.5, 0.5], role: 'face' },
]);

/** Cube wireframe edges in fractional coordinates. */
export const FCC_CUBE_EDGES = Object.freeze([
  [[0, 0, 0], [1, 0, 0]],
  [[0, 0, 0], [0, 1, 0]],
  [[0, 0, 0], [0, 0, 1]],
  [[1, 1, 0], [0, 1, 0]],
  [[1, 1, 0], [1, 0, 0]],
  [[1, 1, 0], [1, 1, 1]],
  [[1, 0, 1], [0, 0, 1]],
  [[1, 0, 1], [1, 0, 0]],
  [[1, 0, 1], [1, 1, 1]],
  [[0, 1, 1], [0, 0, 1]],
  [[0, 1, 1], [0, 1, 0]],
  [[0, 1, 1], [1, 1, 1]],
]);

export const FCC_REFERENCE_COPY = Object.freeze({
  title: 'Static geometric FCC reference',
  contract:
    'Ideal FCC spacing in nm only. Geometric reference — no simulated occupancy '
    + 'and no atomic motion. This is not the animated lattice scene.',
});

/**
 * Convert metres to nanometres.
 * @param {number} meters
 * @returns {number|null}
 */
export function metersToNm(meters) {
  if (!Number.isFinite(meters)) return null;
  return meters * M_TO_NM;
}

/**
 * Format a nanometre length for readout.
 * @param {number|null|undefined} valueNm
 * @param {number} [digits=4]
 * @returns {string}
 */
export function formatNm(valueNm, digits = 4) {
  if (!Number.isFinite(valueNm)) return 'n/a';
  return `${valueNm.toFixed(digits)} nm`;
}

/**
 * Project fractional FCC coordinates to a static isometric SVG plane.
 * @param {[number, number, number]} frac
 * @param {{ originX: number, originY: number, cellPx: number }} layout
 * @returns {{ x: number, y: number }}
 */
export function projectFccIsometric(frac, layout) {
  const [fx, fy, fz] = frac;
  const { originX, originY, cellPx } = layout;
  const x = originX + (fx - fz) * SQRT3_OVER_2 * cellPx;
  const y = originY - (fy + (fx + fz) * 0.5) * cellPx;
  return { x, y };
}

/**
 * Build the static FCC geometric reference for a host material.
 * FCC hosts use that material's tabulated lattice constant. Non-FCC hosts
 * keep an ideal FCC cell spaced with the palladium reference so the panel
 * never pretends an HCP (or other) constant is an FCC cell edge.
 *
 * @param {{ hostMaterial?: string }|null|undefined} parameters
 * @returns {{
 *   ok: true,
 *   materialKey: string,
 *   materialLabel: string,
 *   hostStructure: string,
 *   hostIsFcc: boolean,
 *   spacingSourceKey: string,
 *   spacingSourceLabel: string,
 *   latticeConstantNm: number,
 *   nearestNeighborNm: number,
 *   sites: typeof FCC_CONVENTIONAL_SITES,
 *   edges: typeof FCC_CUBE_EDGES,
 *   note: string,
 * } | { ok: false, reason: string }}
 */
export function buildStaticFccReference(parameters) {
  const hostScale = getMaterialScale(parameters?.hostMaterial);
  const hostIsFcc = hostScale.structure === 'fcc';
  const spacingScale = hostIsFcc ? hostScale : getMaterialScale('palladium');
  const latticeConstantNm = metersToNm(spacingScale.latticeConstantM);
  const nearestNeighborNm = metersToNm(spacingScale.nearestNeighborM);
  if (latticeConstantNm == null || nearestNeighborNm == null) {
    return { ok: false, reason: 'Material lattice spacing is unavailable.' };
  }

  const note = hostIsFcc
    ? `${hostScale.label} FCC geometric cell. Spacing only — not a simulation of occupancy or motion.`
    : `${hostScale.label} host structure is ${hostScale.structure.toUpperCase()}. `
      + `Ideal FCC geometric spacing uses the ${spacingScale.label} reference `
      + `(a = ${formatNm(latticeConstantNm)}). Not the host crystal and not the animated lattice.`;

  return {
    ok: true,
    materialKey: hostScale.key,
    materialLabel: hostScale.label,
    hostStructure: hostScale.structure,
    hostIsFcc,
    spacingSourceKey: spacingScale.key,
    spacingSourceLabel: spacingScale.label,
    latticeConstantNm,
    nearestNeighborNm,
    sites: FCC_CONVENTIONAL_SITES,
    edges: FCC_CUBE_EDGES,
    note,
  };
}
