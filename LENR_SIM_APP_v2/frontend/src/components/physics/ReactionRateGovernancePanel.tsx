/**
 * ReactionRateGovernancePanel.tsx
 *
 * Surfaces the backend `reaction_rate_engine` block (see
 * api/routes/unified_simulation.py) with explicit claim-tier governance so the
 * UI never overstates evidence:
 *   - selectable rate mode (two_body / trapped_state / three_body) + claim-tier chip
 *   - reaction-rate credible / predictive interval (p05..p95) when UQ was run
 *   - typed rate_status (Review 03 P0-02): a channel that was not computed is
 *     labelled as such instead of showing its placeholder zero as an estimate
 *   - model ID and log10 rate (Review 03 P0-01); an interval is shown under the
 *     point only when it carries the point's model ID, and an exploratory
 *     scenario for a different model is shown separately
 *   - KG-RP harmonic-locking diagnostics (Phase 6) when provided
 *   - per-result citation keys
 *
 * Claim-tier labels/colours come from the shared governance source of truth
 * (utils/theoryGovernance.ts), so this panel stays in sync with the backend
 * scoring module and the governance glossary.
 */

import React from 'react';
import { Box, Typography, Chip, Divider, Tooltip, Stack } from '@mui/material';
import ScienceIcon from '@mui/icons-material/Science';
import { CLAIM_TIERS, ClaimTier } from '../../utils/theoryGovernance';
import { describeUncertaintyUnavailable, isRateIntervalForPoint } from '../../utils/rateUncertainty';

type Quantiles<T> = { p05: T; p25: T; p50: T; p75: T; p95: T };

export interface RateResult {
  rate_per_m3_s: number;
  mode: string;
  claim_tier: ClaimTier;
  collective_factor: number;
  references?: string[];
  notes?: string;
  rate_status?: string;
  reaction?: { reaction_id?: string };
  model_id?: string;
  model?: { scenario_class?: string };
  provenance?: { log10_rate_per_m3_s?: number | null; rate_value_status?: string };
}

export interface UQSummary {
  median?: number;
  mean?: number;
  credible_interval?: Quantiles<number>;
  log10_credible_interval?: Quantiles<number | null>;
  interval_kind?: string;
  n_samples?: number;
  seed?: number;
  status?: string;
  reason?: string;
  sensitivity?: Record<string, number>;
  references?: string[];
  model_id?: string;
  scenario_id?: string;
  scenario?: { label?: string };
  claim_tier?: ClaimTier;
  point_outside_prior_support?: string[];
}

export interface KGRPDiagnostics {
  locking_ratio: number;
  nearest_integer_harmonic: number;
  detuning: number;
  is_locked: boolean;
  compression_invariant: number;
  mach_invariant: number;
  claim_tier?: ClaimTier;
  inputs?: {
    drive_frequency_hz: number;
    simulated_duration_s: number;
    sound_speed_m_s: number;
    sample_count: number;
  };
}

export interface ReactionRateEngineBlock {
  rate?: RateResult;
  bare_reference?: RateResult;
  uncertainty?: UQSummary;
  exploratory_uncertainty?: UQSummary;
  kgrp?: KGRPDiagnostics;
  shell_pairing_branching?: { claim_tier?: ClaimTier };
}

interface Props {
  block?: ReactionRateEngineBlock | null;
  kgrp?: KGRPDiagnostics | null;
  onOpenGlossary?: (anchor: 'claim') => void;
}

const fmt = (x: number | undefined): string => {
  if (x === undefined || x === null || !Number.isFinite(x)) return '—';
  if (x === 0) return '0';
  return x.toExponential(2);
};

const fmtLog = (x: number | null | undefined): string =>
  typeof x === 'number' && Number.isFinite(x) ? x.toFixed(1) : '—';

const MODEL_ID_SX = { display: 'block', fontFamily: 'monospace', overflowWrap: 'anywhere' } as const;

const SCENARIO_CLASS_LABEL: Record<string, string> = {
  bare_reference: 'bare reference',
  enhanced_scenario: 'enhanced scenario',
  speculative_mode: 'speculative mode',
};

