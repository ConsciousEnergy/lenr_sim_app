import React, { useMemo } from 'react';
import PropTypes from 'prop-types';
import { Alert, Box, Typography } from '@mui/material';
import { usePhysicalClock } from '../../contexts/PhysicalClockContext';
import {
  formatRadiusUm,
  formatSignedVelocity,
  formatStoredSeconds,
  inspectorPressureLines,
} from '../../utils/metricReplayInspect';
import { inspectSampleForPhysicalClock } from '../../utils/physicalClockInspectSample';

function ReadoutCell({ label, value, testId }) {
  return (
    <Box
      sx={{
        borderLeft: 3,
        borderColor: 'primary.light',
        pl: 1,
        py: 0.5,
        bgcolor: 'action.hover',
        borderRadius: 0.5,
      }}
      data-testid={testId}
    >
      <Typography variant="caption" color="text.secondary" display="block">
        {label}
      </Typography>
      <Typography variant="body1" sx={{ fontVariantNumeric: 'tabular-nums', fontWeight: 600 }}>
        {value}
      </Typography>
    </Box>
  );
}

ReadoutCell.propTypes = {
  label: PropTypes.string.isRequired,
  value: PropTypes.string.isRequired,
  testId: PropTypes.string,
};

/**
 * Compact inspect readout bound to the shared physical-clock selector (#641).
 */
export default function PhysicalClockInspectReadout({ simulationData, parameters }) {
  const { resolved } = usePhysicalClock();
  const mapped = useMemo(
    () => inspectSampleForPhysicalClock(simulationData, parameters, resolved),
    [simulationData, parameters, resolved],
  );

  if (!simulationData) return null;
  if (!resolved?.ok) {
    return (
      <Alert severity="info" data-testid="physical-clock-inspect-readout-empty">
        Run a simulation, then step stored samples to inspect absolute time and signed velocity.
      </Alert>
    );
  }
  if (!mapped.ok) {
    return (
      <Alert severity="warning" data-testid="physical-clock-inspect-readout-error">
        {mapped.reason}
      </Alert>
    );
  }

  const sample = mapped.sample;
  const velocityValue = sample.wall_velocity_m_s == null
    ? '—'
    : `${formatSignedVelocity(sample.wall_velocity_m_s)}${
      sample.direction ? ` (${sample.direction})` : ''
    }`;
  const pressureLines = mapped.summaryOnly ? [] : inspectorPressureLines(sample);
  const gasLaw = pressureLines.find((line) => line.name === 'gas_law_pa');
  const reportingProxy = pressureLines.find((line) => line.name === 'reporting_proxy_pa');

  return (
    <Box
      data-testid="physical-clock-inspect-readout"
      aria-live="polite"
      sx={{
        display: 'grid',
        gridTemplateColumns: { xs: '1fr 1fr', sm: 'repeat(4, 1fr)' },
        gap: 1,
        mb: 1,
      }}
    >
      <ReadoutCell
        label="Absolute time"
        value={formatStoredSeconds(sample.time_s)}
        testId="physical-clock-inspect-time"
      />
      <ReadoutCell
        label="Stored radius"
        value={formatRadiusUm(sample.radius_um)}
        testId="physical-clock-inspect-radius"
      />
      <ReadoutCell
        label="Signed wall velocity"
        value={velocityValue}
        testId="physical-clock-inspect-velocity"
      />
      <ReadoutCell
        label="Gas law / reporting proxy"
        value={
          mapped.summaryOnly
            ? 'Summary grid only'
            : `${gasLaw?.display ?? 'blank'} / ${reportingProxy?.display ?? 'blank'}`
        }
        testId="physical-clock-inspect-pressures"
      />
      {mapped.summaryOnly && (
        <Box sx={{ gridColumn: '1 / -1' }}>
          <Typography variant="caption" color="text.secondary">
            Minimum summary sample is not on the retained collapse grid. Switch to fitted minimum
            or a stored sample index for aligned model pressures.
          </Typography>
        </Box>
      )}
    </Box>
  );
}

PhysicalClockInspectReadout.propTypes = {
  simulationData: PropTypes.object,
  parameters: PropTypes.object,
};

PhysicalClockInspectReadout.defaultProps = {
  simulationData: null,
  parameters: {},
};