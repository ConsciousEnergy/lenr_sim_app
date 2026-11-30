import {
  HEATING_MODE_GLYPHS,
  HOST_MELTING_POINT_K,
  HOST_MELT_OVERLAY_COLORS,
  LIQUID_PHASE_THEORY_BY_HOST,
  LIQUID_PHASE_VIZ_CLAIM_TIER,
  extractLiquidPhaseChannels,
  parsePhaseFractionLiquid,
  resolveHostMeltMeta,
  resolveLiquidPhaseHostKey,
  resolveLiquidPhaseOverlayState,
  resolveLiquidPhaseTheoryId,
} from './liquidPhaseViz';

describe('liquidPhaseViz (VIZ-07 + densified VIZ-12…16)', () => {
  test('Pd XOR Ni melting points match literature locks', () => {
    expect(HOST_MELTING_POINT_K.palladium).toBe(1828);
    expect(HOST_MELTING_POINT_K.nickel).toBe(1728);
    expect(resolveHostMeltMeta('palladium').meltingPointK).toBe(1828);
    expect(resolveHostMeltMeta('Ni-H').meltingPointK).toBe(1728);
    expect(resolveLiquidPhaseHostKey('titanium')).toBe('unsupported');
    expect(resolveHostMeltMeta('copper').meltingPointK).toBeNull();
  });

  test('Constantan / Pd–Ni blends never resolve as melt hosts', () => {
    expect(resolveLiquidPhaseHostKey('constantan')).toBe('unsupported');
    expect(resolveLiquidPhaseHostKey('cu_ni')).toBe('unsupported');
    expect(resolveLiquidPhaseHostKey('pd_ni')).toBe('unsupported');
  });

  test('VIZ-16 host-switched theory ids never blend', () => {
    expect(resolveLiquidPhaseTheoryId('palladium')).toBe('liquid_phase_pd');
    expect(resolveLiquidPhaseTheoryId('nickel')).toBe('liquid_phase_ni');
    expect(resolveLiquidPhaseTheoryId('unsupported')).toBeNull();
    expect(LIQUID_PHASE_THEORY_BY_HOST.palladium).not.toBe(
      LIQUID_PHASE_THEORY_BY_HOST.nickel,
    );
    expect(resolveHostMeltMeta('pd').theoryId).toBe('liquid_phase_pd');
    expect(resolveHostMeltMeta('ni').theoryId).toBe('liquid_phase_ni');
    expect(HOST_MELT_OVERLAY_COLORS.palladium).not.toBe(
      HOST_MELT_OVERLAY_COLORS.nickel,
    );
  });

  test('heating-mode trinity is locked to three source terms', () => {
    expect(HEATING_MODE_GLYPHS.map((g) => g.mode)).toEqual([
      'P_joule',
      'P_resistive',
      'P_photonic',
    ]);
  });

  test('never invents f_L from temperature — null stays gap', () => {
    expect(parsePhaseFractionLiquid(undefined)).toBeNull();
    expect(parsePhaseFractionLiquid(Number.NaN)).toBeNull();
    expect(parsePhaseFractionLiquid(1.5)).toBeNull();
    const gap = resolveLiquidPhaseOverlayState({
      hostMaterial: 'palladium',
      phaseFractionLiquid: null,
    });
    expect(gap.mode).toBe('gap');
    expect(gap.filmScale).toBe(0);
    expect(gap.showCatalystAtoms).toBe(false);
    expect(gap.theoryId).toBe('liquid_phase_pd');
    expect(gap.claimTier).toBe(LIQUID_PHASE_VIZ_CLAIM_TIER);
    expect(gap.lenrProved).toBe(false);
    expect(gap.eqOpenClosed).toBe(false);
    expect(gap.message).toMatch(/gap|refuse invent/i);
  });

  test('schematic local film + VIZ-13 atoms only when finite f_L on Pd or Ni', () => {
    const film = resolveLiquidPhaseOverlayState({
      hostMaterial: 'nickel',
      phaseFractionLiquid: 0.25,
    });
    expect(film.mode).toBe('schematic_film');
    expect(film.claimTier).toBe('speculative_exploratory');
    expect(film.fidelity).toBe('schematic');
    expect(film.filmScale).toBeGreaterThan(0);
    expect(film.showCatalystAtoms).toBe(true);
    expect(film.theoryId).toBe('liquid_phase_ni');
    expect(film.message).toMatch(/Local film/i);

    const unsupported = resolveLiquidPhaseOverlayState({
      hostMaterial: 'titanium',
      phaseFractionLiquid: 0.9,
    });
    expect(unsupported.mode).toBe('gap');
    expect(unsupported.showCatalystAtoms).toBe(false);
  });

  test('VIZ-14/15 arm heating markers and flux only from finite channels', () => {
    const solidWithHeat = resolveLiquidPhaseOverlayState({
      hostMaterial: 'palladium',
      phaseFractionLiquid: 0,
      heat: { P_joule: 2.5, P_resistive: null, P_photonic: 0 },
      flux: { thermionicJACm2: 1e-3, eFieldVm: 1e4, workFunctionEv: 5.12 },
    });
    expect(solidWithHeat.mode).toBe('gap');
    expect(solidWithHeat.activeHeatingModes).toEqual(['P_joule']);
    expect(solidWithHeat.showFluxArrows).toBe(true);
    expect(solidWithHeat.fluxIntensity).toBeGreaterThan(0);

    const noFlux = resolveLiquidPhaseOverlayState({
      hostMaterial: 'nickel',
      phaseFractionLiquid: 0.2,
      heat: { P_joule: null, P_resistive: null, P_photonic: null },
    });
    expect(noFlux.mode).toBe('schematic_film');
    expect(noFlux.activeHeatingModes).toEqual([]);
    expect(noFlux.showFluxArrows).toBe(false);
  });

  test('extractLiquidPhaseChannels refuses inventing heat / melt', () => {
    const empty = extractLiquidPhaseChannels({ temperature_k: 2000 });
    expect(empty.phaseFractionLiquid).toBeNull();
    expect(empty.heat.P_joule).toBeNull();
    expect(empty.flux.thermionicJACm2).toBeNull();

    const withChannels = extractLiquidPhaseChannels({
      viz_channels: {
        'host.phase_fraction_liquid': 0.4,
        'heat.P_joule': 12.5,
        'thermionic.J_A_cm2': 0.01,
      },
    });
    expect(withChannels.phaseFractionLiquid).toBe(0.4);
    expect(withChannels.heat.P_joule).toBe(12.5);
    expect(withChannels.heat.P_photonic).toBeNull();
    expect(withChannels.flux.thermionicJACm2).toBe(0.01);
  });

  test('extractLiquidPhaseChannels binds liquid_phase_* contribution observables', () => {
    const fromTheory = extractLiquidPhaseChannels({
      theory_contributions: [
        {
          theory_id: 'liquid_phase_ni',
          observables: {
            phase_fraction_liquid: 0.3,
            P_resistive: 40,
            thermionic_J_A_cm2: 2e-4,
            e_field_V_m: 5000,
          },
        },
      ],
    });
    expect(fromTheory.theoryId).toBe('liquid_phase_ni');
    expect(fromTheory.phaseFractionLiquid).toBe(0.3);
    expect(fromTheory.heat.P_resistive).toBe(40);
    expect(fromTheory.flux.eFieldVm).toBe(5000);
  });
});
