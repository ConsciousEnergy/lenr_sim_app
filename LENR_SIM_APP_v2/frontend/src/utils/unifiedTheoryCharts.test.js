import { getEnhancementWaterfallData } from './unifiedTheoryCharts';

describe('getEnhancementWaterfallData', () => {
  it('keeps real values, including a real 0', () => {
    const data = getEnhancementWaterfallData({
      prediction: {
        physics_governed: {
          total_log10: 0,
          groups: [
            { group: 'barrier_screening', selected: 'screening', log10_value: 5 },
            { group: 'lattice_coupling', selected: 'phonon', log10_value: 0 },
          ],
        },
        sensitivity_model: { total_log10: 13.4 },
      },
    });
    expect(data.governedLog10).toBe(0);
    expect(data.sensitivityLog10).toBe(13.4);
    expect(data.segments.map((s) => [s.group, s.log10Value])).toEqual([
      ['barrier_screening', 5],
      ['lattice_coupling', 0],
    ]);
  });

  it('reports missing totals as null and skips missing segments instead of drawing 10^0', () => {
    const data = getEnhancementWaterfallData({
      prediction: {
        physics_governed: {
          total_log10: null,
          groups: [
            { group: 'barrier_screening', selected: 'screening', log10_value: 5 },
            { group: 'collapse_geometry', selected: 'compression', log10_value: null },
            { group: 'field_coupling', selected: 'rydberg' },
            { group: 'lattice_coupling', selected: 'phonon', log10_value: 'n/a' },
          ],
        },
      },
    });
    expect(data.governedLog10).toBeNull();
    expect(data.sensitivityLog10).toBeNull();
    expect(data.segments.map((s) => s.group)).toEqual(['barrier_screening']);
  });

  it('returns null totals for an empty breakdown', () => {
    const data = getEnhancementWaterfallData(null);
    expect(data.segments).toEqual([]);
    expect(data.governedLog10).toBeNull();
    expect(data.sensitivityLog10).toBeNull();
  });
});
