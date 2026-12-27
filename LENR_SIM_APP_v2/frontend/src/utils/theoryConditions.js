/**
 * Theory-pipeline condition builder.
 *
 * The Theory Testbed runs against a flat `conditions` dict that the backend
 * pipeline reads (see backend theory_pipeline.TheoryPipeline.run). This mapping
 * used to live inline in UnifiedTheoryPage, so a second host (the dashboard
 * card) could not run the pipeline without duplicating it and drifting.
 */

import { suppliedNumber } from './suppliedNumber';

/** 1 bar = 100000 Pa. Standard atmosphere remains 101325 Pa. */
export const BAR_TO_PA = 100000;
export const STANDARD_ATMOSPHERE_PA = 101325;

/** Default species per alkali family, mirrored from UnifiedTheoryPage. */
export const DEFAULT_ELECTROLYTE_SPECIES_BY_FAMILY = {
  li: 'lioh',
  na: 'naoh',
  k: 'koh',
  rb: 'other',
  cs: 'other',
  mixed: 'mixed',
  other: 'other',
};

/** Resolve an explicit species, falling back to the family default. */
export const resolveElectrolyteSpecies = (family, species) => {
  const normalizedFamily = (family || 'other').toLowerCase();
  if (species) return String(species).toLowerCase();
  return DEFAULT_ELECTROLYTE_SPECIES_BY_FAMILY[normalizedFamily] || 'other';
};

/**
 * Conditions used when no simulation parameters are available (dashboard entry
 * point). Values match the Pd-D reference case in UnifiedTheoryPage presets.
 */
export const DEFAULT_THEORY_PARAMETERS = {
  temperature: 300,
  drivingPressure: 1.5,
  loadingRatio: 0.9,
  surfaceRoughness: 5e-9,
  // Matches the Pd-D reference preset in UnifiedTheoryPage (was 1e14, which
  // silently disagreed with every preset's 1e16).
  defectDensity: 1e16,
  grainSize: 50e-9,
  electrolyteFamily: 'li',
  electrolyteSpecies: null,
  electrolyteMolarityMolL: 0.3,
};

/** Pd conduction electrons. Dashboard default when no host chip is set. */
const PD_ELECTRON_DENSITY_M3 = 6.8e28;
const BASELINE_ELECTRIC_FIELD_V_M = 1e6; // pre-collapse double-layer baseline

/**
 * Host electron densities already stored on the live bubble-lattice table
 * (and core_constants.MATERIALS for Pd/Ni). Unknown hosts keep the Pd default.
 */
const HOST_ELECTRON_DENSITY_M3 = {
  palladium: 6.8e28,
  nickel: 9.1e28,
  titanium: 1.0e29,
  platinum: 6.6e28,
  lithium: 4.7e28,
  graphite: 1.13e29,
  carbon: 1.13e29,
  silicon_carbide: 9.6e28,
  sic: 9.6e28,
  zirconium: 4.3e28,
  zr: 4.3e28,
  constantan: 8.4e28,
  constantan_cu55ni44mn1: 8.4e28,
  cu55ni44mn1: 8.4e28,
};

export const electronDensityForHost = (hostMaterial) => {
  const key = String(hostMaterial || 'palladium').trim().toLowerCase();
  return HOST_ELECTRON_DENSITY_M3[key] || PD_ELECTRON_DENSITY_M3;
};

/**
 * Build the flat conditions dict for POST /api/physics/theories/run.
 *
 * @param {object} args
 * @param {object} [args.parameters] UnifiedTheoryPage-style camelCase parameters.
 * @returns {Record<string, number|string>} conditions accepted by the pipeline.
 */
export const buildTheoryConditions = ({ parameters } = {}) => {
  const params = { ...DEFAULT_THEORY_PARAMETERS, ...(parameters || {}) };

  // Surface roughness doubles as the gap/crack scale for confinement theories.
  // Backend expects nanometres and rejects sub-angstrom gaps, hence the floor.
  const roughnessNm = Math.max(0.5, suppliedNumber(params.surfaceRoughness, 5e-9) * 1e9);
  const family = params.electrolyteFamily || 'li';
  const drivingPressureBar = suppliedNumber(params.drivingPressure, 1.5);

  const conditions = {
    temperature: suppliedNumber(params.temperature, 300),
    // Declared acoustic amplitude in bar. Not a standard atmosphere.
    pressure: drivingPressureBar * BAR_TO_PA,
    pressure_quantity: 'acoustic_drive_amplitude',
    pressure_unit: 'Pa',
    pressure_basis: '1 bar = 100000 Pa',
    electron_density: electronDensityForHost(params.hostMaterial),
    electric_field: BASELINE_ELECTRIC_FIELD_V_M,
    loading_ratio: suppliedNumber(params.loadingRatio, 0.9),
    surface_roughness: suppliedNumber(params.surfaceRoughness, 5e-9),
    defect_density: suppliedNumber(params.defectDensity, 1e16),
    grain_size: suppliedNumber(params.grainSize, 50e-9),
    gap_width_nm: roughnessNm,
    crack_width_nm: roughnessNm,
    electrolyte_family: family,
    electrolyte_species: resolveElectrolyteSpecies(family, params.electrolyteSpecies),
    electrolyte_molarity_mol_l: suppliedNumber(params.electrolyteMolarityMolL, 0.3),
  };
  if (params.beamEnergyKev != null) {
    conditions.beam_energy_kev = params.beamEnergyKev;
  }
  if (params.molecularBeamSpecies) {
    conditions.molecular_beam_species = params.molecularBeamSpecies;
  }
  if (params.hostMaterial) {
    conditions.host_material = params.hostMaterial;
  }
  if (params.hostMaterial && params.reactant) {
    conditions.material_system = `${params.hostMaterial}_${params.reactant}`;
  }
  return conditions;
};
