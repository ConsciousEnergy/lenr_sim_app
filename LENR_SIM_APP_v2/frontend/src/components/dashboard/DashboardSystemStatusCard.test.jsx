import React from 'react';
import { render, screen, waitFor } from '../../tests/test-utils';
import DashboardSystemStatusCard from './DashboardSystemStatusCard';

const NVIDIA_RENDERER = 'NVIDIA GeForce RTX 4090';

function mockWebGlWithRenderer(renderer) {
  HTMLCanvasElement.prototype.getContext = jest.fn((contextType) => {
    if (contextType !== 'webgl' && contextType !== 'webgl2') return null;
    return {
      getExtension: jest.fn(() => ({ UNMASKED_RENDERER_WEBGL: 0x9246 })),
      getParameter: jest.fn(() => renderer),
    };
  });
}

describe('DashboardSystemStatusCard WebGL chip', () => {
  const originalFetch = global.fetch;
  const originalGetContext = HTMLCanvasElement.prototype.getContext;

  beforeEach(() => {
    mockWebGlWithRenderer(NVIDIA_RENDERER);
    global.fetch = jest.fn().mockResolvedValue({ ok: true, status: 200 });
  });

  afterEach(() => {
    global.fetch = originalFetch;
    HTMLCanvasElement.prototype.getContext = originalGetContext;
    jest.restoreAllMocks();
  });

  test('shows WebGL context OK and does not expose the GPU renderer', async () => {
    render(<DashboardSystemStatusCard />);

    const gpuRow = await screen.findByTestId('dashboard-status-gpu');
    const chip = gpuRow.querySelector('.MuiChip-root');

    expect(chip).toHaveTextContent('WebGL context OK');
    expect(chip).not.toHaveTextContent(/not a GPU benchmark/i);
    expect(chip).not.toHaveTextContent(NVIDIA_RENDERER);
    expect(chip.getAttribute('aria-label') || '').not.toContain(NVIDIA_RENDERER);
    expect(chip.getAttribute('aria-label') || '').toBe('3-D view can start');
    expect(gpuRow).not.toHaveTextContent(NVIDIA_RENDERER);

    await waitFor(() => {
      expect(screen.getByTestId('dashboard-status-api')).toHaveTextContent('Connected');
    });
  });
});
