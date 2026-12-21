/**
 * Analytics page header. SQL hydrate averages live on Overview.
 * Public-beta hydrate note collapsed by default to reduce Alert wall.
 */
import React from 'react';
import {
  Accordion,
  AccordionDetails,
  AccordionSummary,
  Alert,
  AlertTitle,
  Box,
  Chip,
  FormControlLabel,
  Switch,
  Typography,
} from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import {
  CloudOff as CloudOffIcon,
  Storage as StorageIcon,
} from '@mui/icons-material';
import ResearchCrossLinks from '../research/ResearchCrossLinks';

export default function AnalyticsPageHeader({
  isOffline,
  includeBaseline,
  onIncludeBaseline,
  simulationHistoryLength,
  loading,
}) {
  return (
    <Box sx={{ mb: 4 }}>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 1 }}>
        <Typography variant="h4" component="h1" sx={{ fontWeight: 600 }}>
          Analytics Dashboard
        </Typography>
        {isOffline ? (
          <Chip icon={<CloudOffIcon />} label="Offline Mode" color="warning" size="small" />
        ) : (
          <Chip
            icon={<StorageIcon />}
            label="Connected to Database"
            color="success"
            size="small"
          />
        )}
      </Box>
      <Typography variant="body1" color="text.secondary">
        Holdout verdict and literature comparison come first. Analyze simulation
        results, compare experiments, and export data. Charts are model outputs,
        not laboratory measurements.
      </Typography>
      <ResearchCrossLinks current="analytics" testId="analytics-research-crosslinks" />
      <Accordion
        defaultExpanded={false}
        disableGutters
        sx={{ mt: 2, mb: 1, '&:before': { display: 'none' } }}
        data-testid="analytics-public-beta-accordion"
      >
        <AccordionSummary expandIcon={<ExpandMoreIcon />}>
          <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
            Public beta: demo dataset, closed SQL writes
          </Typography>
        </AccordionSummary>
        <AccordionDetails>
          <Alert severity="info" data-testid="analytics-public-beta-hydrate">
            <AlertTitle>Public beta: demo dataset, closed SQL writes</AlertTitle>
            <Typography variant="body2" paragraph sx={{ mb: 1 }}>
              Total Records on the live VPS is dominated by the frozen
              <code>q_campaign_demo</code> hydrate (~150 experiments). Visitor simulation runs are
              <strong> not </strong> appended to shared SQL: production sets
              <code>LENR_AUTO_PERSIST=0</code>, and <code>POST /api/analytics/experiments</code>
              requires a write token the SPA does not send (403).
            </Typography>
            <Typography variant="body2">
              Source chips (Baseline / Campaign / Auto / User) describe that hydrate mix.
              Operators grow History via CLI hydrate or authenticated write paths — not anonymous
              auto-persist. Enabling public persist is a separate product change.
            </Typography>
          </Alert>
        </AccordionDetails>
      </Accordion>
      <FormControlLabel
        sx={{ mt: 1 }}
        control={
          <Switch
            checked={includeBaseline}
            onChange={(event) => onIncludeBaseline(event.target.checked)}
            inputProps={{ 'aria-label': 'Include published literature baselines' }}
            data-testid="include-baseline-toggle"
          />
        }
        label="Include published literature baselines"
      />
      <Typography variant="caption" color="text.secondary" display="block">
        Off hides literature seeds only. Campaign and auto-persist model outputs stay visible.
      </Typography>
      {!loading && !simulationHistoryLength && (
        <Alert severity="info" sx={{ mt: 3 }} data-testid="analytics-empty-state">
          <AlertTitle>No rows match this filter</AlertTitle>
          This list is the shared SQL hydrate (demo / campaign / operator writes), not a live feed
          of anonymous visitor runs. Public beta keeps <code>LENR_AUTO_PERSIST=0</code> and rejects
          SPA writes with 403 — running a simulation here does not grow History. Enable baselines
          above, or ask an operator to hydrate / write via authenticated paths.
        </Alert>
      )}
    </Box>
  );
}
