/**
 * Theory Paper first-screen opening for researchers.
 * Adds a short plain lead. Manuscript title, abstract, and contributor list
 * stay available. Does not rewrite claim text, close EQ-OPEN, or flip lenr_proved.
 */
import React from 'react';
import { Box, Chip, Stack, Typography } from '@mui/material';
import { EQ_OPEN_RUNWAY } from '../../config/unifiedTheoryScienceEvidence';

export const THEORY_PAPER_MANUSCRIPT_TITLE =
  'A Computational Framework for Evaluating Proposed Low-Energy Nuclear Reaction Mechanisms in Hydrogen-Loaded Condensed Matter';

export const THEORY_PAPER_ABSTRACT =
  'We present an open computational framework for evaluating proposed LENR mechanisms. It compares ' +
  'bubble dynamics, screening assumptions and nuclear transition models against reaction-rate ' +
  'requirements and experimental observables. The calculations identify assumptions that require ' +
  'independent tests. The current models have yet to demonstrate a mechanism that quantitatively ' +
  'accounts for reported anomalous heat under ordinary lattice conditions.';

export const THEORY_PAPER_AUTHORS_LINE =
  'Diadon Acs (lead, Conscious Energies); contributing Autonomous Intelligences: ' +
  'LENR-ARA/GPT-4, GPT-5.2, Sonnet 4.5, Sonnet 4.6, Opus 4.5, Opus 4.6, Opus 4.8, ' +
  'Gemini 2.5, Gemini 3.0, Grok 4.6, Composer (Cursor). See the Author Contributions & AI Assistance statement below.';

/**
 * @param {{ appVersion: string }} props
 */
export default function TheoryPaperOpening({ appVersion }) {
  return (
    <Box
      data-testid="theory-paper-opening"
      sx={{ mb: 3, textAlign: 'left' }}
    >
      <Typography
        variant="h4"
        component="h1"
        sx={{ fontWeight: 700, mb: 1 }}
        data-testid="theory-paper-page-title"
      >
        Theory Paper
      </Typography>
      <Typography
        variant="body1"
        paragraph
        data-testid="theory-paper-plain-lead"
      >
        This page is the in-app manuscript for the computational framework that
        evaluates proposed low-energy nuclear reaction mechanisms in
        hydrogen-loaded condensed matter. All five open questions remain{' '}
        {EQ_OPEN_RUNWAY.status}. Model outputs described here are not laboratory
        measurements.
      </Typography>

      <Typography
        variant="subtitle1"
        component="h2"
        sx={{ fontWeight: 600, mb: 1.5 }}
        data-testid="theory-paper-manuscript-title"
      >
        {THEORY_PAPER_MANUSCRIPT_TITLE}
      </Typography>

      <Box data-testid="theory-paper-opening-abstract" sx={{ mb: 2 }}>
        <Typography variant="subtitle2" sx={{ fontWeight: 700, mb: 0.5 }}>
          Manuscript abstract
        </Typography>
        <Typography variant="body1">{THEORY_PAPER_ABSTRACT}</Typography>
      </Box>

      <Box
        component="details"
        data-testid="theory-paper-contributors"
        sx={{ mb: 1 }}
      >
        <Box component="summary" sx={{ cursor: 'pointer' }}>
          <Typography component="span" variant="subtitle2" sx={{ fontWeight: 600 }}>
            Authors and AI contributors
          </Typography>
        </Box>
        <Box sx={{ mt: 1.5, maxWidth: 760 }}>
          <Typography variant="subtitle2" sx={{ fontWeight: 'bold' }}>
            Authors
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5 }}>
            {THEORY_PAPER_AUTHORS_LINE}
          </Typography>
          <Stack direction="row" spacing={2} flexWrap="wrap" useFlexGap>
            <Chip
              label="Organization: Conscious Energies"
              size="small"
              color="secondary"
              variant="outlined"
            />
            <Chip
              label={`Date: 2026-02-14 (revised 2026-12-18, Review 03/07 honesty sync, v${appVersion})`}
              size="small"
              variant="outlined"
              data-testid="manuscript-revision-chip"
            />
          </Stack>
        </Box>
      </Box>
    </Box>
  );
}
