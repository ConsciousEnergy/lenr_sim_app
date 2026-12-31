/**
 * Build POST /api/unified/export body from Unified Theory UI parameters.
 * Matches SimulationRequest nesting (material / environmental / lattice / …).
 */

import { resolveElectrolyteSpecies } from './theoryConditions';
import { suppliedNumber } from './suppliedNumber';

/**
 * @param {object} parameters UI parameter bag from UnifiedTheoryPage presets.
 * @param {object} [options]
 * @param {string} [options.rateMode]
 * @param {boolean} [options.includeUncertainty]
 * @param {number} [options.uncertaintySamples]
 * @param {string|number|null} [options.randomSeed]
 * @returns {object} Nested request body for POST /api/unified/export|simulate.
 */
export function buildUnifiedExportPayload(parameters, options = {}) {
  const electrolyteFamily = parameters.electrolyteFamily || 'li';
  const electrolyteSpecies = resolveElectrolyteSpecies(
    electrolyteFamily,
    parameters.electrolyteSpecies,
  );
  const electrolyteMolarity = suppliedNumber(parameters.electrolyteMolarityMolL, 0.3);
  const electrolyteSolventType = parameters.electrolyteSolventType || 'd2o';
  const electrolytePhProxy =
    typeof parameters.electrolytePhProxy === 'number'
      ? Math.max(0, Math.min(14, parameters.electrolytePhProxy))
      : null;
  const electrolyteIonicStrengthProxy =
    typeof parameters.electrolyteIonicStrengthProxy === 'number'
      ? Math.max(0, parameters.electrolyteIonicStrengthProxy)
      : null;

  const seedRaw = options.randomSeed;
  const randomSeed =
    seedRaw === '' || seedRaw === null || seedRaw === undefined
      ? null
      : Number(seedRaw);
  const volume = Number(options.activeVolumeM3);
  const duty = Number(options.dutyFraction);

  const lattice = {
    loading_ratio: suppliedNumber(parameters.loadingRatio, 0.9),
    defect_density: suppliedNumber(parameters.defectDensity, 1e16),
    surface_roughness: suppliedNumber(parameters.surfaceRoughness, 5e-9),
    grain_size: suppliedNumber(parameters.grainSize, 50e-9),
    electrolyte_family: electrolyteFamily,
    electrolyte_species: electrolyteSpecies,
    electrolyte_molarity_mol_l: electrolyteMolarity,
    solvent_type: electrolyteSolventType,
    ph_proxy: electrolytePhProxy,
    ionic_strength_proxy: electrolyteIonicStrengthProxy,
  };

  if (parameters.beamEnergyKev != null) {
    lattice.beam_energy_kev = parameters.beamEnergyKev;
  }
  if (parameters.molecularBeamSpecies) {
    lattice.molecular_beam_species = parameters.molecularBeamSpecies;
  }
  if (parameters.h2AbsorbPressurePa != null) {
    lattice.h2_absorb_pressure_pa = parameters.h2AbsorbPressurePa;
  }
  if (parameters.radiantCalorimetry) {
    lattice.radiant_calorimetry = true;
  }

  const payload = {
    material: {
      host_material: parameters.hostMaterial,
      reactant: parameters.reactant,
    },
    environmental: {
      temperature: parameters.temperature,
      // UI driving pressure is bar; SimulationRequest expects Pa ambient.
      pressure: 101325.0,
      electric_field: 1e6,
    },
    lattice,
    electrolyte: {
      family: electrolyteFamily,
      species: electrolyteSpecies,
      molarity_mol_l: electrolyteMolarity,
      solvent_type: electrolyteSolventType,
      ph_proxy: electrolytePhProxy,
      ionic_strength_proxy: electrolyteIonicStrengthProxy,
    },
    time_steps: 10,
    total_time: 1.0,
    rate_mode: options.rateMode || 'two_body',
    include_uncertainty: Boolean(options.includeUncertainty),
    uncertainty_samples: suppliedNumber(options.uncertaintySamples, 256),
    random_seed: Number.isFinite(randomSeed) ? randomSeed : null,
    parent_execution_id: options.parentExecutionId || null,
  };
  // Ledger heat needs the supplied active volume. Grain volume is not inferred.
  if (Number.isFinite(volume) && volume > 0) {
    payload.active_volume_m3 = volume;
  }
  if (
    options.dutyFraction !== ''
    && options.dutyFraction != null
    && Number.isFinite(duty)
    && duty >= 0
    && duty <= 1
  ) {
    payload.duty_fraction = duty;
  }
  return payload;
}

export const UNIFIED_EXPORT_ENDPOINT = '/api/unified/export';
export const BENCHMARK_PACK_ID = 'umlenr-p1-p6-v1';
export const BENCHMARK_PACK_DOWNLOAD_PATH = `/api/benchmark-packs/${BENCHMARK_PACK_ID}/download`;

export const UNIFIED_EXPORT_ASSIGNED_DEFAULTS = {
  ambient_pressure_pa: 101325.0,
  ambient_pressure_basis: 'standard atmosphere, not acoustic drive amplitude',
  electric_field_v_m: 1e6,
  time_steps: 10,
  total_time_s: 1.0,
};

/**
 * Preview for the separate unified-model calculation.
 * Acoustic bubble inputs are omitted on purpose.
 *
 * @param {object} parameters
 * @returns {object}
 */
export function previewUnifiedExport(parameters = {}) {
  const payload = buildUnifiedExportPayload(parameters);
  return {
    kind: 'separate_unified_calculation',
    is_archive: false,
    carried_forward: {
      host_material: payload.material.host_material,
      reactant: payload.material.reactant,
      temperature_k: payload.environmental.temperature,
      loading_ratio: payload.lattice.loading_ratio,
      electrolyte: payload.electrolyte,
    },
    omitted_acoustic_inputs: {
      initial_radius_um: parameters.initialBubbleRadius ?? null,
      driving_pressure_bar: parameters.drivingPressure ?? null,
      frequency_khz: parameters.frequency ?? null,
      num_cycles: parameters.numCycles ?? null,
    },
    assigned_defaults: { ...UNIFIED_EXPORT_ASSIGNED_DEFAULTS },
    request: payload,
  };
}
