import React from 'react';
import { Alert, Box, Chip, Stack, Typography } from '@mui/material';
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip as RechartsTooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {
  ENHANCEMENT_THRESHOLDS,
  getCollapseTrajectoryData,
  getEnhancementChartData,
} from '../../utils/unifiedTheoryCharts';
import { TIMELINE_SUMMARY_NOTE } from '../../utils/pressureReportingLabels';
import { usePhysicalClockOptional } from '../../contexts/PhysicalClockContext';
import { formatPhysicalClockChip, timeUsFromResolved } from '../../utils/physicalClockSelector';
import {
  collapseTrajectoryChartTitle,
  formatTrajectoryTimeUsTick,
  signedVelocityYAxisDomain,
} from '../../utils/chartSourceBadges';
import SimulationSourceBadges from '../visualizations/SimulationSourceBadges';

export default function EnhancementTimelinePanel({ simulationData, parameters }) {
  const physicalClock = usePhysicalClockOptional();
  const resolved = physicalClock?.resolved;
  const chartData = getEnhancementChartData(simulationData, parameters);
  const saturatedPoints = chartData.filter((point) => point.isSaturated).length;
  const trajectory = getCollapseTrajectoryData(simulationData);
  const minRadius = trajectory.length
    ? Math.min(...trajectory.map((p) => p.radiusUm))
    : null;
  const cursorTimeUs = timeUsFromResolved(resolved);
  const cursorLabel = resolved?.ok ? formatPhysicalClockChip(resolved) : null;
  const trajectoryTitle = collapseTrajectoryChartTitle(simulationData);
  const velocityDomain = signedVelocityYAxisDomain(trajectory);

  return (
    <Box>
      <Typography variant="subtitle2" gutterBottom>
        Enhancement Factor During Collapse Cycle (log10 scale)
      </Typography>
      <Typography
        variant="caption"
        color="text.secondary"
        display="block"
        sx={{ mb: 1 }}
        data-testid="timeline-summary-note"
      >
        {TIMELINE_SUMMARY_NOTE} Timeline pressure_bar, when exported, is the
        reporting proxy, not solver gas-law pressure.
      </Typography>
      {saturatedPoints > 0 && (
        <Alert severity="info" sx={{ mb: 1, py: 0 }}>
          <Typography variant="caption">
            {saturatedPoints} of {chartData.length} samples exceed the{' '}
            {ENHANCEMENT_THRESHOLDS.observable.toExponential(0)} display ceiling.
            The solid line is the uncapped model magnitude; the dashed line is
            the reported (clamped) value, which is flat where it saturates.
          </Typography>
        </Alert>
      )}
      {/* Explicit pixel height: percentage heights under minHeight-only parents
          collapse Recharts to zero height. */}
      <ResponsiveContainer width="100%" height={400}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="time" />
          <YAxis yAxisId="left" label={{ value: 'log10(Enhancement)', angle: -90, position: 'insideLeft' }} />
          <YAxis yAxisId="right" orientation="right" label={{ value: 'Radius %', angle: 90, position: 'insideRight' }} />
          <YAxis yAxisId="right2" orientation="right" hide domain={[0.7, 1.2]} />
          <RechartsTooltip />
          <Legend />
          <Line yAxisId="left" type="monotone" dataKey="enhancement" stroke="#8884d8" name="Enhancement (uncapped log10)" strokeWidth={2} dot={false} />
          <Line yAxisId="left" type="monotone" dataKey="enhancementCapped" stroke="#ce93d8" name="Enhancement (reported, clamped)" strokeWidth={1.5} strokeDasharray="4 3" dot={false} />
          <Line yAxisId="right" type="monotone" dataKey="radius" stroke="#82ca9d" name="Bubble Radius %" dot={false} />
          <Line yAxisId="right2" type="monotone" dataKey="electrolyteMultiplier" stroke="#ff9800" name="Electrolyte Multiplier" strokeDasharray="5 4" dot={false} />
        </LineChart>
      </ResponsiveContainer>
      {resolved?.ok && cursorLabel && (
        <Stack direction="row" spacing={1} sx={{ mt: 1 }} flexWrap="wrap" useFlexGap>
          <Chip
            size="small"
            color="primary"
            variant="outlined"
            label={`Physical clock: ${cursorLabel}`}
            data-testid="trajectory-physical-clock-chip"
          />
        </Stack>
      )}

      {trajectory.length > 0 && (
        <Box sx={{ mt: 4 }} data-testid="collapse-trajectory-chart-panel">
          <Typography
            variant="subtitle2"
            gutterBottom
            data-testid="collapse-trajectory-heading"
          >
            {trajectoryTitle}
          </Typography>
          <SimulationSourceBadges
            simulationData={simulationData}
            surface="chart"
            sx={{ mb: 1 }}
          />
          <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
            Solved R(t) on the retained grid (stored seconds → µs on axis). Signed wall
            velocity includes zero — positive expansion, negative collapse. Minimum radius{' '}
            {minRadius.toExponential(2)} μm
            {simulationData.collapse_trajectory?.sample_count
              ? ` from ${simulationData.collapse_trajectory.sample_count} samples`
              : ''}
            .
          </Typography>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={trajectory}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis
                dataKey="timeUs"
                type="number"
                domain={['dataMin', 'dataMax']}
                tickFormatter={formatTrajectoryTimeUsTick}
                label={{ value: 'Time (µs, from stored s)', position: 'insideBottom', offset: -4 }}
              />
              <YAxis
                yAxisId="radius"
                label={{ value: 'Radius (μm)', angle: -90, position: 'insideLeft' }}
              />
              <YAxis
                yAxisId="velocity"
                orientation="right"
                domain={velocityDomain}
                label={{
                  value: 'Signed wall velocity (m/s)',
                  angle: 90,
                  position: 'insideRight',
                }}
              />
              <ReferenceLine
                y={0}
                yAxisId="velocity"
                stroke="#9e9e9e"
                strokeDasharray="3 3"
              />
              {cursorTimeUs != null && resolved?.ok && resolved.on_retained_grid && (
                <ReferenceLine
                  x={cursorTimeUs}
                  yAxisId="radius"
                  stroke="#ffb300"
                  strokeDasharray="4 4"
                />
              )}
              <RechartsTooltip
                labelFormatter={(value) => `${formatTrajectoryTimeUsTick(value)} µs`}
              />
              <Legend />
              <Line yAxisId="radius" type="monotone" dataKey="radiusUm" stroke="#29b6f6" name="Radius (μm)" strokeWidth={2} dot={false} />
              <Line yAxisId="velocity" type="monotone" dataKey="wallVelocity" stroke="#ef5350" name="Signed wall velocity (m/s)" strokeWidth={1.5} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </Box>
      )}
    </Box>
  );
}
