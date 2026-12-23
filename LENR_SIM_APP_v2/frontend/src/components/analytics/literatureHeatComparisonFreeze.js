/**
 * SPA freeze for Miles / Kasagi / McKubre literature heat comparison.
 * Mirrors locked dataset numbers — never invents σ_Q, never treats seed
 * watts as measurements, never fits model watts to literature Q.
 */

const freezeRow = (row) => Object.freeze({
  claim_tier_raised: false,
  lenr_proved: false,
  closes_eq_open: false,
  ...row,
});

export const LITERATURE_HEAT_COMPARISON_FREEZE = Object.freeze({
  schema: 'lenr-literature-heat-comparison-v1',
  n_rows: 5,
  n_discovery_grade_calorimetry_pairs: 2,
  kasagi_discovery_grade_pair_ids: Object.freeze([
    'kasagi-nicu-radiant-2026',
    'kasagi-ni-radiant-2026',
  ]),
  only_discovery_grade_calorimetry_pairs_in_tree: true,
  model_q_ne_literature_q: true,
  engine_fitted_to_literature_watts: false,
  is_experimental_proof: false,
  lenr_proved: false,
  closes_eq_open: false,
  claim_tier_raised: false,
  honesty:
    'Literature Q, typed MoE class, and pairing status sit beside model '
    + 'watts for comparison only. Model watts are not laboratory watts. '
    + 'Miles seed 1.0 W and literature peak 0.52 W are two scales. '
    + 'Two entries from one study meet the catalog filter. Point-specific '
    + 'uncertainty and replication are unconfirmed. '
    + 'discovery_grade_eligible is an analytics flag, not proof. '
    + 'A Kasagi S_heat or a Miles 24 ± 4 MeV '
    + 'band is not a claim-tier raise and not EQ-OPEN-YIELD or EQ-OPEN-RAD '
    + 'discharge. Seed-scale watts are not measurements. Missing sigma_Q is '
    + 'not invented. Unified algebraic null is not a measured residual of '
    + 'zero and not the literature wattage. The engine is not fitted so '
    + 'simulated heat matches 0.52 W or 1.1 W. lenr_proved stays false; '
    + 'EQ-OPEN-* stay OPEN; claim tiers are unchanged.',
  live_endpoint: 'GET /api/analytics/literature-heat-comparison',
  rows: Object.freeze([
    freezeRow({
      literature_id: 'miles-1993',
      family: 'miles',
      name: 'Miles Heat-Helium Correlation (1993)',
      literature_q_w: 0.52,
      q_source: 'literature_peak_excess_power_W',
      q_is_seed_scale: false,
      seed_scale_w: 1.0,
      literature_peak_w: 0.52,
      definition_scale_w: 1.0,
      sigma_q_w: 0.02,
      moe_provenance: 'literature_reported_instrument_precision',
      pairing_status: 'unverified',
      moe_sigma_q_pairing_verified: false,
      discovery_grade_eligible: false,
      discovery_grade_calorimetry_pair: false,
      miles_two_scales: true,
      miles_band_mev_per_he: '24±4',
    }),
    freezeRow({
      literature_id: 'kasagi-nicu-radiant-2026',
      family: 'kasagi',
      name: 'Kasagi NiCu radiant calorimetry (2026)',
      literature_q_w: 1.1,
      q_source: 'results.q_ex_w',
      q_is_seed_scale: false,
      seed_scale_w: 1.1,
      literature_peak_w: null,
      definition_scale_w: null,
      sigma_q_w: 0.08,
      moe_provenance: 'literature_reported',
      pairing_status: 'verified',
      moe_sigma_q_pairing_verified: true,
      discovery_grade_eligible: true,
      discovery_grade_calorimetry_pair: true,
      miles_two_scales: false,
      miles_band_mev_per_he: null,
    }),
    freezeRow({
      literature_id: 'kasagi-ni-radiant-2026',
      family: 'kasagi',
      name: 'Kasagi pure Ni radiant control (2026)',
      literature_q_w: 0.9,
      q_source: 'results.q_ex_w',
      q_is_seed_scale: false,
      seed_scale_w: 0.9,
      literature_peak_w: null,
      definition_scale_w: null,
      sigma_q_w: 0.08,
      moe_provenance: 'literature_reported',
      pairing_status: 'verified',
      moe_sigma_q_pairing_verified: true,
      discovery_grade_eligible: true,
      discovery_grade_calorimetry_pair: true,
      miles_two_scales: false,
      miles_band_mev_per_he: null,
    }),
    freezeRow({
      literature_id: 'mckubre-sri-p13-p14-1992',
      family: 'mckubre',
      name: 'McKubre SRI Systematic Study P13/P14 (1992)',
      literature_q_w: 15.0,
      q_source: 'excess_heat_watts',
      q_is_seed_scale: true,
      seed_scale_w: 15.0,
      literature_peak_w: null,
      definition_scale_w: null,
      sigma_q_w: null,
      moe_provenance: 'literature_reported_instrument_floor',
      pairing_status: 'sigma_q_absent',
      moe_sigma_q_pairing_verified: false,
      discovery_grade_eligible: false,
      discovery_grade_calorimetry_pair: false,
      miles_two_scales: false,
      miles_band_mev_per_he: null,
    }),
    freezeRow({
      literature_id: 'mckubre-high-loading-1998',
      family: 'mckubre',
      name: 'McKubre High Loading Study (1998)',
      literature_q_w: 25.0,
      q_source: 'excess_heat_watts',
      q_is_seed_scale: true,
      seed_scale_w: 25.0,
      literature_peak_w: null,
      definition_scale_w: null,
      sigma_q_w: null,
      moe_provenance: 'literature_reported_instrument_floor',
      pairing_status: 'sigma_q_absent',
      moe_sigma_q_pairing_verified: false,
      discovery_grade_eligible: false,
      discovery_grade_calorimetry_pair: false,
      miles_two_scales: false,
      miles_band_mev_per_he: null,
    }),
  ]),
});

