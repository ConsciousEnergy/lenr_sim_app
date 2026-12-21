import React from 'react';
import { screen, fireEvent, waitFor } from '@testing-library/react';
import { render } from '../../tests/test-utils';
import ResearchOnboarding, { DISMISS_KEY } from './ResearchOnboarding';
import { CLOSURE_SURFACE_LINKS } from '../../config/unifiedTheoryScienceEvidence';

describe('ResearchOnboarding', () => {
  const originalWebdriver = navigator.webdriver;

  beforeEach(() => {
    window.localStorage.removeItem(DISMISS_KEY);
    Object.defineProperty(navigator, 'webdriver', {
      configurable: true,
      get: () => false,
    });
  });

  afterEach(() => {
    Object.defineProperty(navigator, 'webdriver', {
      configurable: true,
      get: () => originalWebdriver,
    });
  });

  it('shows researcher path drawer until dismissed', () => {
    render(<ResearchOnboarding />);
    expect(screen.getByTestId('research-onboarding-drawer')).toBeInTheDocument();
    expect(screen.getByText(/Public research preview/i)).toHaveTextContent(
      /not a laboratory measurement/i,
    );
    expect(screen.getByText(/Public research preview/i)).toHaveTextContent(/EQ-OPEN stay OPEN/i);

    const steps = screen.getByTestId('research-onboarding-steps');
    const labels = [...steps.querySelectorAll('a')].map((node) => node.textContent);
    expect(labels).toEqual(['1. Case', '2. Result', '3. Literature', '4. Open Questions']);

    expect(screen.getByRole('link', { name: '1. Case' })).toHaveAttribute('href', '/unified-theory');
    expect(screen.getByRole('link', { name: '2. Result' })).toHaveAttribute('href', '/unified-theory');
    expect(screen.getByRole('link', { name: '3. Literature' })).toHaveAttribute('href', '/unified-theory');
    expect(screen.getByRole('link', { name: '4. Open Questions' })).toHaveAttribute(
      'href',
      CLOSURE_SURFACE_LINKS.virtual_lab_route,
    );
    expect(screen.getByRole('link', { name: /Theory Paper/i })).toHaveAttribute(
      'href',
      CLOSURE_SURFACE_LINKS.theory_paper_route,
    );
    expect(screen.queryByRole('link', { name: /1\. Theory Paper/i })).not.toBeInTheDocument();

    fireEvent.click(screen.getByTestId('research-onboarding-dismiss'));
    expect(window.localStorage.getItem(DISMISS_KEY)).toBe('1');
  });

  it('stays closed when previously dismissed', () => {
    window.localStorage.setItem(DISMISS_KEY, '1');
    render(<ResearchOnboarding />);
    expect(screen.queryByTestId('research-onboarding-dismiss')).not.toBeInTheDocument();
  });

  it('stays closed under navigator.webdriver (Playwright) unless forceOpen', () => {
    Object.defineProperty(navigator, 'webdriver', {
      configurable: true,
      get: () => true,
    });
    const { unmount } = render(<ResearchOnboarding />);
    expect(screen.queryByTestId('research-onboarding-dismiss')).not.toBeInTheDocument();
    unmount();
    render(<ResearchOnboarding forceOpen />);
    expect(screen.getByTestId('research-onboarding-dismiss')).toBeInTheDocument();
  });

  it('query force opens under webdriver but dismiss still clears the drawer', async () => {
    Object.defineProperty(navigator, 'webdriver', {
      configurable: true,
      get: () => true,
    });
    window.localStorage.setItem(DISMISS_KEY, '1');
    window.history.pushState({}, '', '/?research_onboarding=1');
    render(<ResearchOnboarding />);
    expect(screen.getByTestId('research-onboarding-dismiss')).toBeInTheDocument();
    fireEvent.click(screen.getByTestId('research-onboarding-dismiss'));
    expect(window.localStorage.getItem(DISMISS_KEY)).toBe('1');
    // MUI Modal exit transition may briefly keep the node mounted
    await waitFor(() => {
      expect(screen.queryByTestId('research-onboarding-dismiss')).not.toBeInTheDocument();
    });
  });
});
