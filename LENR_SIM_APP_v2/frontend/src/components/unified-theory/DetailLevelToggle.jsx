import React from 'react';
import { Box, ToggleButton, ToggleButtonGroup, Typography } from '@mui/material';
import { DETAIL_LEVELS, normalizeDetailLevel } from '../../utils/review03ProgressiveDisclosure';

const LABELS = {
  explorer: 'Explorer',
  researcher: 'Researcher',
  developer: 'Developer',
};

export default function DetailLevelToggle({ value, onChange }) {
  const level = normalizeDetailLevel(value);
  return (
    <Box
      data-testid="detail-level-toggle"
      sx={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 1, mb: 1.5 }}
    >
      <Typography variant="caption" color="text.secondary">
        Detail level
      </Typography>
      <ToggleButtonGroup
        exclusive
        size="small"
        value={level}
        onChange={(_event, next) => {
          if (next) onChange(normalizeDetailLevel(next));
        }}
        aria-label="Result detail level"
        sx={{ flexWrap: 'wrap' }}
      >
        {DETAIL_LEVELS.map((id) => (
          <ToggleButton key={id} value={id} aria-label={LABELS[id]}>
            {LABELS[id]}
          </ToggleButton>
        ))}
      </ToggleButtonGroup>
    </Box>
  );
}
