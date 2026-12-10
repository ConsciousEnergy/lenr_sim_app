import { Alert, AlertTitle, Box, Typography } from '@mui/material';
import SyncProblemIcon from '@mui/icons-material/SyncProblem';
import { useRuntimeManifest } from '../hooks/useRuntimeManifest';
import { APP_VERSION, FRONTEND_BUILD_ID } from '../config/version';

/**
 * R2-12: show FE build id + backend version from GET /api/version.
 * Mixed markers produce a visible warning (never a silent fallback).
 */
export default function VersionCoherenceNotice() {
  const {
    manifest,
    mismatched,
    backendVersion,
    backendGitSha,
    frontendBuildId,
    error,
    loading,
  } = useRuntimeManifest();

  const shortSha = backendGitSha ? String(backendGitSha).slice(0, 7) : null;

  if (mismatched) {
    return (
      <Alert
        severity="warning"
        icon={<SyncProblemIcon fontSize="inherit" />}
        data-testid="version-mismatch-alert"
        sx={{ mb: 1 }}
      >
        <AlertTitle>Frontend / backend version mismatch</AlertTitle>
        <Typography variant="body2" component="div">
          This SPA build is <strong>{APP_VERSION}</strong> (artifact{' '}
          <code>{frontendBuildId || FRONTEND_BUILD_ID}</code>) but the API reports{' '}
          <strong>{backendVersion}</strong>
          {shortSha ? <> @ <code>{shortSha}</code></> : null}. Mixed-version pairs
          are not silently reconciled — refresh, clear a stale CDN/service-worker
          cache, or align deploy tags before citing results. Model output still is
          not laboratory proof; <code>lenr_proved</code> stays false.
        </Typography>
      </Alert>
    );
  }

  if (loading && !manifest) {
    return null;
  }

  if (error || !manifest) {
    // Connectivity failures stay with BetaNotice; avoid duplicate noise.
    return null;
  }

  return (
    <Box
      data-testid="version-coherence-ok"
      sx={{
        mb: 1,
        px: 1.5,
        py: 0.75,
        borderRadius: 1,
        bgcolor: (theme) =>
          theme.palette.mode === 'light'
            ? theme.palette.grey[100]
            : theme.palette.grey[900],
      }}
    >
      <Typography variant="caption" color="text.secondary" component="div">
        Runtime: FE <strong>{APP_VERSION}</strong> / artifact{' '}
        <code>{frontendBuildId || FRONTEND_BUILD_ID}</code>
        {' · '}
        BE <strong>{backendVersion}</strong>
        {shortSha ? <> @ <code>{shortSha}</code></> : null}
        {' · '}
        schema <code>{manifest.engine_schema}</code>
      </Typography>
    </Box>
  );
}
