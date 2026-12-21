/**
 * Dashboard honesty probes — measured API / WebGL state or explicit "Not checked".
 */

export function probeWebGlAvailability() {
  if (typeof document === 'undefined') {
    return { status: 'not_checked', detail: 'SSR' };
  }
  try {
    const canvas = document.createElement('canvas');
    const gl =
      canvas.getContext('webgl2', { failIfMajorPerformanceCaveat: true })
      || canvas.getContext('webgl', { failIfMajorPerformanceCaveat: true });
    if (!gl) {
      return { status: 'unavailable', detail: 'WebGL context unavailable' };
    }
    return { status: 'context_ok', detail: '3-D view can start' };
  } catch (err) {
    return { status: 'error', detail: err?.message || 'probe failed' };
  }
}

/**
 * @param {Response | null} response
 */
export function classifyApiHealth(response) {
  if (!response) {
    return { status: 'not_checked', label: 'Not checked' };
  }
  if (response.ok) {
    return { status: 'connected', label: 'Connected' };
  }
  return { status: 'degraded', label: `HTTP ${response.status}` };
}

export function gpuStatusLabel(webglProbe) {
  if (!webglProbe || webglProbe.status === 'not_checked') {
    return { chipLabel: 'Not checked', color: 'default', detail: '' };
  }
  if (webglProbe.status === 'unavailable' || webglProbe.status === 'error') {
    return {
      chipLabel: 'WebGL unavailable',
      color: 'warning',
      detail: webglProbe.detail || 'WebGL context unavailable',
    };
  }
  return {
    chipLabel: 'WebGL context OK',
    color: 'info',
    detail: '3-D view can start',
  };
}

export function physicsEngineStatusLabel(apiHealth) {
  if (!apiHealth || apiHealth.status === 'not_checked') {
    return { chipLabel: 'Not checked', color: 'default' };
  }
  if (apiHealth.status === 'connected') {
    return { chipLabel: 'Physics API reachable', color: 'success' };
  }
  return { chipLabel: apiHealth.label || 'Unreachable', color: 'warning' };
}