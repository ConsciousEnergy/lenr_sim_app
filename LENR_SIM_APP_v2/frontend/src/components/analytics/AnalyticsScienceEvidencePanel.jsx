/**
 * Analytics Overview → Unified Theory §5B science-evidence summary.
 * Read-only honesty panel; never claims LENR proof, EQ-OPEN closure, or ≥5σ discovery.
 * BDS-354 / gap-map P3: inline EQ-OPEN Affirmative / Falsification / Does-not-count
 * + cite-gated high-success-odds guidance (still OPEN; no fabricated σ_Q).
 * Live corpus MoE counts hydrate from GET /api/analytics/literature-corpus-moe-coverage
 * with SPA CORPUS_MOE_COVERAGE freeze as offline / honesty-fail fallback.
 */
import React, { useEffect, useState } from 'react';
import { Link as RouterLink } from 'react-router-dom';
import {
  Alert,
  AlertTitle,
  Chip,
  Link as MuiLink,
  Paper,
  Stack,
  Typography,
} from '@mui/material';
import {
  AVENUE_RANKING_SUMMARY,
  CAMPAIGN_EVIDENCE,
  CLOSURE_SURFACE_LINKS,
  CORPUS_MOE_COVERAGE,
  DISCOVERY_GRADE_BAR,
  EQ_OPEN_RUNWAY,
  FORMALIZATION_STATUS,
  OPEN_EQ_IDS,
  SCIENCE_EVIDENCE_HONESTY,
} from '../../config/unifiedTheoryScienceEvidence';
import DiscoveryGradeGapChecklist from '../science/DiscoveryGradeGapChecklist';
import EqOpenAvenueLinkage from '../science/EqOpenAvenueLinkage';
import { fetchLiteratureCorpusMoeCoverage } from './fetchLiteratureCorpusMoeCoverage';
import { CLAIM_TIERS } from '../../utils/theoryGovernance';

/** Claim-tier chip beside numeric MoE / S_heat claims (optics only). */
function ClaimTierChip({ tier, testId }) {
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
      sx={{ fontSize: '0.65rem', height: 18, mx: 0.25, verticalAlign: 'middle' }}
    />
  );
}

function freezeCorpusCoverage() {
  return DISCOVERY_GRADE_BAR.corpus_moe_coverage || CORPUS_MOE_COVERAGE;
}

