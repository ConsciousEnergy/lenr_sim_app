/**
 * Review 03 §4 / M07 consistency calculator.
 * Inverse P/(εQ) and forward inventories. ε has no default.
 * Outputs are conditional requirements, not predicted yields.
 */
import React, { useEffect, useMemo, useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Chip,
  FormControl,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  TextField,
  Typography,
} from '@mui/material';
import { api } from '../../api/client';
import ClaimTierChip from '../analytics/ClaimTierChip';
import { epsilonIsReady, sinkIsReady } from '../../utils/consistencyCalculatorFormat';
import ConsistencyCalculatorResult, { ConsistencySection4Table } from './ConsistencyCalculatorResult';

const DEFAULT_CHANNEL = 'dd_he4_23p85_mev_account';

export default function ConsistencyCalculatorPanel() {
  const [channels, setChannels] = useState([]);
  const [section4, setSection4] = useState(null);
  const [mode, setMode] = useState('inverse');
  const [channelId, setChannelId] = useState(DEFAULT_CHANNEL);
  const [powerW, setPowerW] = useState('1');
  const [eventRate, setEventRate] = useState('1e8');
  const [durationS, setDurationS] = useState('86400');
  const [epsilon, setEpsilon] = useState('');
  const [sink, setSink] = useState('');
  const [recovery, setRecovery] = useState('');
  const [detection, setDetection] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loadError, setLoadError] = useState('');

  const selected = useMemo(
    () => channels.find((row) => row.channel_id === channelId) || null,
    [channels, channelId],
  );
  const canCompute = epsilonIsReady(epsilon) && sinkIsReady(sink);

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      api.get('/api/physics/consistency-calculator/channels'),
      api.get('/api/physics/consistency-calculator/section4'),
    ])
      .then(([channelPayload, tablePayload]) => {
        if (cancelled) return;
        setChannels(channelPayload.channels || []);
        setSection4(tablePayload);
      })
      .catch((err) => {
        if (!cancelled) setLoadError(err.message || 'Could not load calculator reference tables');
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const buildEfficiency = (raw) => {
    if (!raw.trim() || !selected) return undefined;
    const value = Number(raw);
    const map = {};
    Object.keys(selected.products || {}).forEach((product) => {
      map[product] = value;
    });
    return map;
  };

  const onCompute = async () => {
    setError('');
    setResult(null);
    if (!canCompute) {
      setError('Enter a deposited fraction ε with 0 < ε ≤ 1 and name the momentum/energy sink.');
      return;
    }
    const payload = {
      mode,
      channel_id: channelId,
      deposited_fraction: Number(epsilon),
      energy_momentum_sink: sink.trim(),
    };
    if (mode === 'inverse') payload.power_W = Number(powerW);
    else {
      payload.event_rate_s = Number(eventRate);
      payload.duration_s = Number(durationS);
      const rec = buildEfficiency(recovery);
      const det = buildEfficiency(detection);
      if (rec) payload.recovery_efficiency = rec;
      if (det) payload.detection_efficiency = det;
    }
    try {
      const data = await api.post('/api/physics/consistency-calculator', payload);
      setResult(data);
    } catch (err) {
      setError(err.message || 'Calculator request failed');
    }
  };

  return (
    <Paper elevation={2} sx={{ p: { xs: 2, md: 3 } }} data-testid="consistency-calculator-panel">
      <Stack direction="row" spacing={1} useFlexGap flexWrap="wrap" sx={{ mb: 1 }}>
        <Chip size="small" color="warning" variant="outlined" label="conditional requirement" data-testid="cc-kind-chip" />
        <Chip size="small" variant="outlined" label="not a predicted yield" data-testid="cc-yield-chip" />
        <Chip size="small" color="warning" variant="outlined" label="lenr_proved: false" />
        <Chip size="small" variant="outlined" label="ε required — no default" data-testid="cc-epsilon-chip" />
      </Stack>
      <Typography variant="h5" sx={{ fontWeight: 700, mb: 1 }}>
        Experimental consistency calculator
      </Typography>
      <Typography variant="body2" color="text.secondary" paragraph>
        Inverse mode reports the event rate a named channel would need to supply an assumed excess
        heat: required rate = P / (ε Q). Forward mode carries that rate to deposited energy, produced
        inventory, recovered counts and detected counts. These figures are conditional requirements,
        not predicted yields.
      </Typography>
      {loadError ? <Alert severity="error">{loadError}</Alert> : null}

      <ConsistencySection4Table section4={section4} />

      <Stack spacing={2} sx={{ maxWidth: 560 }}>
        <FormControl size="small">
          <InputLabel id="cc-mode-label">Mode</InputLabel>
          <Select
            labelId="cc-mode-label"
            label="Mode"
            value={mode}
            onChange={(event) => setMode(event.target.value)}
            inputProps={{ 'data-testid': 'cc-mode' }}
          >
            <MenuItem value="inverse">Inverse — required rate P/(εQ)</MenuItem>
            <MenuItem value="forward">Forward — rate to inventories</MenuItem>
          </Select>
        </FormControl>
        <FormControl size="small">
          <InputLabel id="cc-channel-label">Channel</InputLabel>
          <Select
            labelId="cc-channel-label"
            label="Channel"
            value={channelId}
            onChange={(event) => setChannelId(event.target.value)}
            inputProps={{ 'data-testid': 'cc-channel' }}
          >
            {(channels.length ? channels : [{ channel_id: DEFAULT_CHANNEL, label: 'D+D → ⁴He account' }]).map(
              (row) => (
                <MenuItem key={row.channel_id} value={row.channel_id}>
                  {row.label} {row.q_MeV != null ? `(Q = ${row.q_MeV} MeV)` : ''}
                </MenuItem>
              ),
            )}
          </Select>
        </FormControl>
        {selected ? (
          <Stack direction="row" spacing={1} alignItems="center">
            <Typography variant="body2">Channel Q = {selected.q_MeV} MeV</Typography>
            <ClaimTierChip tier={selected.claim_tier} testId="cc-claim-tier" />
          </Stack>
        ) : null}
        {mode === 'inverse' ? (
          <TextField
            size="small"
            label="Assumed excess heat P (W)"
            value={powerW}
            onChange={(event) => setPowerW(event.target.value)}
            inputProps={{ 'data-testid': 'cc-power' }}
          />
        ) : (
          <>
            <TextField
              size="small"
              label="Channel event rate (s⁻¹)"
              value={eventRate}
              onChange={(event) => setEventRate(event.target.value)}
              inputProps={{ 'data-testid': 'cc-rate' }}
            />
            <TextField
              size="small"
              label="Duration (s)"
              value={durationS}
              onChange={(event) => setDurationS(event.target.value)}
              inputProps={{ 'data-testid': 'cc-duration' }}
            />
            <TextField
              size="small"
              label="Recovery efficiency (optional, all products)"
              value={recovery}
              onChange={(event) => setRecovery(event.target.value)}
              helperText="Leave blank to keep recovered counts as not supplied."
              inputProps={{ 'data-testid': 'cc-recovery' }}
            />
            <TextField
              size="small"
              label="Detection efficiency (optional, all products)"
              value={detection}
              onChange={(event) => setDetection(event.target.value)}
              helperText="Leave blank to keep detected counts as not supplied."
              inputProps={{ 'data-testid': 'cc-detection' }}
            />
          </>
        )}
        <TextField
          size="small"
          required
          label="Deposited fraction ε"
          value={epsilon}
          onChange={(event) => setEpsilon(event.target.value)}
          helperText="Required. 0 < ε ≤ 1. There is no default of 1."
          inputProps={{ 'data-testid': 'cc-epsilon' }}
        />
        <TextField
          size="small"
          required
          label="Named momentum / energy sink"
          value={sink}
          onChange={(event) => setSink(event.target.value)}
          helperText={
            selected
              ? `Required. Recommended for this channel: ${selected.recommended_sink}`
              : 'Required. Name the sink that takes momentum and energy.'
          }
          inputProps={{ 'data-testid': 'cc-sink' }}
        />
        <Button
          variant="contained"
          onClick={onCompute}
          disabled={!canCompute}
          data-testid="cc-compute"
        >
          Compute conditional requirement
        </Button>
      </Stack>

      {error ? (
        <Alert severity="warning" sx={{ mt: 2 }} data-testid="cc-error">
          {error}
        </Alert>
      ) : null}

      <ConsistencyCalculatorResult result={result} />
    </Paper>
  );
}
