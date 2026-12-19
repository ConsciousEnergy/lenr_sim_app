import {
  FUSION_PROBABILITY_UNAVAILABLE_LABEL,
  formatBubbleFusionPeakPressureDisplay,
  formatFusionProbabilityDisplay,
} from './bubbleFusionDisplay';

describe('bubbleFusionDisplay', () => {
  test('null fusion probability is unavailable, not zero', () => {
    expect(formatFusionProbabilityDisplay(null)).toBe(FUSION_PROBABILITY_UNAVAILABLE_LABEL);
    expect(formatFusionProbabilityDisplay(undefined)).toBe(FUSION_PROBABILITY_UNAVAILABLE_LABEL);
  });

  test('preserves true numeric zero', () => {
    expect(formatFusionProbabilityDisplay(0)).toBe('0');
  });

  test('formats small positive probabilities in exponential notation', () => {
    expect(formatFusionProbabilityDisplay(1e-20)).toBe('1.00e-20');
  });

  test('shows MPa instead of rounding to 0.00 GPa', () => {
    expect(formatBubbleFusionPeakPressureDisplay({ max_pressure_pa: 2_927_647 })).toBe('2.93 MPa');
    expect(formatBubbleFusionPeakPressureDisplay({ max_pressure_gpa: 12.5 })).toBe('12.50 GPa');
  });
});