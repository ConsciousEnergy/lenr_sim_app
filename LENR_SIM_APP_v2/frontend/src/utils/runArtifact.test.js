import {
  buildCommittedRunSnapshot,
  buildSaveThisRunArtifact,
} from './runIdentity';
import { restoreCommittedRunFromArtifact } from './runArtifact';

const CASE_A = {
  hostMaterial: 'palladium',
  reactant: 'deuterium',
  temperature: 300,
  loadingRatio: 0.9,
  drivingPressure: 0.9,
  frequency: 20,
  initialBubbleRadius: 10,
  numCycles: 2,
};

const CASE_B = {
  ...CASE_A,
  drivingPressure: 1.5,
  frequency: 25,
  initialBubbleRadius: 8,
  numCycles: 4,
};

function committed(runId, params, minRadius) {
  return buildCommittedRunSnapshot({
    runId,
    committedAt: '2026-12-26T00:00:00.000Z',
    requestPayload: {
      bubble: {
        initial_radius_um: params.initialBubbleRadius,
        driving_pressure_bar: params.drivingPressure,
        frequency_khz: params.frequency,
      },
      num_cycles: params.numCycles,
    },
    uiParameters: params,
    selectedSystem: 'pd_d',
    rateMode: 'two_body',
    includeUncertainty: false,
    uncertaintySamples: 256,
    randomSeed: '',
    eventBasis: { volumeM3: '', dutyFraction: '', duration: '' },
    simulationData: {
      contract_version: 'v0.4.4-beta-science-gate-1',
      collapse_results: {
        min_radius_um: minRadius,
        time_basis: { simulated_duration_s: params.numCycles / (params.frequency * 1000) },
      },
      peak_conditions: { enhancement_factor: minRadius },
    },
    physicalClockSelection: { anchor: 'fitted_minimum', sampleIndex: 0 },
    routeMode: 'api',
  });
}

describe('runArtifact save and reopen', () => {
  test('saving after a draft edit keeps committed case A unchanged', () => {
    const runA = committed('run-a', CASE_A, 8.18);
    const artifact = buildSaveThisRunArtifact(runA);
    expect(artifact.ui_parameters.initialBubbleRadius).toBe(10);
    expect(artifact.ui_parameters.drivingPressure).toBe(0.9);
    expect(artifact.ui_parameters.frequency).toBe(20);
    expect(artifact.ui_parameters.numCycles).toBe(2);
    expect(artifact.model_revision.app_version).toBe('0.4.4-beta');
    expect(artifact.run_id).toBe('run-a');
  });

  test('committed case B differs from case A', () => {
    const artifactA = buildSaveThisRunArtifact(committed('run-a', CASE_A, 8.18));
    const artifactB = buildSaveThisRunArtifact(committed('run-b', CASE_B, 7.10));
    expect(artifactA.run_id).not.toBe(artifactB.run_id);
    expect(artifactA.ui_parameters).not.toEqual(artifactB.ui_parameters);
    expect(artifactA.response.collapse_results.min_radius_um)
      .not.toBe(artifactB.response.collapse_results.min_radius_um);
  });

  test('reopening each archive restores that run screen offline', () => {
    const artifactA = buildSaveThisRunArtifact(committed('run-a', CASE_A, 8.18));
    const artifactB = buildSaveThisRunArtifact(committed('run-b', CASE_B, 7.10));
    const restoredA = restoreCommittedRunFromArtifact(JSON.stringify(artifactA));
    const restoredB = restoreCommittedRunFromArtifact(artifactB);
    expect(restoredA.ok).toBe(true);
    expect(restoredB.ok).toBe(true);
    expect(restoredA.snapshot.run_id).toBe('run-a');
    expect(restoredA.snapshot.ui_parameters.initialBubbleRadius).toBe(10);
    expect(restoredA.snapshot.response.collapse_results.min_radius_um).toBe(8.18);
    expect(restoredB.snapshot.run_id).toBe('run-b');
    expect(restoredB.snapshot.ui_parameters.frequency).toBe(25);
    expect(restoredB.snapshot.response.collapse_results.min_radius_um).toBe(7.10);
  });

  test('refuses to treat a fresh unified export as an archive', () => {
    const refused = restoreCommittedRunFromArtifact({
      schema_version: 'lenr-run-export-v1',
      results: {},
    });
    expect(refused.ok).toBe(false);
    expect(refused.reason).toMatch(/not a frozen bubble-run archive/);
  });

  test('imported loading and molarity of 0 stay 0', () => {
    const artifact = buildSaveThisRunArtifact(committed('run-zero', {
      ...CASE_A,
      loadingRatio: 0,
      electrolyteMolarityMolL: 0,
      defectDensity: 0,
    }, 8.18));
    const restored = restoreCommittedRunFromArtifact(artifact);
    expect(restored.snapshot.ui_parameters.loadingRatio).toBe(0);
    expect(restored.snapshot.ui_parameters.electrolyteMolarityMolL).toBe(0);
    expect(restored.snapshot.ui_parameters.defectDensity).toBe(0);
  });
});
