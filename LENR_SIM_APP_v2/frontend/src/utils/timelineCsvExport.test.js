import { buildTimelineCsv, TIMELINE_CSV_HEADERS } from './timelineCsvExport';
import { formatReactionIdentity, formatRateStatus, reactionIdentityFromRun } from './reactionIdentity';
import { framesToStreamPreview } from './bubbleLatticePayload';

const PARAMS = {
  pd_d: { hostMaterial: 'palladium', reactant: 'deuterium', loadingRatio: 0.9, temperature: 300, drivingPressure: 1.5, frequency: 20, initialBubbleRadius: 10 },
  ni_h: { hostMaterial: 'nickel', reactant: 'hydrogen', loadingRatio: 0.85, temperature: 500, drivingPressure: 1.5, frequency: 20, initialBubbleRadius: 10 },
};

const RUNS = {
  pd_d: {
    reaction_spec: { host_material: 'Palladium', requested_reactant: 'deuterium', loaded_isotope: 'D', reaction_id: 'D(d,n)He3', rate_status: 'computed' },
    enhancement_timeline: [
      { normalized_time: 0, phase: 'EXPANSION', enhancement: 2, radius_um: 10, reaction_id: 'D(d,n)He3' },
      { normalized_time: 0.5, phase: 'COLLAPSE', enhancement: 5, radius_um: 1, reaction_id: 'D(d,n)He3' },
    ],
  },
  ni_h: {
    reaction_spec: { host_material: 'Nickel', requested_reactant: 'hydrogen', loaded_isotope: 'H', reaction_id: 'p(p,e+nu)d', rate_status: 'unsupported_channel' },
    enhancement_timeline: [{ normalized_time: 0, phase: 'EXPANSION', enhancement: 2, radius_um: 10, reaction_id: 'p(p,e+nu)d' }],
  },
};

const csvFor = (key) => buildTimelineCsv({
  simulationData: RUNS[key],
  parameters: PARAMS[key],
  systemName: key,
  generatedAt: '2026-12-13T00:00:00.000Z',
});

describe('timeline CSV reaction identity (Review 03 P0-02)', () => {
  test('Pd-D -> Ni-H -> Pd-D round trip keeps each run\'s channel', () => {
    const [first, niH, last] = ['pd_d', 'ni_h', 'pd_d'].map(csvFor);
    expect(first).toBe(last);
    expect(first).toContain('# Reactant: deuterium');
    expect(first).toContain('# Loaded Isotope: D');
    expect(first).toContain('# Reaction: D(d,n)He3');
    expect(first).toContain('# Rate Status: computed');
    expect(first).toContain('# Drive cycles:');
    const mismatched = buildTimelineCsv({
      simulationData: {
        ...RUNS.pd_d,
        collapse_results: { time_basis: { simulated_duration_s: 1e-4, num_cycles: 2 } },
      },
      parameters: { ...PARAMS.pd_d, numCycles: 5 },
      systemName: 'pd_d',
      generatedAt: 'now',
    });
    expect(mismatched).toContain('# Drive cycles: 2');
    expect(mismatched).not.toContain('# Drive cycles: 5');
    expect(first).toContain('# Simulated duration:');
    expect(niH).toContain('# Reaction: p(p,e+nu)d');
    expect(niH).toContain('# Rate Status: unsupported_channel');
    expect(niH).not.toContain('p(d,gamma)');

    const lines = niH.split('\n').filter((line) => !line.startsWith('#'));
    expect(lines[0]).toBe(TIMELINE_CSV_HEADERS.join(','));
    expect(lines[0].startsWith('time_s,normalized_time,')).toBe(true);
    expect(lines[0].endsWith(',reaction_id')).toBe(true);
    expect(TIMELINE_CSV_HEADERS).toEqual(expect.arrayContaining([
      'screening_enhancement',
      'screening_applied',
      'screening_status',
    ]));
    expect(lines.slice(1).every((row) => row.endsWith(',"p(p,e+nu)d"') || row.endsWith(',p(p,e+nu)d'))).toBe(true);
  });

  test('missing reaction_spec is reported as unresolved, not host-derived', () => {
    const csv = buildTimelineCsv({
      simulationData: { enhancement_timeline: [{ normalized_time: 0, enhancement: 1 }] },
      parameters: PARAMS.ni_h,
      systemName: 'ni_h',
      generatedAt: 'now',
    });
    expect(csv).toContain('# Reactant: hydrogen');
    expect(csv).toContain('# Reaction: unresolved');
    expect(csv).toContain('# Loaded Isotope: unresolved');
  });

  test('two-cycle 20 kHz export recovers 100 us from unrounded time_s', () => {
    const durationS = 2 / 20e3;
    const csv = buildTimelineCsv({
      simulationData: {
        ...RUNS.pd_d,
        collapse_results: { time_basis: { simulated_duration_s: durationS, num_cycles: 2 } },
        enhancement_timeline: [
          { normalized_time: 0, time_s: 0, phase: 'EXPANSION', enhancement: 2, radius_um: 10 },
          { normalized_time: 1, time_s: durationS, phase: 'COLLAPSE', enhancement: 5, radius_um: 8 },
        ],
      },
      parameters: { ...PARAMS.pd_d, drivingPressure: 0.9, frequency: 20, numCycles: 2 },
      systemName: 'pd_d',
      generatedAt: 'now',
    });
    expect(csv).toContain('# Time unit: s');
    expect(csv).toContain('# Sample source: enhancement_timeline_summary');
    const rows = csv.split('\n').filter((line) => !line.startsWith('#') && !line.startsWith('time_s'));
    const last = rows[rows.length - 1].split(',');
    expect(Number(last[0])).toBeCloseTo(1e-4, 12);
    expect(Number(last[0]) * 1e6).toBeCloseTo(100, 8);
  });

  test('empty timeline returns null', () => {
    expect(buildTimelineCsv({ simulationData: {}, parameters: PARAMS.pd_d, systemName: 'x', generatedAt: 'now' })).toBeNull();
  });

  test('labels the 50-row summary and names pressure_bar as the reporting proxy', () => {
    const csv = buildTimelineCsv({
      simulationData: {
        ...RUNS.pd_d,
        collapse_results: { min_radius_um: 8.205203, max_temperature_k: 300, max_pressure_bar: 2324 },
      },
      parameters: PARAMS.pd_d,
      systemName: 'pd_d',
      generatedAt: 'now',
    });
    expect(csv).toContain('# Timeline summary: 50-row enhancement-timeline summary');
    expect(csv).toContain('fitted minimum radius can sit between these rows');
    expect(csv).toContain('# Column pressure_bar:');
    expect(csv).toContain('not the solver gas-law pressure');
    expect(csv).toContain('# Max reporting-proxy pressure: 2324 bar');
    expect(TIMELINE_CSV_HEADERS).toContain('pressure_bar');
  });
});

