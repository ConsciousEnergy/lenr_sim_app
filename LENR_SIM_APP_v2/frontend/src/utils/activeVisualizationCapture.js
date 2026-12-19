/**
 * Review 07 — bind screenshot export to the active visualization renderer.
 * Registry is module-scoped so pages can register without wrapping the whole app.
 */

/** @typedef {{ id: string, getCanvas: () => HTMLCanvasElement | null, prepareFrame?: () => void | Promise<void>, mode?: string }} ActiveVisualizationHandle */

/** @type {ActiveVisualizationHandle | null} */
let activeHandle = null;

/**
 * @param {ActiveVisualizationHandle} handle
 * @returns {() => void} unregister
 */
export function registerActiveVisualization(handle) {
  activeHandle = handle;
  return () => {
    if (activeHandle === handle) activeHandle = null;
  };
}

export function getActiveVisualization() {
  return activeHandle;
}

/**
 * Sample a PNG data URL and return true when at least one pixel is non-transparent.
 * @param {string} dataUrl
 */
export function pngDataUrlHasVisiblePixels(dataUrl) {
  if (typeof document === 'undefined' || !dataUrl?.startsWith('data:image/png')) {
    return false;
  }
  const probe = document.createElement('canvas');
  probe.width = 8;
  probe.height = 8;
  const ctx = probe.getContext('2d');
  if (!ctx) return false;

  const full = document.createElement('canvas');
  const fullCtx = full.getContext('2d');
  if (!fullCtx) return false;

  return new Promise((resolve) => {
    const img = new Image();
    img.onload = () => {
      full.width = img.width;
      full.height = img.height;
      fullCtx.drawImage(img, 0, 0);
      const { data } = fullCtx.getImageData(0, 0, full.width, full.height);
      for (let i = 3; i < data.length; i += 4) {
        if (data[i] > 8) {
          resolve(true);
          return;
        }
        const r = data[i - 3];
        const g = data[i - 2];
        const b = data[i - 1];
        if (r > 8 || g > 8 || b > 8) {
          resolve(true);
          return;
        }
      }
      resolve(false);
    };
    img.onerror = () => resolve(false);
    img.src = dataUrl;
  });
}

/**
 * @param {{
 *   runId?: string,
 *   scale?: string,
 *   timeLabel?: string,
 *   mode?: string,
 *   system?: string,
 * }} meta
 */
export function buildCaptureFilename(meta = {}) {
  const run = meta.runId ? String(meta.runId).slice(0, 8) : 'norun';
  const scale = (meta.scale || '1x').replace(/[^\w.-]+/g, '_');
  const time = (meta.timeLabel || 'frame').replace(/[^\w.-]+/g, '_');
  const mode = (meta.mode || 'viz').replace(/[^\w.-]+/g, '_');
  const system = (meta.system || 'lenr').replace(/[^\w.-]+/g, '_');
  return `lenr_capture_${system}_${run}_${mode}_${scale}_${time}.png`;
}

/**
 * @param {{ meta?: Record<string, string>, handle?: ActiveVisualizationHandle }} options
 * @returns {Promise<{ dataUrl: string, filename: string, rendererId: string }>}
 */
export async function captureActiveVisualizationPng(options = {}) {
  const handle = options.handle || activeHandle;
  if (!handle?.getCanvas) {
    throw new Error('No active visualization renderer is registered for capture.');
  }
  if (typeof handle.prepareFrame === 'function') {
    await handle.prepareFrame();
  }
  const canvas = handle.getCanvas();
  if (!canvas) {
    throw new Error('Active visualization canvas is not available.');
  }
  let dataUrl;
  try {
    dataUrl = canvas.toDataURL('image/png');
  } catch (err) {
    throw new Error(`Canvas export blocked: ${err?.message || 'unknown error'}`);
  }
  const visible = await pngDataUrlHasVisiblePixels(dataUrl);
  if (!visible) {
    throw new Error(
      'Captured PNG appears empty (common with WebGL without a fresh frame). Try pausing playback and capture again.',
    );
  }
  const filename = buildCaptureFilename({
    runId: options.meta?.runId,
    scale: options.meta?.scale,
    timeLabel: options.meta?.timeLabel,
    mode: options.meta?.mode || handle.mode || handle.id,
    system: options.meta?.system,
  });
  return { dataUrl, filename, rendererId: handle.id };
}