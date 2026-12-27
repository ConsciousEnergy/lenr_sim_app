import React from 'react';
import PropTypes from 'prop-types';
import { Stack, Typography } from '@mui/material';

export default function UnifiedExportPreview({ preview }) {
  if (!preview) return null;
  const omitted = preview.omitted_acoustic_inputs || {};
  const defaults = preview.assigned_defaults || {};
  const carried = preview.carried_forward || {};
  return (
    <Stack spacing={0.75} data-testid="unified-export-preview">
      <Typography variant="body2">
        Unified model JSON launches a <strong>separate calculation</strong>.
        It is not an archive of the committed bubble run.
      </Typography>
      <Typography variant="caption" color="text.secondary" data-testid="unified-export-carried">
        {`Carried forward: ${carried.host_material || 'n/a'} / ${carried.reactant || 'n/a'}, ${carried.temperature_k ?? 'n/a'} K, loading ${carried.loading_ratio ?? 'n/a'}.`}
      </Typography>
      <Typography variant="caption" color="text.secondary" data-testid="unified-export-omitted">
        {`Omitted acoustic inputs: radius ${omitted.initial_radius_um ?? 'n/a'} µm, drive ${omitted.driving_pressure_bar ?? 'n/a'} bar, ${omitted.frequency_khz ?? 'n/a'} kHz, ${omitted.num_cycles ?? 'n/a'} cycles.`}
      </Typography>
      <Typography variant="caption" color="text.secondary" data-testid="unified-export-defaults">
        {`Assigned defaults: ambient ${defaults.ambient_pressure_pa} Pa (${defaults.ambient_pressure_basis}), field ${defaults.electric_field_v_m} V/m, ${defaults.time_steps} steps, ${defaults.total_time_s} s.`}
      </Typography>
    </Stack>
  );
}

UnifiedExportPreview.propTypes = {
  preview: PropTypes.object,
};
