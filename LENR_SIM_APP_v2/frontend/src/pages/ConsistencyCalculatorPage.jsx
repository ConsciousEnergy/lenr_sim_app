import React, { useEffect } from 'react';
import { Link as RouterLink } from 'react-router-dom';
import { Container, Link as MuiLink, Stack, Typography } from '@mui/material';
import ConsistencyCalculatorPanel from '../components/physics/ConsistencyCalculatorPanel';
import { track } from '../analytics/events';

export default function ConsistencyCalculatorPage() {
  useEffect(() => {
    track.docsViewed({ slug: 'consistency-calculator', source: 'consistency-calculator-page' });
  }, []);

  return (
    <Container maxWidth="lg" sx={{ mt: 3, mb: 4 }} data-testid="consistency-calculator-page">
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Review 03 experimental consistency calculator. Inverse and forward results are conditional
        requirements for a named channel, deposited fraction and sink. They are not predicted yields
        and they do not close EQ-OPEN obligations.
      </Typography>
      <Stack direction="row" spacing={2} sx={{ mb: 2 }}>
        <MuiLink component={RouterLink} to="/lab-experiments" data-testid="cc-lab-link">
          Laboratory Experiments
        </MuiLink>
      </Stack>
      <ConsistencyCalculatorPanel />
    </Container>
  );
}