describe('timeline CSV screening honesty', () => {
  const unlicensedRun = {
    ...RUNS.pd_d,
    collapse_results: {
      mechanism_provenance: {
        screening: {
          screening_potential_ev: 800,
          thermal_energy_ev: 0.049,
          ue_over_e: 16326.5,
          accuracy_max_ue_over_e: 0.1,
          accuracy_licensed: false,
          approximation_license: 'approximation_not_licensed',
          physical_status: 'omitted_not_licensed',
        },
      },
    },
    peak_conditions: {
      enhancement_breakdown: {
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
    reaction_rate_engine: {
      rate: { mode: 'two_body', s_factor_extrapolated: true, s_factor_range_status: 'below_declared_range' },
      inputs: { evaluated_at: 'collapse_peak', temperature_k: 377.6 },
    },
    enhancement_timeline: [
      {
        normalized_time: 0.5,
        enhancement: 40.3,
        radius_um: 1,
        enhancement_breakdown: {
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
    ],
  };

  test('marks screening_enhancement display-capped and exports applied factor and status', () => {
    const csv = buildTimelineCsv({
      simulationData: unlicensedRun,
      parameters: PARAMS.pd_d,
      systemName: 'pd_d',
      generatedAt: 'now',
    });
    expect(csv).toContain('# Column screening_enhancement: display-capped');
    expect(csv).toContain('# Screening applied factor: 1.0000e+0');
    expect(csv).toContain('# Screening status: omitted_not_licensed (small_shift_check)');
    expect(csv).toContain('does not show that screening is absent');
    expect(csv).toContain(
      '# Two-body rate inputs: Free-particle reference · S-factor extrapolated · collapse-peak input (377.6 K)',
    );
    const lines = csv.split('\n').filter((line) => !line.startsWith('#'));
    const headers = lines[0].split(',');
    const row = lines[1].split(',');
    expect(row[headers.indexOf('screening_enhancement')]).toBe('1.0000e+5');
    expect(row[headers.indexOf('screening_applied')]).toBe('1.0000e+0');
    expect(row[headers.indexOf('screening_status')]).toBe('omitted_not_licensed');
  });
});

describe('reaction identity formatting', () => {
  test('rate status labels never present a non-computed rate as computed', () => {
    expect(formatRateStatus('computed')).toBe('computed');
    expect(formatRateStatus('unsupported_channel')).toBe('not computed (unsupported channel)');
    expect(formatRateStatus('population_unknown')).toBe('not computed (population unknown)');
    expect(formatRateStatus('something_new')).toBe('not computed (something_new)');
    expect(formatRateStatus(undefined)).toBe('unresolved');
  });

  test('formats the backend reaction_spec', () => {
    const text = formatReactionIdentity(reactionIdentityFromRun(RUNS.ni_h, PARAMS.ni_h));
    expect(text).toBe('p(p,e+nu)d · loaded H in Nickel · rate not computed (unsupported channel)');
  });
});

describe('stream preview carries reaction_id', () => {
  test('framesToStreamPreview keeps per-frame reaction_id', () => {
    const preview = framesToStreamPreview([
      { normalized_time: 0, enhancement: 1, reaction_id: 'p(p,e+nu)d' },
      { normalized_time: 0.01, enhancement: 1 },
    ]);
    expect(preview.enhancement_timeline.map((row) => row.reaction_id)).toEqual(['p(p,e+nu)d', null]);
  });
});
