import React from 'react';
import PropTypes from 'prop-types';
import { Box, Button, Stack, Typography } from '@mui/material';
import SaveIcon from '@mui/icons-material/Save';
import UploadFileIcon from '@mui/icons-material/UploadFile';
import { APP_VERSION } from '../../config/version';

function inputSummary(parameters = {}) {
  const radius = parameters.initialBubbleRadius;
  const drive = parameters.drivingPressure;
  const frequency = parameters.frequency;
  const cycles = parameters.numCycles;
  return [
    radius != null ? `${radius} µm` : null,
    drive != null ? `${drive} bar` : null,
    frequency != null ? `${frequency} kHz` : null,
    cycles != null ? `${cycles} cycles` : null,
  ].filter(Boolean).join(' · ');
}

export default function SavedBubbleRunBar({
  committedRun,
  disabled,
  onSaveThisRun,
  onReopenSavedRun,
}) {
  const fileRef = React.useRef(null);
  const runId = committedRun?.run_id;
  const revision = committedRun?.model_revision?.app_version
    || committedRun?.response?.contract_version
    || APP_VERSION;

  return (
    <Box sx={{ mt: 1 }} data-testid="saved-bubble-run-bar">
      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1} alignItems={{ sm: 'center' }}>
        <Button
          variant="contained"
          size="small"
          startIcon={<SaveIcon />}
          onClick={onSaveThisRun}
          disabled={disabled || !committedRun}
          data-testid="save-this-bubble-run"
        >
          Save this bubble run
        </Button>
        <Button
          variant="outlined"
          size="small"
          startIcon={<UploadFileIcon />}
          onClick={() => fileRef.current?.click()}
          disabled={disabled}
          data-testid="reopen-saved-bubble-run"
        >
          Reopen saved bubble run
        </Button>
        <input
          ref={fileRef}
          type="file"
          accept="application/json,.json"
          hidden
          data-testid="reopen-saved-bubble-run-input"
          onChange={(event) => {
            const file = event.target.files?.[0];
            event.target.value = '';
            if (file) onReopenSavedRun?.(file);
          }}
        />
      </Stack>
      {committedRun ? (
        <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.5 }} data-testid="saved-bubble-run-summary">
          {`Run ID: ${runId}. Inputs: ${inputSummary(committedRun.ui_parameters)}. Model revision: ${revision}.`}
        </Typography>
      ) : (
        <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 0.5 }}>
          Save this bubble run after an integrated simulation. A reopened archive restores that frozen screen offline.
        </Typography>
      )}
    </Box>
  );
}

SavedBubbleRunBar.propTypes = {
  committedRun: PropTypes.object,
  disabled: PropTypes.bool,
  onSaveThisRun: PropTypes.func.isRequired,
  onReopenSavedRun: PropTypes.func.isRequired,
};