const ClaimTierChip: React.FC<{ tier?: ClaimTier; onClick?: () => void }> = ({ tier, onClick }) => {
  const info = tier ? CLAIM_TIERS[tier] : undefined;
  if (!info) return null;
  return (
    <Tooltip title={info.description}>
      <Chip
        label={info.label}
        size="small"
        color={info.color}
        variant="outlined"
        onClick={onClick}
        aria-label={`Claim tier: ${info.label}`}
        sx={{ fontSize: '0.65rem', height: 20 }}
      />
    </Tooltip>
  );
};

const IntervalLines: React.FC<{ uq: UQSummary }> = ({ uq }) => {
  const ci = uq.credible_interval;
  const logCi = uq.log10_credible_interval;
  return (
    <>
      {ci && (
        <Typography variant="body2">
          90% interval: <strong>{fmt(ci.p05)}</strong> &ndash; <strong>{fmt(ci.p95)}</strong>{' '}
          (median {fmt(ci.p50)})
        </Typography>
      )}
      {logCi && (
        <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
          log₁₀ 90% interval: {fmtLog(logCi.p05)} &ndash; {fmtLog(logCi.p95)} (median {fmtLog(logCi.p50)})
        </Typography>
      )}
    </>
  );
};

const ExploratoryScenario: React.FC<{ uq: UQSummary }> = ({ uq }) => (
  <Box data-testid="exploratory-uncertainty">
    <Divider sx={{ my: 1 }} />
    <Stack direction="row" alignItems="center" spacing={1} sx={{ mb: 0.5 }}>
      <Typography variant="caption" color="text.secondary" sx={{ flex: 1 }}>
        {uq.status === 'rejected'
          ? `Exploratory scenario rejected (${uq.reason}): ${uq.scenario?.label ?? uq.scenario_id}`
          : `Exploratory scenario, different model from the point: ${uq.scenario?.label ?? uq.scenario_id}`}
      </Typography>
      <ClaimTierChip tier={uq.claim_tier ?? 'speculative_exploratory'} />
    </Stack>
    {uq.status !== 'rejected' && <IntervalLines uq={uq} />}
    {uq.model_id && (
      <Typography variant="caption" color="text.secondary" sx={MODEL_ID_SX}>
        {uq.model_id}
      </Typography>
    )}
  </Box>
);

