/**
 * 2-D Rdd(t) and ED(t) plots for the Takahashi TSC paper benchmark.
 * Reuses the M10 fallback pattern: Recharts only, no three / WebGL imports.
 */
import React from 'react';
import PropTypes from 'prop-types';
import { Box, Typography } from '@mui/material';
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

function formatTimeTick(value) {
  const n = Number(value);
  if (!Number.isFinite(n)) return '';
  return n.toFixed(3);
}

function MiniChart({ title, dataKey, unit, data, stroke, testId }) {
  return (
    <Box sx={{ mb: 1.5 }} data-testid={testId} role="img" aria-label={`${title} versus time`}>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 0.25 }}>
        {title}
        {unit ? ` (${unit})` : ''}
      </Typography>
      <ResponsiveContainer width="100%" height={160}>
        <LineChart data={data} margin={{ top: 4, right: 8, left: 4, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(0,0,0,0.08)" />
          <XAxis
            dataKey="t_fs"
            type="number"
            domain={['dataMin', 'dataMax']}
            tickCount={4}
            tick={{ fontSize: 10 }}
            tickFormatter={formatTimeTick}
          />
          <YAxis tick={{ fontSize: 10 }} />
          <Tooltip />
          <Legend wrapperStyle={{ fontSize: 11 }} />
          <Line
            type="monotone"
            dataKey={dataKey}
            name={title}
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

MiniChart.propTypes = {
  title: PropTypes.string.isRequired,
  dataKey: PropTypes.string.isRequired,
  unit: PropTypes.string,
  data: PropTypes.arrayOf(PropTypes.object).isRequired,
  stroke: PropTypes.string,
  testId: PropTypes.string,
};

export default function TscLangevin2DPlots({ face, testIdPrefix }) {
  const rows = face?.rows || [];
  return (
    <Box data-testid={testIdPrefix}>
      <Typography variant="subtitle2" sx={{ mb: 0.5 }}>
        {face?.label || 'Face rule'}
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
        20 fm crossing: {face?.to_20_fm_fs != null ? `${Number(face.to_20_fm_fs).toFixed(3)} fs` : '—'}
        {' · '}
        status {face?.status || '—'}
      </Typography>
      <MiniChart
        title="Rdd(t)"
        dataKey="rdd_pm"
        unit="pm"
        data={rows}
        stroke="#1565c0"
        testId={`${testIdPrefix}-rdd`}
      />
      <MiniChart
        title="ED(t)"
        dataKey="ed_kev"
        unit="keV"
        data={rows}
        stroke="#c62828"
        testId={`${testIdPrefix}-ed`}
      />
    </Box>
  );
}

TscLangevin2DPlots.propTypes = {
  face: PropTypes.object,
  testIdPrefix: PropTypes.string.isRequired,
};
