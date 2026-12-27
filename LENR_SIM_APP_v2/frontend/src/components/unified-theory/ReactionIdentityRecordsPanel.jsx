/**
 * Three named reaction records: selected branch, table candidate, heat scenario.
 * A library row does not authenticate the calculated channel.
 */
import React from 'react';
import { Box, Chip, Divider, Grid, Paper, Typography } from '@mui/material';
import ClaimTierChip from '../analytics/ClaimTierChip';
import { formatTransmutationValidationChip } from '../../utils/review03BadgeLabels';

function formatSide(side) {
  return (side || [])
    .map((entry) => {
      if (!entry?.symbol) return '';
      if (entry.symbol === 'n' || !(entry.A > 0)) return entry.symbol;
      return `${entry.symbol}-${entry.A}`;
    })
    .filter(Boolean)
    .join(' + ');
}

function formatRate(rate, status) {
  if (status && status !== 'computed') return 'unavailable';
  if (rate == null) return 'unavailable';
  if (!Number.isFinite(Number(rate))) return 'unavailable';
  return Number(rate).toExponential(2);
}

export default function ReactionIdentityRecordsPanel({ simulationData }) {
  const records = simulationData?.reaction_identity_records || {};
  const selected = records.selected_rate_branch || {};
  const table = records.exploratory_table_candidate || {};
  const heat = records.hypothetical_heat_scenario || {};
  const substitution = records.candidate_substitution || {};
  const validation = simulationData?.transmutation_validation || {};
  const candidates = table.candidates?.length
    ? table.candidates
    : validation.matching_reactions || [];
  const match = table.parkhomov_match || validation.parkhomov_match || 'none';
  const total = candidates.length || validation.total_candidates || 0;
  const rateStatus =
    selected.rate_status
    || simulationData?.reaction_rate_engine?.rate?.rate_status
    || simulationData?.reaction_spec?.rate_status;
  const selectedQ = selected.q_value_mev ?? simulationData?.reaction_spec?.spec?.q_value_mev;

  if (!simulationData?.transmutation_validation && !records.schema) return null;

  return (
    <Grid size={12}>
      <Paper sx={{ p: 2 }} variant="outlined" data-testid="reaction-identity-records">
        <Typography variant="h6" gutterBottom>
          Reaction identity
        </Typography>
        <Divider sx={{ mb: 2 }} />

        <Box sx={{ mb: 2 }} data-testid="selected-rate-branch">
          <Typography variant="subtitle2">Selected rate branch</Typography>
          <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
            {selected.reaction_id || simulationData?.reaction_spec?.reaction_id || 'unresolved'}
            {selectedQ != null ? ` · ${Number(selectedQ).toFixed(3)} MeV` : ''}
          </Typography>
          <Typography variant="caption" color="text.secondary" display="block">
            Products:{' '}
            {formatSide(selected.products) || 'not reported'}
            {selected.emitted_particles?.length
              ? ` · emitted ${selected.emitted_particles.join(', ')}`
              : ''}
            {' · '}rate {formatRate(selected.rate_per_m3_s, rateStatus)}
            {rateStatus ? ` (${rateStatus})` : ''}
          </Typography>
        </Box>

        <Box sx={{ mb: 2 }} data-testid="exploratory-table-candidate">
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
            <Typography variant="subtitle2">Exploratory table candidate</Typography>
            <Chip
              label={formatTransmutationValidationChip(match, total)}
              color={match === 'exact' ? 'default' : match === 'partial' ? 'warning' : 'default'}
              size="small"
            />
          </Box>
          <ClaimTierChip tier="speculative_exploratory" testId="table-candidate-claim-tier" />
          {candidates.length > 0 ? (
            <Box sx={{ display: 'grid', gap: 1, mt: 1 }}>
              {candidates.slice(0, 5).map((rxn, idx) => (
                <Box
                  key={idx}
                  sx={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    p: 1,
                    borderRadius: 1,
                    bgcolor: 'action.hover',
                  }}
                >
                  <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
                    {formatSide(rxn.reactants)} {'->'} {formatSide(rxn.products)}
                  </Typography>
                  <Chip
                    label={`${(rxn.energy_mev || 0).toFixed(2)} MeV`}
                    size="small"
                    variant="outlined"
                  />
                </Box>
              ))}
            </Box>
          ) : (
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
              No curated reaction-database entries matched the inferred host/reactant pathway.
            </Typography>
          )}
          <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }}>
            A table hit does not authenticate the selected branch, imply reactant inventory, or
            show that the row&apos;s cross section supplied this rate.
          </Typography>
        </Box>

        <Box data-testid="hypothetical-heat-scenario">
          <Typography variant="subtitle2">Hypothetical heat scenario</Typography>
          <Typography variant="body2">
            {heat.scenario_id || 'named deposition scenario'}
            {heat.q_mev != null ? ` · ${Number(heat.q_mev).toFixed(1)} MeV` : ''}
          </Typography>
          <Typography variant="caption" color="text.secondary" display="block">
            {heat.note
              || 'Named 23.8 MeV helium-4 account. Not the selected-branch heat floor.'}
            {heat.peak_rate_needs_time_model
              ? ' A peak rate needs a time model before it can support a yield.'
              : ''}
          </Typography>
        </Box>

        {substitution.reason && (
          <Typography
            variant="caption"
            color="text.secondary"
            display="block"
            sx={{ mt: 1 }}
            data-testid="candidate-substitution-reason"
          >
            {substitution.reason}
          </Typography>
        )}
      </Paper>
    </Grid>
  );
}
