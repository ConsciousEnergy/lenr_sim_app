import React, { useMemo } from 'react';
import PropTypes from 'prop-types';
import { Chip, Stack, Tooltip } from '@mui/material';
import { buildSimulationSourceBadges } from '../../utils/chartSourceBadges';

export default function SimulationSourceBadges({
  simulationData,
  sampleSource,
  presentationMode,
  surface = 'chart',
  sx,
}) {
  const badges = useMemo(
    () => buildSimulationSourceBadges({
      simulationData,
      sampleSource,
      presentationMode,
      surface,
    }),
    [simulationData, sampleSource, presentationMode, surface],
  );

  if (!badges.length) return null;

  return (
    <Stack
      direction="row"
      spacing={0.75}
      flexWrap="wrap"
      useFlexGap
      sx={sx}
      data-testid="simulation-source-badges"
      data-surface={surface}
    >
      {badges.map((badge) => (
        <Tooltip key={badge.id} title={badge.tooltip}>
          <Chip
            size="small"
            label={badge.label}
            color={badge.color}
            variant={badge.variant}
            data-testid={badge.testId}
          />
        </Tooltip>
      ))}
    </Stack>
  );
}

SimulationSourceBadges.propTypes = {
  simulationData: PropTypes.object,
  sampleSource: PropTypes.string,
  presentationMode: PropTypes.string,
  surface: PropTypes.oneOf(['chart', 'scene']),
  sx: PropTypes.object,
};