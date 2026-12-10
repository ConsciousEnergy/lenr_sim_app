import React from 'react';
import { render, screen, waitFor } from '../../tests/test-utils';
import Footer from './Footer';
import { APP_VERSION } from '../../config/version';

describe('Footer runtime strip (R2-12 / BDS-604)', () => {
  const originalFetch = global.fetch;

  afterEach(() => {
    global.fetch = originalFetch;
    jest.restoreAllMocks();
  });

  test('hosts the coherent Runtime caption in the footer slot', async () => {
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

    render(<Footer />);

    expect(screen.getByTestId('site-footer')).toBeInTheDocument();
    expect(screen.getByTestId('footer-runtime-strip')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Documentation/i })).toHaveAttribute(
      'href',
      '/documentation',
    );

    await waitFor(() => {
      expect(screen.getByTestId('version-coherence-ok')).toBeInTheDocument();
    });
    expect(screen.getByTestId('version-coherence-ok')).toHaveTextContent('Runtime:');
    expect(screen.getByTestId('version-coherence-ok')).toHaveTextContent(APP_VERSION);
    expect(screen.getByTestId('version-coherence-ok')).toHaveTextContent(
      'lenr-engine-schema-v1',
    );
  });
});
