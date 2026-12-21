/** Review 07 — Illustration vs Inspect samples on the Unified Theory visual tab. */

export const VIZ_PRESENTATION_MODES = {
  illustration: 'illustration',
  inspect: 'inspect',
};

export const VIZ_PRESENTATION_LABELS = {
  [VIZ_PRESENTATION_MODES.illustration]: 'Illustration',
  [VIZ_PRESENTATION_MODES.inspect]: 'Inspect samples',
};

export const ILLUSTRATION_INDEPENDENT_SCALES_NOTE =
  'Bubble and lattice use independent scales. The animated bubble clamps R/R₀ for presentation; lattice spacing uses its own nm regime.';

export const INSPECT_SAMPLES_NOTE =
  'Inspect samples leads with stored radius on the orthographic bubble panel and ideal spacing on the static FCC panel. A micron bubble cannot be drawn to scale on a nanometre lattice.';

export const INSPECT_NEST_ILLUSTRATION_NOTE =
  '3-D nest: illustration only. A micron bubble cannot be drawn to scale on a nanometre lattice. This nested drawing is simulated geometry, not a microscope image, and is not nested physical geometry. It is not evidence of lattice-confined fusion.';

export const INSPECT_PHYSICAL_READOUTS_NOTE =
  'Physical readouts are simulated geometry and ideal spacing from stored samples. They are not a microscope image of a lab cathode.';
