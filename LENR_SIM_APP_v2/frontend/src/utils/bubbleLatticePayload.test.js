import {
  buildBubbleLatticePayload,
  driveCyclesError,
  framesToStreamPreview,
  isInvalidNumCyclesEntry,
  parseNumCycles,
  withDriveCycles,
} from './bubbleLatticePayload';

describe('buildBubbleLatticePayload', () => {
  const parameters = {
    hostMaterial: 'palladium',
    reactant: 'deuterium',
    temperature: 300,
    loadingRatio: 0.9,
    initialBubbleRadius: 10.0,
    drivingPressure: 1.5,
    frequency: 20,
    defectDensity: 1e16,
    surfaceRoughness: 5e-9,
    grainSize: 50e-9,
    numCycles: 2,
    electrolyteFamily: 'li',
    electrolyteSpecies: 'lioh',
    electrolyteMolarityMolL: 0.3,
  };

  it('nests the UI bag into the bubble/material/lattice contract', () => {
    const payload = buildBubbleLatticePayload(parameters, {
      rateMode: 'two_body',
      includeUncertainty: false,
      uncertaintySamples: 256,
      randomSeed: '',
    });
    // The slider value is true micrometres and must be sent unmodified.
    expect(payload.bubble.initial_radius_um).toBe(10.0);
    expect(payload.material.host_material).toBe('palladium');
    expect(payload.lattice.loading_ratio).toBe(0.9);
    expect(payload.electrolyte.family).toBe('li');
    expect(payload.rate_mode).toBe('two_body');
    expect(payload.random_seed).toBeNull();
    expect(payload.theory_result).toBeUndefined();
  });

  it('attaches optional theoryResult and literatureId without mixing engines', () => {
    const theoryResult = {
      combined_enhancement: 12,
      enabled_theories: ['electron_screening'],
    };
    const payload = buildBubbleLatticePayload(parameters, {
      literatureId: 'miles-1993',
      theoryResult,
    });
    expect(payload.literature_id).toBe('miles-1993');
    expect(payload.theory_result).toEqual(theoryResult);
    expect(payload.bubble.initial_radius_um).toBe(10.0);
  });

  it('sends active volume and duty only when the event basis is supplied', () => {
    const omitted = buildBubbleLatticePayload(parameters, {
      activeVolumeM3: '',
      dutyFraction: '',
    });
    expect(omitted.active_volume_m3).toBeUndefined();
    expect(omitted.duty_fraction).toBeUndefined();
    const supplied = buildBubbleLatticePayload(parameters, {
      activeVolumeM3: '1e-6',
      dutyFraction: '0.5',
    });
    expect(supplied.active_volume_m3).toBe(1e-6);
    expect(supplied.duty_fraction).toBe(0.5);
  });

  it('forwards optional accelerator and radiant protocol fields', () => {
    const payload = buildBubbleLatticePayload({
      ...parameters,
      hostMaterial: 'zirconium',
      beamEnergyKev: 2.0,
      molecularBeamSpecies: 'D1',
      radiantCalorimetry: true,
      h2AbsorbPressurePa: 250,
    });
    expect(payload.material.host_material).toBe('zirconium');
    expect(payload.lattice.beam_energy_kev).toBe(2.0);
    expect(payload.lattice.molecular_beam_species).toBe('D1');
    expect(payload.lattice.radiant_calorimetry).toBe(true);
    expect(payload.lattice.h2_absorb_pressure_pa).toBe(250);
  });

  it('omits include_dynamics_comparison unless the researcher asks for the comparison', () => {
    const omitted = buildBubbleLatticePayload(parameters);
    expect(omitted.include_dynamics_comparison).toBeUndefined();
    const supplied = buildBubbleLatticePayload(parameters, {
      includeDynamicsComparison: true,
    });
    expect(supplied.include_dynamics_comparison).toBe(true);
  });

  it('keeps a supplied molarity and defect density of 0', () => {
    const payload = buildBubbleLatticePayload({
      ...parameters,
      electrolyteMolarityMolL: 0,
      defectDensity: 0,
      loadingRatio: 0,
    });
    expect(payload.electrolyte.molarity_mol_l).toBe(0);
    expect(payload.lattice.electrolyte_molarity_mol_l).toBe(0);
    expect(payload.lattice.defect_density).toBe(0);
    expect(payload.lattice.loading_ratio).toBe(0);
  });

  it('forwards opt-in enhancement_pressure_choice without changing the default payload', () => {
    const omitted = buildBubbleLatticePayload(parameters);
    expect(omitted.enhancement_pressure_choice).toBeUndefined();
    const supplied = buildBubbleLatticePayload(parameters, {
      enhancementPressureChoice: 'gas_law',
    });
    expect(supplied.enhancement_pressure_choice).toBe('gas_law');
  });
});

