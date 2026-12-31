/**
 * OpenQuestionsVirtualLab — when/how under named conditions and data.
 */
import React, { Suspense, lazy, useCallback, useState } from 'react';
import { Link as RouterLink } from 'react-router-dom';
import {
  Alert,
  Box,
  Chip,
  Divider,
  Link as MuiLink,
  Paper,
  Stack,
  Tab,
  Tabs,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  TextField,
  Tooltip,
  Typography,
  Button,
} from '@mui/material';
import MechanismPathDiagram from './MechanismPathDiagram';
import OpenQuestionsCharts from './OpenQuestionsCharts';
import OpenQuestionsWorkingHypothesis from './OpenQuestionsWorkingHypothesis';
import OpenQuestionsScenarioControls from './OpenQuestionsScenarioControls';
import TscClusterSceneUnavailable from './TscClusterSceneFallback';
import { CLAIM_TIERS } from '../../utils/theoryGovernance';
import { CLOSURE_SURFACE_LINKS } from '../../config/unifiedTheoryScienceEvidence';
import ResearchCrossLinks from '../research/ResearchCrossLinks';
import EngineMaturityBadge from '../EngineMaturityBadge';
import OpenQuestionsShortRows from './OpenQuestionsShortRows';
import { formatRouteModeLabel } from '../../utils/routeModeDisplay';
import OpenQuestionsLeanAffirmDetails from './OpenQuestionsLeanAffirmDetails';
import {
  driveDurationSummary,
  formatPhysicalSeconds,
  rateChannelUnavailable,
} from '../../utils/driveDurationDisplay';
import { NI_H_UNSUPPORTED_FIRST_RESULT } from '../../utils/review03ProgressiveDisclosure';

// three / @react-three ship in their own chunk; only load them when a WH with
// Dicke geometry is actually present. If that chunk fails to evaluate (e.g. the
// R3F reconciler rejects the installed React runtime) fall back to the same
// numbers as text instead of tripping the page-level error boundary.
const TscClusterScene = lazy(() =>
  import('./TscClusterScene').catch(() => ({ default: TscClusterSceneUnavailable })),
);

