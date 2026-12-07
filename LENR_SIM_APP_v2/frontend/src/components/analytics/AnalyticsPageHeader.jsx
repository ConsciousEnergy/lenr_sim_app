/**
 * Analytics page header + overview stats (one page H1).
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
  Grid,
  Stack,
  Switch,
  Typography,
  useTheme,
} from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import {
  Assessment as AssessmentIcon,
  CloudOff as CloudOffIcon,
  Science as ScienceIcon,
  Storage as StorageIcon,
  Timeline as TimelineIcon,
  TrendingUp as TrendingUpIcon,
} from '@mui/icons-material';
import AnalyticsStatCard from './AnalyticsStatCard';
import ResearchCrossLinks from '../research/ResearchCrossLinks';

export default function AnalyticsPageHeader({
  isOffline,
  includeBaseline,
  onIncludeBaseline,
  simulationHistoryLength,
  stats,
}) {
  const theme = useTheme();

  return (
    <>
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
          Analyze simulation results, compare experiments, and export data. Charts plot SQL{' '}
          <code>experiments</code> fields. Auto-saved runs are model outputs — scores ≠ lab
          posteriors; Eligible/AFFIRM ≠ OPEN closed.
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
      </Box>

      {!simulationHistoryLength && (
        <Alert severity="info" sx={{ mb: 3 }} data-testid="analytics-empty-state">
          <AlertTitle>No rows match this filter</AlertTitle>
          This list is the shared SQL hydrate (demo / campaign / operator writes), not a live feed
          of anonymous visitor runs. Public beta keeps <code>LENR_AUTO_PERSIST=0</code> and rejects
          SPA writes with 403 — running a simulation here does not grow History. Enable baselines
          above, or ask an operator to hydrate / write via authenticated paths.
        </Alert>
      )}

      <Grid container spacing={3} sx={{ mb: 2 }}>
        <Grid size={{ xs: 12, sm: 6, md: 4 }}>
          <AnalyticsStatCard
            title="Total Records"
            value={stats?.totalSimulations || 0}
            icon={ScienceIcon}
            color={theme.palette.primary.main}
          />
        </Grid>
        <Grid size={{ xs: 12, sm: 6, md: 4 }}>
          <AnalyticsStatCard
            title="Completion Rate"
            value={stats?.completionRate || stats?.successRate || 0}
            unit="%"
            icon={TrendingUpIcon}
            color={theme.palette.info.main}
          />
        </Grid>
        <Grid size={{ xs: 12, sm: 6, md: 4 }}>
          <AnalyticsStatCard
            title="Scientific-positive"
            value={stats?.scientificPositiveRate || 0}
            unit="%"
            icon={AssessmentIcon}
            color={theme.palette.success.main}
          />
        </Grid>
        <Grid size={{ xs: 12, sm: 6, md: 6 }}>
          <AnalyticsStatCard
            title="Avg Enhancement"
            value={stats?.avgEnhancement || 0}
            unit="×"
            icon={AssessmentIcon}
            color={theme.palette.warning.main}
            claimTier="speculative_exploratory"
            claimTierTestId="stat-avg-enhancement-claim-tier"
          />
        </Grid>
        <Grid size={{ xs: 12, sm: 6, md: 6 }}>
          <AnalyticsStatCard
            title="Total Energy Output"
            value={stats?.totalEnergy || 0}
            unit="keV"
            icon={TimelineIcon}
            color={theme.palette.secondary.main}
            claimTier="speculative_exploratory"
            claimTierTestId="stat-total-energy-claim-tier"
          />
        </Grid>
      </Grid>
      <Typography
        variant="caption"
        color="text.secondary"
        sx={{ display: 'block', mb: 3 }}
        data-testid="completion-vs-scientific-note"
      >
        Completion rate is SQL/HTTP status (completed ÷ total). Scientific-positive is excess heat
        &gt; 0 W only. Enhancement-only rows and the Google/ARPA-E null seed count as null, not
        success. Neither card validates LENR. Total records is the SQL row count (baseline +
        session + shared). Total energy sums estimated <code>energy_output_kev</code> and is not a
        conserved physical total.
        {stats?.outcomeCounts && Object.keys(stats.outcomeCounts).length > 0 && (
          <>
            {' '}
            Outcome mix: positive {stats.outcomeCounts.positive || 0}, null{' '}
            {stats.outcomeCounts.null || 0}, inapplicable {stats.outcomeCounts.inapplicable || 0},
            failed {stats.outcomeCounts.failed || 0}.
          </>
        )}
        {stats?.claimTierCounts && Object.keys(stats.claimTierCounts).length > 0 && (
          <>
            {' '}
            Claim-tier histogram (popularity is not validation):{' '}
            {Object.entries(stats.claimTierCounts)
              .map(([tier, count]) => `${tier} ${count}`)
              .join(', ')}
            .
          </>
        )}
        {stats?.openQuestionCounts && Object.keys(stats.openQuestionCounts).length > 0 && (
          <>
            {' '}
            {Number(stats?.sourceClassCounts?.Campaign || 0) > 0
              ? 'Open-question N on persisted rows (model rows, not closure)'
              : 'Open-question tags on literature seeds (not a hydrated campaign)'}
            {': '}
            {Object.entries(stats.openQuestionCounts)
              .map(([qid, count]) => `${qid} ${count}`)
              .join(', ')}
            .
          </>
        )}
        {stats?.openQuestionCountsCampaign &&
          Object.keys(stats.openQuestionCountsCampaign).length > 0 && (
            <>
              {' '}
              Campaign-only N:{' '}
              {Object.entries(stats.openQuestionCountsCampaign)
                .map(([qid, count]) => `${qid} ${count}`)
                .join(', ')}
              .
            </>
          )}
      </Typography>
      {stats?.openQuestionCounts && Object.keys(stats.openQuestionCounts).length > 0 && (
        <Stack
          direction="row"
          spacing={0.5}
          sx={{ mb: 2, flexWrap: 'wrap', gap: 0.5 }}
          data-testid="open-question-n-chips"
        >
          {Object.entries(stats.openQuestionCounts).map(([qid, count]) => (
            <Chip key={qid} size="small" variant="outlined" label={`${qid} N=${count}`} />
          ))}
        </Stack>
      )}
    </>
  );
}
