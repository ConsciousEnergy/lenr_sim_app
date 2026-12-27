import React from 'react';
import PropTypes from 'prop-types';
import { Alert, Box, Divider, Paper, Typography } from '@mui/material';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip as RechartsTooltip,
  XAxis,
  YAxis,
} from 'recharts';

function EndpointList({ rows, testId }) {
  if (!rows.length) return null;
  return (
    <Box sx={{ mt: 1 }} data-testid={testId}>
      {rows.map((row) => (
        <Typography key={row.name} variant="caption" color="text.secondary" display="block">
          {row.name}: p05 {Number(row.endpoints.p05).toExponential(3)} to p95{' '}
          {Number(row.endpoints.p95).toExponential(3)} {row.endpoints.unit}
          {row.status === 'censored' ? ' (censored at a reporting ceiling)' : ''}
        </Typography>
      ))}
    </Box>
  );
}

EndpointList.propTypes = {
  rows: PropTypes.array.isRequired,
  testId: PropTypes.string,
};

export default function CollapseUncertaintyPanel({
  simulationData,
  fanData,
  mechanismFanData,
}) {
  const uq = simulationData.collapse_uncertainty;
  const sensitivity = uq?.sensitivity?.log10_total_enhancement_raw || {};
  const ranked = Object.entries(sensitivity)
    .sort((a, b) => b[1] - a[1])
    .filter(([, weight]) => weight > 0.01);
  const used = uq?.inputs?.used_draws ?? uq?.inputs?.n_samples;
  const requested = uq?.inputs?.requested_draws;
  const omitted = (fanData.omittedCount || 0) + (mechanismFanData.omittedCount || 0);
  const proxyTotal = uq?.mechanisms?.total;
  const headlineId = simulationData?.quantity_identity?.quantity_id
    || simulationData?.peak_conditions?.quantity_identity?.quantity_id;

  return (
    <Paper sx={{ p: 2 }} variant="outlined" data-testid="collapse-uncertainty-panel">
      <Typography variant="h6" gutterBottom>
        Conditional model ranges
      </Typography>
      <Divider sx={{ mb: 1 }} />
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
        Conditional model ranges over {used} draws
        {requested != null && requested !== used ? ` (requested ${requested})` : ''}
        {' '}(seed {uq?.inputs?.seed}). Dark band is the interquartile range,
        light band spans the 5th to 95th percentile, and the marker is
        the median. Log10 scale, since the four quantities span many
        decades. These ranges are not measurement coverage.
      </Typography>
      {headlineId && proxyTotal?.quantity_id && (
        <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }} data-testid="proxy-total-not-headline">
          Headline quantity {headlineId} is not {proxyTotal.quantity_id}.
          The collapse-proxy total omits the electrolyte adjustment.
        </Typography>
      )}
      <Box sx={{ height: 260 }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={fanData} layout="vertical" barCategoryGap="30%">
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis
              type="number"
              label={{ value: 'log10(value)', position: 'insideBottom', offset: -4 }}
            />
            <YAxis type="category" dataKey="name" width={130} />
            <RechartsTooltip
              formatter={(value, name) => [Number(value).toFixed(2), name]}
            />
            <Bar dataKey="lower" stackId="fan" fill="transparent" />
            <Bar dataKey="innerLowWidth" stackId="fan" fill="#42a5f5" fillOpacity={0.35} name="p05-p25" />
            <Bar dataKey="innerHighWidth" stackId="fan" fill="#1565c0" fillOpacity={0.75} name="p25-p75" />
            <Bar dataKey="outerHighWidth" stackId="fan" fill="#42a5f5" fillOpacity={0.35} name="p75-p95" />
          </BarChart>
        </ResponsiveContainer>
      </Box>
      <EndpointList rows={fanData} testId="collapse-uncertainty-endpoints" />
      {mechanismFanData.length > 0 && (
        <Box sx={{ mt: 2 }}>
          <Typography variant="subtitle2" gutterBottom>
            Mechanism intervals (log10)
          </Typography>
          <Box sx={{ height: 220 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={mechanismFanData} layout="vertical" barCategoryGap="30%">
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis type="number" />
                <YAxis type="category" dataKey="name" width={110} />
                <RechartsTooltip
                  formatter={(value, name) => [Number(value).toFixed(2), name]}
                />
                <Bar dataKey="lower" stackId="mfan" fill="transparent" />
                <Bar dataKey="innerLowWidth" stackId="mfan" fill="#66bb6a" fillOpacity={0.35} name="p05-p25" />
                <Bar dataKey="innerHighWidth" stackId="mfan" fill="#2e7d32" fillOpacity={0.75} name="p25-p75" />
                <Bar dataKey="outerHighWidth" stackId="mfan" fill="#66bb6a" fillOpacity={0.35} name="p75-p95" />
              </BarChart>
            </ResponsiveContainer>
          </Box>
          <EndpointList rows={mechanismFanData} testId="mechanism-uncertainty-endpoints" />
        </Box>
      )}
      {omitted > 0 && (
        <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }} data-testid="omitted-range-count">
          Omitted rows: {omitted} (incomplete, misordered, exact zero, or missing).
        </Typography>
      )}
      {ranked.length > 0 && (
        <Box sx={{ mt: 1 }}>
          <Typography variant="caption" color="text.secondary">
            Dominant contributors to the enhancement spread:{' '}
            {ranked
              .map(([key, weight]) => `${key.replace(/_/g, ' ')} ${(weight * 100).toFixed(0)}%`)
              .join(', ')}
          </Typography>
        </Box>
      )}
      <Alert severity="warning" sx={{ mt: 1, py: 0 }}>
        <Typography variant="caption">
          {uq?.provenance?.note}
        </Typography>
      </Alert>
    </Paper>
  );
}

CollapseUncertaintyPanel.propTypes = {
  simulationData: PropTypes.object.isRequired,
  fanData: PropTypes.array.isRequired,
  mechanismFanData: PropTypes.array.isRequired,
};