export const LOCAL_FALLBACK_OPEN_QUESTIONS = {
  schema: 'lenr-open-questions-v1',
  route_mode: 'local_fallback',
  rate_mode: 'two_body',
  determination: {
    status: 'INCONCLUSIVE',
    oracle_a: { note: 'local_fallback: Oracle A not evaluated.' },
    oracle_b: { note: 'UNAVAILABLE on local_fallback' },
    oracle_emp: { evaluated: false },
  },
  occurrence: { anchored: false, emp_gates: [] },
  when: {},
  how: {},
  emp_chips: [],
  lenr_proved: false,
  q_mev_gap: {
    id: 'EQ-OPEN-MEV-01',
    status: 'OPEN',
    claim_tier: 'speculative_exploratory',
    affirmative_underwrite: {
      ir_id: 'EQ-OPEN-AFFIRM-01',
      legacy_numeric_half_alone_not_eligible: true,
      requires_still_missing_witnesses: true,
      remainder_zero_alone_not_eligible: true,
      lenr_proved: false,
      eligible_is_caller_assertion: true,
      eligible_not_lab_evidence: true,
      provenance_hash_units_unbound: true,
      note:
        'Lean Q1AffirmativeUnderwrite: algebraic remainder=0 alone is not Eligible '
        + 'and is not an empirical equivalence band (F09); null/underflow/uncomputed '
        + '≠ measured residual=0. Eligible is a caller assertion ≠ lab evidence; '
        + 'provenance/hash/typed-units attestation remains unbound (FORM-IMPORT). '
        + 'Does not discharge.',
    },
  },
  q_radiation: {
    id: 'EQ-OPEN-RAD-01',
    status: 'OPEN',
    claim_tier: 'speculative_exploratory',
    affirmative_underwrite: {
      ir_id: 'EQ-OPEN-AFFIRM-01',
      legacy_numeric_half_alone_not_eligible: true,
      requires_still_missing_witnesses: true,
      ratio_alone_not_eligible: true,
      bare_ul_alone_not_eligible: true,
      lenr_proved: false,
      eligible_is_caller_assertion: true,
      eligible_not_lab_evidence: true,
      provenance_hash_units_unbound: true,
      note: 'Lean Q2AffirmativeUnderwrite: ratio-alone / bare UL not Eligible. Eligible is a caller assertion ≠ lab evidence; provenance/hash/typed-units attestation remains unbound (FORM-IMPORT). Does not discharge.',
    },
  },
  q_statistical: {
    id: 'EQ-OPEN-RATE-01',
    status: 'OPEN',
    claim_tier: 'speculative_exploratory',
    affirmative_underwrite: {
      ir_id: 'EQ-OPEN-AFFIRM-01',
      legacy_numeric_half_alone_not_eligible: true,
      requires_still_missing_witnesses: true,
      log_nonneg_alone_not_eligible: true,
      lenr_proved: false,
      eligible_is_caller_assertion: true,
      eligible_not_lab_evidence: true,
      provenance_hash_units_unbound: true,
      note:
        'Lean Q3AffirmativeUnderwrite: log≥0 alone is not Eligible (F05). '
        + 'Nonzero prediction ≠ detectability ≠ power/energy ≠ empirical inference; '
        + 'one expected event ≠ measurable rate (Poisson P(≥1)≈0.632 at mean 1). '
        + 'Eligible is a caller assertion ≠ lab evidence; provenance/hash/typed-units '
        + 'attestation remains unbound (FORM-IMPORT). Does not discharge.',
    },
  },
  q_electron_capture: {
    id: 'EQ-OPEN-EC-01',
    status: 'OPEN',
    claim_tier: 'speculative_exploratory',
    dimmed: true,
    occurrence_claimed: false,
    unmet_reason: 'No backend electron-capture threshold calculation is available in local fallback.',
    affirmative_underwrite: {
      ir_id: 'EQ-OPEN-AFFIRM-01',
      legacy_numeric_half_alone_not_eligible: true,
      requires_still_missing_witnesses: true,
      energy_alone_not_eligible: true,
      lenr_proved: false,
      eligible_is_caller_assertion: true,
      eligible_not_lab_evidence: true,
      provenance_hash_units_unbound: true,
      note: 'Lean Q4AffirmativeUnderwrite: E≥threshold alone is not Eligible. Eligible is a caller assertion ≠ lab evidence; provenance/hash/typed-units attestation remains unbound (FORM-IMPORT). Does not discharge.',
    },
  },
  q_integrated_yield: {
    id: 'EQ-OPEN-YIELD-01',
    status: 'OPEN',
    claim_tier: 'empirical_lenr_correlation',
    dimmed: true,
    occurrence_claimed: false,
    observed_integrated_he4_yield_atoms: null,
    observed_integrated_yield_note: 'No observed integrated yield was supplied.',
    affirmative_underwrite: {
      ir_id: 'EQ-OPEN-AFFIRM-01',
      legacy_numeric_half_alone_not_eligible: true,
      requires_still_missing_witnesses: true,
      remainder_zero_alone_not_eligible: true,
      lenr_proved: false,
      eligible_is_caller_assertion: true,
      eligible_not_lab_evidence: true,
      provenance_hash_units_unbound: true,
      note:
        'Lean Q5AffirmativeUnderwrite: algebraic ΔN=0 alone is not Eligible (F09). '
        + 'Exact bookkeeping zero ≠ empirical tolerance/equivalence band; '
        + 'null/underflow/uncomputed ≠ measured residual=0. Eligible is a caller '
        + 'assertion ≠ lab evidence; provenance/hash/typed-units attestation '
        + 'remains unbound (FORM-IMPORT). Does not discharge.',
    },
  },
  composition: { not_combinable: true, illegal_product: null },
  open_ids: [
    'EQ-OPEN-MEV-01',
    'EQ-OPEN-RAD-01',
    'EQ-OPEN-RATE-01',
    'EQ-OPEN-EC-01',
    'EQ-OPEN-YIELD-01',
  ],
};

function copyText(text) {
  if (typeof navigator !== 'undefined' && navigator.clipboard?.writeText) {
    navigator.clipboard.writeText(text);
  }
}

function LeanId({ id }) {
  const onCopy = useCallback(() => copyText(id), [id]);
  return (
    <Tooltip title="Copy Lean / IR id">
      <Chip
        label={id}
        size="small"
        variant="outlined"
        onClick={onCopy}
        sx={{ fontFamily: 'monospace' }}
      />
    </Tooltip>
  );
}

function TierChip({ tier }) {
  if (!tier) return null;
  const info = CLAIM_TIERS[tier];
  return (
    <Chip
      label={info?.label || tier}
      title={info?.description}
      color={info?.color || 'default'}
      size="small"
      variant="outlined"
    />
  );
}

