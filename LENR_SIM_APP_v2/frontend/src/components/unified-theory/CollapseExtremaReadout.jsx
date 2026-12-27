import React from 'react';
import { Alert, Box, Typography } from '@mui/material';
import Grid from '@mui/material/Grid';
import {
  formatMach,
  formatRadiusUm,
  formatSpeedMs,
  formatTimeUs,
  hasCollapseExtremaReadout,
  PRODUCTION_EXTREMUM_FOLLOW_LABEL,
} from '../../utils/collapseExtremaReadout';

function ExtremumLine({ testId, label, radius, speed, mach }) {
  return (
    <Typography data-testid={testId}>
      {label}:{' '}
      <strong>
        {formatRadiusUm(radius?.value_um ?? (radius?.value != null ? radius.value * 1e6 : null))}
      </strong>
      {radius?.time_s != null ? ` @ ${formatTimeUs(radius.time_s)}` : ''}
      {speed?.value != null ? ` · peak wall speed ${formatSpeedMs(speed.value)}` : ''}
      {speed?.time_s != null ? ` @ ${formatTimeUs(speed.time_s)}` : ''}
      {mach?.value != null ? ` · Mach ${formatMach(mach.value)}` : ''}
    </Typography>
  );
}

function prefixedTestId(testIdPrefix, id) {
  return testIdPrefix ? `${testIdPrefix}${id}` : id;
}

export default function CollapseExtremaReadout({ simulationData, testIdPrefix = '' }) {
  if (!hasCollapseExtremaReadout(simulationData)) return null;
  const readout = simulationData.collapse_results.collapse_extrema_readout;
  const production = readout.production;
  const resolved = readout.resolved;
  const resolvedOutside = resolved.validity && resolved.validity.within_validity === false;
  const tid = (id) => prefixedTestId(testIdPrefix, id);

  return (
    <Box sx={{ display: 'grid', gap: 1 }} data-testid={tid('collapse-extrema-readout')}>
      <Grid container spacing={1}>
        <Grid size={{ xs: 12, md: 6 }}>
          <ExtremumLine
            testId={tid('production-min-radius')}
            label="Min radius (production grid)"
            radius={production.min_radius_m}
            speed={production.peak_wall_speed_m_s}
            mach={production.peak_mach}
          />
        </Grid>
        <Grid size={{ xs: 12, md: 6 }}>
          <ExtremumLine
            testId={tid('resolved-min-radius')}
            label="Min radius (resolved integrator)"
            radius={resolved.min_radius_m}
            speed={resolved.peak_wall_speed_m_s}
            mach={resolved.peak_mach}
          />
        </Grid>
      </Grid>
      <Typography variant="caption" color="text.secondary">
        Peak wall speed is a different instant from minimum radius, because the wall is at rest at the minimum.
      </Typography>
      <Typography variant="caption" color="text.secondary" data-testid={tid('peak-conditions-follow-production')}>
        {PRODUCTION_EXTREMUM_FOLLOW_LABEL} Peak temperature, reporting-proxy pressure,
        field, and enhancement use that production extremum.
      </Typography>
      {simulationData.collapse_results?.waveform_decision?.timeline && (
        <Typography variant="caption" color="text.secondary" data-testid={tid('waveform-timeline-gap')}>
          50-point timeline minimum{' '}
          {formatRadiusUm(simulationData.collapse_results.waveform_decision.timeline.min_radius_um)}
          {' '}cannot override the solver minimum. Sampling gap{' '}
          {formatRadiusUm(simulationData.collapse_results.waveform_decision.sampling_gap_um)}.
        </Typography>
      )}
      <Alert severity="info" data-testid={tid('resolved-collapse-honesty')}>
        Resolved peaks are model output, not a laboratory collapse, nuclear event, or LENR
        result.
        {resolvedOutside
          ? ' At the resolved Mach number this model is outside its validity band; both Rayleigh–Plesset and Keller–Miksis can leave their validity bands at resolved Mach.'
          : ' Both Rayleigh–Plesset and Keller–Miksis can leave their validity bands at resolved Mach.'}
        {' '}
        lenr_proved stays false. EQ-OPEN-* stay OPEN.
      </Alert>
    </Box>
  );
}
