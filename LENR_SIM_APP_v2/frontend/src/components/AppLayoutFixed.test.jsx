import React from 'react';
import { screen, fireEvent, waitFor, act, within } from '@testing-library/react';
import { MemoryRouter, Routes, Route, Link } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import { render } from '@testing-library/react';
import AppLayoutFixed from './AppLayoutFixed';
import { APP_VERSION } from '../config/version';

jest.mock('./BetaNotice', () => () => <div data-testid="beta-notice-stub" />);
jest.mock('./research/ResearchOnboarding', () => () => (
  <div data-testid="research-onboarding-stub" />
));

const theme = createTheme({ palette: { mode: 'dark' } });

beforeAll(() => {
  // jsdom does not implement Element.scrollTo
  if (!Element.prototype.scrollTo) {
    Element.prototype.scrollTo = function scrollToPolyfill() {};
  }
});

function renderLayout(initialPath = '/') {
  return render(
    <ThemeProvider theme={theme}>
      <MemoryRouter initialEntries={[initialPath]}>
        <AppLayoutFixed darkMode>
          <Routes>
            <Route
              path="/"
              element={(
                <div>
                  <p>Dashboard page</p>
                  <Link to="/about">Go about</Link>
                </div>
              )}
            />
            <Route path="/about" element={<div>About page</div>} />
          </Routes>
        </AppLayoutFixed>
      </MemoryRouter>
    </ThemeProvider>,
  );
}

function mockMainScrollMetrics(main, { scrollTop = 0, clientHeight = 400 } = {}) {
  let currentScrollTop = scrollTop;
  Object.defineProperty(main, 'scrollTop', {
    configurable: true,
    get: () => currentScrollTop,
    set: (value) => {
      currentScrollTop = value;
    },
  });
  Object.defineProperty(main, 'clientHeight', {
    configurable: true,
    get: () => clientHeight,
  });
  main.scrollTo = jest.fn(({ top = 0 } = {}) => {
    currentScrollTop = top;
  });
  return {
    setScrollTop: (value) => {
      currentScrollTop = value;
    },
  };
}

describe('AppLayoutFixed runtime strip placement (BDS-604)', () => {
  const originalFetch = global.fetch;

  afterEach(() => {
    global.fetch = originalFetch;
    jest.restoreAllMocks();
  });

  it('mounts the Runtime strip in the shared footer, not above page content', async () => {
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

    renderLayout('/');

    const footerSlot = screen.getByTestId('layout-footer-slot');
    expect(footerSlot).toBeInTheDocument();
    expect(within(footerSlot).getByTestId('site-footer')).toBeInTheDocument();

    await waitFor(() => {
      expect(within(footerSlot).getByTestId('version-coherence-ok')).toBeInTheDocument();
    });

    const main = document.querySelector('main');
    expect(main).toBeTruthy();
    // Coherent strip must not sit as a near-top sibling under Main outside the footer slot
    const topLevelOk = Array.from(main.children).filter(
      (el) => el.getAttribute('data-testid') === 'version-coherence-ok',
    );
    expect(topLevelOk).toHaveLength(0);
    expect(screen.queryByTestId('version-mismatch-alert')).not.toBeInTheDocument();
  });
});

describe('AppLayoutFixed documentation nav', () => {
  it('exposes Overview under Documentation pointing at /documentation', async () => {
    renderLayout('/');
    fireEvent.click(screen.getByTestId('nav-submenu-documentation'));
    const overview = await screen.findByRole('link', { name: /Overview/i });
    expect(overview).toHaveAttribute('href', '/documentation');
    expect(screen.getByRole('link', { name: /Theory Guide/i })).toHaveAttribute('href', '/theory');
    expect(screen.queryByRole('link', { name: /Theory Paper/i })).not.toBeInTheDocument();
  });
});

describe('AppLayoutFixed Research nav (Theme C / NAV-01)', () => {
  it('promotes Theory Paper and Open Questions under Research without Documentation submenu', async () => {
    renderLayout('/');
    fireEvent.click(screen.getByTestId('nav-submenu-research'));
    const paper = await screen.findByRole('link', { name: /Theory Paper/i });
    expect(paper).toHaveAttribute('href', '/theory-paper');
    expect(screen.getByRole('link', { name: /Open Questions/i })).toHaveAttribute(
      'href',
      '/unified-theory?tab=open-questions',
    );
    expect(screen.getByRole('link', { name: /Laboratory Experiments/i })).toHaveAttribute(
      'href',
      '/lab-experiments',
    );
    expect(screen.getByRole('link', { name: /Unified Theory/i })).toHaveAttribute(
      'href',
      '/unified-theory',
    );
    expect(screen.getByTestId('nav-submenu-documentation')).toBeInTheDocument();
  });
});

describe('AppLayoutFixed scroll UX', () => {
  it('resets Main scroll on pathname change', async () => {
    renderLayout('/');
    const main = document.querySelector('main');
    expect(main).toBeTruthy();
    mockMainScrollMetrics(main, { scrollTop: 900, clientHeight: 400 });

    await act(async () => {
      fireEvent.click(screen.getByRole('link', { name: 'Go about' }));
    });

    await waitFor(() => {
      expect(screen.getByText('About page')).toBeInTheDocument();
    });

    expect(main.scrollTo).toHaveBeenCalledWith({
      top: 0,
      left: 0,
      behavior: 'instant',
    });
  });

  it('shows back-to-top FAB after two viewport heights and scrolls Main smoothly', async () => {
    renderLayout('/');
    const main = document.querySelector('main');
    expect(main).toBeTruthy();
    const { setScrollTop } = mockMainScrollMetrics(main, {
      scrollTop: 0,
      clientHeight: 400,
    });

    expect(screen.queryByRole('button', { name: 'Back to top' })).not.toBeInTheDocument();

    await act(async () => {
      setScrollTop(800);
      fireEvent.scroll(main);
    });

    const fab = await screen.findByRole('button', { name: 'Back to top' });
    fireEvent.click(fab);

    expect(main.scrollTo).toHaveBeenCalledWith({ top: 0, behavior: 'smooth' });
  });

  it('hides back-to-top FAB near the top of Main', async () => {
    renderLayout('/');
    const main = document.querySelector('main');
    const { setScrollTop } = mockMainScrollMetrics(main, {
      scrollTop: 900,
      clientHeight: 400,
    });

    await act(async () => {
      fireEvent.scroll(main);
    });
    expect(await screen.findByRole('button', { name: 'Back to top' })).toBeInTheDocument();

    await act(async () => {
      setScrollTop(0);
      fireEvent.scroll(main);
    });

    await waitFor(() => {
      expect(screen.queryByRole('button', { name: 'Back to top' })).not.toBeInTheDocument();
    });
  });
});
