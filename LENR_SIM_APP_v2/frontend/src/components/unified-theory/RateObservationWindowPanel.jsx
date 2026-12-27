import React from 'react';
import PropTypes from 'prop-types';
import { Paper, Typography } from '@mui/material';

function formatMaybe(value) {
  if (value == null || value === '') return 'unavailable';
  const number = Number(value);
  if (!Number.isFinite(number)) return 'unavailable';
  if (number === 0) return '0';
  return number.toExponential(3);
}

export default function RateObservationWindowPanel({ simulationData }) {
  const window = simulationData?.rate_observation_window;
  if (!window || !window.num_cycles) return null;
  const selected = window.selected_peak || {};
  const startup = window.startup_maximum || {};
  const perCycle = window.per_cycle_statistic || {};
  const integrated = window.integrated_count || {};

  return (
    <Paper sx={{ p: 2 }} variant="outlined" data-testid="rate-observation-window">
      <Typography variant="h6" gutterBottom>
        Rate observation window
      </Typography>
      <Typography variant="body2" data-testid="rate-window-cycles">
        {window.num_cycles} acoustic cycles, {Number(window.simulated_duration_s).toExponential(3)} s.
        Selected peak is the global peak over this window.
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }}>
        Startup maximum (cycle {startup.cycle || 1} timeline peak enhancement):{' '}
        {formatMaybe(startup.peak_enhancement)}
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block">
        Per-cycle statistic (max of cycle peaks): {formatMaybe(perCycle.max_of_cycle_peaks)}
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block">
        Integrated count: {integrated.status || 'unavailable'}
        {integrated.n_events != null ? ` (${formatMaybe(integrated.n_events)})` : ''}
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block">
        Selected peak rate: {formatMaybe(selected.rate_per_m3_s)} m⁻³ s⁻¹
        {selected.log10_rate_per_m3_s != null
          ? ` (log10 ${Number(selected.log10_rate_per_m3_s).toFixed(2)})`
          : ''}
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }} data-testid="amplitude-sensitivity-note">
        {window.amplitude_sensitivity_note}
      </Typography>
      <Typography variant="caption" color="text.secondary" display="block" data-testid="cycle-count-note">
        {window.cycle_count_note}
      </Typography>
    </Paper>
  );
}

RateObservationWindowPanel.propTypes = {
  simulationData: PropTypes.object,
};
