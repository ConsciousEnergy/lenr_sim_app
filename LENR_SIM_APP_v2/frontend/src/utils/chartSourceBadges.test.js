import {
  buildSimulationSourceBadges,
  collapseTrajectoryChartTitle,
  formatTrajectoryTimeUsTick,
  resolveEffectiveCollapseSolverLabel,
  signedVelocityYAxisDomain,
} from './chartSourceBadges';

describe('chartSourceBadges', () => {
  test('resolveEffectiveCollapseSolverLabel prefers bounds_solver_used', () => {
    expect(
      resolveEffectiveCollapseSolverLabel({
        collapse_results: {
          bubble_dynamics: {
            bounds_solver_used: 'keller_miksis',
            mode: 'rayleigh_plesset',
          },
        },
        collapse_trajectory: { source: 'rayleigh_plesset_trajectory' },
      }),
    ).toBe('Keller–Miksis');
  });

  test('collapseTrajectoryChartTitle follows response solver', () => {
    expect(
      collapseTrajectoryChartTitle({
        collapse_results: { bubble_dynamics: { mode: 'rayleigh_plesset' } },
      }),
    ).toBe('Integrated Collapse Trajectory (Rayleigh–Plesset)');
  });

  test('signedVelocityYAxisDomain always brackets zero', () => {
    const domain = signedVelocityYAxisDomain([
      { wallVelocity: -81 },
      { wallVelocity: 324 },
    ]);
    expect(domain[0]).toBeLessThanOrEqual(0);
    expect(domain[1]).toBeGreaterThanOrEqual(0);
  });

  test('formatTrajectoryTimeUsTick uses stored numeric µs', () => {
    expect(formatTrajectoryTimeUsTick(12.064007)).toBe('12.064');
  });

  test('buildSimulationSourceBadges labels integrated runs as simulated model output', () => {
    const badges = buildSimulationSourceBadges({
      simulationData: {
        validation: { route_mode: 'bubble_lattice_legacy' },
        collapse_results: { bubble_dynamics: { mode: 'keller_miksis' } },
      },
      surface: 'chart',
    });
    expect(badges.some((b) => b.testId === 'simulation-source-simulated-chip')).toBe(true);
    expect(badges.some((b) => b.testId === 'simulation-source-solver-chip')).toBe(true);
    expect(badges.some((b) => /observation/i.test(b.label))).toBe(false);
  });

  test('inspect scene badges label the 3-D nest as illustration', () => {
    const badges = buildSimulationSourceBadges({
      simulationData: {
        validation: { route_mode: 'bubble_lattice_legacy' },
        collapse_results: { bubble_dynamics: { mode: 'rayleigh_plesset' } },
      },
      presentationMode: 'inspect',
      surface: 'scene',
    });
    expect(badges.some((b) => b.testId === 'simulation-source-inspect-nest-chip')).toBe(true);
    expect(badges.find((b) => b.testId === 'simulation-source-inspect-nest-chip').label)
      .toMatch(/illustration/i);
  });

  test('preview routes surface schematic provenance only', () => {
    const badges = buildSimulationSourceBadges({
      simulationData: { validation: { route_mode: 'local_fallback' } },
      surface: 'scene',
    });
    expect(badges).toHaveLength(1);
    expect(badges[0].testId).toBe('simulation-source-preview-chip');
  });
});