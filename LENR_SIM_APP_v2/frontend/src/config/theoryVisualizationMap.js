/**
 * theoryVisualizationMap.js
 *
 * Single source of truth mapping each backend `theory_id` to its visualization
 * representation (3D overlay layer + legend group + label copy).
 *
 * Added as part of v0.3.6-beta refactor (plan §2A).
 * VIZ-04: every entry carries `fidelity` for Quantitative vs Schematic legend split.
 *
 * Each entry describes:
 *   - vizLayer       : name of the Three.js group in UnifiedBubbleLatticeVisualization
 *                      (or `null` if the theory contributes only a scalar
 *                      enhancement statistic, not a dedicated 3D overlay)
 *   - legendGroup    : category label used to group rows in VisualizationLegend
 *   - has3DOverlay   : boolean convenience flag for UI toggles
 *   - fidelity       : 'quantitative' | 'schematic' | 'indirect'
 *                      (Quantitative · from solver vs Schematic · illustrative;
 *                      Indirect · via other channels for colour/indirect influence)
 *   - displayName    : human-readable label for the legend / tooltips
 *   - description    : short (<160 chars) physics blurb shown in tooltip
 *   - reference      : canonical citation string
 *
 * Overlay items that have NO dedicated backend theory module
 * ("Rydberg Orbitals", "Halo Electrons") are also listed here under
 * `theory_id: null` so the legend can still render them as heuristic visuals.
 */

/** @typedef {'quantitative' | 'schematic' | 'indirect'} VizMapFidelity */

export const VIZ_FIDELITY_LABELS = Object.freeze({
  quantitative: 'Quantitative · from solver',
  schematic: 'Schematic · illustrative',
  indirect: 'Indirect · via other channels',
});