const ReactionRateGovernancePanel: React.FC<Props> = ({ block, kgrp, onOpenGlossary }) => {
  const rate = block?.rate;
  const uq = block?.uncertainty;
  const diagnostics = kgrp ?? block?.kgrp ?? null;

  if (!rate) {
    return (
      <Box role="region" aria-label="Reaction rate engine" sx={{ p: 2 }}>
        <Typography variant="body2" color="text.secondary">
          No reaction-rate engine output for this run. Enable a rate mode (and
          optionally uncertainty quantification) to see governed rate estimates.
        </Typography>
      </Box>
    );
  }

  const exploratory = block?.exploratory_uncertainty;
  const intervalForPoint = isRateIntervalForPoint(rate, uq);
  const intervalWithheld = Boolean(uq?.credible_interval) && !intervalForPoint;
  const isComputed = !rate.rate_status || rate.rate_status === 'computed';
  const log10Rate = rate.provenance?.log10_rate_per_m3_s;
  const underflows = rate.provenance?.rate_value_status === 'underflow';
  const scenarioClass = rate.model?.scenario_class;

  return (
    <Box role="region" aria-label="Reaction rate engine with governance" sx={{ p: 2 }}>
      <Stack direction="row" alignItems="center" spacing={1} sx={{ mb: 1 }}>
        <ScienceIcon color="primary" fontSize="small" />
        <Typography variant="subtitle2" sx={{ flex: 1 }}>
          Reaction rate &mdash; {rate.mode}
        </Typography>
        <ClaimTierChip tier={rate.claim_tier} onClick={() => onOpenGlossary?.('claim')} />
      </Stack>

      {isComputed ? (
        <Typography variant="body2">
          Point estimate: <strong>{fmt(rate.rate_per_m3_s)}</strong> reactions·m⁻³·s⁻¹
          {scenarioClass && ` (${SCENARIO_CLASS_LABEL[scenarioClass] ?? scenarioClass})`}
        </Typography>
      ) : (
        <Typography variant="body2" data-testid="rate-not-computed">
          Rate not computed: <strong>{rate.rate_status}</strong> for{' '}
          {rate.reaction?.reaction_id ?? 'the loaded isotope'}
        </Typography>
      )}
      {isComputed && underflows && (
        <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }} data-testid="rate-underflow">
          Below double precision: log₁₀ rate = {fmtLog(log10Rate)}
        </Typography>
      )}
      {rate.model_id && (
        <Typography variant="caption" color="text.secondary" sx={MODEL_ID_SX}>
          {rate.model_id}
        </Typography>
      )}
      {uq?.status === 'unavailable' && (
        <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
          {describeUncertaintyUnavailable(uq.reason)}
        </Typography>
      )}
      {intervalWithheld && (
        <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }} data-testid="interval-withheld">
          Interval withheld: its model ID does not match the point&apos;s
        </Typography>
      )}
      {rate.collective_factor > 1 && (
        <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
          Coherent collective factor: ×{fmt(rate.collective_factor)} (model assumption)
        </Typography>
      )}

      {intervalForPoint && uq && (
        <>
          <Divider sx={{ my: 1 }} />
          <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 0.5 }}>
            {uq.interval_kind === 'posterior_credible'
              ? 'Posterior credible interval'
              : 'Prior predictive interval'}{' '}
            ({uq.n_samples} Sobol samples, seed {uq.seed})
            {uq.scenario?.label && ` — ${uq.scenario.label}`}
          </Typography>
          <IntervalLines uq={uq} />
          {uq.point_outside_prior_support && uq.point_outside_prior_support.length > 0 && (
            <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }} data-testid="point-outside-support">
              The point&apos;s {uq.point_outside_prior_support.join(', ')} lies outside this scenario&apos;s
              prior support, so the interval need not contain the point
            </Typography>
          )}
          {uq.sensitivity && Object.keys(uq.sensitivity).length > 0 && (
            <Box sx={{ mt: 0.5 }}>
              <Typography variant="caption" color="text.secondary">
                Dominant uncertainty drivers:
              </Typography>{' '}
              {Object.entries(uq.sensitivity)
                .sort((a, b) => b[1] - a[1])
                .slice(0, 2)
                .map(([k, v]) => (
                  <Chip
                    key={k}
                    label={`${k} ${(v * 100).toFixed(0)}%`}
                    size="small"
                    variant="outlined"
                    sx={{ fontSize: '0.6rem', height: 18, mr: 0.5 }}
                  />
                ))}
            </Box>
          )}
        </>
      )}

      {exploratory && <ExploratoryScenario uq={exploratory} />}

      {diagnostics && (
        <>
          <Divider sx={{ my: 1 }} />
          <Stack direction="row" alignItems="center" spacing={1} sx={{ mb: 0.5 }}>
            <Typography variant="caption" color="text.secondary" sx={{ flex: 1 }}>
              KG-RP harmonic locking (separate scenario)
            </Typography>
            <ClaimTierChip tier={diagnostics.claim_tier ?? 'speculative_exploratory'} />
          </Stack>
          <Typography variant="body2">
            {diagnostics.is_locked
              ? `Locked ${diagnostics.nearest_integer_harmonic}:1 (detuning ${diagnostics.detuning.toFixed(3)})`
              : `Unlocked (detuning ${diagnostics.detuning.toFixed(3)})`}
          </Typography>
          <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
            Compression ×{fmt(diagnostics.compression_invariant)}, Mach {diagnostics.mach_invariant.toFixed(2)}{' '}
            (from {diagnostics.inputs?.sample_count ?? 'decimated'} timeline samples; not the main solver&apos;s extrema)
          </Typography>
          {diagnostics.inputs && (
            <Typography variant="caption" color="text.secondary" sx={{ display: 'block' }}>
              Inputs: drive {(diagnostics.inputs.drive_frequency_hz / 1e3).toFixed(1)} kHz over{' '}
              {(diagnostics.inputs.simulated_duration_s * 1e6).toFixed(1)} µs simulated, c ={' '}
              {diagnostics.inputs.sound_speed_m_s.toFixed(0)} m/s
            </Typography>
          )}
        </>
      )}

      {rate.references && rate.references.length > 0 && (
        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 1 }}>
          Refs: {rate.references.join(', ')}
        </Typography>
      )}
      {rate.notes && (
        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 0.5, fontStyle: 'italic' }}>
          {rate.notes}
        </Typography>
      )}
    </Box>
  );
};

export default ReactionRateGovernancePanel;
