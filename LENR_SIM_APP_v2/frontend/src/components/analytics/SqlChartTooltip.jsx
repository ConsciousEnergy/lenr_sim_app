import React from 'react';
import { Paper, Typography } from '@mui/material';

export default function SqlChartTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  const row = payload[0].payload || {};
  return (
    <Paper sx={{ p: 1.25 }} elevation={3} data-testid="sql-chart-tooltip">
      <Typography variant="caption" display="block">{label}</Typography>
      <Typography variant="caption" display="block" sx={{ fontWeight: 600 }}>
        {row.name}
      </Typography>
      {row.sourceClass && (
        <Typography variant="caption" display="block">{row.sourceClass}</Typography>
      )}
      {payload.map((entry) => (
        <Typography key={entry.dataKey} variant="caption" display="block">
          {entry.name}: {Number(entry.value).toFixed(2)}
        </Typography>
      ))}
    </Paper>
  );
}