describe('framesToStreamPreview', () => {
  it('folds stream frames into a timeline the charts understand', () => {
    const preview = framesToStreamPreview([
      {
        type: 'physics_update',
        normalized_time: 0.1,
        phase: 'EXPANSION',
        enhancement: 10,
        radius_um: 9,
        temperature_k: 320,
        pressure_bar: 2,
        electric_field_v_m: 1e8,
        proton_distribution: { FREE: 1, SCREENED: 0, CAPTURE_READY: 0, NUCLEAR: 0 },
        enhancement_breakdown: { total: 10, screening: 10, electrolyte: 1 },
        conditions: { radius_factor: 0.9 },
      },
      {
        type: 'physics_update',
        normalized_time: 0.5,
        phase: 'MINIMUM',
        enhancement: 1e5,
        radius_um: 1.5,
        temperature_k: 2500,
        pressure_bar: 1800,
        electric_field_v_m: 1e12,
        proton_distribution: { FREE: 0.1, SCREENED: 0.2, CAPTURE_READY: 0.3, NUCLEAR: 0.4 },
        enhancement_breakdown: { total: 1e5, screening: 1e5, electrolyte: 1.05 },
        conditions: { radius_factor: 0.15 },
      },
    ]);
    expect(preview.source).toBe('bubble_lattice_stream');
    expect(preview.enhancement_timeline).toHaveLength(2);
    expect(preview.collapse_results.min_radius_um).toBe(1.5);
    expect(preview.peak_conditions.enhancement_factor).toBe(1e5);
    expect(preview.spacetime_sample_buffer.schema).toBe('lenr-spacetime-sample-v1');
    expect(preview.spacetime_sample_buffer.sample_count).toBe(2);
  });

  it('uses peak enhancement, not the last frame, with times on extrema', () => {
    const preview = framesToStreamPreview([
      { normalized_time: 0.1, enhancement: 10, radius_um: 9, temperature_k: 300, pressure_bar: 1 },
      { normalized_time: 0.4, enhancement: 2582.95, radius_um: 2, temperature_k: 800, pressure_bar: 50 },
      { normalized_time: 0.9, enhancement: 57.5, radius_um: 1.5, temperature_k: 1200, pressure_bar: 80 },
    ]);
    expect(preview.peak_conditions.enhancement_factor).toBe(2582.95);
    expect(preview.stream_preview.last_frame_enhancement.value).toBe(57.5);
    expect(preview.stream_preview.peak_enhancement.frame_index).toBe(1);
    expect(preview.stream_preview.peak_enhancement.normalized_time).toBe(0.4);
  });

  it('carries the peak frame screening status so the preview can explain omission', () => {
    const preview = framesToStreamPreview([
      {
        normalized_time: 0.5,
        enhancement: 40.3,
        radius_um: 1.5,
        temperature_k: 377,
        pressure_bar: 100,
        enhancement_breakdown: {
          total: 40.3,
          screening: 1e5,
          saturation: {
            mechanisms: {
              screening: {
                applied_value: 1.0,
                entered_product: false,
                physical_status: 'omitted_not_licensed',
              },
            },
          },
        },
      },
    ]);
    expect(preview.collapse_results.mechanism_provenance.screening.physical_status)
      .toBe('omitted_not_licensed');
    expect(preview.peak_conditions.enhancement_breakdown.saturation.mechanisms.screening.applied_value)
      .toBe(1.0);
  });
});

describe('drive cycles (num_cycles: int, 1–10)', () => {
  it('accepts only whole numbers from 1 to 10', () => {
    expect(parseNumCycles(1)).toBe(1);
    expect(parseNumCycles('10')).toBe(10);
    expect(parseNumCycles('2.5')).toBeNull();
    expect(parseNumCycles(0)).toBeNull();
    expect(parseNumCycles(11)).toBeNull();
    expect(parseNumCycles('')).toBeNull();
    expect(parseNumCycles(null)).toBeNull();
    expect(parseNumCycles('abc')).toBeNull();
    expect(parseNumCycles('1e1')).toBeNull();
    expect(parseNumCycles('0x3')).toBeNull();
  });

  it('flags filled-in entries the backend would reject', () => {
    expect(isInvalidNumCyclesEntry('')).toBe(false);
    expect(isInvalidNumCyclesEntry(null)).toBe(false);
    expect(isInvalidNumCyclesEntry('3')).toBe(false);
    expect(isInvalidNumCyclesEntry('0')).toBe(true);
    expect(isInvalidNumCyclesEntry('1.5')).toBe(true);
    expect(isInvalidNumCyclesEntry('50')).toBe(true);
  });

  it('applies a valid entry and leaves the bag alone otherwise', () => {
    const bag = { numCycles: 2 };
    expect(withDriveCycles(bag, '4')).toEqual({ numCycles: 4 });
    expect(withDriveCycles(bag, '')).toBe(bag);
    expect(withDriveCycles(bag, '2.5')).toBe(bag);
  });

  it('defaults only a missing numCycles, not a supplied value', () => {
    expect(buildBubbleLatticePayload({}).num_cycles).toBe(2);
    expect(buildBubbleLatticePayload({ numCycles: 5 }).num_cycles).toBe(5);
    // 0 is passed through (and rejected by the backend), not silently run as 2
    expect(buildBubbleLatticePayload({ numCycles: 0 }).num_cycles).toBe(0);
  });

  it('reports an error for whatever invalid value would be sent', () => {
    expect(driveCyclesError({ numCycles: 2 }, '')).toBeNull();
    expect(driveCyclesError({ numCycles: 2 }, '4')).toBeNull();
    expect(driveCyclesError({}, '')).toBeNull();
    expect(driveCyclesError({ numCycles: 2 }, '50')).toMatch(/whole number from 1 to 10/);
    expect(driveCyclesError({ numCycles: 0 }, '')).toMatch(/whole number from 1 to 10/);
    expect(driveCyclesError({ numCycles: 0 }, '3')).toBeNull();
  });
});
