import React from 'react';
import { Alert, Chip } from '@mui/material';
import {
  previewProvenanceLabel,
  routeModeFromSimulation,
} from '../../utils/previewBoundaries';

export default function PreviewProvenanceBanner({
  simulationData,
  severity = 'warning',
  variant = 'filled',
  sx,
}) {
  const routeMode = routeModeFromSimulation(simulationData);
  const label = previewProvenanceLabel(routeMode);
  if (!label) return null;

  return (
    <Alert
      severity={severity}
      variant={variant}
      sx={sx}
      data-testid="preview-provenance-banner"
      data-route-mode={routeMode}
    >
      {label}
    </Alert>
  );
}

export function PreviewProvenanceChip({ simulationData, size = 'small' }) {
  const label = previewProvenanceLabel(routeModeFromSimulation(simulationData));
  if (!label) return null;
  return (
    <Chip
      size={size}
      color="warning"
      variant="outlined"
      label={label}
      data-testid="preview-provenance-chip"
    />
  );
}