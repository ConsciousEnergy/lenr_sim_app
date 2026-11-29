/**
 * Liquid-phase visualization helpers (VIZ-07 + densified VIZ-12…16).
 *
 * Honesty locks:
 * - Never invent `phase_fraction_liquid` from ambient T or excess heat.
 * - Excess heat ≠ host-melt switch.
 * - Pd XOR Ni only (never blended host melt / never Constantan-as-Ni).
 * - Literature Tm are cite-backed constants for HUD/legend; not TheoryModule output.
 * - Overlay morph activates only when engine supplies a finite f_L in [0, 1].
 * - Bound to `liquid_phase_pd` / `liquid_phase_ni` TheoryModules (host-switched).
 * - claim_tier stays speculative_exploratory; never lenr_proved / EQ-OPEN close.
 */

export const LIQUID_PHASE_VIZ_CLAIM_TIER = 'speculative_exploratory' as const;

export const LIQUID_PHASE_THEORY_BY_HOST = Object.freeze({
  palladium: 'liquid_phase_pd',
  nickel: 'liquid_phase_ni',
} as const);

/** Literature melting points (K) — RSC/CRC-class cites from liquid-phase research packs. */
export const HOST_MELTING_POINT_K = Object.freeze({
  palladium: 1828,
  pd: 1828,
  nickel: 1728,
  ni: 1728,
});

/** Exclusive melt-overlay hex colors (never blended Pd/Ni palette). */
export const HOST_MELT_OVERLAY_COLORS = Object.freeze({
  palladium: 0xc0b8a8,
  nickel: 0x6fa8c9,
  unsupported: 0x888888,
} as const);

export const HEATING_MODE_GLYPHS = Object.freeze([
  {
    channel_id: 'heat.P_joule',
    mode: 'P_joule',
    label: 'P_joule',
    reactorClass: 'Electrolytic',
    description: 'Joule heating along electrode / electrolyte current path',
  },
  {
    channel_id: 'heat.P_resistive',
    mode: 'P_resistive',
    label: 'P_resistive',
    reactorClass: 'Gaseous',
    description: 'Separate ohmic heater / filament (not electrolyte current)',
  },
  {
    channel_id: 'heat.P_photonic',
    mode: 'P_photonic',
    label: 'P_photonic',
    reactorClass: 'Laser',
    description: 'Absorbed laser power → local film / melt pool when cite-gated',
  },
] as const);

export type LiquidPhaseHostKey = 'palladium' | 'nickel' | 'unsupported';
export type LiquidPhaseTheoryId = 'liquid_phase_pd' | 'liquid_phase_ni';

export type HostMeltMeta = {
  hostKey: LiquidPhaseHostKey;
  displayName: string;
  meltingPointK: number | null;
  exclusive: boolean;
  citeNote: string;
  theoryId: LiquidPhaseTheoryId | null;
  overlayColor: number;
};

export type LiquidPhaseHeatChannels = {
  P_joule: number | null;
  P_resistive: number | null;
  P_photonic: number | null;
};

export type LiquidPhaseFluxChannels = {
  thermionicJACm2: number | null;
  eFieldVm: number | null;
  workFunctionEv: number | null;
};

export type LiquidPhaseOverlayState = {
  mode: 'gap' | 'schematic_film';
  hostKey: LiquidPhaseHostKey;
  theoryId: LiquidPhaseTheoryId | null;
  meltingPointK: number | null;
  phaseFractionLiquid: number | null;
  /** Local film scale in [0, 1] when mode is schematic_film. */
  filmScale: number;
  overlayColor: number;
  /** VIZ-13 — schematic liquid-atom Points when film active. */
  showCatalystAtoms: boolean;
  /** VIZ-14 — which P_* 3D markers are armed (finite engine power only). */
  activeHeatingModes: Array<'P_joule' | 'P_resistive' | 'P_photonic'>;
  /** VIZ-15 — thermionic / EM flux arrows when observables exist. */
  showFluxArrows: boolean;
  fluxIntensity: number;
  claimTier: typeof LIQUID_PHASE_VIZ_CLAIM_TIER;
  fidelity: 'schematic';
  message: string;
  lenrProved: false;
  eqOpenClosed: false;
};

function normalizeHostToken(hostMaterial: string | null | undefined): string {
  if (!hostMaterial || typeof hostMaterial !== 'string') return '';
  return hostMaterial.trim().toLowerCase().replace(/[^a-z0-9]/g, '');
}

/** Map UI / API host strings to palladium | nickel | unsupported. */
export function resolveLiquidPhaseHostKey(
  hostMaterial: string | null | undefined,
): LiquidPhaseHostKey {
  const token = normalizeHostToken(hostMaterial);
  if (!token) return 'unsupported';
  // Alloys / blends are never pure-Ni or pure-Pd melt overlays.
  if (
    token.includes('constantan')
    || token.includes('cuni')
    || token.includes('pdni')
    || token.includes('nipd')
  ) {
    return 'unsupported';
  }
  if (token === 'pd' || token === 'palladium' || token.startsWith('palladium')) {
    return 'palladium';
  }
  if (token === 'ni' || token === 'nickel' || token.startsWith('nickel')) {
    return 'nickel';
  }
  if (token.includes('palladium') || token === 'pdd') return 'palladium';
  if (token.includes('nickel') || token === 'nih') return 'nickel';
  return 'unsupported';
}