function QuestionRow({ title, block, dimmed = false, children }) {
  if (!block) return null;
  const isOpenObligation = String(block.id || '').startsWith('EQ-OPEN-');
  const showObligationOpen = isOpenObligation && block.status && block.status !== 'OPEN';
  return (
    <Box sx={{ opacity: dimmed || block.dimmed ? 0.55 : 1, mb: 1.5 }}>
      <Stack direction="row" spacing={1} alignItems="center" flexWrap="wrap" useFlexGap>
        <Typography variant="subtitle2">{title}</Typography>
        <Chip label={block.status || 'OPEN'} size="small" color={block.status === 'OPEN' ? 'warning' : 'default'} />
        {showObligationOpen && (
          <Tooltip title="Negative determination for this mode only; the EQ-OPEN obligation is not closed.">
            <Chip
              label="obligation OPEN"
              size="small"
              color="warning"
              variant="outlined"
              data-testid={`obligation-open-${block.id}`}
            />
          </Tooltip>
        )}
        <TierChip tier={block.claim_tier} />
        {block.id && <LeanId id={block.id} />}
        {(block.lean_theorems || []).map((id) => (
          <LeanId key={id} id={id} />
        ))}
      </Stack>
      {children}
    </Box>
  );
}

function formatScientific(value) {
  const numeric = Number(value);
  return Number.isFinite(numeric) ? numeric.toExponential(2) : '—';
}

const Q4_ZERO_DEFICIT_FALLBACK_NOTE = (
  'A 0 MeV deficit follows from the assumed m*/mₑ scenario input, not a derived '
  + 'condensed-matter electron source; the stated 0.1 eV double-layer budget is still '
  + '~7.8e6× below 0.782 MeV (EQ-OPEN-EC-DEFICIT-01). EQ-OPEN-EC-01 stays OPEN.'
);

function ElectronCaptureDetails({ block }) {
  if (!block) return null;
  const threshold = Number(block.electron_capture_threshold_mev);
  const massInput = Number(block.mass_renormalization_input_mstar_over_me);
  const massThreshold = Number(block.mass_renormalization_threshold_mstar_over_me);
  const hasComputedThresholds = [threshold, massInput, massThreshold].every(Number.isFinite);

  return (
    <Box sx={{ mt: 0.75, pl: 1 }} data-testid="q4-computed-fields">
      {hasComputedThresholds && (
        <Typography variant="body2" color="text.secondary">
          Energy gate {threshold.toFixed(3)} MeV · m*/mₑ {massInput.toFixed(2)}
          {' / '}{massThreshold.toFixed(2)} required · mass gate{' '}
          {block.mass_renormalization_threshold_met ? 'met in scenario' : 'not met'}
        </Typography>
      )}
      {block.energy_deficit_mev != null && (
        <Typography variant="caption" color="text.secondary" display="block">
          Remaining energy deficit: {Number(block.energy_deficit_mev).toFixed(3)} MeV.
          {' '}Threshold status does not establish capture occurrence.
        </Typography>
      )}
      {block.energy_deficit_mev != null && Number(block.energy_deficit_mev) <= 0 && (
        <Typography
          variant="caption"
          color="text.secondary"
          display="block"
          data-testid="q4-zero-deficit-note"
        >
          {block.zero_deficit_note || Q4_ZERO_DEFICIT_FALLBACK_NOTE}
        </Typography>
      )}
      {block.unmet_reason && (
        <Typography variant="caption" color="text.secondary" display="block">
          Open because: {block.unmet_reason}
        </Typography>
      )}
    </Box>
  );
}

const Q5_ZERO_TOLERANCE_NOTE = (
  'Exact algebraic ΔN=0 is IR bookkeeping only — empirical acceptance needs a '
  + 'predeclared equivalence band with uncertainty (F09). Null, underflow, and '
  + 'uncomputed yield fields are not a measured residual of 0.'
);

