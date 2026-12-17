/**
 * Physical inspector for the retained collapse grid.
 *
 * Review 06 items 4–5. Shows stored radius, absolute seconds, signed wall
 * velocity, and aligned model pressures. Sample stepping is by index.
 * Time-uniform requests interpolate and say so. The orthographic panel uses
 * s = 2.6 R_max / min(W, H), shares that scale with the ruler, and warns when
 * the projected diameter falls below one CSS pixel. The animated scene stays
 * a presentation surface; glow and flashes stay off this panel.
 */
import React, { useEffect, useMemo, useState } from 'react';
import PropTypes from 'prop-types';
import {
  Alert,
  Box,
  Button,
  Chip,
  Paper,
  Slider,
  Stack,
  Typography,
} from '@mui/material';
import { CLAIM_TIERS } from '../../utils/theoryGovernance';
import {
  REPORTING_PROXY_EXPLANATION,
  GAS_LAW_EXPLANATION,
} from '../../utils/pressureReportingLabels';
import {
  formatRadiusUm,
  formatSignedVelocity,
  formatStoredSeconds,
  inspectRetainedGrid,
  inspectorPressureLines,
  interpolateRetainedAtTime,
} from '../../utils/metricReplayInspect';
import OrthographicScalePanel from './OrthographicScalePanel';

const RADIUS_TIER = CLAIM_TIERS.empirical_lenr_correlation;

function Readout({ label, value, testId }) {
  return (
    <Typography variant="body2" data-testid={testId}>
      {label}: <strong>{value}</strong>
    </Typography>
  );
}

Readout.propTypes = {
  label: PropTypes.string.isRequired,
  value: PropTypes.string.isRequired,
  testId: PropTypes.string,
};

