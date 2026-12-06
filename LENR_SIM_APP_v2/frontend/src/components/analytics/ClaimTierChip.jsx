/**
 * Shared claim-tier chip (optics only; never upgrades honesty locks).
 * Mirrors CLAIM_TIERS from theoryGovernance — no invented tiers.
 */
import React from 'react';
import { Chip } from '@mui/material';
import { CLAIM_TIERS } from '../../utils/theoryGovernance';

export default function ClaimTierChip({ tier, testId, sx }) {
  if (!tier) return null;
  const info = CLAIM_TIERS[tier];
  return (
    <Chip
      label={info?.label || String(tier).replace(/_/g, ' ')}
      title={info?.description || tier}
      color={info?.color || 'default'}
      size="small"
      variant="outlined"
      data-testid={testId}
      data-claim-tier={tier}
      sx={{ fontSize: '0.65rem', height: 18, ...sx }}
    />
  );
}
