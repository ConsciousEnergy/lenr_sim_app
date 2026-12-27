import {
  classifyRangeValue,
  getEnhancementWaterfallData,
  getMechanismUncertaintyFanData,
  getUncertaintyFanData,
  log10PreservingSmallValues,
} from './unifiedTheoryCharts';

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

describe('uncertainty fan ranges', () => {
  const complete = {
    unit: 'K',
    median: 1e-40,
    credible_interval: { p05: 1e-40, p25: 1e-39, p50: 1e-38, p75: 1e-37, p95: 1e-36 },
  };

  it('keeps values smaller than 1e-30 instead of flooring them', () => {
    expect(log10PreservingSmallValues(1e-40)).toBeCloseTo(-40);
    const rows = getUncertaintyFanData({
      collapse_uncertainty: { observables: { peak_temperature_k: complete } },
    });
    expect(rows).toHaveLength(1);
    expect(rows[0].lower).toBeCloseTo(-40);
    expect(rows[0].endpoints.unit).toBe('K');
  });

  it('skips incomplete or misordered ranges and counts omitted rows', () => {
    const rows = getUncertaintyFanData({
      collapse_uncertainty: {
        observables: {
          peak_temperature_k: complete,
          peak_pressure_pa: { unit: 'Pa', credible_interval: { p05: 2, p95: 1 } },
          min_radius_um: { unit: 'um', credible_interval: { p05: 1 } },
        },
      },
    });
    expect(rows).toHaveLength(1);
    expect(rows.omittedCount).toBe(2);
  });

  it('keeps missing, exact zero, and ok distinct', () => {
    expect(classifyRangeValue(null).status).toBe('missing');
    expect(classifyRangeValue(0).status).toBe('exact_zero');
    expect(classifyRangeValue(1e-40).status).toBe('ok');
    const rows = getUncertaintyFanData({
      collapse_uncertainty: {
        observables: {
          min_radius_um: {
            unit: 'um',
            median: 0,
            credible_interval: { p05: 0, p25: 0, p50: 0, p75: 0, p95: 0 },
          },
        },
      },
    });
    expect(rows).toHaveLength(0);
    expect(rows.omitted[0].reason).toBe('exact_zero');
  });

  it('still omits mechanism total from the chart', () => {
    const rows = getMechanismUncertaintyFanData({
      collapse_uncertainty: {
        mechanisms: {
          total: complete,
          screening: complete,
        },
      },
    });
    expect(rows.map((row) => row.name)).toEqual(['Screening']);
  });
});
