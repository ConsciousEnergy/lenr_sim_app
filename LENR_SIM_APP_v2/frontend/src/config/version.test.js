import {
  APP_VERSION,
  FRONTEND_BUILD_ID,
  detectVersionMismatch,
} from './version';

describe('version config (R2-12)', () => {
  test('exposes locked release marker and build id', () => {
    expect(APP_VERSION).toBe('0.4.3-beta');
    expect(FRONTEND_BUILD_ID).toBeTruthy();
  });

  test('detectVersionMismatch warns only on mixed markers', () => {
    expect(
      detectVersionMismatch({
        frontendVersion: '0.4.3-beta',
        backendVersion: '0.4.3-beta',
      }).mismatched,
    ).toBe(false);

    const mixed = detectVersionMismatch({
      frontendVersion: '0.4.3-beta',
      backendVersion: '0.4.2-beta',
    });
    expect(mixed.mismatched).toBe(true);
    expect(mixed.reason).toBe('version_mismatch');
  });

  test('missing backend is not a silent match', () => {
    const result = detectVersionMismatch({
      frontendVersion: APP_VERSION,
      backendVersion: null,
    });
    expect(result.mismatched).toBe(false);
    expect(result.reason).toBe('backend_unavailable');
  });
});
