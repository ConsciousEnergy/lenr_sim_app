import React from 'react';
import { Alert, Box, Button, Stack, Typography } from '@mui/material';
import ReplayIcon from '@mui/icons-material/Replay';
import RestoreIcon from '@mui/icons-material/Restore';

/**
 * Draft vs committed controls for Review 07 run identity.
 */
export default function RunIdentityBanner({
  inputsChanged,
  lastRunLabel,
  runId,
  onRunAgain,
  onRestoreInputs,
  isLoading,
}) {
  if (!inputsChanged && !runId) return null;

  return (
    <Alert
      severity={inputsChanged ? 'warning' : 'info'}
      sx={{ mb: 2 }}
      data-testid="run-identity-banner"
    >
      <Stack spacing={1}>
        {inputsChanged ? (
          <Typography variant="body2" data-testid="run-identity-changed">
            {`Inputs changed · last run ${lastRunLabel || 'unknown'}`}
          </Typography>
        ) : (
          <Typography variant="body2">
            Committed run frozen for exports and Analytics.
          </Typography>
        )}
        {runId ? (
          <Typography variant="caption" color="text.secondary" data-testid="run-identity-id">
            {`Run ID: ${runId}`}
          </Typography>
        ) : null}
        {inputsChanged ? (
          <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
            <Button
              size="small"
              variant="contained"
              startIcon={<ReplayIcon />}
              onClick={onRunAgain}
              disabled={isLoading}
              data-testid="run-identity-run-again"
            >
              Run again
            </Button>
            <Button
              size="small"
              variant="outlined"
              startIcon={<RestoreIcon />}
              onClick={onRestoreInputs}
              disabled={isLoading}
              data-testid="run-identity-restore"
            >
              Restore inputs
            </Button>
          </Box>
        ) : null}
      </Stack>
    </Alert>
  );
}