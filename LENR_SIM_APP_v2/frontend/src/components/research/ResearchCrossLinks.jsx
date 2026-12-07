/**
 * Shared claim-tier-safe cross-links: Analytics ↔ Open Questions ↔ Theory Paper.
 * Uses DocViewer-safe SPA routes from CLOSURE_SURFACE_LINKS (no orphan deep links).
 */
import React from 'react';
import { Link as RouterLink } from 'react-router-dom';
import { Link as MuiLink, Stack, Typography } from '@mui/material';
import { CLOSURE_SURFACE_LINKS } from '../../config/unifiedTheoryScienceEvidence';

const LINKS = Object.freeze([
  {
    id: 'theory-paper',
    to: CLOSURE_SURFACE_LINKS.theory_paper_route,
    label: 'Theory Paper',
    testId: 'research-crosslink-theory-paper',
  },
  {
    id: 'open-questions',
    to: CLOSURE_SURFACE_LINKS.virtual_lab_route,
    label: 'Open Questions',
    testId: 'research-crosslink-open-questions',
  },
  {
    id: 'analytics',
    to: CLOSURE_SURFACE_LINKS.analytics_route,
    label: 'Analytics',
    testId: 'research-crosslink-analytics',
  },
]);

/**
 * @param {object} props
 * @param {'theory-paper'|'open-questions'|'analytics'|null} [props.current]
 * @param {string} [props.testId]
 */
export default function ResearchCrossLinks({ current = null, testId = 'research-crosslinks' }) {
  const visible = LINKS.filter((link) => link.id !== current);

  return (
    <Stack
      direction="row"
      spacing={1.5}
      useFlexGap
      flexWrap="wrap"
      alignItems="baseline"
      data-testid={testId}
      sx={{ my: 1 }}
    >
      <Typography variant="caption" color="text.secondary" sx={{ fontWeight: 600 }}>
        Research path:
      </Typography>
      {visible.map((link, index) => (
        <React.Fragment key={link.id}>
          {index > 0 && (
            <Typography variant="caption" color="text.disabled" aria-hidden>
              ·
            </Typography>
          )}
          <MuiLink
            component={RouterLink}
            to={link.to}
            variant="body2"
            data-testid={link.testId}
          >
            {link.label}
          </MuiLink>
        </React.Fragment>
      ))}
      <Typography variant="caption" color="text.secondary" sx={{ width: '100%', mt: 0.25 }}>
        Scores and avenue ranks are model outputs — claim tiers stay labeled; Eligible/AFFIRM ≠
        EQ-OPEN closed; <code>lenr_proved</code> stays false.
      </Typography>
    </Stack>
  );
}

export { LINKS as RESEARCH_CROSS_LINK_DEFS };