export const THEORY_VISUALIZATION_MAP = {
  electron_screening: {
    vizLayer: 'ProtonPhaseGroup',
    legendGroup: 'Screening',
    has3DOverlay: true,
    indirect: true, // influences proton colour via screening enhancement
    fidelity: 'indirect',
    displayName: 'Electron Screening',
    description:
      'Debye/Thomas-Fermi screening lowers Coulomb barrier; rendered indirectly via proton phase colours.',
    reference: 'Cvetinovic et al., Phys. Lett. B (2023)',
  },
  coherent_qed: {
    vizLayer: null,
    legendGroup: 'QED',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Coherent QED (Preparata)',
    description:
      'Del Giudice / Preparata coherent EM domains; contributes scalar enhancement only, no dedicated overlay.',
    reference: 'Preparata (1995); Del Giudice & Vitiello (2006)',
  },
  bubble_mhd_confinement: {
    vizLayer: 'MHDFlowGroup',
    legendGroup: 'MHD Flow',
    has3DOverlay: true,
    // Schematic: UBLV uses phase-selected vortex speeds / soft Points + ribbon wave look,
    // including local-fallback paths — not solver field outputs or continuum CFD.
    fidelity: 'schematic',
    displayName: 'Bubble-MHD Confinement',
    description:
      'Schematic MHD / wave-particle presentation (soft Points + ribbons). Phase-staged swirl only — not Navier–Stokes CFD or fluid proof.',
    reference: 'COMSOL Hartmann benchmark; OpenFOAM mhdFoam (context only; overlay is schematic)',
  },
  casimir_confinement: {
    vizLayer: 'CasimirFieldGroup',
    legendGroup: 'Casimir Geometry',
    has3DOverlay: true,
    // Schematic: compression-based illustrative Casimir effects, not solver vacuum fields.
    fidelity: 'schematic',
    displayName: 'Casimir Confinement',
    description:
      'Vacuum-fluctuation confinement between lattice voids; Lifshitz correction for real metals.',
    reference: 'Casimir (1948); Lifshitz (1956)',
  },
  quantum_tunneling: {
    vizLayer: null,
    legendGroup: 'Tunneling',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Quantum Tunneling (Gamow/WKB)',
    description:
      'Base Gamow/WKB tunneling probability; scalar enhancement only. Reported via U/t Fermi-Hubbard ratio.',
    reference: 'Gamow (1928); Bojovic et al., Nature (2026)',
  },
  hagelstein_phonon: {
    vizLayer: 'LatticeHostAtoms',
    legendGroup: 'Phonon Transfer',
    has3DOverlay: true,
    fidelity: 'schematic',
    claimTier: 'speculative_exploratory',
    displayName: 'Hagelstein Phonon-Nuclear',
    description:
      'Phonon-nuclear coupling for energy transfer to lattice (ARA P1 partial: Q/N=Q/ℏω energy accounting; coupling/branching bridges free — not rates from phonon count). UBLV schematic: acoustic+optical standing waves on material-size lattice from temperature_k / compression / enhancement_breakdown.phonon — not mode eigenvectors or MD. Continuum phonon wavefronts parked; contested dual-laser heat claims stay contested (guffey2016). EQ-OPEN-MEV-01 stays OPEN.',
    reference: 'Hagelstein & Chaudhary (2015) — hagelstein2015; Hagelstein (2012) — hagelstein2012',
  },
  kim_bec: {
    vizLayer: null,
    legendGroup: 'Coherence',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Kim Bose-Einstein Condensate (BECNF)',
    description:
      'Yeong Kim BECNF — deuteron BEC in nano-grains. Distinct from Holmlid H(0)/D(0).',
    reference: 'Kim et al. (2009)',
  },
  holmlid_udh: {
    vizLayer: null,
    legendGroup: 'Ultra-dense H',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Holmlid ultra-dense H(0)/D(0)',
    description:
      'Phenomenological H(0)/D(0) + laser/TOF regime flags. Not a generic BEC Tc model.',
    reference: 'Holmlid arXiv:1302.2781 / 1508.01332',
  },
  matsumoto_enc: {
    vizLayer: null,
    legendGroup: 'Transmutation',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Matsumoto ENC (phenomenological)',
    description:
      'Electro-nuclear collapse / itonic clusters — phenomenological labels; no invented author rate law.',
    reference: 'Matsumoto (1992–2000)',
  },
  shoulders_evo: {
    vizLayer: null,
    legendGroup: 'Transmutation',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Shoulders EVO / charge clusters (phenomenological)',
    description:
      'Registry stub for EVOs / charge clusters. No invented nuclear rate law; P1 branch networks queued.',
    reference: 'Shoulders (1991+)',
  },
  null_recombination: {
    vizLayer: null,
    legendGroup: 'Null controls',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Null: chemical recombination',
    description:
      'Non-nuclear heat/artifact control under the same experiment inputs. Not LENR.',
    reference: 'Conventional chemistry / calorimetry control',
  },
  widom_larsen: {
    vizLayer: null,
    legendGroup: 'Weak Interaction',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Widom-Larsen Ultra-Low-Momentum Neutrons',
    description:
      'Heavy-electron-mediated weak capture producing ULMN. Scalar-only contribution.',
    reference: 'Widom & Larsen, Eur. Phys. J. C (2006)',
  },
  nae_model: {
    vizLayer: null,
    legendGroup: 'NAE Sites',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Nuclear Active Environment (Storms)',
    description: 'Statistical NAE site density. Scalar only; NAE sites implicit in lattice lattice.',
    reference: 'Storms (2007, 2014)',
  },
  takahashi_tsc: {
    vizLayer: null,
    legendGroup: 'TSC',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Takahashi 4D Tetrahedral Symmetric Condensate',
    description:
      'Hypothesized 4D tetrahedral symmetric condensate (the author’s claim, not established). Simulator surrogate: scalar enhancement only, not the published EQPET/Langevin model. 4H/TSC WS (protium Weak-Strong) is cited literature, not implemented; its WS yield is the author’s estimate, conditional on an assumed end-state lifetime and an unresolved weak-capture threshold (272 keV in the decks vs 0.782 MeV free).',
    reference: 'Takahashi (ICCF-10 EQPET 2003; JCMNS 1 2007; ACS 2008/2009; 2013; JCMNS 13 2014; JCF14; 2016; 2026 brief view)',
  },
  vysotskii_ccs: {
    vizLayer: null,
    legendGroup: 'Coherent Correlated States',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Vysotskii Coherent Correlated States',
    description:
      'Non-stationary quantum states with enhanced tunneling. Scalar contribution.',
    reference: 'Vysotskii & Vysotskyy (2013)',
  },
  chubb_ion_band: {
    vizLayer: null,
    legendGroup: 'Ion Band States',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Chubb Ion-Band States',
    description: 'Bloch-wave ion-band states in Pd. Scalar-only contribution.',
    reference: 'Chubb & Chubb (1991)',
  },
  iwamura_transmutation: {
    vizLayer: null,
    legendGroup: 'Transmutation',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Iwamura Transmutation',
    description: 'Ba->Sm, Cs->Pr multi-nucleon transfer in Pd/CaO/Pd sandwich. Scalar only.',
    reference: 'Iwamura et al., Jpn. J. Appl. Phys. (2002)',
  },
  piantelli_ni_h: {
    vizLayer: null,
    legendGroup: 'Ni-H Reactions',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Piantelli Ni-H',
    description: 'Ni-H reactions with H1-like intermediate. Scalar contribution; requires alkali.',
    reference: 'Piantelli (2010)',
  },
  swartz_nanor: {
    vizLayer: null,
    legendGroup: 'Nanor',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Swartz Nanor',
    description: 'ZrO2-PdD Nanor device phenomenology. Scalar only.',
    reference: 'Swartz (2015)',
  },
  letts_laser: {
    vizLayer: null,
    legendGroup: 'Laser Triggering',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Letts Laser Triggering',
    description: 'Dual-laser surface plasmon triggering. Scalar only.',
    reference: 'Letts & Hagelstein (2009)',
  },
  miles_heat_helium: {
    vizLayer: null,
    legendGroup: 'Heat/Helium Correlation',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Miles Heat-Helium Correlation',
    description: 'Excess heat vs 4He production correlation. Scalar only.',
    reference: 'Miles et al. (1993)',
  },
  kasagi_radiant: {
    vizLayer: null,
    legendGroup: 'Radiant BREMS Calorimetry',
    has3DOverlay: false,
    claimTier: 'speculative_exploratory',
    fidelity: 'schematic',
    displayName: 'Kasagi Radiant BREMS Calorimetry',
    description:
      'Radiant-spectrum / BREMS heat pathway for Ni–H / NiCu multilayer desorption. Model output only; not discovery MoE.',
    reference: 'Kasagi et al. (2026) — kasagi2026',
  },
  hydroton: {
    vizLayer: null,
    legendGroup: 'Hydroton',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Hydroton (Storms)',
    description: 'Linear H/D chain Coulomb-analog cluster. Scalar only.',
    reference: 'Storms (2014)',
  },
  non_equilibrium_thermo: {
    vizLayer: null,
    legendGroup: 'Non-Equilibrium',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Non-Equilibrium Thermodynamics',
    description: 'Prigogine-style dissipative structures. Scalar only.',
    reference: 'Prigogine (1977)',
  },
  phonon_coupling_legacy: {
    vizLayer: null,
    legendGroup: 'Phonon (Legacy)',
    has3DOverlay: false,
    fidelity: 'schematic',
    displayName: 'Phonon Coupling (Legacy)',
    description: 'Legacy phonon-coupling module kept for backwards compatibility.',
    reference: 'Internal (deprecated - see hagelstein_phonon)',
  },
  stellar_scaling_mhd: {
    vizLayer: 'MHDFlowGroup',
    legendGroup: 'MHD Flow',
    has3DOverlay: false,
    indirect: true,
    fidelity: 'indirect',
    claimTier: 'cross_regime_extrapolation',
    displayName: 'Stellar-Scaling MHD (context line)',
    description:
      'Astrophysical MHD scaling shown for cross-regime comparison only; strongly down-weighted, not a direct LENR claim.',
    reference: 'Parkin & Pudritz (2004); Shercliff (1953)',
  },
  czerski_thermal_spike: {
    vizLayer: null,
    legendGroup: 'Ion tracks',
    has3DOverlay: false,
    claimTier: 'speculative_exploratory',
    fidelity: 'schematic',
    displayName: 'Czerski thermal spike (ion tracks)',
    description:
      'Accelerator ion-track thermal DD fusion. Complements screening; not an electrolytic LENR proof.',
    reference: 'Czerski et al., arXiv:2409.02112',
  },
  santilli_icnf: {
    vizLayer: null,
    legendGroup: 'Hadronic synthesis',
    has3DOverlay: false,
    claimTier: 'speculative_exploratory',
    fidelity: 'schematic',
    displayName: 'Santilli ICNF (D+C→N, phenomenological)',
    description:
      'Arc / warm D+C→N ICNF stub. Speculative exploratory; not lattice D+D→He⁴; no invented rate law.',
    reference: 'Kadeisvili et al. (2013) — kadeisvili2013; related Santilli (2007) — santilli2007',
  },
  liquid_phase_pd: {
    vizLayer: 'LiquidPhaseGroup',
    legendGroup: 'Host melt (Pd)',
    has3DOverlay: true,
    claimTier: 'speculative_exploratory',
    fidelity: 'schematic',
    displayName: 'Liquid-phase Pd (P_joule / P_resistive / P_photonic)',
    description:
      'Pd-only VIZ-12…16 overlays: local f_L film, schematic catalyst Points, P_* markers, EM/thermionic flux when finite. Liquid Wf/Z* GAP. Never blends Ni.',
    reference:
      'ADR_LIQUID_PHASE_PD_NI; Michaelson 1977; DuBridge 1932; Cagran 2006; Verbruggen 1984',
  },
  liquid_phase_ni: {
    vizLayer: 'LiquidPhaseGroup',
    legendGroup: 'Host melt (Ni)',
    has3DOverlay: true,
    claimTier: 'speculative_exploratory',
    fidelity: 'schematic',
    displayName: 'Liquid-phase Ni (P_joule / P_resistive / P_photonic)',
    description:
      'Ni-only VIZ-12…16 overlays: local f_L film, schematic catalyst Points, P_* markers, EM/thermionic flux when finite. Liquid Wf/Z* GAP. Never blends Pd/Constantan.',
    reference:
      'ADR_LIQUID_PHASE_PD_NI; Michaelson 1977; Wahlin 1933; Ishikawa 2004; RSC Ni',
  },
};