function IntegratedYieldDetails({ block }) {
  if (!block) return null;
  const discrepancy = block.reported_integrated_yield_discrepancy;
  const band = discrepancy?.factor_band;
  const bandLabel = Array.isArray(band) && band.length === 2
    ? `${Number(band[0]).toExponential(0).replace('e+', 'e')}–${Number(band[1]).toExponential(0).replace('e+', 'e')}×`
    : null;
  const driveTimeLabel = block.yield_window_label || 'drive time';
  const driveTime = Number.isFinite(Number(block.active_duration_s))
    ? ` (${formatPhysicalSeconds(block.active_duration_s)})`
    : '';

  return (
    <Box sx={{ mt: 0.75, pl: 1 }} data-testid="q5-computed-fields">
      {block.expected_he4_rate_per_s != null ? (
        <Typography variant="body2" color="text.secondary">
          Expected He-4 from supplied excess power: {formatScientific(block.expected_he4_rate_per_s)} atoms/s active
          {' · '}{formatScientific(block.duty_adjusted_expected_he4_rate_per_s)} atoms/s duty-adjusted
          {' · '}{formatScientific(block.expected_integrated_he4_yield_atoms)} atoms over the {driveTimeLabel}{driveTime}
        </Typography>
      ) : (
        <Typography variant="body2" color="text.secondary">
          Expected He-4 rate unavailable until excess power is supplied.
        </Typography>
      )}
      {Number.isFinite(Number(block.active_duration_s)) && (
        <Typography variant="caption" color="text.secondary" display="block" data-testid="q5-drive-time-window">
          Integrated yield window: {driveTimeLabel}{driveTime}.
        </Typography>
      )}
      {bandLabel && (
        <Typography variant="caption" color="text.secondary" display="block">
          Reported / known integrated-yield shortfall: {bandLabel} lower than the Miles expectation.
        </Typography>
      )}
      {block.retention_time_resolved_caveat && (
        <Typography variant="caption" color="text.secondary" display="block">
          {block.retention_time_resolved_caveat}
        </Typography>
      )}
      {block.observed_integrated_he4_yield_atoms == null && block.observed_integrated_yield_note && (
        <Typography variant="caption" color="text.secondary" display="block">
          {block.observed_integrated_yield_note}
        </Typography>
      )}
      <Typography
        variant="caption"
        color="text.secondary"
        display="block"
        data-testid="q5-exact-zero-tolerance-note"
      >
        {block.exact_zero_tolerance_note || Q5_ZERO_TOLERANCE_NOTE}
      </Typography>
    </Box>
  );
}

function RateGateHonesty({ underwrite }) {
  return (
    <Box sx={{ mt: 0.75, pl: 1 }} data-testid="q3-rate-gate-split">
      <Typography variant="caption" color="text.secondary" display="block">
        Rate gates stay split (F05 / MATH-06): nonzero prediction ≠ detectability ≠
        power/energy ≠ empirical inference. log₁₀(N)≥0 / one expected event is
        nonzero-expectation bookkeeping only — at mean N=1, Poisson P(≥1)≈0.632
        before instrument losses; prefer residual / log-gap over pass/fail cosmetics.
      </Typography>
      {underwrite?.note && (
        <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.25 }}>
          EQ-OPEN-RATE-01 remains OPEN; lenr_proved stays false.
        </Typography>
      )}
    </Box>
  );
}

