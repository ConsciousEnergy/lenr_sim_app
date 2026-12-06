import React from 'react';
import { screen, fireEvent } from '@testing-library/react';
import { render } from '../../tests/test-utils';
import ResearchOnboarding, { DISMISS_KEY } from './ResearchOnboarding';
import { CLOSURE_SURFACE_LINKS } from '../../config/unifiedTheoryScienceEvidence';

describe('ResearchOnboarding', () => {
  beforeEach(() => {
    window.localStorage.removeItem(DISMISS_KEY);
  });

  it('shows researcher path drawer until dismissed', () => {
    render(<ResearchOnboarding />);
    expect(screen.getByTestId('research-onboarding-drawer')).toBeInTheDocument();
    expect(screen.getByText(/not energetic freedom/i)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Theory Paper/i })).toHaveAttribute(
      'href',
      CLOSURE_SURFACE_LINKS.theory_paper_route,
    );
    expect(screen.getByRole('link', { name: /Open Questions/i })).toHaveAttribute(
      'href',
      CLOSURE_SURFACE_LINKS.virtual_lab_route,
    );

    fireEvent.click(screen.getByTestId('research-onboarding-dismiss'));
    expect(window.localStorage.getItem(DISMISS_KEY)).toBe('1');
  });

  it('stays closed when previously dismissed', () => {
    window.localStorage.setItem(DISMISS_KEY, '1');
    render(<ResearchOnboarding />);
    // MUI Drawer keeps content mounted but open=false; dismiss control should be gone from a11y tree when closed
    expect(screen.queryByTestId('research-onboarding-dismiss')).not.toBeInTheDocument();
  });
});