/**
 * Heuristic overlay entries WITHOUT a dedicated backend theory. Kept in the
 * legend so UI is self-describing.
 */
export const HEURISTIC_OVERLAYS = {
  rydberg_orbitals: {
    vizLayer: 'RydbergOrbitalGroup',
    legendGroup: 'Orbital Visualization',
    has3DOverlay: true,
    fidelity: 'schematic',
    displayName: 'Rydberg Orbitals',
    description:
      'Visualization-only model (no dedicated backend theory). Illustrates high-n orbital sketches at lattice sites.',
    reference: 'Visualization heuristic (v0.3.6-beta)',
  },
  halo_electrons: {
    vizLayer: 'HaloElectronGroup',
    legendGroup: 'Orbital Visualization',
    has3DOverlay: true,
    fidelity: 'schematic',
    displayName: 'Halo Electrons',
    description:
      'Visualization-only cloud scaled by screening enhancement. Not a standalone theory.',
    reference: 'Visualization heuristic (v0.3.6-beta)',
  },
  kgrp_harmonic_locking: {
    vizLayer: 'MHDFlowGroup',
    legendGroup: 'Cavitation Diagnostics',
    has3DOverlay: false,
    claimTier: 'speculative_exploratory',
    fidelity: 'schematic',
    displayName: 'KG-RP harmonic locking',
    description:
      'Speculative cavitation diagnostic (Mulnix KG-RP): collapse-vs-drive locking ratio and detuning. Diagnostic overlay, not a rate driver.',
    reference: 'Mulnix (2026) doi:10.5281/zenodo.19079074; Pyyhtiä et al. (2026) doi:10.1016/j.jelechem.2026.120104 (CR-39 cavitation confounder)',
  },
  // VIZ-06 — DynamicDraw InstancedMesh host lattice (schematic loading tint / pickable).
  dynamic_lattice_host: {
    vizLayer: 'LatticeGroup',
    legendGroup: 'Host lattice',
    has3DOverlay: true,
    claimTier: 'speculative_exploratory',
    fidelity: 'schematic',
    displayName: 'DynamicDraw host lattice (pickable)',
    description:
      'Per-instance matrix/color path for loading tint and future schematic displacement. Pd/Ni colors exclusive; occupancy tint is schematic unless engine exports site occupancy.',
    reference: 'VIZ-06 InstancedMesh DynamicDraw; prerequisite for VIZ-08/09',
  },
  // VIZ-07 glyphs + densified VIZ-12…16 LiquidPhaseGroup (Pd/Ni TheoryModules).
  heating_mode_glyphs: {
    vizLayer: null,
    legendGroup: 'Heating modes',
    has3DOverlay: false,
    claimTier: 'speculative_exploratory',
    fidelity: 'schematic',
    displayName: 'Heating-mode gap glyphs (P_joule / P_resistive / P_photonic)',
    description:
      'UX trinity + theory-id chips; gap when engine powers are null. Never invent power. VIZ-14 3D markers arm only on finite P_*.',
    reference: 'Liquid-phase research packs (Pd/Ni heating regimes); VIZ-07/14',
  },
  liquid_phase_host_film: {
    vizLayer: 'LiquidPhaseGroup',
    legendGroup: 'Host melt (local film)',
    has3DOverlay: true,
    claimTier: 'speculative_exploratory',
    fidelity: 'schematic',
    displayName: 'Host liquid-fraction film (Pd XOR Ni)',
    description:
      'Densified VIZ-12…16: local f_L film, catalyst Points, P_* markers, flux arrows when finite. Never blended Pd/Ni; not bulk melt proof.',
    reference: 'Liquid-phase research packs; VIZ-12…16 densify',
  },
};

