import React from 'react';
import PropTypes from 'prop-types';
import { Chip, Tooltip } from '@mui/material';
import { formatPhysicalClockChip } from '../../utils/physicalClockSelector';
import { usePhysicalClockOptional } from '../../contexts/PhysicalClockContext';

export default function PhysicalClockSceneChip({ resolved: resolvedProp }) {
  const context = usePhysicalClockOptional();
  const resolved = resolvedProp ?? context?.resolved;
  if (!resolved?.ok) return null;
  const label = formatPhysicalClockChip(resolved);
  if (!label) return null;
  const tooltip = resolved.on_retained_grid
    ? 'Physical clock from the retained collapse grid. The scrubber % above stays a non-physical presentation mapping.'
    : '50-row enhancement summary minimum — not the same grid as the retained trajectory until both views share one sampler.';
  return (
    <Tooltip title={tooltip}>
      <Chip
        size="small"
        color="primary"
        variant="outlined"
        label={label}
        data-testid="physical-clock-scene-chip"
        sx={{ fontSize: '0.65rem', height: 20, maxWidth: '100%' }}
      />
    </Tooltip>
  );
}

PhysicalClockSceneChip.propTypes = {
  resolved: PropTypes.object,
};