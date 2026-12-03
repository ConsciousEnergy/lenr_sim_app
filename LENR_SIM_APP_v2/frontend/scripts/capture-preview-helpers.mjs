/**
 * Shared Playwright helpers for turbulent-torus preview captures.
 * Require a rendered-preview ack before writing screenshots —
 * do not treat elapsed-time hooks or networkidle as proof of render.
 */

/**
 * Navigate to the preview and fail fast on non-OK HTTP or missing canvas.
 * @param {import('playwright').Page} page
 * @param {string} url
 * @param {{ timeout?: number }} [opts]
 */
export async function gotoPreview(page, url, { timeout = 60000 } = {}) {
  const response = await page.goto(url, { waitUntil: 'domcontentloaded', timeout });
  if (!response) {
    throw new Error(`preview navigation returned no response: ${url}`);
  }
  const status = response.status();
  if (status < 200 || status >= 400) {
    throw new Error(`preview navigation failed HTTP ${status}: ${url}`);
  }
  await waitForPreviewReady(page, { timeout });
}

/**
 * Wait until the preview module has rendered at least one frame.
 * @param {import('playwright').Page} page
 * @param {{ timeout?: number }} [opts]
 */
export async function waitForPreviewReady(page, { timeout = 30000 } = {}) {
  await page.waitForFunction(
    () => {
      const canvas = document.querySelector('canvas#c');
      const state = window.__previewRenderState;
      return Boolean(
        canvas
        && canvas.width > 0
        && canvas.height > 0
        && state
        && state.ready === true
        && state.frameId > 0,
      );
    },
    null,
    { timeout },
  );
}

/**
 * Seek the patched performance clock and wait for a new rendered frame ack.
 * @param {import('playwright').Page} page
 * @param {number} elapsedSec
 * @param {{ timeout?: number }} [opts]
 */
export async function seekAndWaitForRender(page, elapsedSec, { timeout = 15000 } = {}) {
  // Read baseline + seek in one evaluate so an intervening RAF cannot
  // advance frameId at the old elapsed time and satisfy the wait early.
  const before = await page.evaluate((sec) => {
    if (typeof window.__setElapsedSec !== 'function') {
      throw new Error('__setElapsedSec missing — init script did not install seek clock');
    }
    const baseline = window.__previewRenderState?.frameId ?? 0;
    window.__setElapsedSec(sec);
    return baseline;
  }, elapsedSec);
  await page.waitForFunction(
    (prevFrameId) => {
      const state = window.__previewRenderState;
      return Boolean(
        state
        && state.ready === true
        && state.frameId > prevFrameId,
      );
    },
    before,
    { timeout },
  );
}
