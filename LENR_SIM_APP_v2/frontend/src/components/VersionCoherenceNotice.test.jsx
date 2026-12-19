import React from 'react';
import { act } from '@testing-library/react';
import { render, screen, waitFor } from '../tests/test-utils';
import VersionCoherenceNotice from './VersionCoherenceNotice';
import { APP_VERSION } from '../config/version';

describe('VersionCoherenceNotice (R2-12)', () => {
  const originalFetch = global.fetch;

  afterEach(() => {
    global.fetch = originalFetch;
    jest.restoreAllMocks();
  });

  test('renders coherent FE+BE identities when markers match', async () => {
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        schema: 'lenr-runtime-manifest-v1',
        app_version: APP_VERSION,
        git_sha: 'c8d018d0123456789abcdef',
        engine_schema: 'lenr-engine-schema-v1',
        lenr_proved: false,
      }),
    });

    render(<VersionCoherenceNotice />);

    await waitFor(() => {
      expect(screen.getByTestId('version-coherence-ok')).toBeInTheDocument();
    });
    expect(screen.getByTestId('version-coherence-ok')).toHaveTextContent(APP_VERSION);
    expect(screen.getByTestId('version-coherence-ok')).toHaveTextContent('c8d018d');
    expect(screen.getByTestId('version-coherence-ok')).toHaveTextContent(
      'lenr-engine-schema-v1',
    );
    expect(screen.queryByTestId('version-mismatch-alert')).not.toBeInTheDocument();
  });

  test('shows "unknown" when git_sha is null', async () => {
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        schema: 'lenr-runtime-manifest-v1',
        app_version: APP_VERSION,
        git_sha: null,
        engine_schema: 'lenr-engine-schema-v1',
        lenr_proved: false,
      }),
    });

    render(<VersionCoherenceNotice />);

    await waitFor(() => {
      expect(screen.getByTestId('runtime-git-sha')).toHaveTextContent('unknown');
    });
  });

  test('footer placement shows Runtime strip without a mismatch alert shell', async () => {
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        schema: 'lenr-runtime-manifest-v1',
        app_version: APP_VERSION,
        git_sha: 'c8d018d0123456789abcdef',
        engine_schema: 'lenr-engine-schema-v1',
        lenr_proved: false,
      }),
    });

    render(<VersionCoherenceNotice placement="footer" />);

    await waitFor(() => {
      expect(screen.getByTestId('version-coherence-ok')).toBeInTheDocument();
    });
    expect(screen.getByTestId('version-coherence-ok')).toHaveTextContent('Runtime:');
    expect(screen.queryByTestId('version-mismatch-alert')).not.toBeInTheDocument();
  });

  test('banner placement stays empty when markers match (strip is footer-only)', async () => {
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        schema: 'lenr-runtime-manifest-v1',
        app_version: APP_VERSION,
        git_sha: 'c8d018d0123456789abcdef',
        engine_schema: 'lenr-engine-schema-v1',
        lenr_proved: false,
      }),
    });

    const { container } = render(<VersionCoherenceNotice placement="banner" />);

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalled();
    });
    expect(screen.queryByTestId('version-coherence-ok')).not.toBeInTheDocument();
    expect(container).toBeEmptyDOMElement();
  });

  test('shows visible warning on mixed FE/BE markers', async () => {
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        schema: 'lenr-runtime-manifest-v1',
        app_version: '0.4.2-beta',
        git_sha: '0d49b66aaaaaaaaaaaaaaaaa',
        engine_schema: 'lenr-engine-schema-v1',
        lenr_proved: false,
      }),
    });

    render(<VersionCoherenceNotice />);

    await waitFor(() => {
      expect(screen.getByTestId('version-mismatch-alert')).toBeInTheDocument();
    });
    expect(screen.getByTestId('version-mismatch-alert')).toHaveTextContent('0.4.2-beta');
    expect(screen.getByTestId('version-mismatch-alert')).toHaveTextContent(APP_VERSION);
  });

  test('footer placement stays quiet on mismatch (banner owns the Alert)', async () => {
    global.fetch = jest.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        schema: 'lenr-runtime-manifest-v1',
        app_version: '0.4.2-beta',
        git_sha: '0d49b66aaaaaaaaaaaaaaaaa',
        engine_schema: 'lenr-engine-schema-v1',
        lenr_proved: false,
      }),
    });

    const { container } = render(<VersionCoherenceNotice placement="footer" />);

    // Wait for fetch → json → setManifest / setLoading(false) before absence asserts
    await act(async () => {
      await global.fetch.mock.results[0].value;
      await Promise.resolve();
    });

    expect(screen.queryByTestId('version-mismatch-alert')).not.toBeInTheDocument();
    expect(screen.queryByTestId('version-coherence-ok')).not.toBeInTheDocument();
    expect(container).toBeEmptyDOMElement();
  });

  test('stays quiet when the version endpoint is unreachable', async () => {
    global.fetch = jest.fn().mockRejectedValue(new Error('network down'));

    const { container } = render(<VersionCoherenceNotice />);

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalled();
    });
    expect(container).toBeEmptyDOMElement();
  });
});
