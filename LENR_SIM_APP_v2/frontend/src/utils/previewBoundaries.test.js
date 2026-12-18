import {
  SCHEMATIC_PREVIEW_LABEL,
  canCommitScientificRecord,
  frameExtremum,
  sanitizeFallbackCollapseResults,
  scientificCommittedRun,
  showQuantitativeReportingProxy,
} from './previewBoundaries';

describe('previewBoundaries', () => {
  test('integrated routes may commit; preview routes may not', () => {
    expect(canCommitScientificRecord('bubble_lattice_legacy')).toBe(true);
    expect(canCommitScientificRecord('local_fallback')).toBe(false);
    expect(canCommitScientificRecord('bubble_lattice_stream')).toBe(false);
  });

  test('scientificCommittedRun filters preview snapshots', () => {
    const integrated = {
      route_mode: 'bubble_lattice_legacy',
      response: { validation: { route_mode: 'bubble_lattice_legacy' } },
      run_id: 'run-1',
    };
    const fallback = {
      route_mode: 'local_fallback',
      response: { validation: { route_mode: 'local_fallback' } },
      run_id: 'run-2',
    };
    expect(scientificCommittedRun(integrated)?.run_id).toBe('run-1');
    expect(scientificCommittedRun(fallback)).toBeNull();
  });

  test('fallback collapse strips quantitative proxy pressure', () => {
    const sanitized = sanitizeFallbackCollapseResults({
      max_pressure_bar: 528923,
      compression_ratio: 8.5,
    });
    expect(sanitized.max_pressure_bar).toBeNull();
    expect(sanitized.max_pressure_bar_quantitative).toBe(false);
  });

  test('showQuantitativeReportingProxy false on local_fallback', () => {
    expect(showQuantitativeReportingProxy({
      validation: { route_mode: 'local_fallback' },
    })).toBe(false);
    expect(showQuantitativeReportingProxy({
      validation: { route_mode: 'bubble_lattice_legacy' },
    })).toBe(true);
  });

  test('frameExtremum picks peak enhancement not last frame', () => {
    const frames = [
      { enhancement: 10, normalized_time: 0.1 },
      { enhancement: 2582.95, normalized_time: 0.4 },
      { enhancement: 57.5, normalized_time: 0.9 },
    ];
    const peak = frameExtremum(frames, (f) => f.enhancement);
    expect(peak.value).toBe(2582.95);
    expect(peak.index).toBe(1);
  });

  test('schematic preview label constant', () => {
    expect(SCHEMATIC_PREVIEW_LABEL).toMatch(/Schematic preview/);
  });
});