export default function MetricReplay({ simulationData, parameters }) {
  const inspected = useMemo(
    () => inspectRetainedGrid(simulationData, parameters),
    [simulationData, parameters],
  );
  const [sampleIndex, setSampleIndex] = useState(0);
  const [timeFraction, setTimeFraction] = useState(null);

  useEffect(() => {
    setSampleIndex(0);
    setTimeFraction(null);
  }, [simulationData]);

  const sampleCount = inspected.ok ? inspected.samples.length : 0;
  const clampedIndex = sampleCount ? Math.min(sampleIndex, sampleCount - 1) : 0;
  const span = inspected.ok ? inspected.timeEndS - inspected.timeStartS : 0;
  const requestedTime = inspected.ok && timeFraction != null
    ? inspected.timeStartS + timeFraction * span
    : null;
  const interpolated = requestedTime == null
    ? null
    : interpolateRetainedAtTime(inspected, requestedTime);
  const sample = interpolated?.ok
    ? interpolated.sample
    : inspected.ok
      ? inspected.samples[clampedIndex]
      : null;

  const stepTo = (nextIndex) => {
    setTimeFraction(null);
    setSampleIndex(Math.max(0, Math.min(sampleCount - 1, nextIndex)));
  };

  return (
    <Paper
      variant="outlined"
      sx={{ p: 1.5, height: '100%' }}
      data-testid="physical-inspector"
      component="section"
      aria-label="Physical inspector"
    >
      <Stack direction="row" spacing={1} alignItems="center" flexWrap="wrap" useFlexGap>
        <Typography variant="subtitle1">Physical inspector</Typography>
        <Chip
          size="small"
          variant="outlined"
          color={RADIUS_TIER.color}
          label={RADIUS_TIER.label}
          data-testid="physical-inspector-claim-tier"
        />
        <Chip
          size="small"
          color="info"
          variant="outlined"
          label="Modelled / Contested Hydro"
          data-testid="physical-inspector-hydro-chip"
        />
      </Stack>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.5 }}>
        Stored radius, absolute seconds, signed wall velocity, and aligned model
        pressures. Geometry and stored seconds stay unwarped. Select samples by
        index. Glow and illustrative emission stay on the animated scene.
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.5 }}>
        {GAS_LAW_EXPLANATION} {REPORTING_PROXY_EXPLANATION}
      </Typography>

      {!simulationData && (
        <Alert severity="info" sx={{ mt: 1 }} data-testid="physical-inspector-empty">
          Run a simulation to inspect retained collapse samples.
        </Alert>
      )}
      {simulationData && !inspected.ok && (
        <Alert severity="warning" sx={{ mt: 1 }} data-testid="physical-inspector-error">
          {inspected.reason}
        </Alert>
      )}

      {inspected.ok && sample && (
        <Box sx={{ mt: 1.5, display: 'grid', gap: 1 }}>
          {inspected.disagreements.length > 0 && (
            <Alert severity="warning" data-testid="physical-inspector-disagreement-summary">
              {inspected.disagreements.length} of {sampleCount} stored samples have a
              presentation phase that disagrees with signed wall velocity. Read
              direction from signed velocity. Phase names stay presentation cues.
            </Alert>
          )}

          <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap>
            <Button
              size="small"
              variant="outlined"
              onClick={() => stepTo(clampedIndex - 1)}
              disabled={timeFraction == null && clampedIndex <= 0}
              data-testid="physical-inspector-prev"
            >
              Previous sample
            </Button>
            <Button
              size="small"
              variant="outlined"
              onClick={() => stepTo(clampedIndex + 1)}
              disabled={timeFraction == null && clampedIndex >= sampleCount - 1}
              data-testid="physical-inspector-next"
            >
              Next sample
            </Button>
            <Button
              size="small"
              variant="outlined"
              onClick={() => stepTo(inspected.minIndex ?? 0)}
              disabled={inspected.minIndex == null}
              data-testid="physical-inspector-min"
            >
              Fitted minimum
            </Button>
          </Stack>

          <Typography variant="caption" color="text.secondary">
            Sample steps advance one stored sample. Adjacent stored time gaps vary.
          </Typography>
          <Slider
            min={0}
            max={sampleCount - 1}
            step={1}
            value={timeFraction == null ? clampedIndex : clampedIndex}
            onChange={(_event, value) => stepTo(Number(value))}
            aria-label="Stored sample index"
            data-testid="physical-inspector-index-slider"
          />

          <Typography variant="caption" color="text.secondary">
            Time-uniform request on stored seconds. Interpolation is labelled when
            the requested time sits between stored samples.
          </Typography>
          <Slider
            min={0}
            max={1}
            step={0.001}
            value={timeFraction == null ? 0 : timeFraction}
            onChange={(_event, value) => setTimeFraction(Number(value))}
            aria-label="Requested stored time"
            data-testid="physical-inspector-time-slider"
          />

          {sample.interpolated && (
            <Alert severity="info" data-testid="physical-inspector-interpolation">
              {sample.interpolation.label}
            </Alert>
          )}

          <Readout
            label="Sample index"
            value={sample.sample_index == null ? 'interpolated' : `${sample.sample_index} of ${sampleCount - 1}`}
            testId="physical-inspector-index"
          />
          <Readout
            label="Absolute time"
            value={formatStoredSeconds(sample.time_s)}
            testId="physical-inspector-time"
          />
          <Readout
            label="Stored radius"
            value={formatRadiusUm(sample.radius_um)}
            testId="physical-inspector-radius"
          />

          <OrthographicScalePanel
            samples={inspected.samples}
            radiusUm={sample.radius_um}
          />

          <Readout
            label="Signed wall velocity"
            value={`${formatSignedVelocity(sample.wall_velocity_m_s)} (${sample.direction})`}
            testId="physical-inspector-velocity"
          />
          <Readout
            label="Presentation phase"
            value={sample.phase || 'unresolved'}
            testId="physical-inspector-phase"
          />
          <Readout
            label="Gap to previous stored sample"
            value={sample.prev_gap_s == null ? 'none' : formatStoredSeconds(sample.prev_gap_s)}
            testId="physical-inspector-prev-gap"
          />
          <Readout
            label="Gap to next stored sample"
            value={sample.next_gap_s == null ? 'none' : formatStoredSeconds(sample.next_gap_s)}
            testId="physical-inspector-next-gap"
          />

          {sample.is_fitted_minimum && (
            <Alert severity="info" data-testid="physical-inspector-fitted-min">
              This stored sample is the fitted minimum. A fitted zero wall velocity
              is an assumption.
            </Alert>
          )}
          {sample.phase_velocity?.disagrees && (
            <Alert severity="warning" data-testid="physical-inspector-disagreement">
              {sample.phase_velocity.reason}
            </Alert>
          )}
          {sample.phase_velocity?.fittedZeroAssumption && !sample.phase_velocity.disagrees && (
            <Typography variant="caption" color="text.secondary" data-testid="physical-inspector-fitted-zero">
              {sample.phase_velocity.reason}
            </Typography>
          )}

          <Typography variant="subtitle2" sx={{ mt: 0.5 }}>Aligned model pressures</Typography>
          {inspectorPressureLines(sample).map((line) => (
            <Readout
              key={line.name}
              label={line.label}
              value={line.display}
              testId={`physical-inspector-${line.name}`}
            />
          ))}
          {sample.blank_reason && (
            <Typography variant="caption" color="text.secondary" data-testid="physical-inspector-blank-reason">
              Blank pressure cells carry no numerical value ({sample.blank_reason}).
            </Typography>
          )}
          <Typography variant="caption" color="text.secondary">
            Enhancement still consumes the reporting proxy. These pressures are
            diagnostic model outputs, not a laboratory measurement.
          </Typography>
        </Box>
      )}
    </Paper>
  );
}

MetricReplay.propTypes = {
  simulationData: PropTypes.object,
  parameters: PropTypes.object,
};
