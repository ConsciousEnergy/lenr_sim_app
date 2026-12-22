import { buildEngineData, buildRateData } from './OpenQuestionsCharts';

describe('OpenQuestionsCharts data builders', () => {
  it('labels a missing paper benchmark n/a with no bar', () => {
    for (const value of [undefined, null, '', 'n/a']) {
      const rows = buildRateData({ q_statistical: { n_events_log10_two_body: value } });
      expect(rows[0]).toMatchObject({ name: 'Paper benchmark (n/a)', log10: null });
    }
  });

  it('keeps a real paper benchmark value, including 0', () => {
    expect(buildRateData({ q_statistical: { n_events_log10_two_body: -12.5 } })[0])
      .toMatchObject({ name: 'Paper benchmark', log10: -12.5 });
    expect(buildRateData({ q_statistical: { n_events_log10_two_body: 0 } })[0])
      .toMatchObject({ name: 'Paper benchmark', log10: 0 });
  });

  it('skips missing composition engines instead of drawing a bar', () => {
    const rows = buildEngineData({
      pipeline_combined_enhancement: 1e4,
      bubble_peak_enhancement: null,
      legacy_geometric_mean: undefined,
      illegal_product: 'n/a',
    });
    expect(rows).toEqual([{ name: 'pipeline', value: 1e4 }]);
    expect(buildEngineData(undefined)).toEqual([]);
  });
});
