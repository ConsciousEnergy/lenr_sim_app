import React from 'react';
import { Alert, Box, Button, CircularProgress, Typography } from '@mui/material';
import ClaimTierChip from '../analytics/ClaimTierChip';
import {
  canRequestRpKmComparison,
  formatIntegralRatio,
  formatModelExtrema,
  formatValidity,
  hasRpKmComparison,
  RP_KM_HONESTY,
} from '../../utils/rpKmComparison';

function ModelRow({ testId, label, report }) {
  return (
    <Box data-testid={testId}>
      <Typography variant="body2">
        {label} matched-input resolved extrema:{' '}
        <strong>{formatModelExtrema(report)}</strong>
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block">
        Resolved validity: {formatValidity(report?.validity)}
      </Typography>
    </Box>
  );
}

export default function RpKmComparisonPanel({
  simulationData,
  onRequestComparison,
  isComparing = false,
  comparisonError = '',
  showRequest = true,
  testIdPrefix = '',
}) {
  const tid = (id) => (testIdPrefix ? `${testIdPrefix}${id}` : id);
  const comparison = simulationData?.dynamics_comparison;
  const hasComparison = hasRpKmComparison(simulationData);
  const canRequest = Boolean(onRequestComparison) && canRequestRpKmComparison(simulationData);

  if (!hasComparison && !showRequest) return null;
  if (!hasComparison && !canRequest && !comparisonError) return null;

  const switchInfo = comparison?.solver_switch;
  const ratio = comparison?.synchronized_rate_timeline?.km_over_rp_integral_ratio;

  return (
    <Box sx={{ mt: 1.5, display: 'grid', gap: 1 }} data-testid={tid('rp-km-comparison')}>
      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1, alignItems: 'center' }}>
        <Typography variant="subtitle2">Rayleigh–Plesset vs Keller–Miksis</Typography>
        <ClaimTierChip tier="speculative_exploratory" testId={tid('rp-km-claim-tier')} />
      </Box>
      {showRequest && canRequest && !hasComparison && (
        <>
          <Typography variant="caption" color="text.secondary">
            Opt-in diagnostic after this result. Adds several seconds. Production
            solver stays the default. KM wall-term and zero-drive studies stay engine-only.
          </Typography>
          <Button
            variant="outlined"
            size="small"
            onClick={onRequestComparison}
            disabled={isComparing}
            startIcon={isComparing ? <CircularProgress size={16} /> : null}
            data-testid={tid('rp-km-compare-button')}
            sx={{ justifySelf: 'start' }}
          >
            {isComparing
              ? 'Comparing RP and KM…'
              : 'Compare Rayleigh–Plesset and Keller–Miksis'}
          </Button>
        </>
      )}
      {comparisonError && (
        <Alert severity="warning" data-testid={tid('rp-km-comparison-error')}>
          {comparisonError} The production first result is unchanged.
        </Alert>
      )}
      {hasComparison && (
        <>
          <Typography variant="caption" color="text.secondary" data-testid={tid('rp-km-inputs-identical')}>
            Inputs identical: {comparison.inputs_identical ? 'yes' : 'no'}. Only
            bubble_dynamics_mode differs.
          </Typography>
          <ModelRow
            testId={tid('rp-km-rp-extrema')}
            label="Rayleigh–Plesset"
            report={comparison.models.rayleigh_plesset}
          />
          <ModelRow
            testId={tid('rp-km-km-extrema')}
            label="Keller–Miksis"
            report={comparison.models.keller_miksis}
          />
          <Typography variant="body2" data-testid={tid('rp-km-auto-switch')}>
            RP→KM auto-switch (Mach ≥ {switchInfo?.threshold_peak_mach ?? 0.3}):{' '}
            engine RP Mach {switchInfo?.rp_engine_peak_mach ?? 'n/a'}{' '}
            {switchInfo?.switches_on_engine_value ? 'would switch' : 'does not switch'};
            resolved RP Mach {switchInfo?.rp_resolved_peak_mach ?? 'n/a'}{' '}
            {switchInfo?.switches_on_resolved_value ? 'would switch' : 'does not switch'}.
            Decision stable: {switchInfo?.decision_stable ? 'yes' : 'no'}.
          </Typography>
          <Typography variant="body2" data-testid={tid('rp-km-integral-ratio')}>
            KM/RP enhancement-integral ratio: <strong>{formatIntegralRatio(ratio)}</strong>
            . Relative exposure on a base rate, not an event count or predicted yield.
          </Typography>
          <Alert severity="info" data-testid={tid('rp-km-honesty')}>
            {RP_KM_HONESTY}
          </Alert>
        </>
      )}
    </Box>
  );
}
