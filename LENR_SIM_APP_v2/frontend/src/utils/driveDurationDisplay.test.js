import {
  driveDurationSummary,
  formatPhysicalSeconds,
  rateChannelUnavailable,
} from './driveDurationDisplay';

describe('driveDurationDisplay', () => {
  test('two cycles at 20 kHz are 100 µs with 50 µs on-time at duty 0.5', () => {
    expect(formatPhysicalSeconds(1e-4)).toBe('100 µs');
    expect(driveDurationSummary({
      numCycles: 2,
      frequencyKhz: 20,
      dutyFraction: 0.5,
    })).toBe('2 cycles at 20 kHz · 100 µs simulated · 50 µs on-time');
    expect(driveDurationSummary({
      numCycles: 2,
      frequencyKhz: 20,
      dutyFraction: '',
    })).toBe('2 cycles at 20 kHz · 100 µs simulated');
  });

  test('unsupported channel is unavailable', () => {
    expect(rateChannelUnavailable({
      reaction_rate_engine: { rate: { rate_status: 'unsupported_channel' } },
    })).toBe(true);
    expect(rateChannelUnavailable({
      reaction_rate_engine: { rate: { rate_status: 'computed' } },
    })).toBe(false);
  });
});
