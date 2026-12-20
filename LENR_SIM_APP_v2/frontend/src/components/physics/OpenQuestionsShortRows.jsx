/**
 * Five short EQ-OPEN rows for the Open Questions landing.
 * Each row is ID, OPEN, and one-line still-missing. Does not close any obligation.
 */
import React from 'react';
import { Box, Chip, Stack, Typography } from '@mui/material';
import { OPEN_QUESTION_SHORT_ROWS } from '../../utils/openQuestionsLanding';

export default function OpenQuestionsShortRows() {
  return (
    <Box data-testid="open-questions-short-rows" sx={{ mb: 1.5 }}>
      <Typography variant="subtitle2" sx={{ mb: 0.75 }}>
        Five open questions
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
        Every EQ-OPEN row stays OPEN. lenr_proved stays false. These are still-missing
        lab asks, not a measurement.
      </Typography>
      <Stack spacing={1}>
        {OPEN_QUESTION_SHORT_ROWS.map((row) => (
          <Stack
            key={row.id}
            direction={{ xs: 'column', sm: 'row' }}
            spacing={1}
            alignItems={{ xs: 'flex-start', sm: 'center' }}
            data-testid={`open-questions-short-row-${row.id}`}
          >
            <Chip
              label={row.id}
              size="small"
              variant="outlined"
              sx={{ fontFamily: 'monospace' }}
            />
            <Chip label="OPEN" size="small" color="warning" />
            <Typography variant="body2" color="text.secondary">
              {row.stillMissing}
            </Typography>
          </Stack>
        ))}
      </Stack>
    </Box>
  );
}
