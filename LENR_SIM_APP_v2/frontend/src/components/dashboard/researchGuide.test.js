import runs from './pressureExamples.json';
import { restoreDraftFromSearchParams } from '../../utils/runIdentity';
import {
  COMPARISON_PRESSURES,
  PLAN_TOPICS,
  REFERENCE_PRESSURE,
  buildCurveCsv,
  buildPlanText,
  exampleMinimum,
  requiredEventRatePerSecond,
  unifiedSharePath,
} from './researchGuide';

describe('researchGuide helpers', () => {
  it('keeps each saved curve on absolute time with the smallest retained point', () => {
    expect(Object.keys(runs)).toEqual(['0.6', '0.8', '0.9', '1.0']);
    Object.values(runs).forEach(({ samples, min }) => {
      expect(samples[0]).toEqual([0, 10]);
      expect(samples[samples.length - 1][0]).toBe(100);
      expect(samples.every(([t, r], i) => r > 0 && (!i || t > samples[i - 1][0]))).toBe(true);
      expect(samples[min][1]).toBe(Math.min(...samples.map((row) => row[1])));
    });
    expect(exampleMinimum('0.9').radiusUm).toBeCloseTo(8.179164, 5);
    expect(exampleMinimum('1.0').radiusUm).toBeCloseTo(5.054522, 5);
  });

  it('withholds a required heat rate until a deposited fraction is chosen', () => {
    expect(requiredEventRatePerSecond(null)).toBeNull();
    expect(requiredEventRatePerSecond(0)).toBeNull();
    const half = requiredEventRatePerSecond(0.5);
    expect(half / 1e9).toBeCloseTo(523.4, 1);
    expect(requiredEventRatePerSecond(1) / 1e9).toBeCloseTo(261.7, 1);
  });

  it('builds a model-example CSV and a plan with no lab results', () => {
    const csv = buildCurveCsv('1.0');
    const rows = csv.split('\r\n');
    expect(rows[0]).toMatch(/model_example|source/);
    expect(rows).toHaveLength(1 + runs[REFERENCE_PRESSURE].samples.length + runs['1.0'].samples.length);
    expect(rows.filter((row) => row.includes(',true,')).length).toBe(2);
    expect(csv).toContain('saved_model_example_not_a_laboratory_measurement');

    const plan = buildPlanText(2);
    expect(PLAN_TOPICS[2].topic).toBe('Particle counts');
    expect(plan).toContain('matched background');
    expect(plan).toContain('No data have been assessed');
    expect(plan).toContain('no laboratory results');
  });

  it('opens Unified with restored mild-drive settings and without a guide override', () => {
    const path = unifiedSharePath('1.0');
    expect(path).toContain('/unified-theory?');
    expect(path).not.toContain('guide=');
    const url = new URL(path, 'http://localhost');
    expect(restoreDraftFromSearchParams(url.searchParams, {}).parameters).toMatchObject({
      drivingPressure: 1,
      frequency: 20,
      initialBubbleRadius: 10,
      numCycles: 2,
    });
    expect(COMPARISON_PRESSURES).not.toContain('1.5');
  });
});