export function resolveLiquidPhaseTheoryId(
  hostKey: LiquidPhaseHostKey,
): LiquidPhaseTheoryId | null {
  if (hostKey === 'palladium') return LIQUID_PHASE_THEORY_BY_HOST.palladium;
  if (hostKey === 'nickel') return LIQUID_PHASE_THEORY_BY_HOST.nickel;
  return null;
}

export function resolveHostMeltMeta(
  hostMaterial: string | null | undefined,
): HostMeltMeta {
  const hostKey = resolveLiquidPhaseHostKey(hostMaterial);
  if (hostKey === 'palladium') {
    return {
      hostKey,
      displayName: 'Pd',
      meltingPointK: HOST_MELTING_POINT_K.palladium,
      exclusive: true,
      citeNote: 'Literature T_m (RSC/CRC-class); liquid_phase_pd materials helper',
      theoryId: 'liquid_phase_pd',
      overlayColor: HOST_MELT_OVERLAY_COLORS.palladium,
    };
  }
  if (hostKey === 'nickel') {
    return {
      hostKey,
      displayName: 'Ni',
      meltingPointK: HOST_MELTING_POINT_K.nickel,
      exclusive: true,
      citeNote: 'Literature T_m (RSC/CRC-class); liquid_phase_ni materials helper',
      theoryId: 'liquid_phase_ni',
      overlayColor: HOST_MELT_OVERLAY_COLORS.nickel,
    };
  }
  return {
    hostKey: 'unsupported',
    displayName: hostMaterial || 'host',
    meltingPointK: null,
    exclusive: false,
    citeNote: 'Liquid-phase melt viz is Pd XOR Ni only (never Constantan blend)',
    theoryId: null,
    overlayColor: HOST_MELT_OVERLAY_COLORS.unsupported,
  };
}

/**
 * Parse engine-supplied liquid fraction. Returns null for missing / invalid.
 * Does not derive f_L from temperature.
 */
export function parsePhaseFractionLiquid(
  value: unknown,
): number | null {
  if (value === null || value === undefined) return null;
  const num = typeof value === 'number' ? value : Number(value);
  if (!Number.isFinite(num)) return null;
  if (num < 0 || num > 1) return null;
  return num;
}

function readFiniteNumber(...candidates: unknown[]): number | null {
  for (const c of candidates) {
    if (typeof c === 'number' && Number.isFinite(c)) return c;
  }
  return null;
}

function activeHeatingModesFromHeat(
  heat: LiquidPhaseHeatChannels,
): Array<'P_joule' | 'P_resistive' | 'P_photonic'> {
  const active: Array<'P_joule' | 'P_resistive' | 'P_photonic'> = [];
  if (heat.P_joule != null && heat.P_joule > 0) active.push('P_joule');
  if (heat.P_resistive != null && heat.P_resistive > 0) active.push('P_resistive');
  if (heat.P_photonic != null && heat.P_photonic > 0) active.push('P_photonic');
  return active;
}

/**
 * Resolve densified VIZ-12…16 overlay state from host + optional engine channels.
 * Gap unless a finite phase fraction is supplied for Pd or Ni.
 */
export function resolveLiquidPhaseOverlayState(args: {
  hostMaterial?: string | null;
  phaseFractionLiquid?: unknown;
  heat?: LiquidPhaseHeatChannels | null;
  flux?: LiquidPhaseFluxChannels | null;
}): LiquidPhaseOverlayState {
  const meta = resolveHostMeltMeta(args.hostMaterial);
  const fraction = parsePhaseFractionLiquid(args.phaseFractionLiquid);
  const heat = args.heat || {
    P_joule: null,
    P_resistive: null,
    P_photonic: null,
  };
  const flux = args.flux || {
    thermionicJACm2: null,
    eFieldVm: null,
    workFunctionEv: null,
  };
  const activeHeatingModes = activeHeatingModesFromHeat(heat);
  const hasFlux =
    (flux.thermionicJACm2 != null && flux.thermionicJACm2 > 0)
    || (flux.eFieldVm != null && Math.abs(flux.eFieldVm) > 0);
  const fluxIntensity = hasFlux
    ? Math.min(
      1,
      Math.log10(
        1 + Math.max(flux.thermionicJACm2 || 0, Math.abs(flux.eFieldVm || 0) * 1e-4),
      ) / 6,
    )
    : 0;

  const baseHonesty = {
    claimTier: LIQUID_PHASE_VIZ_CLAIM_TIER,
    fidelity: 'schematic' as const,
    lenrProved: false as const,
    eqOpenClosed: false as const,
    overlayColor: meta.overlayColor,
    theoryId: meta.theoryId,
    activeHeatingModes,
    showFluxArrows: false,
    fluxIntensity: 0,
    showCatalystAtoms: false,
  };

  if (meta.hostKey === 'unsupported') {
    return {
      ...baseHonesty,
      mode: 'gap',
      hostKey: 'unsupported',
      meltingPointK: null,
      phaseFractionLiquid: null,
      filmScale: 0,
      message: 'Pd XOR Ni only — gap (never blended / Constantan)',
    };
  }

  if (fraction === null || fraction <= 0) {
    return {
      ...baseHonesty,
      mode: 'gap',
      hostKey: meta.hostKey,
      meltingPointK: meta.meltingPointK,
      phaseFractionLiquid: fraction,
      filmScale: 0,
      // VIZ-14/15 may still arm from finite heat/flux while solid (no invent melt).
      showFluxArrows: hasFlux,
      fluxIntensity,
      message:
        fraction === 0
          ? `f_L = 0 — solid (${meta.theoryId}); no melt morph`
          : `f_L gap — ${meta.theoryId} bound; refuse invent from T / excess heat`,
    };
  }

  // Local film / pool only — never "bulk electrode melted" copy.
  const filmScale = Math.min(1, Math.max(0.05, Math.sqrt(fraction)));
  return {
    ...baseHonesty,
    mode: 'schematic_film',
    hostKey: meta.hostKey,
    meltingPointK: meta.meltingPointK,
    phaseFractionLiquid: fraction,
    filmScale,
    showCatalystAtoms: true,
    showFluxArrows: hasFlux,
    fluxIntensity,
    message: `Local film · ${meta.theoryId} · f_L=${fraction.toFixed(2)} · speculative`,
  };
}