export default function AnalyticsScienceEvidencePanel() {
  const [corpusCoverage, setCorpusCoverage] = useState(freezeCorpusCoverage);
  const [coverageSource, setCoverageSource] = useState('spa_freeze');

  useEffect(() => {
    const controller = new AbortController();
    let cancelled = false;
    fetchLiteratureCorpusMoeCoverage({ signal: controller.signal }).then((live) => {
      if (cancelled || !live) return;
      setCorpusCoverage({
        ...freezeCorpusCoverage(),
        ...live,
        // Keep SPA locked S_heat / refuse rows when live payload is counts-only.
        locked_s_heat: freezeCorpusCoverage().locked_s_heat,
        closes_eq_open: false,
        lenr_proved: false,
      });
      setCoverageSource('live_api');
    });
    return () => {
      cancelled = true;
      controller.abort();
    };
  }, []);

  return (
    <Paper sx={{ p: 2, mb: 2 }} data-testid="analytics-science-evidence-panel">
      <Typography variant="h6" gutterBottom>
        Unified Theory §5B — science evidence
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        Research pointers for campaign packs, avenue ranking, Lean formalization, and the
        EQ-OPEN closure runway. This panel summarizes Theory Paper section 5B for Analytics
        reviewers; live corpus MoE counts are read-only bookkeeping and never prove LENR.
      </Typography>

      <Alert severity="warning" sx={{ mb: 1.5 }} data-testid="analytics-5b-honesty">
        <AlertTitle>
          Honesty — <code>lenr_proved: false</code>
        </AlertTitle>
        <Typography variant="body2">{SCIENCE_EVIDENCE_HONESTY.disclaimer}</Typography>
        <Stack direction="row" spacing={0.5} useFlexGap flexWrap="wrap" sx={{ mt: 1 }}>
          <Chip label="lenr_proved: false" size="small" color="warning" variant="outlined" />
          <Chip
            label={SCIENCE_EVIDENCE_HONESTY.kind}
            size="small"
            variant="outlined"
            sx={{ fontFamily: 'monospace', fontSize: '0.65rem' }}
          />
          <Chip
            label={`≥${DISCOVERY_GRADE_BAR.sigma_threshold}σ discovery: ${DISCOVERY_GRADE_BAR.status}`}
            size="small"
            color="warning"
            variant="outlined"
            data-testid="analytics-5b-5sigma"
          />
          <Chip
            label="model Q ≠ literature Q"
            size="small"
            color="info"
            variant="outlined"
            title="Unified / pipeline watts are model_output only; cite-gated literature calorimetry stays on literature_reported MoE. Unified null on literature-positive cells ≠ measured residual=0."
            data-testid="analytics-5b-model-q-ne-lit"
          />
          <Chip
            label="letts off-protocol gated"
            size="small"
            variant="outlined"
            title="letts_laser gated off non-photonic regimes so laser watts cannot dominate radiant/electrolytic/resistive rankings."
            data-testid="analytics-5b-letts-gated"
          />
        </Stack>
        <Stack direction="row" spacing={0.5} useFlexGap flexWrap="wrap" sx={{ mt: 0.5 }}>
          {OPEN_EQ_IDS.map((id) => (
            <Chip
              key={id}
              label={`${id}: OPEN`}
              size="small"
              color="warning"
              variant="outlined"
              sx={{ fontFamily: 'monospace', fontSize: '0.6rem', height: 18 }}
            />
          ))}
        </Stack>
      </Alert>

      <Stack spacing={1} sx={{ mb: 1.5 }}>
        <Typography variant="body2">
          <strong>Campaign pack</strong> <code>{CAMPAIGN_EVIDENCE.preset}</code>:{' '}
          {CAMPAIGN_EVIDENCE.n_experiments} experiments / {CAMPAIGN_EVIDENCE.n_theory_runs}{' '}
          theory runs · UQ samples{' '}
          <code>{CAMPAIGN_EVIDENCE.uq_samples}</code> ({CAMPAIGN_EVIDENCE.hydro_label}).
          Literature: {CAMPAIGN_EVIDENCE.literature_anchor}.
        </Typography>
        <Stack direction="row" spacing={0.5} useFlexGap flexWrap="wrap" sx={{ mb: 0.5 }}>
          <Chip
            size="small"
            variant="outlined"
            label={`N=${CAMPAIGN_EVIDENCE.n_experiments}`}
            data-testid="analytics-5b-campaign-n"
          />
          <Chip
            size="small"
            variant="outlined"
            label={`UQ=${CAMPAIGN_EVIDENCE.uq_samples}`}
            data-testid="analytics-5b-uq-samples"
          />
          <Chip
            size="small"
            color="warning"
            variant="outlined"
            label={`MoE pairing: ${DISCOVERY_GRADE_BAR.moe_pairing_status}`}
            data-testid="analytics-5b-moe-pairing"
          />
        </Stack>
        <Typography
          variant="caption"
          color="text.secondary"
          display="block"
          data-testid="analytics-5b-densification-note"
        >
          {CAMPAIGN_EVIDENCE.densification_note}
        </Typography>
        <Typography
          variant="caption"
          color="text.secondary"
          display="block"
          data-testid="analytics-5b-emp-histogram-note"
        >
          Theory-score EMP histogram ≠ pack evidence (spec=
          {CAMPAIGN_EVIDENCE.claim_tier_histogram?.speculative_exploratory ?? 'n/a'}, EMP=
          {CAMPAIGN_EVIDENCE.claim_tier_histogram?.empirical_lenr_correlation ?? 'n/a'}).{' '}
          {CAMPAIGN_EVIDENCE.claim_tier_histogram_note}
        </Typography>
        <Typography variant="body2">
          <strong>Avenue ranking</strong>: <code>{AVENUE_RANKING_SUMMARY.kind}</code>,{' '}
          {AVENUE_RANKING_SUMMARY.avenues.length} stress avenues, claim tier{' '}
          <code>{AVENUE_RANKING_SUMMARY.claim_tier}</code> — lab-design aid, not a posterior.
        </Typography>
        <Typography variant="body2">
          <strong>Lean / formalization</strong>: {FORMALIZATION_STATUS.summary}
        </Typography>
        <Typography variant="body2">
          <strong>EQ-OPEN runway</strong>: status <code>{EQ_OPEN_RUNWAY.status}</code> —{' '}
          {EQ_OPEN_RUNWAY.note}{' '}
          <MuiLink
            component={RouterLink}
            to={CLOSURE_SURFACE_LINKS.docs_eq_open_runway}
            variant="body2"
            data-testid="analytics-5b-runway-doc-link"
          >
            Open runway criteria doc
          </MuiLink>
          .
        </Typography>
        <Alert
          severity="info"
          variant="outlined"
          sx={{ my: 0.5 }}
          data-testid="analytics-5b-high-success-odds"
        >
          <AlertTitle>High-success-odds path (honest)</AlertTitle>
          <Typography variant="body2">
            Cite-gated MoE pairing is exhausted at{' '}
            <code>
              {corpusCoverage.with_moe_pairing_verified}/
              {corpusCoverage.n_records}
            </code>{' '}
            (Kasagi NiCu + Ni only; locked S_heat{' '}
            <code>{corpusCoverage.locked_s_heat?.['kasagi-nicu-radiant-2026']}</code>{' '}
            <ClaimTierChip
              tier={
                corpusCoverage.kasagi_nicu_claim_tier ||
                CORPUS_MOE_COVERAGE.kasagi_nicu_claim_tier
              }
              testId="analytics-5b-claim-tier-kasagi-nicu-s-heat"
            />{' '}
            /{' '}
            <code>{corpusCoverage.locked_s_heat?.['kasagi-ni-radiant-2026']}</code>{' '}
            <ClaimTierChip
              tier={
                corpusCoverage.kasagi_ni_claim_tier ||
                CORPUS_MOE_COVERAGE.kasagi_ni_claim_tier
              }
              testId="analytics-5b-claim-tier-kasagi-ni-s-heat"
            />
            ). Soft chips stay <code>analytics_gates_clear</code> — never “≥5σ met”. Miles
            stays exploratory (S_heat=
            <code>{corpusCoverage.locked_s_heat?.['miles-1993']}</code>{' '}
            <ClaimTierChip
              tier={
                corpusCoverage.miles_claim_tier || CORPUS_MOE_COVERAGE.miles_claim_tier
              }
              testId="analytics-5b-claim-tier-miles-s-heat"
            />{' '}
            under instrument_precision / pairing unverified; JEAC ±0.04 ≠ discovery pair).
            Iwamura / Mizuno / Arata / Celani stay{' '}
            <code>REFUSE_FABRICATED_SIGMA_Q</code>. Campaign model-output σ_Q=
            <code>{CORPUS_MOE_COVERAGE.campaign_model_output_sigma_Q_W}</code>{' '}
            <ClaimTierChip
              tier={
                CORPUS_MOE_COVERAGE.campaign_model_output_claim_tier ||
                'speculative_exploratory'
              }
              testId="analytics-5b-claim-tier-campaign-sigma-q"
            />{' '}
            is not literature MoE. Remaining high-P(success) software levers are runway criteria UX
            + densified <code>NEXT_LAB_MOE_TARGETS</code> acceptance / corpus-gap / DAQ maps
            — not inventing σ_Q. Lab MoE under those asks still leaves every EQ-OPEN{' '}
            <strong>OPEN</strong> and <code>lenr_proved: false</code> until governed
            discharge + sign-off.
          </Typography>
        </Alert>
        <Typography variant="body2" color="text.secondary">
          ≥5σ heat criterion <code>{DISCOVERY_GRADE_BAR.heat_formula}</code> (BDS-302). Campaign
          History rows and Relevance Map overlays are model outputs; they do not satisfy
          discovery-grade closure.
        </Typography>
        <Typography variant="body2" color="text.secondary" data-testid="analytics-5b-discovery-gap">
          {DISCOVERY_GRADE_BAR.gap_note}
        </Typography>
        <Stack direction="row" spacing={0.5} useFlexGap flexWrap="wrap" sx={{ mb: 0.5 }}>
          <Chip
            size="small"
            variant="outlined"
            color={coverageSource === 'live_api' ? 'success' : 'default'}
            label={`MoE coverage source: ${coverageSource}`}
            data-testid="analytics-5b-moe-coverage-source"
            sx={{ fontFamily: 'monospace', fontSize: '0.65rem' }}
          />
        </Stack>
        <Typography
          variant="body2"
          color="text.secondary"
          data-testid="analytics-5b-moe-coverage"
        >
          Corpus MoE coverage:{' '}
          {corpusCoverage.with_sigma_q}/
          {corpusCoverage.n_records} σ_Q ·{' '}
          {corpusCoverage.with_literature_reported_cite_gated}/
          {corpusCoverage.n_records} literature_reported ·{' '}
          {corpusCoverage.with_moe_pairing_verified}/
          {corpusCoverage.n_records} pairing verified ·{' '}
          {corpusCoverage.discovery_grade_eligible_count}/
          {corpusCoverage.n_records} analytics discovery
          {' '}(
          {(corpusCoverage.discovery_grade_eligible_ids || []).join(
            ', ',
          )}
          ) — closes_eq_open=<code>false</code>, lenr_proved=<code>false</code>. Soft chip
          language stays <code>analytics_gates_clear</code>, never “≥5σ met”. Publishable
          MoE pairs <code>exhausted</code> at{' '}
          <code>
            {corpusCoverage.with_moe_pairing_verified}/{corpusCoverage.n_records}
          </code>{' '}
          — refuse fabricated σ_Q. Analytics eligibility ≠ EQ-OPEN /{' '}
          <code>lenr_proved</code>.
        </Typography>
        <Typography
          variant="body2"
          color="text.secondary"
          data-testid="analytics-5b-history-envelope-note"
        >
          History / export rows now carry <code>discovery_grade_gap</code> and{' '}
          <code>honest_closure</code> envelopes from the API. Row chips stay{' '}
          <code>not_met</code> for honest closure even when an analytics discovery flag clears —
          they never set <code>lenr_proved</code> or close EQ-OPEN-*.
        </Typography>
      </Stack>

      <DiscoveryGradeGapChecklist
        testIdPrefix="analytics-5b-gap"
        corpusMoeCoverage={corpusCoverage}
        coverageSource={coverageSource}
      />

      <EqOpenAvenueLinkage testIdPrefix="analytics-5b-linkage" density="compact" />

      <Stack direction="row" spacing={1} useFlexGap flexWrap="wrap" sx={{ mt: 1.5 }}>
        <MuiLink
          component={RouterLink}
          to={CLOSURE_SURFACE_LINKS.lab_experiments_route}
          variant="body2"
          data-testid="analytics-5b-lab-experiments-link"
        >
          Laboratory Experiments hub
        </MuiLink>
        <MuiLink
          component={RouterLink}
          to={CLOSURE_SURFACE_LINKS.lab_experiments_next_lab}
          variant="body2"
          data-testid="analytics-5b-next-lab-hub-link"
        >
          NEXT_LAB checklist
        </MuiLink>
        <MuiLink
          component={RouterLink}
          to="/theory-paper"
          variant="body2"
          data-testid="analytics-5b-theory-paper-link"
        >
          Theory Paper §5B
        </MuiLink>
        <MuiLink
          component={RouterLink}
          to={CLOSURE_SURFACE_LINKS.docs_eq_open_runway}
          variant="body2"
          data-testid="analytics-5b-runway-footer-link"
        >
          EQ-OPEN closure runway
        </MuiLink>
        <MuiLink
          component={RouterLink}
          to={CLOSURE_SURFACE_LINKS.virtual_lab_route}
          variant="body2"
          data-testid="analytics-5b-virtual-lab-link"
        >
          Open Questions Virtual Lab
        </MuiLink>
        <MuiLink component={RouterLink} to="/docs/issue-ledger" variant="body2">
          Issue ledger
        </MuiLink>
        <MuiLink component={RouterLink} to="/docs/testable-predictions" variant="body2">
          Testable predictions
        </MuiLink>
        <MuiLink
          component={RouterLink}
          to="/docs/reviewer-packets"
          variant="body2"
          data-testid="analytics-5b-reviewer-packets-link"
        >
          Paper packets A–E
        </MuiLink>
        <MuiLink
          component={RouterLink}
          to="/docs/researcher-review-pack"
          variant="body2"
          data-testid="analytics-5b-researcher-pack-link"
        >
          Researcher pack / CLI hydrate
        </MuiLink>
      </Stack>
    </Paper>
  );
}
