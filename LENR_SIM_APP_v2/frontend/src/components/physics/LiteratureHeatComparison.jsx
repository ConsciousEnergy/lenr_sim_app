/**
 * Literature Q beside model watts for Miles / Kasagi / McKubre cells.
 * Labels only: model watts stay model watts. Not a fit, not proof.
 */
import React from 'react';
import { Alert, Box, Chip, Stack, Typography } from '@mui/material';
import ClaimTierChip from '../analytics/ClaimTierChip';
import {
  LITERATURE_HEAT_COMPARISON_FREEZE,
  associatedFamilies,
  rowsForFamilies,
} from '../analytics/literatureHeatComparisonFreeze';

function formatWatts(value) {
  if (!Number.isFinite(value)) return '—';
  const abs = Math.abs(value);
  if (abs !== 0 && (abs >= 1e4 || abs < 1e-3)) return `${value.toExponential(2)} W`;
  return `${value} W`;
}

function literatureQLabel(row) {
  if (row.miles_two_scales) {
    return `seed ${formatWatts(row.definition_scale_w)}; literature peak ${formatWatts(row.literature_peak_w)}`;
  }
  if (Number.isFinite(row.sigma_q_w)) {
    return `${formatWatts(row.literature_q_w)} ± ${row.sigma_q_w} W`;
  }
  const seedNote = row.q_is_seed_scale ? ' (seed-scale, not a measurement)' : '';
  return `${formatWatts(row.literature_q_w)}${seedNote}`;
}

export function resolveLiteratureHeatComparison({
  simulationData,
  literatureId,
  hostMaterial,
  reactant,
  radiant,
  heatingMode,
} = {}) {
  const stamp = simulationData?.analytics_transparency?.literature_heat_comparison
    || simulationData?.validation?.literature_heat_comparison
    || null;
  if (stamp && stamp.associated && Array.isArray(stamp.rows) && stamp.rows.length) {
    return stamp;
  }
  const families = associatedFamilies({
    literatureId:
      literatureId
      || stamp?.literature_id
      || simulationData?.literature_id,
    hostMaterial,
    reactant,
    radiant: Boolean(
      radiant
      || simulationData?.analytics_transparency?.heating_mode === 'radiant'
    ),
    heatingMode:
      heatingMode
      || simulationData?.validation?.heating_mode
      || simulationData?.analytics_transparency?.coupled_heat_he?.heating_mode,
  });
  const rows = rowsForFamilies(families);
  if (!rows.length) return null;
  return {
    ...LITERATURE_HEAT_COMPARISON_FREEZE,
    associated: true,
    families,
    rows,
    simulated_watts:
      stamp?.simulated_watts
      ?? simulationData?.observables?.excess_heat_watts
      ?? null,
  };
}

export function resolveModelWatts(simulationData, fallbackWatts) {
  const candidates = [
    fallbackWatts,
    simulationData?.observables?.excess_heat_watts,
    simulationData?.analytics_transparency?.literature_heat_comparison?.simulated_watts,
    simulationData?.validation?.literature_heat_comparison?.simulated_watts,
    simulationData?.observables_bridge?.excess_heat?.value,
    simulationData?.analytics_transparency?.coupled_heat_he?.excess_heat_watts,
    simulationData?.total_energy_watts,
  ];
  const found = candidates.find((value) => Number.isFinite(value));
  return found ?? null;
}

/**
 * @param {object} props
 * @param {object|null} [props.comparison]
 * @param {number|null} [props.modelWatts]
 * @param {boolean} [props.compact]
 * @param {string} [props.testIdPrefix]
 */
export default function LiteratureHeatComparison({
  comparison,
  modelWatts = null,
  compact = false,
  testIdPrefix = 'literature-heat-comparison',
}) {
  if (!comparison || !comparison.associated || !(comparison.rows || []).length) {
    return null;
  }
  const rows = comparison.rows;
  const watts = Number.isFinite(modelWatts)
    ? modelWatts
    : comparison.simulated_watts;

  return (
    <Box data-testid={testIdPrefix} sx={{ mt: compact ? 0.5 : 1 }}>
      {!compact && (
        <Typography variant="body2" data-testid={`${testIdPrefix}-model-watts`}>
          Model watts:{' '}
          <strong>
            {Number.isFinite(watts)
              ? formatWatts(watts)
              : 'not reported on this route'}
          </strong>
          {' '}
          (model_output, not laboratory watts)
        </Typography>
      )}
      {rows.map((row) => (
        <Box
          key={row.literature_id}
          data-testid={`${testIdPrefix}-row-${row.literature_id}`}
          sx={{ mt: 0.5 }}
        >
          <Typography
            variant={compact ? 'caption' : 'body2'}
            display="block"
            data-testid={`${testIdPrefix}-q-${row.literature_id}`}
          >
            {row.literature_id}: literature Q {literatureQLabel(row)}
          </Typography>
          <Stack direction="row" spacing={0.5} useFlexGap flexWrap="wrap" sx={{ mt: 0.25 }}>
            <Chip
              size="small"
              variant="outlined"
              label={`MoE: ${row.moe_provenance || 'untyped'}`}
              data-testid={`${testIdPrefix}-moe-${row.literature_id}`}
              sx={{ height: 18, fontSize: '0.6rem' }}
            />
            <Chip
              size="small"
              variant="outlined"
              label={`pairing: ${row.pairing_status}`}
              data-testid={`${testIdPrefix}-pairing-${row.literature_id}`}
              sx={{ height: 18, fontSize: '0.6rem' }}
            />
            {row.discovery_grade_calorimetry_pair && (
              <Chip
                size="small"
                color="info"
                variant="outlined"
                label="catalog-filter pair; point uncertainty and replication unconfirmed"
                data-testid={`${testIdPrefix}-kasagi-pair-${row.literature_id}`}
                sx={{ height: 18, fontSize: '0.6rem' }}
              />
            )}
            <ClaimTierChip
              tier="empirical_lenr_correlation"
              testId={`${testIdPrefix}-tier-${row.literature_id}`}
            />
          </Stack>
        </Box>
      ))}
      {!compact && (
        <Alert severity="info" sx={{ mt: 1, py: 0.5 }} data-testid={`${testIdPrefix}-honesty`}>
          <Typography variant="caption">
            {comparison.honesty || LITERATURE_HEAT_COMPARISON_FREEZE.honesty}
          </Typography>
        </Alert>
      )}
    </Box>
  );
}
