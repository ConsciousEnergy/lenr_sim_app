import {
  INSPECT_NEST_ILLUSTRATION_NOTE,
  INSPECT_PHYSICAL_READOUTS_NOTE,
  INSPECT_SAMPLES_NOTE,
} from './vizPresentationMode';

describe('vizPresentationMode inspect copy', () => {
  test('inspect samples lead with stored physical readouts', () => {
    expect(INSPECT_SAMPLES_NOTE).toMatch(/orthographic bubble panel/i);
    expect(INSPECT_SAMPLES_NOTE).toMatch(/static FCC panel/i);
    expect(INSPECT_SAMPLES_NOTE).toMatch(/cannot be drawn to scale/i);
    expect(INSPECT_PHYSICAL_READOUTS_NOTE).toMatch(/simulated geometry/i);
    expect(INSPECT_PHYSICAL_READOUTS_NOTE).toMatch(/not a microscope image/i);
  });

  test('3-D nest note refuses nested physical geometry', () => {
    expect(INSPECT_NEST_ILLUSTRATION_NOTE).toMatch(/illustration only/i);
    expect(INSPECT_NEST_ILLUSTRATION_NOTE).toMatch(/cannot be drawn to scale/i);
    expect(INSPECT_NEST_ILLUSTRATION_NOTE).toMatch(/not nested physical geometry/i);
    expect(INSPECT_NEST_ILLUSTRATION_NOTE).toMatch(/lattice-confined fusion/i);
  });
});
