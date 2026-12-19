/**
 * Review 03 P2 — Paper benchmark — Takahashi TSC.
 * 2-D Langevin plots, both face rules, Q_tsc input, required-rate calculator.
 * No default Q_tsc. Recorded Langevin misses stay labelled as misses.
 */
import React, { useEffect, useMemo, useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Chip,
  FormControl,
  FormControlLabel,
  FormLabel,
  Grid,
  Paper,
  Radio,
  RadioGroup,
  Stack,
  TextField,
  Typography,
} from '@mui/material';
import { api } from '../../api/client';
import ClaimTierChip from '../analytics/ClaimTierChip';
import TscLangevin2DPlots from '../visualization/TscLangevin2DPlots';
import TscPaperBenchmarkMissTable from './TscPaperBenchmarkMissTable';
import {
  epsilonIsReady,
  etaIsReady,
  formatSci,
  qTscIsReady,
  sinkIsReady,
} from '../../utils/tscPaperBenchmarkFormat';

const GET_URL = '/api/physics/takahashi-tsc-paper-benchmark';

export default function TscPaperBenchmarkPanel() {
  const [payload, setPayload] = useState(null);
  const [loadError, setLoadError] = useState('');
  const [forceMode, setForceMode] = useState('listing_faithful');
  const [qTsc, setQTsc] = useState('');
  const [eta, setEta] = useState('');
  const [powerW, setPowerW] = useState('');
  const [epsilon, setEpsilon] = useState('');
  const [sink, setSink] = useState('');
  const [formation, setFormation] = useState(null);
  const [required, setRequired] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    api.get(GET_URL)
      .then((data) => {
        if (cancelled) return;
        setPayload(data);
        setForceMode(data.default_force_mode || 'listing_faithful');
        setFormation(data.formation || null);
      })
      .catch((err) => {
        if (!cancelled) setLoadError(err.message || 'Could not load the TSC paper benchmark');
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const faces = payload?.trajectories?.[forceMode] || {};
  const canForm = qTscIsReady(qTsc) && etaIsReady(eta);
  const canRequired = (
    powerW !== ''
    && Number(powerW) >= 0
    && epsilonIsReady(epsilon)
    && etaIsReady(eta)
    && sinkIsReady(sink)
  );
  const listingChip = forceMode === 'listing_faithful'
    ? payload?.listing_faithful_chip
    : null;
  const chips = useMemo(() => payload?.chips || [], [payload]);

  const onFormation = async () => {
    setError('');
    try {
      const data = await api.post(`${GET_URL}/formation`, {
        q_tsc_m3_s: qTscIsReady(qTsc) ? Number(qTsc) : null,
        per_cluster_yield: etaIsReady(eta) ? Number(eta) : null,
      });
      setFormation(data);
    } catch (err) {
      setError(err.message || 'Formation request failed');
    }
  };

  const onRequired = async () => {
    setError('');
    setRequired(null);
    if (!canRequired) {
      setError('Enter P, deposited fraction ε, η and a named sink. None of these has a default.');
      return;
    }
    try {
      const data = await api.post(`${GET_URL}/required-rate`, {
        power_W: Number(powerW),
        deposited_fraction: Number(epsilon),
        energy_momentum_sink: sink.trim(),
        per_cluster_yield: Number(eta),
      });
      setRequired(data);
    } catch (err) {
      setError(err.message || 'Required-rate request failed');
    }
  };

  if (loadError) {
    return <Alert severity="error" data-testid="tsc-paper-benchmark-load-error">{loadError}</Alert>;
  }
  if (!payload) {
    return (
      <Typography data-testid="tsc-paper-benchmark-loading" role="status">
        Loading paper benchmark…
      </Typography>
    );
  }

  return (
    <Paper elevation={2} sx={{ p: { xs: 2, md: 3 } }} data-testid="tsc-paper-benchmark-panel">
      <Stack direction="row" spacing={1} useFlexGap flexWrap="wrap" sx={{ mb: 1 }}>
        {chips.map((chip, index) => (
          <Chip
            key={chip}
            size="small"
            color="warning"
            variant="outlined"
            label={chip}
            data-testid={`tsc-honesty-chip-${index}`}
            sx={{
              maxWidth: '100%',
              height: 'auto',
              '& .MuiChip-label': { whiteSpace: 'normal', lineHeight: 1.3, py: 0.35 },
            }}
          />
        ))}
        {listingChip ? (
          <Chip
            size="small"
            variant="outlined"
            label={listingChip}
            data-testid="tsc-listing-chip"
            sx={{
              maxWidth: '100%',
              height: 'auto',
              '& .MuiChip-label': { whiteSpace: 'normal', lineHeight: 1.3, py: 0.35 },
            }}
          />
        ) : null}
        <ClaimTierChip tier={payload.claim_tier} testId="tsc-claim-tier" />
        <Chip size="small" variant="outlined" label="lenr_proved: false" />
      </Stack>
      <Typography variant="h5" component="h1" sx={{ fontWeight: 700, mb: 1 }}>
        Paper benchmark — Takahashi TSC
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        Deterministic Langevin trajectories and EQPET barrier comparisons from the published
        listings. These figures are paper model estimates. DDL2 end-state reproduction stays parked.
      </Typography>

      <FormControl sx={{ mb: 2 }}>
        <FormLabel id="tsc-force-mode-label">Force mode</FormLabel>
        <RadioGroup
          row
          aria-labelledby="tsc-force-mode-label"
          value={forceMode}
          onChange={(event) => setForceMode(event.target.value)}
          data-testid="tsc-force-mode"
        >
          <FormControlLabel value="listing_faithful" control={<Radio />} label="listing_faithful — as published" />
          <FormControlLabel value="gradient_consistent" control={<Radio />} label="gradient_consistent — analytic derivative" />
        </RadioGroup>
      </FormControl>

      <Grid container spacing={2} sx={{ mb: 2 }} data-testid="tsc-face-rules">
        <Grid item xs={12} md={6}>
          <TscLangevin2DPlots face={faces.old} testIdPrefix="tsc-face-old" />
        </Grid>
        <Grid item xs={12} md={6}>
          <TscLangevin2DPlots face={faces.new} testIdPrefix="tsc-face-new" />
        </Grid>
      </Grid>

      <Alert severity="warning" sx={{ mb: 2 }} data-testid="tsc-land-policy">
        {payload.langevin?.land_policy}
      </Alert>

      <TscPaperBenchmarkMissTable
        title="Langevin comparisons against Diadon ±5% times and ±2% lengths"
        rows={payload.langevin?.mismatches}
        testId="tsc-langevin-misses"
      />
      <TscPaperBenchmarkMissTable
        title="EQPET / GWF2 / HMEQPET recorded comparisons"
        rows={payload.eqpet?.mismatches}
        testId="tsc-eqpet-misses"
      />

      <Box component="section" aria-labelledby="tsc-qtsc-heading" sx={{ mt: 2, maxWidth: 560 }}>
        <Typography id="tsc-qtsc-heading" variant="h6" sx={{ mb: 1 }}>
          Formation rate Q_tsc and required-rate calculator
        </Typography>
        <Typography variant="body2" color="text.secondary" paragraph>
          Q_tsc has no default. Until a value is supplied the volumetric rate is not computable.
          The inverse calculator reports Q_tsc,req = P/(ε·Q·η) on the 4D/TSC 47.6 MeV channel
          as a conditional requirement, not a predicted yield.
        </Typography>
        <Stack spacing={2}>
          <TextField
            size="small"
            label="Q_tsc (m⁻³ s⁻¹)"
            value={qTsc}
            onChange={(event) => setQTsc(event.target.value)}
            helperText="Unconstrained model assumption. Leave blank to keep status not_computable."
            inputProps={{ 'data-testid': 'tsc-q-tsc', 'aria-required': 'false' }}
          />
          <TextField
            size="small"
            label="Per-cluster yield η"
            value={eta}
            onChange={(event) => setEta(event.target.value)}
            helperText="Required for R = Q_tsc · η and for Q_tsc,req. There is no default."
            inputProps={{ 'data-testid': 'tsc-eta' }}
          />
          <Button
            variant="outlined"
            onClick={onFormation}
            disabled={!canForm}
            data-testid="tsc-formation-compute"
          >
            Compute R = Q_tsc · η
          </Button>
          {formation ? (
            <Alert severity="info" data-testid="tsc-formation-status">
              Status: {formation.rate_status}
              {formation.rate_per_m3_s != null ? ` · R = ${formatSci(formation.rate_per_m3_s)} m⁻³ s⁻¹` : ''}
              {' · '}
              {formation.notes}
            </Alert>
          ) : null}
          <TextField
            size="small"
            label="Assumed excess heat P (W)"
            value={powerW}
            onChange={(event) => setPowerW(event.target.value)}
            inputProps={{ 'data-testid': 'tsc-power' }}
          />
          <TextField
            size="small"
            required
            label="Deposited fraction ε"
            value={epsilon}
            onChange={(event) => setEpsilon(event.target.value)}
            helperText="Required. 0 < ε ≤ 1. There is no default of 1."
            inputProps={{ 'data-testid': 'tsc-epsilon' }}
          />
          <TextField
            size="small"
            required
            label="Named momentum / energy sink"
            value={sink}
            onChange={(event) => setSink(event.target.value)}
            inputProps={{ 'data-testid': 'tsc-sink' }}
          />
          <Button
            variant="contained"
            onClick={onRequired}
            disabled={!canRequired}
            data-testid="tsc-required-compute"
          >
            Compute required Q_tsc,req
          </Button>
        </Stack>
      </Box>

      {error ? (
        <Alert severity="warning" sx={{ mt: 2 }} data-testid="tsc-paper-benchmark-error">
          {error}
        </Alert>
      ) : null}

      {required ? (
        <Alert severity="info" sx={{ mt: 2 }} data-testid="tsc-required-result">
          Conditional requirement, not a predicted yield.
          {' '}
          Q_tsc,req = {formatSci(required.required_formation_rate_s)} s⁻¹
          {' · '}
          Q = {required.q_MeV} MeV
        </Alert>
      ) : null}
    </Paper>
  );
}