const VALID_FIDELITIES = new Set(['quantitative', 'schematic', 'indirect']);

/**
 * Resolve fidelity for a map entry. Prefer explicit `fidelity`; fall back from
 * legacy `indirect` flag; default schematic (never invent quantitative).
 * @param {object|null|undefined} entry
 * @returns {VizMapFidelity}
 */
export function resolveVizMapFidelity(entry) {
  if (!entry || typeof entry !== 'object') return 'schematic';
  if (VALID_FIDELITIES.has(entry.fidelity)) return entry.fidelity;
  if (entry.indirect) return 'indirect';
  return 'schematic';
}

/** Resolve the viz-map entry for a given theory_id (safely). */
export function getTheoryViz(theoryId) {
  return THEORY_VISUALIZATION_MAP[theoryId] || null;
}

/** Return the list of theories that render an actual 3D overlay. */
export function getTheoriesWith3DOverlay() {
  return Object.entries(THEORY_VISUALIZATION_MAP)
    .filter(([, entry]) => entry.has3DOverlay)
    .map(([id, entry]) => ({ theory_id: id, ...entry }));
}

/** Return the list of overlay layers that are purely heuristic. */
export function getHeuristicOverlays() {
  return Object.entries(HEURISTIC_OVERLAYS).map(([id, entry]) => ({ id, ...entry }));
}

