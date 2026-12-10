/**
 * Fetch public GET /api/version and compare against this SPA build (R2-12).
 */

import { useCallback, useEffect, useState } from 'react';
import { resolveApiUrl } from '../config/api';
import {
  APP_VERSION,
  FRONTEND_BUILD_ID,
  detectVersionMismatch,
} from '../config/version';

const DEFAULT_TIMEOUT_MS = 8000;

async function fetchRuntimeManifest(signal) {
  const url = resolveApiUrl('/api/version');
  const response = await fetch(url, {
    method: 'GET',
    headers: { Accept: 'application/json' },
    signal,
  });
  if (!response.ok) {
    const err = new Error(`version endpoint HTTP ${response.status}`);
    err.status = response.status;
    throw err;
  }
  return response.json();
}

export function useRuntimeManifest({ enabled = true } = {}) {
  const [manifest, setManifest] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(Boolean(enabled));

  useEffect(() => {
    if (!enabled) {
      setLoading(false);
      return undefined;
    }

    let cancelled = false;
    const controller = typeof AbortController !== 'undefined' ? new AbortController() : null;
    const timer =
      controller &&
      setTimeout(() => controller.abort(), DEFAULT_TIMEOUT_MS);

    setLoading(true);
    setError(null);

    (async () => {
      try {
        const body = await fetchRuntimeManifest(controller?.signal);
        if (cancelled) return;
        setManifest(body);
      } catch (err) {
        if (cancelled) return;
        setManifest(null);
        setError(err);
      } finally {
        if (timer) clearTimeout(timer);
        if (!cancelled) setLoading(false);
      }
    })();

    return () => {
      cancelled = true;
      if (timer) clearTimeout(timer);
      controller?.abort();
    };
  }, [enabled]);

  const refresh = useCallback(async () => {
    if (!enabled) return null;
    setLoading(true);
    setError(null);
    try {
      const body = await fetchRuntimeManifest();
      setManifest(body);
      return body;
    } catch (err) {
      setManifest(null);
      setError(err);
      return null;
    } finally {
      setLoading(false);
    }
  }, [enabled]);

  const mismatch = detectVersionMismatch({
    frontendVersion: APP_VERSION,
    backendVersion: manifest?.app_version,
  });

  return {
    manifest,
    error,
    loading,
    refresh,
    frontendVersion: APP_VERSION,
    frontendBuildId: FRONTEND_BUILD_ID,
    backendVersion: manifest?.app_version || null,
    backendGitSha: manifest?.git_sha || null,
    mismatched: mismatch.mismatched,
    mismatchReason: mismatch.reason,
  };
}

export default useRuntimeManifest;
