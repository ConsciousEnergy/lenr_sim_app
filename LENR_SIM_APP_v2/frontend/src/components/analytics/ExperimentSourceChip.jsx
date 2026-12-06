import React from 'react';
import { Chip, Tooltip } from '@mui/material';
import { experimentSourceChip } from './analyticsFormatters';

export default function ExperimentSourceChip({ row }) {
  const chip = experimentSourceChip(row);
  return (
    <Tooltip title={chip.title}>
      <Chip size="small" label={chip.label} color={chip.color} variant={chip.variant} />
    </Tooltip>
  );
}
