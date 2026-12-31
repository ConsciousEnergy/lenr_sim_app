/**
 * HIP-03 Laboratory Experiments hub (LAB-01…05).
 * First-class experimental path + corpus honesty hub.
 * Ask met ≠ EQ-OPEN discharge; no fabricated σ_Q; markers stay 0.4.4-beta.
 */
import React, { useEffect } from 'react';
import { Link as RouterLink } from 'react-router-dom';
import {
  Alert,
  AlertTitle,
  Box,
  Chip,
  Container,
  Link as MuiLink,
  Paper,
  Stack,
  Typography,
} from '@mui/material';
import ScienceIcon from '@mui/icons-material/Science';
import {
  CLOSURE_SURFACE_LINKS,
  EQ_OPEN_RUNWAY,
  OPEN_EQ_IDS,
} from '../config/unifiedTheoryScienceEvidence';
import useLiteratureCorpusMoeCoverage from '../hooks/useLiteratureCorpusMoeCoverage';
import { track } from '../analytics/events';
import NextLabChecklist from '../components/science/NextLabChecklist';
import DischargeWalkthrough from '../components/science/DischargeWalkthrough';
import PositiveResultsOperatorPath from '../components/science/PositiveResultsOperatorPath';
import ExperimentCoverageMatrix from '../components/science/ExperimentCoverageMatrix';

