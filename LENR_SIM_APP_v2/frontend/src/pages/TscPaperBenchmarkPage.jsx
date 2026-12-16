import React, { useEffect } from 'react';
import { Link as RouterLink } from 'react-router-dom';
import { Container, Link as MuiLink, Stack, Typography } from '@mui/material';
import TscPaperBenchmarkPanel from '../components/physics/TscPaperBenchmarkPanel';
import { track } from '../analytics/events';

export default function TscPaperBenchmarkPage() {
  useEffect(() => {
    track.docsViewed({ slug: 'takahashi-tsc-paper-benchmark', source: 'tsc-paper-benchmark-page' });
  }, []);

  return (
    <Container maxWidth="lg" sx={{ mt: 3, mb: 4 }} data-testid="tsc-paper-benchmark-page">
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Paper benchmark for Takahashi TSC. Langevin and EQPET figures are model estimates.
        Formation rate stays unconstrained until Q_tsc is supplied. Nothing here scores a theory
        or discharges an EQ-OPEN obligation.
      </Typography>
      <Stack direction="row" spacing={2} sx={{ mb: 2 }} useFlexGap flexWrap="wrap">
        <MuiLink component={RouterLink} to="/lab-experiments" data-testid="tsc-lab-link">
          Laboratory Experiments
        </MuiLink>
        <MuiLink component={RouterLink} to="/consistency-calculator" data-testid="tsc-calculator-link">
          Consistency calculator
        </MuiLink>
        <MuiLink href="/models/takahashi_tsc.html" data-testid="tsc-static-model-link">
          Static model page
        </MuiLink>
      </Stack>
      <TscPaperBenchmarkPanel />
    </Container>
  );
}
