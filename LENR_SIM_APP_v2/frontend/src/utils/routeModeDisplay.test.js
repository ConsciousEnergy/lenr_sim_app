import {
  formatEnhancementPressureChoiceLabel,
  formatRouteModeLabel,
} from './routeModeDisplay';

describe('routeModeDisplay', () => {
  test('maps run-path IDs to researcher labels', () => {
    expect(formatRouteModeLabel('bubble_lattice_legacy')).toBe('Bubble–lattice model');
    expect(formatRouteModeLabel('bubble_lattice_stream')).toBe('Bubble–lattice preview');
    expect(formatRouteModeLabel('local_fallback')).toBe('Schematic preview');
    expect(formatRouteModeLabel('legacy_unified_model')).toBe('Unified model');
    expect(formatRouteModeLabel(null)).toBe('Unknown');
  });

  test('maps enhancement pressure choice IDs to scientific names', () => {
    expect(formatEnhancementPressureChoiceLabel('reporting_proxy')).toBe(
      'Reporting-proxy pressure',
    );
    expect(formatEnhancementPressureChoiceLabel('gas_law')).toBe(
      'Solver gas-law pressure',
    );
  });
});
