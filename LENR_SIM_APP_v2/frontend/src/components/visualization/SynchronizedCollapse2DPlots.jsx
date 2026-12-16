/**
 * Review 03 M10 — synchronized 2-D plots when WebGL cannot run the UBLV scene.
 * Extends the TscClusterSceneFallback pattern (no three / WebGL imports).
 */
import React, { useMemo } from 'react';
import PropTypes from 'prop-types';
import {
  Alert,
  Box,
  Chip,
  Stack,
  Typography,
} from '@mui/material';
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  buildSynchronizedCollapse2DData,
  nearestRowForFraction,
} from '../../utils/synchronizedCollapse2DPlots';
import {
  REPORTING_PROXY_EXPLANATION,
  REPORTING_PROXY_SERIES_NAME,
} from '../../utils/pressureReportingLabels';

function MiniSyncChart({
  title,
  dataKey,
  unit,
  data,
  cycleFraction,
  yAxisProps = {},
  stroke = '#90caf9',
  name,
  domain,
}) {
  const refX = `${Math.round(Math.min(1, Math.max(0, cycleFraction)) * 100)}%`;
  return (
    <Box sx={{ mb: 1.5 }}>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 0.25 }}>
        {title}
        {unit ? ` (${unit})` : ''}
      </Typography>
      <ResponsiveContainer width="100%" height={120}>
        <LineChart data={data} margin={{ top: 4, right: 8, left: 4, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
          <XAxis dataKey="cycleLabel" tick={{ fontSize: 10 }} interval="preserveStartEnd" />
          <YAxis tick={{ fontSize: 10 }} domain={domain} {...yAxisProps} />
          <Tooltip />
          <Legend wrapperStyle={{ fontSize: 11 }} />
          <ReferenceLine x={refX} stroke="#ffb74d" strokeDasharray="4 3" />
          <Line
            type="monotone"
            dataKey={dataKey}
            name={name || title}
            stroke={stroke}
            dot={false}
            strokeWidth={1.5}
            connectNulls
          />
        </LineChart>
      </ResponsiveContainer>
    </Box>
  );
}

MiniSyncChart.propTypes = {
  title: PropTypes.string.isRequired,
  dataKey: PropTypes.string.isRequired,
  unit: PropTypes.string,
  data: PropTypes.arrayOf(PropTypes.object).isRequired,
  cycleFraction: PropTypes.number.isRequired,
  yAxisProps: PropTypes.object,
  stroke: PropTypes.string,
  name: PropTypes.string,
  domain: PropTypes.array,
};

export default function SynchronizedCollapse2DPlots({
  simulationData,
  parameters,
  cycleFraction = 0,
  reason,
  height = 480,
}) {
  const { rows, meta } = useMemo(
    () => buildSynchronizedCollapse2DData(simulationData, parameters),
    [simulationData, parameters],
  );
  const scrubSample = useMemo(
    () => nearestRowForFraction(rows, cycleFraction),
    [rows, cycleFraction],
  );

  if (!rows.length) {
    return (
      <Alert severity="info" data-testid="viz-webgl-2d-fallback" sx={{ minHeight: height }}>
        <Typography variant="subtitle2">2-D visualization fallback</Typography>
        <Typography variant="body2">
          {reason || 'WebGL is not available; run a physics simulation to populate synchronized plots. Timeline pressure_bar is the reporting proxy, not solver gas-law pressure.'}
        </Typography>
      </Alert>
    );
  }

  return (
    <Box
      data-testid="viz-webgl-2d-fallback"
      sx={{
        width: '100%',
        minHeight: height,
        bgcolor: '#0a0a1a',
        color: '#e8eaf6',
        p: 2,
        borderRadius: 1,
        overflow: 'auto',
      }}
    >
      <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap sx={{ mb: 1 }}>
        <Chip size="small" color="info" label="2-D fallback — schematic timelines" />
        <Chip size="small" variant="outlined" label="No WebGL scene" />
        {meta.casimirDomainValidPeak != null && (
          <Chip
            size="small"
            color={meta.casimirDomainValidPeak ? 'success' : 'warning'}
            label={`Casimir continuum domain ${meta.casimirDomainValidPeak ? 'valid' : 'invalid'} (peak)`}
          />
        )}
      </Stack>
      {reason && (
        <Typography variant="body2" sx={{ mb: 1, color: 'rgba(255,255,255,0.75)' }}>
          {reason}
        </Typography>
      )}
      {scrubSample && (
        <Typography
          variant="caption"
          component="div"
          sx={{ mb: 1, fontFamily: 'monospace', color: 'rgba(255,255,255,0.65)' }}
          data-testid="viz-webgl-2d-scrub-readout"
        >
          Scrub {scrubSample.cycleLabel}
          {' · '}R={scrubSample.radiusUm?.toExponential(2) ?? '—'} μm
          {' · '}T={scrubSample.temperatureK?.toFixed(0) ?? '—'} K
          {' · '}P_proxy={scrubSample.pressureBar?.toExponential(2) ?? '—'} bar
          {' · '}Ṙ={scrubSample.wallSpeedMs?.toFixed(0) ?? '—'} m/s
          {' · '}domain={scrubSample.domainValid == null ? '—' : scrubSample.domainValid ? 'ok' : 'gap'}
          {' · '}log₁₀~{scrubSample.logRate?.toFixed(2) ?? '—'}
        </Typography>
      )}
      <MiniSyncChart
        title="Radius"
        dataKey="radiusUm"
        unit="μm"
        data={rows}
        cycleFraction={cycleFraction}
        stroke="#29b6f6"
      />
      <MiniSyncChart
        title="Temperature"
        dataKey="temperatureK"
        unit="K"
        data={rows}
        cycleFraction={cycleFraction}
        stroke="#ef5350"
      />
      <MiniSyncChart
        title={REPORTING_PROXY_SERIES_NAME}
        dataKey="pressureBar"
        unit="bar"
        data={rows}
        cycleFraction={cycleFraction}
        stroke="#ab47bc"
        name={REPORTING_PROXY_SERIES_NAME}
      />
      <Typography
        variant="caption"
        display="block"
        sx={{ mb: 1, color: 'rgba(255,255,255,0.7)' }}
        data-testid="viz-webgl-2d-pressure-proxy-note"
      >
        {REPORTING_PROXY_EXPLANATION}
      </Typography>
      <MiniSyncChart
        title="Wall speed"
        dataKey="wallSpeedMs"
        unit="m/s"
        data={rows}
        cycleFraction={cycleFraction}
        stroke="#ffa726"
        name={meta.hasTrajectory ? 'Wall speed' : 'Wall speed (no trajectory)'}
      />
      <MiniSyncChart
        title="Continuum domain validity"
        dataKey="domainValid"
        unit="0/1"
        data={rows}
        cycleFraction={cycleFraction}
        stroke="#66bb6a"
        domain={[0, 1]}
      />
      <MiniSyncChart
        title="log₁₀ rate proxy"
        dataKey="logRate"
        unit="enhancement raw"
        data={rows}
        cycleFraction={cycleFraction}
        stroke="#26c6da"
        name="log₁₀ enhancement raw"
      />
      {meta.logRateScalar != null && (
        <Typography variant="caption" color="text.secondary" display="block">
          Scalar reaction-rate engine log₁₀ at run: {meta.logRateScalar.toFixed(2)} (not time-resolved).
        </Typography>
      )}
    </Box>
  );
}

SynchronizedCollapse2DPlots.propTypes = {
  simulationData: PropTypes.object,
  parameters: PropTypes.object,
  cycleFraction: PropTypes.number,
  reason: PropTypes.string,
  height: PropTypes.number,
};