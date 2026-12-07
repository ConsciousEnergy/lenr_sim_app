/**
 * Optional dismissible researcher-path onboarding (NAV-04).
 * Research-preview only — not energetic freedom. LocalStorage dismiss; no PostHog
 * capture (autocapture stays off).
 *
 * E2E safety: Playwright sets navigator.webdriver — skip the modal overlay there
 * so specs are not blocked. Force with prop forceOpen or ?research_onboarding=1.
 */
import React, { useState } from 'react';
import { Link as RouterLink } from 'react-router-dom';
import {
  Box,
  Button,
  Drawer,
  Link as MuiLink,
  List,
  ListItem,
  ListItemText,
  Typography,
} from '@mui/material';
import { CLOSURE_SURFACE_LINKS } from '../../config/unifiedTheoryScienceEvidence';

export const DISMISS_KEY = 'lenr-research-onboarding-dismissed';
export const FORCE_QUERY = 'research_onboarding';

const STEPS = Object.freeze([
  {
    primary: '1. Theory Paper',
    secondary: 'Claim-tiered manuscript — EQ-OPEN stay OPEN; AFFIRM Eligible is bookkeeping.',
    to: CLOSURE_SURFACE_LINKS.theory_paper_route,
  },
  {
    primary: '2. Open Questions',
    secondary: 'Virtual lab on Unified Results — when/how under named conditions, not proof.',
    to: CLOSURE_SURFACE_LINKS.virtual_lab_route,
  },
  {
    primary: '3. Unified Theory run',
    secondary: 'Primary sim — Visual / Models / Open Q tabs. Model outputs only.',
    to: '/unified-theory',
  },
  {
    primary: '4. Analytics',
    secondary: 'Compare runs. Scores ≠ lab posteriors; soft clear ≠ discovery.',
    to: CLOSURE_SURFACE_LINKS.analytics_route,
  },
]);

function wantsForcedOpenFromQuery() {
  try {
    return new URLSearchParams(window.location.search).get(FORCE_QUERY) === '1';
  } catch (_) {
    return false;
  }
}

function readDismissed() {
  try {
    // ?research_onboarding=1 must open even if fixtures pre-dismissed localStorage
    if (wantsForcedOpenFromQuery()) return false;
    return window.localStorage.getItem(DISMISS_KEY) === '1';
  } catch (_) {
    return false;
  }
}

function isAutomatedBrowser() {
  try {
    return Boolean(typeof navigator !== 'undefined' && navigator.webdriver);
  } catch (_) {
    return false;
  }
}

/**
 * @param {object} [props]
 * @param {boolean} [props.forceOpen] - test hook to bypass dismiss / webdriver skip
 */
export default function ResearchOnboarding({ forceOpen = false }) {
  const [dismissed, setDismissed] = useState(readDismissed);
  // Query force overrides webdriver skip; session dismiss always wins after Got it.
  const open = forceOpen
    || (!dismissed && (wantsForcedOpenFromQuery() || !isAutomatedBrowser()));

  const dismiss = () => {
    setDismissed(true);
    try {
      window.localStorage.setItem(DISMISS_KEY, '1');
    } catch (_) {
      // private mode — drawer simply reappears next visit
    }
  };

  return (
    <Drawer
      anchor="right"
      open={open}
      onClose={dismiss}
      data-testid="research-onboarding-drawer"
      ModalProps={{
        // Keep backdrop from stealing clicks when closed; when open, dismiss is required.
        keepMounted: false,
      }}
      PaperProps={{ sx: { width: { xs: '100%', sm: 360 }, p: 2 } }}
    >
      <Typography variant="h6" component="h2" gutterBottom>
        Researcher path
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        Public research preview — not energetic freedom, not a laboratory measurement, and not{' '}
        <code>lenr_proved</code>. Follow this order the first time:
      </Typography>
      <List dense disablePadding>
        {STEPS.map((step) => (
          <ListItem key={step.to} disableGutters sx={{ alignItems: 'flex-start' }}>
            <ListItemText
              primary={
                <MuiLink component={RouterLink} to={step.to} onClick={dismiss} underline="hover">
                  {step.primary}
                </MuiLink>
              }
              secondary={step.secondary}
            />
          </ListItem>
        ))}
      </List>
      <Box sx={{ mt: 2, display: 'flex', justifyContent: 'flex-end' }}>
        <Button
          variant="contained"
          size="small"
          onClick={dismiss}
          aria-label="Dismiss research onboarding"
          data-testid="research-onboarding-dismiss"
        >
          Got it
        </Button>
      </Box>
    </Drawer>
  );
}
