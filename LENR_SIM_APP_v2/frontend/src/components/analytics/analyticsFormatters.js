/**
 * Shared Analytics formatters and small helpers (scientific Analytics page).
 * No API contract changes — display helpers only.
 */

export const CHART_COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042'];

export const SOURCE_CHIP = {
  simulation_campaign: { label: 'Campaign', color: 'info', variant: 'outlined' },
  auto_persist: { label: 'Auto', color: 'secondary', variant: 'outlined' },
};

export function experimentSourceChip(row) {
  if (row.isBaseline) {
    return { label: 'Baseline', color: 'primary', variant: 'filled', title: row.source || 'Published Research' };
  }
  const mapped = SOURCE_CHIP[row.source];
  if (mapped) {
    return { ...mapped, title: row.source };
  }
  return { label: 'User', color: 'default', variant: 'outlined', title: row.source || 'User Simulation' };
}

export const UNCALIBRATED_SCALING_IDS = new Set([
  'iwamura_transmutation',
  'swartz_nanor',
  'hagelstein_phonon',
  'non_equilibrium_thermo',
]);

export function isUncalibratedScore(theoryId, score) {
  if (theoryId && UNCALIBRATED_SCALING_IDS.has(theoryId)) return true;
  if (score && typeof score === 'object') {
    if (score.scoring_status === 'uncalibrated_not_scored') return true;
    if (score.empirical_scoring === false) return true;
  }
  return false;
}

export function formatAssociationScore(value, theoryIdOrScore) {
  const theoryId = typeof theoryIdOrScore === 'string' ? theoryIdOrScore : null;
  const score = theoryIdOrScore && typeof theoryIdOrScore === 'object' ? theoryIdOrScore : null;
  if (isUncalibratedScore(theoryId, score)) return 'not scored';
  if (score && isUncalibratedScore(score.theory_id, score)) return 'not scored';
  return formatAssociation(value);
}

export function scoresFromOverlay(overlay) {
  const scores = {};
  Object.entries(overlay?.per_theory || {}).forEach(([tid, rec]) => {
    const uncalibrated = isUncalibratedScore(tid, rec);
    const finalScore = uncalibrated ? 0 : (rec.mean_final_score ?? rec.mean_score ?? 0);
    scores[tid] = {
      final_score: finalScore,
      scoring_status: uncalibrated
        ? 'uncalibrated_not_scored'
        : (rec.scoring_status || 'scored'),
      empirical_scoring: !uncalibrated,
      physical_consistency: rec.mean_physical_consistency ?? 0,
      experimental_agreement: rec.mean_experimental_agreement ?? 0,
      parameter_sensitivity: rec.mean_parameter_sensitivity ?? 0,
      parameter_sensitivity_status:
        rec.mean_parameter_sensitivity_status || 'not_computed',
      cross_theory_agreement: rec.mean_cross_theory_agreement ?? 0,
      observables_completeness: rec.mean_observables_completeness ?? 0,
      n: rec.n ?? rec.n_runs,
      ci_lo: rec.ci_lo,
      ci_hi: rec.ci_hi,
      spread_lo: rec.spread_lo ?? rec.ci_lo,
      spread_hi: rec.spread_hi ?? rec.ci_hi,
      interval_kind: rec.interval_kind || 'spread_across_runs',
      ci_method: rec.ci_method,
      score_formula: rec.score_formula || overlay.score_formula,
      claim_tier: rec.claim_tier,
    };
  });
  return scores;
}

export function formatAssociation(score) {
  if (!Number.isFinite(score)) return '—';
  return `${(score * 100).toFixed(0)}%`;
}

export const ENHANCEMENT_CEILING = 1e5;

export function isEnhancementCapped(factor, saturated) {
  if (saturated) return true;
  return Number.isFinite(factor) && factor >= ENHANCEMENT_CEILING * (1 - 1e-9);
}

export function formatEnhancement(factor, saturated, log10Raw) {
  if (isEnhancementCapped(factor, saturated)) {
    const rawHint = Number.isFinite(log10Raw)
      ? ` Uncapped log10 ≈ ${Number(log10Raw).toFixed(2)}.`
      : '';
    return {
      capped: true,
      label: '≥1e5 (capped)',
      title: `Governance ceiling 1e5, not a physical prediction.${rawHint}`,
    };
  }
  if (!Number.isFinite(factor)) {
    return { capped: false, label: '—', title: '' };
  }
  return { capped: false, label: `${factor.toFixed(2)}×`, title: '' };
}

export function formatEnergyKev(value) {
  if (!Number.isFinite(value)) return '—';
  return value.toFixed(3);
}

export function formatPowerWatts(value) {
  if (!Number.isFinite(value)) return '—';
  const abs = Math.abs(value);
  if (abs !== 0 && (abs >= 1e4 || abs < 1e-3)) return value.toExponential(2);
  return Number(value.toPrecision(4)).toString();
}

export function formatCi(lo, hi) {
  if (!Number.isFinite(lo) || !Number.isFinite(hi)) return null;
  return `${(lo * 100).toFixed(0)}–${(hi * 100).toFixed(0)}%`;
}

export function formatSensitivity(score) {
  if (score?.parameter_sensitivity_status === 'not_computed') {
    return 'Sens: not computed';
  }
  const value = score?.parameter_sensitivity;
  if (!Number.isFinite(value)) return 'Sens: not computed';
  return `Sens: ${(value * 100).toFixed(0)}%`;
}

export function formatRunSpread(lo, hi) {
  const range = formatCi(lo, hi);
  if (!range) return null;
  return `Spread ${range}`;
}

function typedReactionRate(exp) {
  return exp?.results?.quantity_results?.quantities?.reaction_rate || null;
}

export function formatFusionRate(exp) {
  const typed = typedReactionRate(exp);
  const status = typed?.status || exp?.fusion_rate_status || exp?.fusionRateStatus || null;
  const value = typed ? typed.value : (exp?.fusion_rate ?? exp?.fusionRate);
  const log10 = typed?.log10_value ?? exp?.fusion_rate_log10 ?? exp?.fusionRateLog10;

  if (status === 'underflow') {
    return Number.isFinite(log10)
      ? `underflow (log10 ${Number(log10).toFixed(2)})`
      : 'underflow';
  }
  if (status === 'exact_zero') {
    return '0';
  }
  if (status && status !== 'finite') {
    return 'unavailable';
  }
  if (value === 0) {
    return '0';
  }
  if (value == null || value === '') {
    return 'unavailable';
  }
  const numeric = Number(value);
  if (!Number.isFinite(numeric)) {
    return 'unavailable';
  }
  return numeric.toExponential(2);
}
