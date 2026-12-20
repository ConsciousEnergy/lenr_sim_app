/**
 * Open Questions landing when Results has no run yet.
 * Shows the five OPEN rows so the nav label is not an empty prompt.
 */
import React from 'react';
import { Paper, Typography } from '@mui/material';
import { OPEN_QUESTIONS_BLOCK_ID } from '../../utils/openQuestionsLanding';
import OpenQuestionsShortRows from './OpenQuestionsShortRows';

export default function OpenQuestionsLandingPanel() {
  return (
    <Paper
      id={OPEN_QUESTIONS_BLOCK_ID}
      sx={{ p: 2 }}
      variant="outlined"
      data-testid="open-questions-landing"
    >
      <Typography variant="h6" gutterBottom>
        Open questions
      </Typography>
      <OpenQuestionsShortRows />
      <Typography variant="body2" color="text.secondary">
        Run a named case to open the virtual lab for that model result. Model output is
        not a laboratory measurement.
      </Typography>
    </Paper>
  );
}
