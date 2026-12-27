import {
  BUBBLE_LATTICE_CONTROL_DEPENDENCIES,
  formatUsedByLabel,
} from './controlDependencies';

describe('controlDependencies', () => {
  test('unused advanced controls name the inactive reason', () => {
    expect(formatUsedByLabel('defectDensity')).toMatch(/unused on this path \(inactive\)/i);
    expect(formatUsedByLabel('grainSize')).toMatch(/sample metadata only/i);
    expect(formatUsedByLabel('surfaceRoughness')).toMatch(/inactive/i);
    expect(BUBBLE_LATTICE_CONTROL_DEPENDENCIES.surfaceRoughness.note).toMatch(/Testbed assumption/i);
  });

  test('cycle count is used by the observation window', () => {
    expect(formatUsedByLabel('numCycles')).toMatch(/observation window/i);
    expect(BUBBLE_LATTICE_CONTROL_DEPENDENCIES.numCycles.unused).toBe(false);
  });
});
