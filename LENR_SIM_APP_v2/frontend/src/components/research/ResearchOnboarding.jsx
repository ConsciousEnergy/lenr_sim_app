/**
 * Optional dismissible researcher-path onboarding (NAV-04).
 * Research-preview only — not energetic freedom. LocalStorage dismiss; no PostHog
 * capture (autocapture stays off).
 *
 * First-visit order: Case → Result → Literature → Open Questions.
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

export const RESEARCH_ONBOARDING_STEPS = Object.freeze([
  {
    id: 'case',
    primary: '1. Case',
    secondary: 'Pick a named preset such as Palladium-Deuterium, then Run.',
    to: '/unified-theory',
  },
  {
    id: 'result',
    primary: '2. Result',
    secondary: 'Read the first-result card. Modelled scenario estimate, not a laboratory measurement.',
    to: '/unified-theory',
  },
  {
    id: 'literature',
    primary: '3. Literature',
    secondary:
      'Compare model watts with Miles, Kasagi, or McKubre when associated. Literature Q stays literature; seed-scale stays labelled.',
    to: '/unified-theory',
  },
  {
    id: 'open-questions',
    primary: '4. Open Questions',
    secondary: 'Five EQ-OPEN rows, still OPEN, plus what the next lab still needs.',
    to: CLOSURE_SURFACE_LINKS.virtual_lab_route,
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
        Public research preview — model outputs only, not a laboratory measurement.
        EQ-OPEN stay OPEN and <code>lenr_proved</code> stays false. Follow this order
        the first time:
      </Typography>
      <List dense disablePadding data-testid="research-onboarding-steps">
        {RESEARCH_ONBOARDING_STEPS.map((step) => (
          <ListItem
            key={step.id}
            disableGutters
            sx={{ alignItems: 'flex-start' }}
            data-testid={`research-onboarding-step-${step.id}`}
          >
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
      <Typography
        variant="body2"
        color="text.secondary"
        sx={{ mt: 1.5 }}
        data-testid="research-onboarding-reference-paper"
      >
        After a result,{' '}
        <MuiLink
          component={RouterLink}
          to={CLOSURE_SURFACE_LINKS.theory_paper_route}
          onClick={dismiss}
          underline="hover"
        >
          Theory Paper
        </MuiLink>
        {' '}is the claim-tiered manuscript reference.
      </Typography>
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
