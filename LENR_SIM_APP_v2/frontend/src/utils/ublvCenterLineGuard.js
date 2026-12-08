/**
 * Guards against the UBLV "thin gold center line" viewport artifact (0.4.3 P0).
 * Phonon schematic waveguide must not mount a world-axis-aligned gold Line through z=0.
 */

export const UBLV_FORBIDDEN_CENTER_LINE_OBJECT_NAMES = Object.freeze([
  'PhononWaveguideRibbon',
]);

/** Gold/yellow hex values tied to the reported artifact (legend overlap allowed elsewhere). */
export const UBLV_CENTER_LINE_GOLD_HEX = Object.freeze([0xffcc66, 0xf1c40f, 0xffee66]);

/**
 * @param {import('three').Object3D | null | undefined} root
 * @returns {string[]} forbidden object names still present in the scene graph
 */
export function findUblvCenterLineArtifactNames(root) {
  const found = new Set();
  if (!root?.traverse) return [];

  root.traverse((obj) => {
    if (UBLV_FORBIDDEN_CENTER_LINE_OBJECT_NAMES.includes(obj.name)) {
      found.add(obj.name);
      return;
    }
    if (obj.type !== 'Line' && obj.type !== 'LineSegments') return;
    const color = obj.material?.color;
    const hex = typeof color?.getHex === 'function' ? color.getHex() : color;
    if (!UBLV_CENTER_LINE_GOLD_HEX.includes(hex)) return;
    const pos = obj.geometry?.attributes?.position;
    if (!pos?.array || pos.count < 2) return;
    const y0 = pos.array[1];
    const y1 = pos.array[pos.count >= 2 ? 4 : 1];
    const z0 = pos.array[2];
    const z1 = pos.array[pos.count >= 2 ? 5 : 2];
    const horizontal = Math.abs(y0 - y1) < 1e-4 && Math.abs(z0) < 1e-3 && Math.abs(z1) < 1e-3;
    if (horizontal) found.add(obj.name || 'anonymous_gold_center_line');
  });

  return [...found];
}

/** @param {import('three').Object3D | null | undefined} root */
export function ublvCenterLineArtifactPresent(root) {
  return findUblvCenterLineArtifactNames(root).length > 0;
}