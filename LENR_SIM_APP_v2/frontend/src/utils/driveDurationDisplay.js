/**
 * Physical drive-time labels for bubble runs.
 * Cycles are a count; duration is cycles / frequency.
 */

export function formatPhysicalSeconds(seconds) {
  const value = Number(seconds);
  if (!Number.isFinite(value)) return null;
  const abs = Math.abs(value);
  if (abs > 0 && abs < 1e-3) return `${Number((value * 1e6).toPrecision(6))} µs`;
  if (abs > 0 && abs < 1) return `${Number((value * 1e3).toPrecision(6))} ms`;
  return `${value} s`;
}

export function driveDurationSummary({
  numCycles,
  frequencyKhz,
  simulatedDurationS,
  dutyFraction,
} = {}) {
  const cycles = Number(numCycles);
  const khz = Number(frequencyKhz);
  let duration = Number(simulatedDurationS);
  if (!Number.isFinite(duration) && Number.isFinite(cycles) && Number.isFinite(khz) && khz > 0) {
    duration = cycles / (khz * 1e3);
  }
  if (!Number.isFinite(cycles) || !Number.isFinite(khz) || !Number.isFinite(duration)) {
    return null;
  }
  const parts = [
    `${cycles} cycle${cycles === 1 ? '' : 's'} at ${khz} kHz`,
    `${formatPhysicalSeconds(duration)} simulated`,
  ];
  if (dutyFraction !== '' && dutyFraction != null) {
    const duty = Number(dutyFraction);
    if (Number.isFinite(duty) && duty >= 0 && duty <= 1) {
      parts.push(`${formatPhysicalSeconds(duration * duty)} on-time`);
    }
  }
  return parts.join(' · ');
}

export function rateChannelUnavailable(simulationData) {
  const status = simulationData?.reaction_rate_engine?.rate?.rate_status
    || simulationData?.reaction_spec?.rate_status
    || simulationData?.open_questions?.when?.active_expected_events?.rate_status
    || null;
  return Boolean(status && status !== 'computed');
}
