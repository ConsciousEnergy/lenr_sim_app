import {
  BENCHMARK_PACK_ID,
  UNIFIED_EXPORT_ENDPOINT,
  buildUnifiedExportPayload,
  previewUnifiedExport,
} from './unifiedExportPayload';

describe('buildUnifiedExportPayload', () => {
  const baseParams = {
    hostMaterial: 'palladium',
    reactant: 'deuterium',
    temperature: 300,
    loadingRatio: 0.9,
    defectDensity: 1e16,
    surfaceRoughness: 5e-9,
    grainSize: 50e-9,
    electrolyteFamily: 'li',
    electrolyteSpecies: 'lioh',
    electrolyteMolarityMolL: 0.3,
  };

  test('nests SimulationRequest fields for /api/unified/export', () => {
    const payload = buildUnifiedExportPayload(baseParams, {
      rateMode: 'two_body',
      includeUncertainty: true,
      uncertaintySamples: 32,
      randomSeed: 5,
    });
    expect(payload.material.host_material).toBe('palladium');
    expect(payload.material.reactant).toBe('deuterium');
    expect(payload.environmental.temperature).toBe(300);
    expect(payload.lattice.loading_ratio).toBe(0.9);
    expect(payload.rate_mode).toBe('two_body');
    expect(payload.include_uncertainty).toBe(true);
    expect(payload.uncertainty_samples).toBe(32);
    expect(payload.random_seed).toBe(5);
    expect(UNIFIED_EXPORT_ENDPOINT).toBe('/api/unified/export');
    expect(BENCHMARK_PACK_ID).toBe('umlenr-p1-p6-v1');
  });

  test('empty randomSeed becomes null', () => {
    const payload = buildUnifiedExportPayload(baseParams, { randomSeed: '' });
    expect(payload.random_seed).toBeNull();
  });

  test('keeps a supplied molarity and defect density of 0', () => {
    const payload = buildUnifiedExportPayload({
      ...baseParams,
      electrolyteMolarityMolL: 0,
      defectDensity: 0,
      loadingRatio: 0,
    });
    expect(payload.electrolyte.molarity_mol_l).toBe(0);
    expect(payload.lattice.defect_density).toBe(0);
    expect(payload.lattice.loading_ratio).toBe(0);
  });

  test('preview labels a separate calculation and omits acoustic inputs', () => {
    const preview = previewUnifiedExport({
      ...baseParams,
      initialBubbleRadius: 10,
      drivingPressure: 0.9,
      frequency: 20,
      numCycles: 2,
    });
    expect(preview.kind).toBe('separate_unified_calculation');
    expect(preview.is_archive).toBe(false);
    expect(preview.request.environmental.pressure).toBe(101325.0);
    expect(preview.omitted_acoustic_inputs.driving_pressure_bar).toBe(0.9);
    expect(preview.assigned_defaults.ambient_pressure_pa).toBe(101325.0);
    expect(preview.request.bubble).toBeUndefined();
  });

  test('passes supplied event-basis volume and duty for the heat ledger', () => {
    const omitted = buildUnifiedExportPayload(baseParams);
    expect(omitted.active_volume_m3).toBeUndefined();
    expect(omitted.duty_fraction).toBeUndefined();
    const supplied = buildUnifiedExportPayload(baseParams, {
      activeVolumeM3: '1e-6',
      dutyFraction: '0.5',
    });
    expect(supplied.active_volume_m3).toBe(1e-6);
    expect(supplied.duty_fraction).toBe(0.5);
  });

  test('records a parent execution id without using an input hash', () => {
    const payload = buildUnifiedExportPayload(baseParams, {
      parentExecutionId: 'exec-parent-1',
    });
    expect(payload.parent_execution_id).toBe('exec-parent-1');
  });
});