/**
 * Overlay-relevant legend rows for the VIZ-04 fidelity split.
 * Includes 3D theory overlays + heuristic overlays (not scalar-only map rows).
 * @returns {Array<{ id: string, displayName: string, fidelity: VizMapFidelity, legendGroup: string, description: string, reference: string, source: 'theory'|'heuristic' }>}
 */
export function getFidelityLegendEntries() {
  const theoryRows = Object.entries(THEORY_VISUALIZATION_MAP)
    .filter(([, entry]) => entry.has3DOverlay || entry.indirect)
    .map(([id, entry]) => ({
      id,
      displayName: entry.displayName,
      fidelity: resolveVizMapFidelity(entry),
      legendGroup: entry.legendGroup,
      description: entry.description,
      reference: entry.reference,
      source: 'theory',
    }));

  const heuristicRows = Object.entries(HEURISTIC_OVERLAYS).map(([id, entry]) => ({
    id,
    displayName: entry.displayName,
    fidelity: resolveVizMapFidelity(entry),
    legendGroup: entry.legendGroup,
    description: entry.description,
    reference: entry.reference,
    source: 'heuristic',
  }));

  return [...theoryRows, ...heuristicRows];
}

/**
 * Group fidelity legend entries into Quantitative / Schematic / Indirect buckets.
 * @returns {{ quantitative: object[], schematic: object[], indirect: object[] }}
 */
export function groupFidelityLegendEntries() {
  const groups = { quantitative: [], schematic: [], indirect: [] };
  for (const row of getFidelityLegendEntries()) {
    groups[row.fidelity].push(row);
  }
  return groups;
}

export default THEORY_VISUALIZATION_MAP;
