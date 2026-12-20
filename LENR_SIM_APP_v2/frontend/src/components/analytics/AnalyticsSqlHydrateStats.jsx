/**
 * SQL hydrate summary cards. Parked on Overview so Analytics does not
 * open on session averages. Captions keep the existing honesty wording.
 */
import React from 'react';
import { Chip, Grid, Stack, Typography, useTheme } from '@mui/material';
import {
  Assessment as AssessmentIcon,
  Science as ScienceIcon,
  Timeline as TimelineIcon,
  TrendingUp as TrendingUpIcon,
} from '@mui/icons-material';
import AnalyticsStatCard from './AnalyticsStatCard';

export default function AnalyticsSqlHydrateStats({ stats }) {
  const theme = useTheme();

  return (
    <div data-testid="analytics-sql-hydrate-stats">
      <Typography variant="h2" sx={{ typography: 'h6', fontWeight: 600, mb: 1 }}>
        SQL hydrate averages
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        These cards summarize the shared SQL hydrate. They are not the holdout
        verdict and not a literature heat comparison.
      </Typography>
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
    </div>
  );
}
