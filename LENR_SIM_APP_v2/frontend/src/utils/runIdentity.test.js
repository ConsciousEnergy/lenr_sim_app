import {
  RUN_SNAPSHOT_SCHEMA,
  analyticsDurationSeconds,
  buildCommittedRunSnapshot,
  buildDraftFingerprint,
  buildSaveThisRunArtifact,
  inputsChangedSinceCommit,
  restoreDraftFromSearchParams,
  searchParamsFromCommittedRun,
} from './runIdentity';

describe('runIdentity', () => {
  const baseParams = {
    hostMaterial: 'palladium',
    reactant: 'deuterium',
    temperature: 300,
    loadingRatio: 0.9,
    drivingPressure: 1.5,
    frequency: 20,
    initialBubbleRadius: 10,
    numCycles: 2,
  };

  function mockRun(timeBasisOverrides = {}) {
    return {
      collapse_results: {
        time_basis: {
          simulated_duration_s: 1e-4,
          num_cycles: 2,
          ...timeBasisOverrides,
        },
      },
      enhancement_timeline: new Array(50).fill({ normalized_time: 0, phase: 'EXPANSION' }),
      schedule_provenance: { frequency_hz: 20000 },
    };
  }

  test('analytics duration uses time_basis not timeline row count', () => {
    const data = mockRun();
    expect(analyticsDurationSeconds(data, baseParams)).toBe(1e-4);
    data.enhancement_timeline = new Array(200).fill({});
    expect(analyticsDurationSeconds(data, baseParams)).toBe(1e-4);
  });

  test.each([
    [1, 1 / 20e3],
    [2, 2 / 20e3],
    [5, 5 / 20e3],
  ])('%i cycles at 20 kHz → %s s', (cycles, expected) => {
    const data = {
      collapse_results: { time_basis: { simulated_duration_s: expected, num_cycles: cycles } },
      enhancement_timeline: [],
    };
    expect(analyticsDurationSeconds(data, { ...baseParams, numCycles: cycles })).toBe(expected);
  });

  test('save this run carries one run_id across nested fields', () => {
    const committed = buildCommittedRunSnapshot({
      runId: 'test-run-uuid',
      committedAt: '2026-01-01T00:00:00.000Z',
      requestPayload: { num_cycles: 2 },
      uiParameters: baseParams,
      selectedSystem: 'pd_d',
      rateMode: 'two_body',
      includeUncertainty: false,
      uncertaintySamples: 256,
      randomSeed: '',
      eventBasis: { volumeM3: '', dutyFraction: '', duration: '' },
      simulationData: mockRun(),
      physicalClockSelection: { anchor: 'fitted_minimum', sampleIndex: 0 },
      routeMode: 'api',
      backendGitSha: 'abc1234',
    });
    const artifact = buildSaveThisRunArtifact(committed);
    expect(artifact.schema).toBe(RUN_SNAPSHOT_SCHEMA);
    expect(artifact.run_id).toBe('test-run-uuid');
    expect(artifact.simulated_duration_s).toBe(1e-4);
    expect(artifact.request).toEqual({ num_cycles: 2 });
    expect(committed.model_revision.backend_git_sha).toBe('abc1234');
  });

  test('inputsChangedSinceCommit detects frequency edits', () => {
    const fingerprint = buildDraftFingerprint({
      uiParameters: baseParams,
      selectedSystem: 'pd_d',
      rateMode: 'two_body',
      includeUncertainty: false,
      uncertaintySamples: 256,
      randomSeed: '',
      eventBasis: { volumeM3: '', dutyFraction: '', duration: '' },
    });
    const committed = buildCommittedRunSnapshot({
      runId: 'id',
      committedAt: 't',
      requestPayload: {},
      uiParameters: baseParams,
      selectedSystem: 'pd_d',
      rateMode: 'two_body',
      includeUncertainty: false,
      uncertaintySamples: 256,
      randomSeed: '',
      eventBasis: { volumeM3: '', dutyFraction: '', duration: '' },
      simulationData: mockRun(),
      physicalClockSelection: { anchor: 'fitted_minimum', sampleIndex: 0 },
      routeMode: 'api',
    });
    expect(inputsChangedSinceCommit(fingerprint, committed)).toBe(false);
    const edited = buildDraftFingerprint({
      ...fingerprint,
      uiParameters: { ...baseParams, frequency: 21 },
    });
    expect(inputsChangedSinceCommit(edited, committed)).toBe(true);
  });

  test('restoreDraftFromSearchParams restores supported fields', () => {
    const params = new URLSearchParams({
      temp: '330',
      loading: '0.8',
      pressure: '0.7',
      freq: '24',
      radius: '9.5',
      cycles: '3',
      rate: 'three_body',
    });
    const restored = restoreDraftFromSearchParams(params, baseParams);
    expect(restored.parameters.temperature).toBe(330);
    expect(restored.parameters.loadingRatio).toBe(0.8);
    expect(restored.parameters.drivingPressure).toBe(0.7);
    expect(restored.parameters.frequency).toBe(24);
    expect(restored.parameters.initialBubbleRadius).toBe(9.5);
    expect(restored.parameters.numCycles).toBe(3);
    expect(restored.rateMode).toBe('three_body');
    expect(restored.restoredFields.length).toBeGreaterThan(5);
  });

  test.each(['0', '2.5', '50'])('restoreDraftFromSearchParams ignores invalid cycles=%s', (cycles) => {
    const restored = restoreDraftFromSearchParams(new URLSearchParams({ cycles }), baseParams);
    expect(restored.parameters.numCycles).toBe(baseParams.numCycles);
    expect(restored.restoredFields).not.toContain('cycles');
  });

  test('searchParamsFromCommittedRun round-trips share keys', () => {
    const committed = buildCommittedRunSnapshot({
      runId: 'share-id',
      committedAt: 't',
      requestPayload: {},
      uiParameters: { ...baseParams, temperature: 330, loadingRatio: 0.8, drivingPressure: 0.7, frequency: 24 },
      selectedSystem: 'pd_d',
      rateMode: 'two_body',
      includeUncertainty: false,
      uncertaintySamples: 256,
      randomSeed: '',
      eventBasis: { volumeM3: '', dutyFraction: '', duration: '' },
      simulationData: mockRun(),
      physicalClockSelection: { anchor: 'fitted_minimum', sampleIndex: 0 },
      routeMode: 'api',
    });
    const qs = searchParamsFromCommittedRun(committed);
    expect(qs.get('temp')).toBe('330');
    expect(qs.get('loading')).toBe('0.8');
    expect(qs.get('pressure')).toBe('0.7');
    expect(qs.get('freq')).toBe('24');
    expect(qs.get('run')).toBe('share-id');
  });
});