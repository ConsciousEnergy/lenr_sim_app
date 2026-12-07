/**
 * AFFIRM Eligible honesty chips — bookkeeping only (EQ-OPEN-AFFIRM-01).
 * Eligible ≠ OPEN closed; still_missing required; lenr_proved stays false.
 */
import React from 'react';
import { Box, Chip, Stack, Tooltip, Typography } from '@mui/material';

export const AFFIRM_ELIGIBLE_BANNER =
  'AFFIRM Eligible is Lean/IR bookkeeping only — Eligible ≠ OPEN closed; '
  + 'still_missing witnesses required; lenr_proved stays false.';

/**
 * @param {object} props
 * @param {object|null|undefined} props.underwrite — block.affirmative_underwrite
 * @param {string} [props.questionId] — EQ-OPEN-* id for testids
 */
export default function AffirmativeUnderwriteHonesty({ underwrite, questionId }) {
  if (!underwrite || typeof underwrite !== 'object') return null;

  const irId = underwrite.ir_id || 'EQ-OPEN-AFFIRM-01';
  const requiresStillMissing = underwrite.requires_still_missing_witnesses !== false;
  const lenrProvedFalse = underwrite.lenr_proved !== true;
  const legacyHalfAlone = underwrite.legacy_numeric_half_alone_not_eligible === true;
  const aloneKeys = [
    ['remainder_zero_alone_not_eligible', 'remainder=0 alone ⇏ Eligible'],
    ['ratio_alone_not_eligible', 'ratio alone ⇏ Eligible'],
    ['bare_ul_alone_not_eligible', 'bare UL alone ⇏ Eligible'],
    ['log_nonneg_alone_not_eligible', 'log≥0 alone ⇏ Eligible'],
    ['energy_alone_not_eligible', 'E≥threshold alone ⇏ Eligible'],
  ].filter(([key]) => underwrite[key] === true);

  const testPrefix = questionId
    ? `affirm-underwrite-${questionId}`
    : 'affirm-underwrite';

  return (
    <Box sx={{ mt: 0.75, pl: 1 }} data-testid={testPrefix}>
      <Stack direction="row" spacing={0.75} flexWrap="wrap" useFlexGap sx={{ mb: 0.5 }}>
        <Tooltip title={AFFIRM_ELIGIBLE_BANNER}>
          <Chip
            label="AFFIRM Eligible = bookkeeping"
            size="small"
            color="info"
            variant="outlined"
            data-testid={`${testPrefix}-bookkeeping`}
          />
        </Tooltip>
        <Tooltip title="Constructive/Decidable Eligible does not discharge any EQ-OPEN-* obligation.">
          <Chip
            label="Eligible ≠ OPEN closed"
            size="small"
            color="warning"
            variant="outlined"
            data-testid={`${testPrefix}-ne-open`}
          />
        </Tooltip>
        {requiresStillMissing && (
          <Chip
            label="still_missing required"
            size="small"
            variant="outlined"
            data-testid={`${testPrefix}-still-missing`}
          />
        )}
        {lenrProvedFalse && (
          <Chip
            label="lenr_proved: false"
            size="small"
            variant="outlined"
            data-testid={`${testPrefix}-lenr-proved`}
          />
        )}
        {legacyHalfAlone && (
          <Chip
            label="legacy half alone ⇏ Eligible"
            size="small"
            variant="outlined"
            data-testid={`${testPrefix}-legacy-half`}
          />
        )}
        {aloneKeys.map(([, label]) => (
          <Chip
            key={label}
            label={label}
            size="small"
            variant="outlined"
          />
        ))}
        <Chip
          label={irId}
          size="small"
          variant="outlined"
          sx={{ fontFamily: 'monospace' }}
          data-testid={`${testPrefix}-ir`}
        />
      </Stack>
      {underwrite.note && (
        <Typography
          variant="caption"
          color="text.secondary"
          display="block"
          data-testid={`${testPrefix}-note`}
        >
          {underwrite.note}
        </Typography>
      )}
    </Box>
  );
}
