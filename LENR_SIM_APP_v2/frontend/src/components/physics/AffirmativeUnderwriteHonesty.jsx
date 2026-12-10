/**
 * AFFIRM Eligible honesty chips — bookkeeping only (EQ-OPEN-AFFIRM-01).
 * Eligible ≠ OPEN closed; Eligible = caller assertion ≠ lab evidence;
 * provenance/hash/typed-units attestation unbound; lenr_proved stays false.
 */
import React from 'react';
import { Box, Chip, Stack, Tooltip, Typography } from '@mui/material';

export const AFFIRM_ELIGIBLE_BANNER =
  'AFFIRM Eligible is Lean/IR bookkeeping only — Eligible ≠ OPEN closed; '
  + 'Eligible = caller assertion ≠ lab evidence; '
  + 'Eligible provenance/hash/typed-units remain unbound; '
  + 'FORM-IMPORT attest path (ImportSource + signed digest) is separate '
  + 'and authenticates assertion/provenance only (≠ physical correctness); '
  + 'still_missing witnesses required; lenr_proved stays false.';

export const AFFIRM_ELIGIBLE_CALLER_ASSERTION_TOOLTIP =
  'Eligible Bool flags are caller assertions shaped like IR still_missing — '
  + 'not verified laboratory evidence, calibration, or signed review.';

export const AFFIRM_ELIGIBLE_PROVENANCE_TOOLTIP =
  'Eligible does not bind source hashes, typed SI units, or calibration. '
  + 'FORM-IMPORT may verify artifact digest + trusted signer for provenance '
  + 'only — never physical correctness, never EQ-OPEN discharge.';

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
  // F13 residual: Eligible is always a caller assertion on AFFIRM surfaces.
  const isCallerAssertion = underwrite.eligible_is_caller_assertion !== false;
  const notLabEvidence = underwrite.eligible_not_lab_evidence !== false;
  const provenanceUnbound = underwrite.provenance_hash_units_unbound !== false;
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
        {isCallerAssertion && notLabEvidence && (
          <Tooltip title={AFFIRM_ELIGIBLE_CALLER_ASSERTION_TOOLTIP}>
            <Chip
              label="Eligible = caller assertion ≠ lab evidence"
              size="small"
              color="warning"
              variant="outlined"
              data-testid={`${testPrefix}-caller-assertion`}
            />
          </Tooltip>
        )}
        {provenanceUnbound && (
          <Tooltip title={AFFIRM_ELIGIBLE_PROVENANCE_TOOLTIP}>
            <Chip
              label="provenance/hash/units unbound"
              size="small"
              variant="outlined"
              data-testid={`${testPrefix}-provenance-unbound`}
            />
          </Tooltip>
        )}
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