export function familyForLiteratureId(literatureId) {
  if (!literatureId) return null;
  const token = String(literatureId).trim().toLowerCase();
  if (token.startsWith('miles')) return 'miles';
  if (token.startsWith('kasagi')) return 'kasagi';
  if (token.startsWith('mckubre')) return 'mckubre';
  return null;
}

export function associatedFamilies({
  literatureId,
  hostMaterial,
  reactant,
  radiant = false,
  heatingMode,
} = {}) {
  const family = familyForLiteratureId(literatureId);
  if (family) return [family];
  if (literatureId) return [];
  const mode = String(heatingMode || '').trim().toLowerCase();
  if (radiant || mode === 'radiant') return ['kasagi'];
  const host = String(hostMaterial || '').trim().toLowerCase();
  const fuel = String(reactant || '').trim().toLowerCase();
  const isPdD = (host === 'palladium' || host === 'pd')
    && (fuel === 'deuterium' || fuel === 'd' || fuel === 'd2');
  if (isPdD) {
    return ['miles', 'mckubre'];
  }
  return [];
}

export function rowsForFamilies(families, catalog = LITERATURE_HEAT_COMPARISON_FREEZE) {
  const wanted = new Set(families || []);
  return (catalog.rows || []).filter((row) => wanted.has(row.family));
}

export function associationFromHistoryRow(row = {}) {
  const params = row.parameters || {};
  const system = String(params.material_system || '');
  const [systemHost, systemFuel] = system.split('_');
  return {
    literatureId: row.literatureId || params.literature_id || params.literatureId,
    hostMaterial:
      params.hostMaterial
      || params.host_material
      || systemHost
      || row.material,
    reactant: params.reactant || systemFuel,
    radiant: Boolean(
      params.radiantCalorimetry
      || params.radiant_calorimetry,
    ),
    heatingMode: params.heatingMode || params.heating_mode,
  };
}