/**
 * Pull melt / heating / flux channels from optional payload surfaces without inventing.
 * Also peeks theory contribution observables for liquid_phase_pd / liquid_phase_ni.
 */
export function extractLiquidPhaseChannels(
  payload: Record<string, unknown> | null | undefined,
): {
  phaseFractionLiquid: number | null;
  heat: LiquidPhaseHeatChannels;
  flux: LiquidPhaseFluxChannels;
  theoryId: LiquidPhaseTheoryId | null;
} {
  const empty = {
    phaseFractionLiquid: null as number | null,
    heat: {
      P_joule: null as number | null,
      P_resistive: null as number | null,
      P_photonic: null as number | null,
    },
    flux: {
      thermionicJACm2: null as number | null,
      eFieldVm: null as number | null,
      workFunctionEv: null as number | null,
    },
    theoryId: null as LiquidPhaseTheoryId | null,
  };
  if (!payload || typeof payload !== 'object') return empty;

  const vizChannels =
    (payload.viz_channels as Record<string, unknown> | undefined) || {};
  const host = (payload.host as Record<string, unknown> | undefined) || {};
  const heatBag = (payload.heat as Record<string, unknown> | undefined) || {};
  const observables =
    (payload.observables as Record<string, unknown> | undefined) || {};

  // Prefer explicit viz/host channels; fall back to liquid_phase_* contribution observables.
  let theoryObs: Record<string, unknown> = {};
  let theoryId: LiquidPhaseTheoryId | null = null;
  const contributions =
    (payload.theory_contributions as unknown[])
    || (payload.contributions as unknown[])
    || (payload.per_theory as unknown[])
    || [];
  if (Array.isArray(contributions)) {
    for (const row of contributions) {
      if (!row || typeof row !== 'object') continue;
      const tid = String((row as { theory_id?: string }).theory_id || '');
      if (tid === 'liquid_phase_pd' || tid === 'liquid_phase_ni') {
        theoryId = tid;
        theoryObs =
          ((row as { observables?: Record<string, unknown> }).observables) || {};
        break;
      }
    }
  }

  return {
    phaseFractionLiquid: parsePhaseFractionLiquid(
      vizChannels['host.phase_fraction_liquid']
        ?? host.phase_fraction_liquid
        ?? observables.phase_fraction_liquid
        ?? theoryObs.phase_fraction_liquid,
    ),
    heat: {
      P_joule: readFiniteNumber(
        vizChannels['heat.P_joule'],
        heatBag.P_joule,
        theoryObs.P_joule,
      ),
      P_resistive: readFiniteNumber(
        vizChannels['heat.P_resistive'],
        heatBag.P_resistive,
        theoryObs.P_resistive,
      ),
      P_photonic: readFiniteNumber(
        vizChannels['heat.P_photonic'],
        heatBag.P_photonic,
        theoryObs.P_photonic,
      ),
    },
    flux: {
      thermionicJACm2: readFiniteNumber(
        vizChannels['thermionic.J_A_cm2'],
        observables.thermionic_J_A_cm2,
        theoryObs.thermionic_J_A_cm2,
      ),
      eFieldVm: readFiniteNumber(
        vizChannels['em.e_field_V_m'],
        observables.e_field_V_m,
        theoryObs.e_field_V_m,
      ),
      workFunctionEv: readFiniteNumber(
        vizChannels['thermionic.work_function_eV'],
        observables.work_function_eV,
        theoryObs.work_function_eV,
      ),
    },
    theoryId,
  };
}
