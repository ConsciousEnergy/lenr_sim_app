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
  'Inspect samples uses a fixed field of view, physical ruler, absolute stored time, and signed wall velocity on the retained grid. Below-resolution bubbles are not inflated.';