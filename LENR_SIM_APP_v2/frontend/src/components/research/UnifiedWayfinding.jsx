/**
 * Compact Unified Theory first-viewport wayfinding (NAV-02).
 * One short path + tab legend + honesty one-liner — not a dashboard of cards.
 */
import React from 'react';
import { Link as RouterLink } from 'react-router-dom';
import { Box, Button, Link as MuiLink, Stack, Typography } from '@mui/material';
import { CLOSURE_SURFACE_LINKS } from '../../config/unifiedTheoryScienceEvidence';

const TAB_LEGEND = Object.freeze([
  {
    id: 'visual',
    label: 'Visual',
    hint: '3D Visualization — watch bubble–lattice collapse',
    tabQuery: 'visualization',
  },
  {
    id: 'models',
    label: 'Models',
    hint: 'Theory Testbed — compare theory modules (not lab proof)',
    tabQuery: 'testbed',
  },
  {
    id: 'open-q',
    label: 'Open Q',
    hint: 'Results — Open Questions virtual lab (EQ-OPEN stay OPEN)',
    tabQuery: 'results',
  },
]);

/**
 * @param {object} props
 * @param {(tabQuery: string) => void} [props.onSelectTab]
 */
export default function UnifiedWayfinding({ onSelectTab = null }) {
  return (
    <Box
      data-testid="unified-wayfinding"
      sx={{
        mb: 2,
        pb: 1.5,
        borderBottom: (theme) => `1px solid ${theme.palette.divider}`,
      }}
    >
      <Typography variant="subtitle2" sx={{ fontWeight: 600 }} gutterBottom>
        What to do next
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
        Pick a system → Run → scan Visual / Models / Open Q. This is a research preview of model
        outputs, not a laboratory measurement or energetic-freedom claim.
      </Typography>
      <Stack
        direction={{ xs: 'column', sm: 'row' }}
        spacing={1}
        useFlexGap
        flexWrap="wrap"
        sx={{ mb: 1 }}
        data-testid="unified-wayfinding-tab-legend"
      >
        {TAB_LEGEND.map((item) => {
          const shared = {
            key: item.id,
            size: 'small',
            variant: 'text',
            'aria-label': `${item.label}: ${item.hint}`,
            sx: { justifyContent: 'flex-start', textTransform: 'none', px: 1 },
          };
          const body = (
            <Box component="span" sx={{ textAlign: 'left' }}>
              <Typography component="span" variant="body2" sx={{ fontWeight: 600 }}>
                {item.label}
              </Typography>
              <Typography component="span" variant="caption" color="text.secondary" sx={{ display: 'block' }}>
                {item.hint}
              </Typography>
            </Box>
          );
          if (onSelectTab) {
            return (
              <Button {...shared} onClick={() => onSelectTab(item.tabQuery)}>
                {body}
              </Button>
            );
          }
          return (
            <Button {...shared} component={RouterLink} to={`/unified-theory?tab=${item.tabQuery}`}>
              {body}
            </Button>
          );
        })}
      </Stack>
      <Typography variant="caption" color="text.secondary" component="div">
        Also:{' '}
        <MuiLink component={RouterLink} to={CLOSURE_SURFACE_LINKS.theory_paper_route}>
          Theory Paper
        </MuiLink>
        {' · '}
        <MuiLink component={RouterLink} to={CLOSURE_SURFACE_LINKS.virtual_lab_route}>
          Open Questions
        </MuiLink>
        {' · '}
        <MuiLink component={RouterLink} to={CLOSURE_SURFACE_LINKS.analytics_route}>
          Analytics
        </MuiLink>
        {' — '}scores ≠ lab posteriors; claim tiers required on quantitative claims.
      </Typography>
    </Box>
  );
}

export { TAB_LEGEND as UNIFIED_WAYFINDING_TABS };
