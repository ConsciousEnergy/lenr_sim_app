import {
  gpuStatusLabel,
  probeWebGlAvailability,
} from './dashboardSystemProbe';

const NVIDIA_RENDERER = 'NVIDIA GeForce RTX 4090';

function mockWebGlContext({ renderer = NVIDIA_RENDERER, disclosed = true } = {}) {
  return {
    getExtension: jest.fn(() => (
      disclosed
        ? { UNMASKED_RENDERER_WEBGL: 0x9246 }
        : null
    )),
    getParameter: jest.fn(() => renderer),
  };
}

describe('gpuStatusLabel', () => {
  test('context OK uses the short chip label and keeps the 3-D meaning', () => {
    const labeled = gpuStatusLabel({
      status: 'context_ok',
      detail: NVIDIA_RENDERER,
    });

    expect(labeled.chipLabel).toBe('WebGL context OK');
    expect(labeled.chipLabel).not.toMatch(/GPU benchmark/i);
    expect(labeled.detail).toBe('3-D view can start');
    expect(labeled.detail).not.toContain(NVIDIA_RENDERER);
    expect(labeled.color).toBe('info');
  });

  test('unavailable and not-checked labels stay unchanged', () => {
    expect(gpuStatusLabel(null).chipLabel).toBe('Not checked');
    expect(gpuStatusLabel({ status: 'not_checked' }).chipLabel).toBe('Not checked');
    expect(gpuStatusLabel({ status: 'unavailable' }).chipLabel).toBe('WebGL unavailable');
    expect(gpuStatusLabel({ status: 'error' }).chipLabel).toBe('WebGL unavailable');
  });
});

describe('probeWebGlAvailability', () => {
  const originalGetContext = HTMLCanvasElement.prototype.getContext;

  afterEach(() => {
    HTMLCanvasElement.prototype.getContext = originalGetContext;
  });

  test('reports context OK without putting the GPU renderer in the detail', () => {
    HTMLCanvasElement.prototype.getContext = jest.fn(() => mockWebGlContext());

    const probe = probeWebGlAvailability();

    expect(probe.status).toBe('context_ok');
    expect(String(probe.detail || '')).not.toContain(NVIDIA_RENDERER);
    expect(String(probe.detail || '')).not.toMatch(/NVIDIA|GeForce|Radeon/i);
  });
});
