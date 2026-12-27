/**
 * Used-by labels for Unified Theory advanced controls on the bubble-lattice path.
 * A flat slider is unused here. Do not invent a coupling to animate it.
 */

export const BUBBLE_LATTICE_CONTROL_DEPENDENCIES = {
  initialBubbleRadius: {
    usedBy: 'collapse solver and peak conditions',
    unused: false,
    reason: null,
  },
  defectDensity: {
    usedBy: 'unused on this path',
    unused: true,
    reason: 'inactive',
    note: 'This slider does not create additional active sites on the bubble-lattice path.',
  },
  surfaceRoughness: {
    usedBy: 'sample metadata only on this path',
    unused: true,
    reason: 'inactive',
    note: 'Theory Testbed maps roughness to gap and crack width. That mapping is a Testbed assumption.',
  },
  grainSize: {
    usedBy: 'sample metadata only on this path',
    unused: true,
    reason: 'inactive',
    note: 'Grain size may remain sample metadata. The bubble-lattice calculation does not read it.',
  },
  numCycles: {
    usedBy: 'observation window and simulated duration',
    unused: false,
    reason: null,
    note: 'Changing cycles changes the window that selects the reported peak.',
  },
  solventType: {
    usedBy: 'pressure fields, electrolyte diagnostics, observables bridge',
    unused: false,
    reason: null,
    note: 'A solvent tag alone is not an isotope comparison.',
  },
};

export function formatUsedByLabel(controlKey, dependencies = BUBBLE_LATTICE_CONTROL_DEPENDENCIES) {
  const row = dependencies[controlKey];
  if (!row) return 'Used by: not listed for this path';
  if (row.unused) {
    const reason = row.reason ? ` (${row.reason})` : '';
    return `Used by: ${row.usedBy}${reason}`;
  }
  return `Used by: ${row.usedBy}`;
}
