import {
  attachWallSpeedToTimeline,
  buildSynchronizedCollapse2DData,
  nearestRowForFraction,
} from './synchronizedCollapse2DPlots';

describe('synchronizedCollapse2DPlots', () => {
  const timeline = [
    {
      normalized_time: 0,
      radius_um: 10,
      temperature_k: 300,
      pressure_bar: 1,
      enhancement_log10_raw: 0,
    },
    {
      normalized_time: 0.5,
      radius_um: 1,
      temperature_k: 2000,
      pressure_bar: 500,
      enhancement_log10_raw: 4,
    },
    {
      normalized_time: 1,
      radius_um: 9,
      temperature_k: 400,
      pressure_bar: 2,
      enhancement_log10_raw: 1,
    },
  ];

  test('builds six synchronized channels from enhancement_timeline', () => {
    const { rows, meta } = buildSynchronizedCollapse2DData(
      {
        enhancement_timeline: timeline,
        collapse_trajectory: {
          time_s: [0, 1e-5, 2e-5],
          wall_velocity_m_s: [0, -800, 200],
        },
        collapse_results: {
          mechanism_provenance: {
            casimir: { domain_valid: false },
          },
        },
        reaction_rate_engine: { rate: { log10_reaction_rate: -40 } },
      },
      { initialBubbleRadius: 10 },
    );
    expect(rows).toHaveLength(3);
    expect(rows[1].radiusUm).toBe(1);
    expect(rows[1].wallSpeedMs).toBeCloseTo(-800, 0);
    expect(rows[0].domainValid).toBe(0);
    expect(meta.logRateScalar).toBe(-40);
  });

  test('attachWallSpeedToTimeline interpolates normalized time', () => {
    const base = timeline.map((p) => ({
      normalizedTime: p.normalized_time,
      cycleLabel: `${p.normalized_time}`,
    }));
    const merged = attachWallSpeedToTimeline(base, {
      time_s: [0, 2e-5],
      wall_velocity_m_s: [0, -1000],
    });
    expect(merged[1].wallSpeedMs).toBeCloseTo(-500, 0);
  });

  test('nearestRowForFraction picks closest sample', () => {
    const { rows } = buildSynchronizedCollapse2DData(
      { enhancement_timeline: timeline },
      {},
    );
    expect(nearestRowForFraction(rows, 0.48).radiusUm).toBe(1);
  });

  test('returns empty rows without timeline', () => {
    const { rows } = buildSynchronizedCollapse2DData({}, {});
    expect(rows).toEqual([]);
  });
});