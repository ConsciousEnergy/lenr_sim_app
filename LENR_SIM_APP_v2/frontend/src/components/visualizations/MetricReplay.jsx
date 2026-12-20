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
import { usePhysicalClock } from '../../contexts/PhysicalClockContext';
import {
  PHYSICAL_CLOCK_ANCHORS,
  PHYSICAL_CLOCK_LABELS,
} from '../../utils/physicalClockSelector';
import { VIZ_PRESENTATION_MODES } from '../../utils/vizPresentationMode';
import PhysicalClockInspectReadout from './PhysicalClockInspectReadout';
import { resolvedReadoutPointer } from '../../utils/solverGasLabels';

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

export default function MetricReplay({
  simulationData,
  parameters,
  presentationMode = VIZ_PRESENTATION_MODES.inspect,
  inspectLeadSlot = null,
}) {
  const inspectMode = presentationMode === VIZ_PRESENTATION_MODES.inspect;
  const {
    selection,
    selectFittedMinimum,
    selectSummaryMinimum,
    selectSampleIndex,
  } = usePhysicalClock();
  const inspected = useMemo(
    () => inspectRetainedGrid(simulationData, parameters),
    [simulationData, parameters],
  );
  const [timeFraction, setTimeFraction] = useState(null);

  useEffect(() => {
    setTimeFraction(null);
  }, [simulationData, selection.anchor, selection.sampleIndex]);

  const sampleCount = inspected.ok ? inspected.samples.length : 0;
  const summaryOnly = selection.anchor === PHYSICAL_CLOCK_ANCHORS.summary_minimum;
  const sampleIndex = summaryOnly
    ? (inspected.minIndex ?? 0)
    : (selection.anchor === PHYSICAL_CLOCK_ANCHORS.sample_index
      ? selection.sampleIndex
      : (inspected.minIndex ?? 0));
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
  const resolvedPointer = resolvedReadoutPointer(simulationData);

  const stepTo = (nextIndex) => {
    setTimeFraction(null);
    selectSampleIndex(Math.max(0, Math.min(sampleCount - 1, nextIndex)));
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
      {inspectMode ? (
        <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.5 }}>
          Stored radius, absolute seconds, signed wall velocity, and aligned model
          pressures stay on the retained grid. Glow and illustrative emission stay on
          the animated scene.
        </Typography>
      ) : (
        <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.5 }}>
          Switch to Inspect samples for the fixed-scale orthographic panel, ruler, and
          subpixel warning. Sample readouts still follow the shared physical clock.
        </Typography>
      )}

      {inspectMode && (
        <PhysicalClockInspectReadout
          simulationData={simulationData}
          parameters={parameters}
        />
      )}
      {resolvedPointer && (
        <Alert severity="info" sx={{ mt: 1 }} data-testid="inspect-resolved-readout-pointer">
          {resolvedPointer.text}
        </Alert>
      )}
      {inspectMode && inspected.ok && sample && (
        <Box sx={{ mt: 1 }} data-testid="physical-inspector-quantitative-lead">
          <Readout
            label="Stored radius"
            value={formatRadiusUm(sample.radius_um)}
            testId="physical-inspector-radius"
          />
          <OrthographicScalePanel
            samples={inspected.samples}
            radiusUm={sample.radius_um}
          />
        </Box>
      )}
      {inspectMode && inspectLeadSlot ? (
        <Box sx={{ mt: 1.5 }} data-testid="physical-inspector-fcc-lead">
          {inspectLeadSlot}
        </Box>
      ) : null}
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
              variant={selection.anchor === PHYSICAL_CLOCK_ANCHORS.fitted_minimum ? 'contained' : 'outlined'}
              onClick={() => {
                setTimeFraction(null);
                selectFittedMinimum();
              }}
              disabled={inspected.minIndex == null}
              data-testid="physical-inspector-min"
            >
              {PHYSICAL_CLOCK_LABELS.fitted_minimum}
            </Button>
            <Button
              size="small"
              variant={selection.anchor === PHYSICAL_CLOCK_ANCHORS.summary_minimum ? 'contained' : 'outlined'}
              onClick={() => {
                setTimeFraction(null);
                selectSummaryMinimum();
              }}
              disabled={!simulationData?.enhancement_timeline?.length}
              data-testid="physical-inspector-summary-min"
            >
              {PHYSICAL_CLOCK_LABELS.summary_minimum}
            </Button>
          </Stack>

          {summaryOnly && (
            <Alert severity="info" data-testid="physical-inspector-summary-grid-note">
              {PHYSICAL_CLOCK_LABELS.summary_minimum} uses the 50-row enhancement
              timeline. Fitted minimum uses the retained collapse grid — times can
              differ until both views share one sampler.
            </Alert>
          )}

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
          {!inspectMode && (
            <Readout
              label="Stored radius"
              value={formatRadiusUm(sample.radius_um)}
              testId="physical-inspector-radius"
            />
          )}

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
  presentationMode: PropTypes.oneOf(Object.values(VIZ_PRESENTATION_MODES)),
  inspectLeadSlot: PropTypes.node,
};
