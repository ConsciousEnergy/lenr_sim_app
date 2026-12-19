/**
 * RateUncertaintyAudit.tsx — Review 03 P1-07 audit lines under a rate interval:
 * draw counts, the prior-only interval beside a weighted one with its effective
 * sample size and incompatible-data flag, and the input / log-rate correlation
 * screen (labelled as such: these scores are not Sobol indices).
 */

import React from 'react';
import { Box, Chip, Typography } from '@mui/material';
import { formatLog10, formatRate } from '../../utils/rateUncertainty';

type Quantiles<T> = { p05: T; p25: T; p50: T; p75: T; p95: T };

export interface UQAuditFields {
  interval_kind?: string;
  counts?: {
    attempted?: number;
    valid?: number;
    excluded?: number;
    out_of_domain?: number | null;
  };
  prior_credible_interval?: Quantiles<number>;
  prior_log10_credible_interval?: Quantiles<number | null>;
  likelihood?: {
    status?: string;
    reason?: string;
    effective_sample_size?: number;
    incompatible_data?: boolean;
  };
  log_rate_correlation?: { scores?: Record<string, number> };
  sensitivity?: Record<string, number>;
}

const CAPTION_SX = { display: 'block' } as const;

const CountsLine: React.FC<{ counts: NonNullable<UQAuditFields['counts']> }> = ({ counts }) => {
  const domain =
    counts.out_of_domain === null || counts.out_of_domain === undefined
      ? 'domain not checked for this model'
      : `${counts.out_of_domain} outside the declared domain (kept)`;
  return (
    <Typography variant="caption" color="text.secondary" sx={CAPTION_SX} data-testid="uq-counts">
      Draws: {counts.valid ?? '—'} valid of {counts.attempted ?? '—'} attempted ({counts.excluded ?? 0} excluded;{' '}
      {domain})
    </Typography>
  );
};

const LikelihoodLines: React.FC<{ uq: UQAuditFields }> = ({ uq }) => {
  const like = uq.likelihood;
  if (!like || like.status === 'not_supplied') return null;
  if (like.status === 'invalid_band') {
    return (
      <Typography variant="caption" color="text.secondary" sx={CAPTION_SX} data-testid="uq-likelihood">
        Experimental band not used: {like.reason}
      </Typography>
    );
  }
  const prior = uq.prior_credible_interval;
  const priorLog = uq.prior_log10_credible_interval;
  const ess = like.effective_sample_size;
  return (
    <Box data-testid="uq-likelihood">
      {like.incompatible_data ? (
        <Typography variant="caption" color="warning.main" sx={CAPTION_SX}>
          Band incompatible with the prior draws: the interval above is prior-only
        </Typography>
      ) : (
        prior && (
          <Typography variant="caption" color="text.secondary" sx={CAPTION_SX}>
            Prior-only 90% interval: {formatRate(prior.p05)} &ndash; {formatRate(prior.p95)} (log₁₀{' '}
            {formatLog10(priorLog?.p05)} &ndash; {formatLog10(priorLog?.p95)})
          </Typography>
        )
      )}
      {typeof ess === 'number' && (
        <Typography variant="caption" color="text.secondary" sx={CAPTION_SX}>
          Effective sample size {ess.toFixed(1)}
        </Typography>
      )}
    </Box>
  );
};

const RateUncertaintyAudit: React.FC<{ uq: UQAuditFields }> = ({ uq }) => {
  const scores = uq.log_rate_correlation?.scores ?? uq.sensitivity;
  return (
    <>
      {uq.counts && <CountsLine counts={uq.counts} />}
      <LikelihoodLines uq={uq} />
      {scores && Object.keys(scores).length > 0 && (
        <Box sx={{ mt: 0.5 }} data-testid="uq-correlation">
          <Typography variant="caption" color="text.secondary">
            Inputs most correlated with log₁₀ rate (not Sobol indices):
          </Typography>{' '}
          {Object.entries(scores)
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
  );
};

export default RateUncertaintyAudit;
