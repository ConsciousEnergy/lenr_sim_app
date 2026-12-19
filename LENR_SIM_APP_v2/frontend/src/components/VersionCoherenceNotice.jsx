import { Alert, AlertTitle, Typography } from '@mui/material';
import SyncProblemIcon from '@mui/icons-material/SyncProblem';
import { useRuntimeManifest } from '../hooks/useRuntimeManifest';
import { APP_VERSION, FRONTEND_BUILD_ID } from '../config/version';

/**
 * R2-12: show FE build id + backend version from GET /api/version.
 * Mixed markers produce a visible warning (never a silent fallback).
 *
 * @param {'banner' | 'footer' | 'all'} placement
 *   - banner: mismatch Alert only (top of main)
 *   - footer: coherent Runtime caption only (shared site footer)
 *   - all: both (component unit tests / standalone)
 */
export default function VersionCoherenceNotice({ placement = 'all' }) {
  const {
    manifest,
    mismatched,
    backendVersion,
    backendGitSha,
    frontendBuildId,
    error,
    loading,
  } = useRuntimeManifest();

  const shortSha = backendGitSha ? String(backendGitSha).slice(0, 7) : 'unknown';
  const showBanner = placement === 'banner' || placement === 'all';
  const showFooter = placement === 'footer' || placement === 'all';

  if (mismatched) {
    if (!showBanner) {
      return null;
    }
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
          {' '}@ <code data-testid="runtime-git-sha">{shortSha}</code>. Mixed-version pairs
          are not silently reconciled — refresh, clear a stale CDN/service-worker
          cache, or align deploy tags before citing results. Model output still is
          not laboratory proof; <code>lenr_proved</code> stays false.
        </Typography>
      </Alert>
    );
  }

  if (!showFooter) {
    return null;
  }

  if (loading && !manifest) {
    return null;
  }

  if (error || !manifest) {
    // Connectivity failures stay with BetaNotice; avoid duplicate noise.
    return null;
  }

  return (
    <Typography
      variant="caption"
      color="text.secondary"
      component="div"
      data-testid="version-coherence-ok"
      sx={{ textAlign: { xs: 'center', md: 'inherit' } }}
    >
      Runtime: FE <strong>{APP_VERSION}</strong> / artifact{' '}
      <code>{frontendBuildId || FRONTEND_BUILD_ID}</code>
      {' · '}
      BE <strong>{backendVersion}</strong>
      {' '}@ <code data-testid="runtime-git-sha">{shortSha}</code>
      {' · '}
      schema <code>{manifest.engine_schema}</code>
    </Typography>
  );
}
