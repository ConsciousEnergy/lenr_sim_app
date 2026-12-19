import React, { useEffect, useState } from 'react';
import PropTypes from 'prop-types';
import { Box, Chip, Stack, Tooltip, Typography } from '@mui/material';
import { resolveApiUrl } from '../../config/api';
import {
  classifyApiHealth,
  gpuStatusLabel,
  physicsEngineStatusLabel,
  probeWebGlAvailability,
} from '../../utils/dashboardSystemProbe';

function StatusRow({ title, chipLabel, color, detail, testId }) {
  return (
    <Box data-testid={testId}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 0.5, gap: 1 }}>
        <Typography variant="body2">{title}</Typography>
        <Tooltip title={detail || ''} disableHoverListener={!detail}>
          <Chip label={chipLabel} size="small" color={color} variant="outlined" />
        </Tooltip>
      </Box>
    </Box>
  );
}

StatusRow.propTypes = {
  title: PropTypes.string.isRequired,
  chipLabel: PropTypes.string.isRequired,
  color: PropTypes.string,
  detail: PropTypes.string,
  testId: PropTypes.string,
};

export default function DashboardSystemStatusCard() {
  const [webglProbe, setWebglProbe] = useState(() => probeWebGlAvailability());
  const [apiHealth, setApiHealth] = useState({ status: 'not_checked', label: 'Not checked' });
  const [checkedAt, setCheckedAt] = useState(null);

  useEffect(() => {
    setWebglProbe(probeWebGlAvailability());
    let cancelled = false;
    const url = resolveApiUrl('/api/health');
    fetch(url, { method: 'GET' })
      .then((response) => {
        if (cancelled) return;
        setApiHealth(classifyApiHealth(response));
        setCheckedAt(new Date());
      })
      .catch(() => {
        if (cancelled) return;
        setApiHealth({ status: 'degraded', label: 'Probe failed' });
        setCheckedAt(new Date());
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const gpu = gpuStatusLabel(webglProbe);
  const physics = physicsEngineStatusLabel(apiHealth);

  return (
    <Stack spacing={2} data-testid="dashboard-system-status">
      <StatusRow
        title="GPU / WebGL"
        chipLabel={gpu.chipLabel}
        color={gpu.color}
        detail={webglProbe?.detail}
        testId="dashboard-status-gpu"
      />
      <StatusRow
        title="Physics engine API"
        chipLabel={physics.chipLabel}
        color={physics.color}
        detail={apiHealth.status === 'connected' ? resolveApiUrl('/api/health') : apiHealth.label}
        testId="dashboard-status-physics"
      />
      <StatusRow
        title="API server"
        chipLabel={apiHealth.label}
        color={apiHealth.status === 'connected' ? 'success' : 'default'}
        detail={checkedAt ? `Checked ${checkedAt.toLocaleString()}` : 'Probe pending'}
        testId="dashboard-status-api"
      />
    </Stack>
  );
}