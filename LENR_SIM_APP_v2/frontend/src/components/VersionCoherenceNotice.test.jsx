import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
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
    expect(screen.queryByTestId('version-mismatch-alert')).not.toBeInTheDocument();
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

  test('stays quiet when the version endpoint is unreachable', async () => {
    global.fetch = jest.fn().mockRejectedValue(new Error('network down'));

    const { container } = render(<VersionCoherenceNotice />);

    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalled();
    });
    expect(container).toBeEmptyDOMElement();
  });
});