function OracleBPanel({ oracleB, mechanismPaths, viewMode }) {
  if (!oracleB?.hypotheses?.length) return null;

  if (viewMode === 'diagram') {
    const paths = mechanismPaths?.length
      ? mechanismPaths
      : oracleB.hypotheses.map((row) => ({ id: row.id, posterior: row.posterior }));
    return (
      <Box sx={{ mb: 2 }} data-testid="oracle-b-diagrams">
        <Typography variant="subtitle2" gutterBottom>Oracle B — mechanism path diagrams</Typography>
        <Stack spacing={2}>
          {paths.map((row) => (
            <MechanismPathDiagram
              key={row.id}
              pathId={row.id}
              diagramSpec={row.diagram_spec}
              posterior={row.posterior ?? 0}
            />
          ))}
        </Stack>
      </Box>
    );
  }

  return (
    <Box sx={{ mb: 2 }} data-testid="oracle-b-panel">
      <Typography variant="subtitle2" gutterBottom>Oracle B — mechanism paths</Typography>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 1 }}>
        Priors: {oracleB.priors_source || 'default_skeptical'}
        {oracleB.occurrence_anchored ? ' · occurrence anchored' : ''}
      </Typography>
      <Table size="small">
        <TableHead>
          <TableRow>
            <TableCell>Hypothesis</TableCell>
            <TableCell align="right">Posterior</TableCell>
            <TableCell align="right">log10 BF vs two_body</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {oracleB.hypotheses.map((row) => (
            <TableRow key={row.id}>
              <TableCell>{row.id}</TableCell>
              <TableCell align="right">{(row.posterior * 100).toFixed(1)}%</TableCell>
              <TableCell align="right">
                {Number(row.log10_bayes_vs_two_body).toFixed(2)}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </Box>
  );
}

function WhenHowRow({ occurrence, when, how }) {
  return (
    <Box sx={{ mb: 2 }} data-testid="when-how-row">
      {occurrence?.anchored && (
        <Chip
          label="Occurrence anchored (Miles EMP)"
          color="success"
          size="small"
          sx={{ mr: 1, mb: 1 }}
          data-testid="occurrence-anchored-chip"
        />
      )}
      {when?.heat_bound_verdict && (
        <Chip
          label={
            when.heat_bound_verdict === 'cannot_meet'
              ? 'Heat bound cannot meet target'
              : when.heat_bound_verdict === 'inconclusive'
                ? 'Heat bound inconclusive'
                : when.heat_bound_verdict === 'withheld'
                  ? 'Heat bound withheld'
                  : `Heat bound ${when.heat_bound_verdict}`
          }
          color={when.heat_bound_verdict === 'cannot_meet' ? 'warning' : 'default'}
          size="small"
          sx={{ mr: 1, mb: 1 }}
          data-testid="heat-bound-verdict-chip"
        />
      )}
      {!when?.heat_bound_verdict && when?.threshold_crossed != null && (
        <Chip
          label={when.threshold_crossed ? 'Rate floor crossed' : 'Rate floor not crossed'}
          color="default"
          size="small"
          sx={{ mr: 1, mb: 1 }}
          data-testid="rate-floor-chip"
        />
      )}
      {when?.stimulation_active && (
        <Chip label="Stimulation active" size="small" sx={{ mr: 1, mb: 1 }} />
      )}
      {when?.loading_ratio != null && (
        <Chip label={`loading ${when.loading_ratio}`} size="small" sx={{ mr: 1, mb: 1 }} />
      )}
      {how?.best_mechanism_path && (
        <Chip
          label={`path: ${how.best_mechanism_path}`}
          size="small"
          variant="outlined"
          sx={{ mr: 1, mb: 1 }}
        />
      )}
      {how?.fgr_parameters && (
        <Typography variant="caption" color="text.secondary" display="block">
          FGR: P_occ={String(how.fgr_parameters.P_occ ?? '—')}
          {' · '}Γ_tun={String(how.fgr_parameters.Gamma_tun ?? '—')}
          {' · '}active log10 N={
            how.fgr_parameters.log10_n_events ?? when?.active_mode_log10_n ?? 'basis not supplied'
          }
        </Typography>
      )}
      {when?.selected_q_mev != null && (
        <Typography variant="caption" color="text.secondary" display="block" data-testid="selected-branch-q">
          Selected-branch heat uses Q = {Number(when.selected_q_mev).toFixed(3)} MeV.
          {when.helium4_scenario_q_mev != null
            ? ` Named ${Number(when.helium4_scenario_q_mev).toFixed(1)} MeV helium-4 scenario is separate.`
            : ''}
        </Typography>
      )}
      {when?.heat_comparison_reason && (
        <Typography variant="caption" color="text.secondary" display="block" data-testid="heat-comparison-reason">
          {when.heat_comparison_reason}
        </Typography>
      )}
      {when?.R_mode_per_m3_s == null && when?.heat_bound_verdict === 'withheld' && (
        <Typography variant="caption" color="text.secondary" display="block" data-testid="heat-rate-unavailable">
          Selected rate unavailable. Heat comparison is withheld; this is not a computed zero.
        </Typography>
      )}
      {when?.nominal_volume_m3 != null && (
        <Typography variant="caption" color="text.secondary" display="block" data-testid="nominal-volume">
          Nominal volume used: {Number(when.nominal_volume_m3).toExponential(3)} m³.
        </Typography>
      )}
      {when?.heat_bound_verdict === 'inconclusive' && (
        <Typography variant="caption" color="text.secondary" display="block" data-testid="heat-bound-inconclusive">
          Selected-branch upper bound exceeds the target, so the bound is inconclusive.
        </Typography>
      )}
      {when?.peak_rate_needs_time_model && (
        <Typography variant="caption" color="text.secondary" display="block">
          A peak rate needs a time model before it can support a yield.
        </Typography>
      )}
    </Box>
  );
}

function NextMeasurementPanel({ items }) {
  if (!items?.length) return null;
  return (
    <Box sx={{ mb: 2 }} data-testid="next-measurement-ivg">
      <Typography variant="subtitle2" gutterBottom>Next measurement (IVG)</Typography>
      {items.map((row) => (
        <Typography key={row.observable} variant="body2">
          #{row.rank} {row.observable}: {row.rationale}
        </Typography>
      ))}
    </Box>
  );
}

function formatActiveN(events) {
  if (!events || events.status !== 'computed') return null;
  if (events.n_events == null) return null;
  return Number(events.n_events);
}

function PaperBenchmarkPanel({
  oq,
  basis,
  onBasisChange,
  onRecompute,
  simulationData,
  parameters,
}) {
  const paper = oq?.when?.paper_benchmark || oq?.q_statistical?.paper_benchmark || {};
  const paperLog = oq?.q_statistical?.n_events_log10_two_body
    ?? oq?.when?.two_body_reference_log10_n
    ?? -40;
  const events = oq?.when?.active_expected_events;
  const activeN = formatActiveN(events);
  const computed = events?.status === 'computed' && (activeN != null || events.log10_n_events != null);
  const unavailable = rateChannelUnavailable(simulationData)
    || (events?.status && !['computed', 'exact_zero', 'basis_not_supplied', 'withheld'].includes(events.status));
  const timeBasis = simulationData?.collapse_results?.time_basis || {};
  const durationLine = driveDurationSummary({
    numCycles: timeBasis.num_cycles ?? parameters?.numCycles ?? basis?.duration,
    frequencyKhz: parameters?.frequency
      ?? (timeBasis.drive_period_s ? 1e-3 / timeBasis.drive_period_s : null),
    simulatedDurationS: timeBasis.simulated_duration_s ?? oq?.when?.simulated_duration_s,
    dutyFraction: events?.duty_fraction,
  });
  const withheldCopy = unavailable
    ? (simulationData?.reaction_spec?.reaction_id === 'p(p,e+nu)d'
      || simulationData?.reaction_rate_engine?.rate?.reaction?.reaction_id === 'p(p,e+nu)d'
      ? NI_H_UNSUPPORTED_FIRST_RESULT
      : 'The selected channel has no computed rate. Event count and heat comparison are unavailable.')
    : 'Supply active volume, duty and drive cycles to estimate events for this run.';
  return (
    <Box sx={{ mb: 2 }} data-testid="paper-benchmark-panel">
      <Typography variant="subtitle2">Paper benchmark</Typography>
      <Typography variant="body2" data-testid="paper-benchmark-value">
        Paper benchmark log10 N_events = {paperLog}
        {paper.compact_sum ? ` (${paper.compact_sum})` : ' (23+12+5−80)'}.
        Fixed §5A.3 exposure. Not the active-run expected-event count.
        EQ-OPEN-RATE-01 stays OPEN.
      </Typography>
      {durationLine && (
        <Typography variant="body2" data-testid="drive-duration-summary">
          {durationLine}. Empirical yield stays unavailable.
        </Typography>
      )}
      {computed ? (
        <Typography variant="body2" data-testid="active-expected-events">
          {events.peak_rate_approximation
            ? 'If the peak rate persisted throughout the on-time. '
            : ''}
          Active expected events N = {activeN != null ? activeN : 'underflow'}
          {events.log10_n_events != null ? ` (log10 N = ${events.log10_n_events})` : ''}
          {events.volume_m3 != null ? `; V = ${events.volume_m3} m³` : ''}
          {events.time_s != null ? `; Δt = ${formatPhysicalSeconds(events.time_s) || `${events.time_s} s`}` : ''}
          {events.duty_fraction != null ? `; exposure d = ${events.duty_fraction}` : ''}
          . Formula: N = ∫ R dV dt, or R·V·Δt·d for a uniform on-state rate.
          {' '}Not an empirical yield.
        </Typography>
      ) : (
        <Typography variant="body2" data-testid="active-expected-events-withheld">
          {withheldCopy}
        </Typography>
      )}
      {onBasisChange && !unavailable && (
        <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap sx={{ mt: 1 }}>
          <TextField
            size="small"
            label="Active volume (m³)"
            value={basis?.volumeM3 ?? ''}
            onChange={(event) => onBasisChange({ ...basis, volumeM3: event.target.value })}
            inputProps={{ 'data-testid': 'active-volume-m3' }}
          />
          <TextField
            size="small"
            label="Exposure (duty 0–1)"
            value={basis?.dutyFraction ?? ''}
            onChange={(event) => onBasisChange({ ...basis, dutyFraction: event.target.value })}
            inputProps={{ 'data-testid': 'exposure-duty-fraction' }}
          />
          <TextField
            size="small"
            type="number"
            label="Drive cycles"
            value={basis?.duration ?? ''}
            onChange={(event) => onBasisChange({ ...basis, duration: event.target.value })}
            inputProps={{
              'data-testid': 'time-basis-duration',
              min: 1,
              max: 10,
              step: 1,
            }}
            error={Boolean(
              basis?.duration
              && !/^\s*\d+\s*$/.test(String(basis.duration)),
            )}
            helperText={
              basis?.duration && !/^\s*\d+\s*$/.test(String(basis.duration))
                ? 'Drive cycles must be a whole number from 1 to 10.'
                : 'Whole number from 1 to 10.'
            }
          />
          {onRecompute && (
            <Button size="small" variant="outlined" onClick={onRecompute} data-testid="recompute-expected-events">
              Recompute expected events
            </Button>
          )}
        </Stack>
      )}
    </Box>
  );
}

export default function OpenQuestionsVirtualLab({
  simulationData,
  openQuestions,
  eventBasis,
  onEventBasisChange,
  onRecomputeEvents,
  parameters,
}) {
  const [oracleView, setOracleView] = useState('table');
  const routeMode = simulationData?.validation?.route_mode;
  const raw = openQuestions || simulationData?.open_questions;
  const isFallback = routeMode === 'local_fallback' || raw?.route_mode === 'local_fallback';
  const oq = raw && Object.keys(raw).length
    ? raw
    : (isFallback ? LOCAL_FALLBACK_OPEN_QUESTIONS : null);
  if (!oq) return null;

  const status = oq.determination?.status || (isFallback ? 'INCONCLUSIVE' : 'OPEN');
  const empChips = isFallback ? [] : (oq.emp_chips || []);
  const illegal = oq.composition?.illegal_product;
  const tscLeak = oq.composition?.tsc_enhancement_can_scale_two_body;
  const wh = oq.working_hypothesis;

  return (
    <Paper sx={{ p: 2 }} variant="outlined" data-testid="open-questions-virtual-lab">
      <Typography variant="h6" gutterBottom>Open questions virtual lab</Typography>
      <OpenQuestionsShortRows />
      <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
        When and how under named conditions. EQ-OPEN stay OPEN. lenr_proved stays false.
      </Typography>
      <OpenQuestionsLeanAffirmDetails openQuestions={oq} />
      <ResearchCrossLinks current="open-questions" testId="open-questions-research-crosslinks" />
      <Stack
        direction="row"
        spacing={1}
        flexWrap="wrap"
        useFlexGap
        sx={{ mb: 1.5 }}
        data-testid="virtual-lab-lab-ask-links"
      >
        <MuiLink
          component={RouterLink}
          to={CLOSURE_SURFACE_LINKS.lab_experiments_route}
          variant="body2"
          data-testid="virtual-lab-lab-experiments-link"
        >
          Laboratory Experiments hub
        </MuiLink>
        <MuiLink
          component={RouterLink}
          to={CLOSURE_SURFACE_LINKS.lab_experiments_next_lab}
          variant="body2"
          data-testid="virtual-lab-next-lab-link"
        >
          NEXT_LAB checklist
        </MuiLink>
        <MuiLink
          component={RouterLink}
          to={CLOSURE_SURFACE_LINKS.docs_eq_open_runway}
          variant="body2"
          data-testid="virtual-lab-runway-link"
        >
          EQ-OPEN closure runway
        </MuiLink>
        <MuiLink
          component={RouterLink}
          to={CLOSURE_SURFACE_LINKS.lab_experiments_discharge}
          variant="body2"
          data-testid="virtual-lab-discharge-link"
        >
          Discharge walkthrough
        </MuiLink>
      </Stack>
      <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap sx={{ mb: 1.5 }}>
        <EngineMaturityBadge engineId="EQ-OPEN-MEV-01" />
        <EngineMaturityBadge engineId="EQ-OPEN-RATE-01" />
        <EngineMaturityBadge engineId="WH-ENP-01" />
      </Stack>

      <Alert
        severity={status === 'RATE_BUDGET_DOES_NOT_CLOSE' ? 'warning' : 'info'}
        sx={{ mb: 2 }}
      >
        <Typography variant="subtitle2">
          Oracle A / B status: {String(status).split('_').join(' ')}
        </Typography>
        {status === 'RATE_BUDGET_DOES_NOT_CLOSE' && (
          <Typography variant="body2">
            Two-body rate budget does not close under f ≤ 10^5.
            Paper benchmark log10 N_events = −40. Occurrence EMP is separate from this reference.
            Even a hypothetical log₁₀(N)≥0 / one expected event would not by itself
            establish detectability, watt-level energy, or empirical inference (F05).
          </Typography>
        )}
        {status === 'OCCURRENCE_ANCHORED_EMP' && (
          <Typography variant="body2">
            Miles-band heat–He anchors occurrence; mechanism path remains open.
          </Typography>
        )}
        {isFallback && (
          <Typography variant="body2">
            local_fallback: INCONCLUSIVE / UNAVAILABLE. No EMP chips.
          </Typography>
        )}
      </Alert>

      <PaperBenchmarkPanel
        oq={oq}
        basis={eventBasis}
        onBasisChange={onEventBasisChange}
        onRecompute={onRecomputeEvents}
        simulationData={simulationData}
        parameters={parameters}
      />

      <WhenHowRow occurrence={oq.occurrence} when={oq.when} how={oq.how} />

      <OpenQuestionsWorkingHypothesis workingHypothesis={oq.working_hypothesis} />
      {wh?.dicke && (
        <Suspense
          fallback={(
            <Typography variant="caption" color="text.secondary" display="block" sx={{ mb: 2 }}>
              Loading TSC cluster scene…
            </Typography>
          )}
        >
          <TscClusterScene
            dicke={wh.dicke}
            alphaStopping={wh.q1?.alpha_stopping}
            channels={wh.channels}
          />
        </Suspense>
      )}
      {wh?.id && (
        <OpenQuestionsScenarioControls q1={wh.q1} q2={wh.q2} q3={wh.q3} dicke={wh.dicke} />
      )}

      <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap sx={{ mb: 2 }}>
        {(oq.determination?.oracle_a?.lean_theorems || ['EQ-RATE-2B-NC-01']).map((id) => (
          <LeanId key={id} id={id} />
        ))}
        <TierChip tier="established_reference" />
      </Stack>

      <Box sx={{ mb: 2 }}>
        <Tabs value={oracleView} onChange={(_, value) => setOracleView(value)} sx={{ mb: 1 }}>
          <Tab label="Table" value="table" data-testid="oracle-b-tab-table" />
          <Tab label="Diagram" value="diagram" data-testid="oracle-b-tab-diagram" />
        </Tabs>
        <OracleBPanel
          oracleB={oq.determination?.oracle_b}
          mechanismPaths={oq.how?.mechanism_paths}
          viewMode={oracleView}
        />
      </Box>

      <NextMeasurementPanel items={oq.determination?.next_measurement} />

      <Divider sx={{ mb: 2 }} />
      <QuestionRow title="Q1 MeV energy gap" block={oq.q_mev_gap} />
      <QuestionRow title="Q2 Radiation suppression" block={oq.q_radiation} />
      <QuestionRow title="Q3 Statistical feasibility" block={oq.q_statistical}>
        <RateGateHonesty underwrite={oq.q_statistical?.affirmative_underwrite} />
        <Typography variant="caption" color="text.secondary" display="block" data-testid="q3-scenario-basis">
          Q3 uses the named 23.8 MeV helium-4 scenario
          {oq.when?.helium4_scenario_q_mev != null
            ? ` (Q = ${Number(oq.when.helium4_scenario_q_mev).toFixed(1)} MeV)`
            : ''}
          . That scenario is not the selected-branch heat ledger
          {oq.when?.duty_applied_once === false ? '' : ', and duty is not reapplied inside the Q3 scenario rate'}
          .
        </Typography>
      </QuestionRow>
      <QuestionRow title="Q4 Electron capture" block={oq.q_electron_capture} dimmed>
        <ElectronCaptureDetails block={oq.q_electron_capture} />
      </QuestionRow>
      <QuestionRow title="Q5 Integrated yield" block={oq.q_integrated_yield} dimmed>
        <IntegratedYieldDetails block={oq.q_integrated_yield} />
      </QuestionRow>

      <Typography variant="subtitle2" sx={{ mt: 2 }}>Composition (three engines, never multiplied)</Typography>
      <Typography variant="body2" color="text.secondary">
        Model: {formatRouteModeLabel(oq.route_mode || routeMode)} · not combinable
      </Typography>
      {illegal != null && (
        <Typography
          variant="body2"
          sx={{ textDecoration: 'line-through' }}
          color="error"
        >
          illegal product {Number(illegal).toExponential(0)} (not physical)
        </Typography>
      )}
      {tscLeak && (
        <Alert severity="warning" sx={{ mt: 1 }}>
          Takahashi TSC enhancement can scale two-body f_enh as a coherence-group
          rival. It is not trapped_state and must not multiply that rate.
        </Alert>
      )}

      {empChips.map((chip) => (
        <Chip
          key={chip.id}
          label={chip.label}
          size="small"
          sx={{ mr: 1, mt: 1 }}
          variant="outlined"
        />
      ))}

      <OpenQuestionsCharts openQuestions={oq} />
    </Paper>
  );
}
