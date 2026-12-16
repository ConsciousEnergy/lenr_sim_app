import {
  epsilonIsReady,
  etaIsReady,
  formatSci,
  missLabel,
  qTscIsReady,
  sinkIsReady,
} from './tscPaperBenchmarkFormat';

describe('tscPaperBenchmarkFormat', () => {
  test('Q_tsc stays empty until a finite value is typed', () => {
    expect(qTscIsReady('')).toBe(false);
    expect(qTscIsReady('1e20')).toBe(true);
    expect(qTscIsReady('-1')).toBe(false);
  });

  test('η and ε have no ready state when blank', () => {
    expect(etaIsReady('')).toBe(false);
    expect(etaIsReady('1')).toBe(true);
    expect(epsilonIsReady('')).toBe(false);
    expect(epsilonIsReady('1')).toBe(true);
    expect(epsilonIsReady('1.1')).toBe(false);
    expect(sinkIsReady('')).toBe(false);
    expect(sinkIsReady('host_lattice')).toBe(true);
  });

  test('miss labels never call a miss a reproduction', () => {
    expect(missLabel({
      successful_reproduction: false,
      status_label: 'recorded miss — not a successful reproduction',
    })).toMatch(/recorded miss/);
    expect(formatSci(1.311e11)).toMatch(/1\.311e\+11/);
  });
});
