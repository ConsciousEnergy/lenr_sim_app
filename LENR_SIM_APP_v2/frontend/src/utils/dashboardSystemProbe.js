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
    const dbg = gl.getExtension('WEBGL_debug_renderer_info');
    const renderer = dbg
      ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL)
      : 'renderer not disclosed';
    return { status: 'context_ok', detail: String(renderer) };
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
    return { chipLabel: 'Not checked', color: 'default' };
  }
  if (webglProbe.status === 'unavailable' || webglProbe.status === 'error') {
    return { chipLabel: 'WebGL unavailable', color: 'warning' };
  }
  return {
    chipLabel: 'WebGL context OK (not a GPU benchmark)',
    color: 'info',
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