export default function LaboratoryExperimentsPage() {
  const { coverage: corpusCoverage, source: coverageSource } = useLiteratureCorpusMoeCoverage();
  useEffect(() => {
    track.docsViewed({ slug: 'lab-experiments', source: 'laboratory-experiments-hub' });
  }, []);

  return (
    <Container
      maxWidth="lg"
      sx={{ mt: 3, mb: 4 }}
      data-testid="lab-experiments-page"
      data-coverage-source={coverageSource}
    >
      <Paper elevation={2} sx={{ p: { xs: 2, md: 3 }, mb: 3 }}>
        <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
          <ScienceIcon color="primary" />
          <Typography variant="h4" sx={{ fontWeight: 700 }} data-testid="lab-experiments-title">
            Laboratory Experiments
          </Typography>
        </Stack>
        <Typography variant="body1" color="text.secondary" paragraph>
          Experimental path for the still-open questions. Model outputs are not
          laboratory measurements. EQ-OPEN stay OPEN.
        </Typography>

        <Stack
          direction="row"
          spacing={0.5}
          useFlexGap
          flexWrap="wrap"
          sx={{ mb: 2 }}
          data-testid="lab-experiments-honesty-chips"
        >
          {OPEN_EQ_IDS.map((id) => (
            <Chip
              key={id}
              size="small"
              color="warning"
              variant="outlined"
              label={`${id}: OPEN`}
              sx={{ fontFamily: 'monospace', fontSize: '0.55rem', height: 20 }}
            />
          ))}
        </Stack>
        <Box
          component="details"
          data-testid="lab-experiments-header-details"
          sx={{ mb: 2 }}
        >
          <Box component="summary" sx={{ cursor: 'pointer' }}>
            <Typography component="span" variant="body2" sx={{ fontWeight: 600 }}>
              Details
            </Typography>
          </Box>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1, mb: 1 }}>
            Soft analytics clear is not discovery. Lab Ask met does not discharge
            EQ-OPEN. lenr_proved stays false.
          </Typography>
          <Stack direction="row" spacing={0.5} useFlexGap flexWrap="wrap">
            <Chip
              size="small"
              color="warning"
              variant="outlined"
              label="lenr_proved: false"
              sx={{ fontFamily: 'monospace', fontSize: '0.65rem' }}
            />
            <Chip
              size="small"
              color="warning"
              variant="outlined"
              label="EQ-OPEN: OPEN"
              sx={{ fontFamily: 'monospace', fontSize: '0.65rem' }}
            />
            <Chip
              size="small"
              variant="outlined"
              label="ask met ≠ discharge"
              sx={{ fontSize: '0.65rem' }}
            />
            <Chip
              size="small"
              variant="outlined"
              label="refuse fabricated σ_Q"
              sx={{ fontSize: '0.65rem' }}
            />
          </Stack>
        </Box>

        <Alert severity="info" sx={{ mb: 2 }} data-testid="lab-experiments-corpus-hub">
          <AlertTitle>Literature pairing</AlertTitle>
          <Typography variant="body2" data-testid="lab-experiments-corpus-lead">
            {corpusCoverage.with_moe_pairing_verified ?? 2} of{' '}
            {corpusCoverage.n_records ?? 26} calorimetry records currently pair a
            published heat measurement with a cited uncertainty that can support a
            discovery-grade comparison. Those two records are Kasagi NiCu and the
            Kasagi nickel control. Miles, Celani, and De Ninno remain exploratory. This app
            does not invent a discovery-grade uncertainty for Iwamura, Mizuno, Arata, or
            Celani. All five open questions remain {EQ_OPEN_RUNWAY.status}. A checklist on
            this page cannot establish a nuclear reaction. Model outputs here are not
            laboratory measurements.
          </Typography>
          <Stack
            direction="row"
            spacing={1.5}
            useFlexGap
            flexWrap="wrap"
            sx={{ mt: 1 }}
          >
            <Typography variant="body2" data-testid="lab-experiments-corpus-count">
              {`Pairing count: ${
                corpusCoverage.with_moe_pairing_verified ?? 2
              }/${corpusCoverage.n_records ?? 26}`}
            </Typography>
            <Typography variant="body2" data-testid="lab-experiments-corpus-status">
              {`Status: ${EQ_OPEN_RUNWAY.status}`}
            </Typography>
          </Stack>
          <Box
            component="details"
            data-testid="lab-experiments-corpus-details"
            sx={{ mt: 1 }}
          >
            <Box component="summary" sx={{ cursor: 'pointer' }}>
              <Typography component="span" variant="body2" sx={{ fontWeight: 600 }}>
                Corpus identifiers
              </Typography>
            </Box>
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
              Cite-gated discovery stays Kasagi{' '}
              <code>
                {corpusCoverage.with_moe_pairing_verified ?? 2}/
                {corpusCoverage.n_records ?? 26}
              </code>
              . Miles / Celani / De Ninno stay exploratory. Iwamura / Mizuno / Arata / Celani
              discovery σ stay refused. Runway status: <code>{EQ_OPEN_RUNWAY.status}</code>.
            </Typography>
          </Box>
        </Alert>

        <Stack direction="row" spacing={1.5} useFlexGap flexWrap="wrap" sx={{ mb: 1 }}>
          <MuiLink
            component={RouterLink}
            to={CLOSURE_SURFACE_LINKS.virtual_lab_route}
            variant="body2"
            data-testid="lab-experiments-virtual-lab-link"
          >
            Open Questions Virtual Lab
          </MuiLink>
          <MuiLink
            component={RouterLink}
            to={CLOSURE_SURFACE_LINKS.analytics_route}
            variant="body2"
            data-testid="lab-experiments-analytics-link"
          >
            Analytics §5B / σ ladder
          </MuiLink>
          <MuiLink
            component={RouterLink}
            to={CLOSURE_SURFACE_LINKS.docs_eq_open_runway}
            variant="body2"
            data-testid="lab-experiments-runway-link"
          >
            EQ-OPEN closure runway
          </MuiLink>
          <MuiLink
            component={RouterLink}
            to={CLOSURE_SURFACE_LINKS.docs_testable_predictions}
            variant="body2"
            data-testid="lab-experiments-predictions-link"
          >
            Testable predictions
          </MuiLink>
          <MuiLink
            component={RouterLink}
            to={CLOSURE_SURFACE_LINKS.theory_paper_route}
            variant="body2"
            data-testid="lab-experiments-theory-paper-link"
          >
            Theory Paper §5
          </MuiLink>
          <MuiLink
            component={RouterLink}
            to="/consistency-calculator"
            variant="body2"
            data-testid="lab-experiments-calculator-link"
          >
            Consistency calculator
          </MuiLink>
          <MuiLink
            component={RouterLink}
            to="/paper-benchmark-tsc"
            variant="body2"
            data-testid="lab-experiments-tsc-benchmark-link"
          >
            TSC paper benchmark
          </MuiLink>
        </Stack>
      </Paper>

      <Box id="coverage" sx={{ scrollMarginTop: 96, mb: 3 }}>
        <ExperimentCoverageMatrix />
      </Box>

      <Box id="next-lab" sx={{ scrollMarginTop: 96, mb: 3 }}>
        <NextLabChecklist testIdPrefix="lab-hub-next-lab" />
      </Box>

      <Box id="discharge" sx={{ scrollMarginTop: 96, mb: 3 }}>
        <DischargeWalkthrough testIdPrefix="lab-hub-discharge" />
      </Box>

      <Box id="positive-results" sx={{ scrollMarginTop: 96, mb: 3 }}>
        <PositiveResultsOperatorPath testIdPrefix="lab-hub-positive" />
      </Box>
    </Container>
  );
}
