/**
 * ENG-01/02 heat-bridge honesty chips.
 * Labels only: model Q ≠ literature Q; unified null ≠ measured residual;
 * letts off-protocol gated. Never invents heat or closes EQ-OPEN.
 */
import React from 'react';
import { Alert, Box, Chip, Stack, Tooltip, Typography } from '@mui/material';

export const MODEL_Q_NE_LITERATURE_Q =
  'model Q ≠ literature Q — unified / pipeline watts are model_output only; '
  + 'cite-gated literature calorimetry stays on literature_reported MoE rows.';

export const UNIFIED_NULL_BANNER =
  'unified observables ≈ 0 on unbridged / volumetric path (incl. literature-'
  + 'positive Miles/Kasagi-class cells) is an algebraic or uncomputed null — '
  + 'not a measured residual=0 and not literature Q.';

export const LETTS_OFF_PROTOCOL_BANNER =
  'letts_laser is gated off non-photonic regimes so off-protocol laser watts '
  + 'cannot dominate radiant / electrolytic / resistive rankings.';

/**
 * Resolve honesty flags from observables_bridge / analytics_transparency.
 * @param {object|null|undefined} observablesBridge
 * @param {object|null|undefined} [analyticsTransparency]
 */
export function resolveHeatBridgeHonesty(observablesBridge, analyticsTransparency) {
  const coupled =
    (observablesBridge && typeof observablesBridge === 'object'
      ? observablesBridge.coupled_heat_he
      : null)
    || (analyticsTransparency && typeof analyticsTransparency === 'object'
      ? analyticsTransparency.coupled_heat_he
      : null)
    || {};
  const labels =
    coupled.honesty_labels
    || (analyticsTransparency && analyticsTransparency.heat_bridge_honesty)
    || {};
  const excess =
    observablesBridge?.excess_heat?.value
    ?? coupled.excess_heat_watts
    ?? analyticsTransparency?.excess_heat_watts
    ?? null;
  const unifiedNull =
    labels.unified_null_not_literature_residual
    ?? coupled.unified_null_not_literature_residual
    ?? (typeof excess === 'number' && Math.abs(excess) < 1e-12);
  const lettsGated =
    labels.letts_off_protocol_dominance_gated
    ?? coupled.letts_off_protocol_dominance_gated
    ?? coupled.letts_gated_off_non_laser
    ?? false;
  const literaturePositiveNull =
    labels.unified_null_on_literature_positive_cells
    ?? coupled.unified_null_on_literature_positive_cells
    ?? (Boolean(unifiedNull) && coupled.bridged === false);

  return {
    present: Boolean(
      observablesBridge
      || analyticsTransparency?.heat_bridge_honesty
      || coupled.honesty_class
      || coupled.model_q_ne_literature_q,
    ),
    modelQNeLiteratureQ:
      labels.model_q_ne_literature_q
      ?? coupled.model_q_ne_literature_q
      ?? analyticsTransparency?.model_q_ne_literature_q
      ?? true,
    unifiedNull: Boolean(unifiedNull),
    literaturePositiveNull: Boolean(literaturePositiveNull),
    lettsGated: Boolean(lettsGated),
    lenrProvedFalse:
      (labels.lenr_proved !== true)
      && (coupled.lenr_proved !== true)
      && (analyticsTransparency?.lenr_proved !== true),
    note: coupled.note || null,
  };
}

/**
 * @param {object} props
 * @param {object|null|undefined} [props.observablesBridge]
 * @param {object|null|undefined} [props.analyticsTransparency]
 * @param {string} [props.testIdPrefix]
 */
export default function HeatBridgeHonestyChips({
  observablesBridge,
  analyticsTransparency,
  testIdPrefix = 'heat-bridge-honesty',
}) {
  const honesty = resolveHeatBridgeHonesty(observablesBridge, analyticsTransparency);
  if (!honesty.present) return null;

  return (
    <Box data-testid={testIdPrefix} sx={{ mb: 1.5 }}>
      {(honesty.unifiedNull || honesty.literaturePositiveNull) && (
        <Alert
          severity="info"
          sx={{ mb: 1, py: 0.5 }}
          data-testid={`${testIdPrefix}-null-alert`}
        >
          <Typography variant="caption">{UNIFIED_NULL_BANNER}</Typography>
        </Alert>
      )}
      <Stack direction="row" spacing={0.5} useFlexGap flexWrap="wrap" alignItems="center">
        <Typography variant="caption" color="text.secondary">
          Heat/He honesty:
        </Typography>
        {honesty.modelQNeLiteratureQ && (
          <Tooltip title={MODEL_Q_NE_LITERATURE_Q}>
            <Chip
              size="small"
              color="info"
              variant="outlined"
              label="model Q ≠ literature Q"
              data-testid={`${testIdPrefix}-model-q`}
              sx={{ height: 20, fontSize: '0.65rem' }}
            />
          </Tooltip>
        )}
        {honesty.literaturePositiveNull && (
          <Tooltip title={UNIFIED_NULL_BANNER}>
            <Chip
              size="small"
              color="warning"
              variant="outlined"
              label="unified null ≠ literature residual"
              data-testid={`${testIdPrefix}-lit-null`}
              sx={{ height: 20, fontSize: '0.65rem' }}
            />
          </Tooltip>
        )}
        {!honesty.literaturePositiveNull && honesty.unifiedNull && (
          <Tooltip title={UNIFIED_NULL_BANNER}>
            <Chip
              size="small"
              color="warning"
              variant="outlined"
              label="unified null ≠ measured 0"
              data-testid={`${testIdPrefix}-null`}
              sx={{ height: 20, fontSize: '0.65rem' }}
            />
          </Tooltip>
        )}
        {honesty.lettsGated && (
          <Tooltip title={LETTS_OFF_PROTOCOL_BANNER}>
            <Chip
              size="small"
              variant="outlined"
              label="letts off-protocol gated"
              data-testid={`${testIdPrefix}-letts`}
              sx={{ height: 20, fontSize: '0.65rem' }}
            />
          </Tooltip>
        )}
        {honesty.lenrProvedFalse && (
          <Chip
            size="small"
            variant="outlined"
            label="lenr_proved: false"
            data-testid={`${testIdPrefix}-lenr-proved`}
            sx={{ height: 20, fontSize: '0.65rem' }}
          />
        )}
        <Chip
          size="small"
          variant="outlined"
          label="EQ-OPEN stay OPEN"
          data-testid={`${testIdPrefix}-eq-open`}
          sx={{ height: 20, fontSize: '0.65rem' }}
        />
      </Stack>
      {honesty.note && (
        <Typography
          variant="caption"
          color="text.secondary"
          sx={{ display: 'block', mt: 0.5 }}
          data-testid={`${testIdPrefix}-note`}
        >
          {honesty.note}
        </Typography>
      )}
    </Box>
  );
}
