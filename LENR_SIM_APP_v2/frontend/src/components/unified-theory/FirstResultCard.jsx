import React from 'react';
import { Alert, Box, Paper, Typography } from '@mui/material';
import ClaimTierChip from '../analytics/ClaimTierChip';
import {
  deriveFirstResultConclusion,
  firstResultPlainText,
} from '../../utils/review03ProgressiveDisclosure';
import { formatScreeningLicenseBrief } from '../../utils/appliedScreeningDisplay';

export default function FirstResultCard({ simulationData, parameters, eventBasis }) {
  const conclusion = deriveFirstResultConclusion(simulationData, parameters, eventBasis);
  const rate = simulationData?.reaction_rate_engine?.rate;
  const claimTier = rate?.claim_tier || 'established_reference';
  const missing = conclusion.kind === 'missing_reactant';
  const licenseBrief = missing ? null : formatScreeningLicenseBrief(simulationData);

  return (
    <Paper
      variant="outlined"
      sx={{ p: 2, mb: 2 }}
      data-testid="first-result-card"
      data-conclusion-kind={conclusion.kind}
    >
      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, alignItems: 'center', mb: 1 }}>
        <Typography variant="h6">Scientific conclusion</Typography>
        {!missing && <ClaimTierChip tier={claimTier} testId="first-result-claim-tier" />}
      </Box>
      {missing && (
        <Alert severity="warning" data-testid="missing-reactant-alert" sx={{ mb: 1 }}>
          Missing reactant: {conclusion.missingReactant}. Identify the loaded isotope before any
          rate is shown.
        </Alert>
      )}
      <Typography variant="body1" data-testid="first-result-copy">
        {firstResultPlainText(conclusion)}
      </Typography>
      {licenseBrief && (
        <Typography
          variant="caption"
          color="text.secondary"
          display="block"
          sx={{ mt: 1 }}
          data-testid="first-result-screening-license"
        >
          {licenseBrief}
        </Typography>
      )}
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }}>
        Modelled scenario estimate. This is not a laboratory measurement.
      </Typography>
    </Paper>
  );
}
