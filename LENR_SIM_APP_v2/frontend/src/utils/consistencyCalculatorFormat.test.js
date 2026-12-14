import { epsilonIsReady, formatSci, sinkIsReady } from './consistencyCalculatorFormat';

describe('consistencyCalculatorFormat', () => {
  test('ε is never ready when blank', () => {
    expect(epsilonIsReady('')).toBe(false);
    expect(epsilonIsReady('0')).toBe(false);
    expect(epsilonIsReady('1.1')).toBe(false);
    expect(epsilonIsReady('0.25')).toBe(true);
    expect(epsilonIsReady('1')).toBe(true);
  });

  test('sink must be named', () => {
    expect(sinkIsReady('')).toBe(false);
    expect(sinkIsReady('  ')).toBe(false);
    expect(sinkIsReady('host_lattice')).toBe(true);
  });

  test('formatSci uses scientific notation', () => {
    expect(formatSci(2.62e8, 2)).toBe('2.62e+8');
    expect(formatSci(null)).toBe('—');
  });
});
