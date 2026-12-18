import {
  buildCaptureFilename,
  registerActiveVisualization,
  captureActiveVisualizationPng,
} from './activeVisualizationCapture';

describe('activeVisualizationCapture', () => {
  test('buildCaptureFilename includes run id, mode, scale, and time', () => {
    expect(
      buildCaptureFilename({
        runId: 'abcd1234-efgh',
        scale: 'dpr2',
        timeLabel: '48.4us',
        mode: 'inspect',
        system: 'pd_d',
      }),
    ).toBe('lenr_capture_pd_d_abcd1234_inspect_dpr2_48.4us.png');
  });

  test('capture refuses when registry is empty', async () => {
    registerActiveVisualization({
      id: 'temp',
      getCanvas: () => null,
    })();
    await expect(captureActiveVisualizationPng()).rejects.toThrow(/No active visualization/);
  });
});