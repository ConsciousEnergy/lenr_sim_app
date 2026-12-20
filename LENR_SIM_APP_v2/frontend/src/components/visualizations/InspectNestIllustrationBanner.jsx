import React from 'react';
import { Alert, Chip, Stack, Typography } from '@mui/material';
import { INSPECT_NEST_ILLUSTRATION_NOTE } from '../../utils/vizPresentationMode';

/**
 * Inspect-mode label for the animated 3-D nest.
 * The nest stays a presentation drawing; quantitative radius and ideal
 * lattice spacing live on the physical readouts above this banner.
 */
export default function InspectNestIllustrationBanner() {
  return (
    <Alert
      severity="warning"
      icon={false}
      sx={{ mb: 1 }}
      data-testid="inspect-nest-illustration-banner"
    >
      <Stack direction="row" spacing={1} alignItems="center" flexWrap="wrap" useFlexGap sx={{ mb: 0.5 }}>
        <Chip
          size="small"
          color="warning"
          variant="outlined"
          label="Illustration only"
          data-testid="inspect-nest-illustration-chip"
        />
      </Stack>
      <Typography variant="body2">
        {INSPECT_NEST_ILLUSTRATION_NOTE}
      </Typography>
    </Alert>
  );
}
