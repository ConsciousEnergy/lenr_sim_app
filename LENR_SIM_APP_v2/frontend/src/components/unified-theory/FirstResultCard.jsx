import React from 'react';
import { Alert, Box, Chip, Paper, Typography } from '@mui/material';
import ClaimTierChip from '../analytics/ClaimTierChip';
import HeatBridgeHonestyChips from '../physics/HeatBridgeHonestyChips';
import LiteratureHeatComparison, {
  resolveLiteratureHeatComparison,
  resolveModelWatts,
} from '../physics/LiteratureHeatComparison';
import CollapseExtremaReadout from './CollapseExtremaReadout';
import RpKmComparisonPanel from './RpKmComparisonPanel';
import {
  deriveFirstResultConclusion,
  firstResultPlainText,
} from '../../utils/review03ProgressiveDisclosure';
import {
  formatRateInputHonestyLabel,
  formatScreeningLicenseBrief,
} from '../../utils/appliedScreeningDisplay';
import { hasCollapseExtremaReadout } from '../../utils/collapseExtremaReadout';
import { formatReactionIdentity, reactionIdentityFromRun } from '../../utils/reactionIdentity';

const UNAVAILABLE_RATE_STATUSES = new Set([
  'unsupported_channel',
  'population_unknown',
  'loaded_isotope_unknown',
  'not_computable',
  'invalid',
  'missing',
  'unavailable',
]);

export function firstResultClaimTier(simulationData) {
  const rate = simulationData?.reaction_rate_engine?.rate;
  const status = rate?.rate_status || simulationData?.reaction_spec?.rate_status || null;
  if (!status || UNAVAILABLE_RATE_STATUSES.has(status)) return null;
  return rate?.claim_tier || null;
}

export default function FirstResultCard({
  simulationData,
  parameters,
  eventBasis,
  theoryResult,
  onRequestDynamicsComparison,
  isComparingDynamics = false,
  dynamicsComparisonError = '',
}) {
  const conclusion = deriveFirstResultConclusion(simulationData, parameters, eventBasis);
  const claimTier = firstResultClaimTier(simulationData);
  const missing = conclusion.kind === 'missing_reactant';
  const licenseBrief = missing ? null : formatScreeningLicenseBrief(simulationData);
  const rateInputLabel = missing ? null : formatRateInputHonestyLabel(simulationData);
  const comparison = missing
    ? null
    : resolveLiteratureHeatComparison({
      simulationData,
      literatureId: parameters?.literatureId || parameters?.literature_id,
      hostMaterial: parameters?.hostMaterial || parameters?.host_material,
      reactant: parameters?.reactant,
      radiant: Boolean(parameters?.radiantCalorimetry || parameters?.radiant_calorimetry),
      heatingMode: parameters?.heatingMode || parameters?.heating_mode,
    });
  const modelWatts = resolveModelWatts(
    simulationData,
    theoryResult?.total_energy_watts,
  );
  const reactionIdentity = missing
    ? null
    : formatReactionIdentity(reactionIdentityFromRun(simulationData, parameters));
  const showCollapseReadout = !missing && hasCollapseExtremaReadout(simulationData);

  return (
    <Paper
      variant="outlined"
      sx={{ p: 2, mb: 2 }}
      data-testid="first-result-card"
      data-conclusion-kind={conclusion.kind}
    >
      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, alignItems: 'center', mb: 1 }}>
        <Typography variant="h6">Scientific conclusion</Typography>
        {!missing && (
          claimTier ? (
            <ClaimTierChip tier={claimTier} testId="first-result-claim-tier" />
          ) : (
            <Chip
              label="Unknown"
              title="Run status is missing or the selected rate is unavailable."
              size="small"
              variant="outlined"
              data-testid="first-result-claim-tier"
              data-claim-tier="unknown"
              sx={{ fontSize: '0.65rem', height: 18 }}
            />
          )
        )}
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
      {reactionIdentity && (
        <Typography
          variant="caption"
          color="text.secondary"
          display="block"
          sx={{ mt: 1 }}
          data-testid="first-result-reaction-identity"
        >
          Reaction: {reactionIdentity}
          {simulationData?.reaction_identity_records?.selected_rate_branch?.q_value_mev != null
            ? ` · selected Q ${Number(
              simulationData.reaction_identity_records.selected_rate_branch.q_value_mev,
            ).toFixed(3)} MeV`
            : ''}
        </Typography>
      )}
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
      {rateInputLabel && conclusion.showRate && (
        <Typography
          variant="caption"
          color="text.secondary"
          display="block"
          sx={{ mt: 1 }}
          data-testid="first-result-rate-input-honesty"
        >
          Two-body rate: {rateInputLabel}
        </Typography>
      )}
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }}>
        Modelled scenario estimate. This is not a laboratory measurement.
      </Typography>
      {showCollapseReadout && (
        <Box sx={{ mt: 1.5 }} data-testid="first-result-collapse-readout">
          <CollapseExtremaReadout
            simulationData={simulationData}
            testIdPrefix="first-result-"
          />
        </Box>
      )}
      {!missing && (
        <RpKmComparisonPanel
          simulationData={simulationData}
          onRequestComparison={onRequestDynamicsComparison}
          isComparing={isComparingDynamics}
          comparisonError={dynamicsComparisonError}
          testIdPrefix="first-result-"
        />
      )}
      {comparison && (
        <Box sx={{ mt: 1.5 }} data-testid="first-result-literature-heat">
          <LiteratureHeatComparison
            comparison={comparison}
            modelWatts={modelWatts}
            testIdPrefix="first-result-literature-heat-readout"
          />
          <Typography variant="caption" color="text.secondary" display="block" data-testid="first-result-heat-source">
            {simulationData?.quantity_results?.quantities?.nuclear_heat
              ? 'Model watts are canonical nuclear heat from the event ledger, or unavailable when that ledger cannot form a linear value. Pipeline watts are labelled scenarios.'
              : 'Canonical nuclear heat is not on this route. Pipeline scenario watts are not shown as nuclear heat.'}
          </Typography>
          <HeatBridgeHonestyChips
            observablesBridge={simulationData?.observables_bridge}
            analyticsTransparency={simulationData?.analytics_transparency}
            testIdPrefix="first-result-heat-bridge-honesty"
          />
        </Box>
      )}
    </Paper>
  );
}
