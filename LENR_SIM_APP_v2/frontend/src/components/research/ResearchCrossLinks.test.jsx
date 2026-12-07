import React from 'react';
import { screen } from '@testing-library/react';
import { render } from '../../tests/test-utils';
import ResearchCrossLinks from './ResearchCrossLinks';
import { CLOSURE_SURFACE_LINKS } from '../../config/unifiedTheoryScienceEvidence';

describe('ResearchCrossLinks', () => {
  it('links Theory Paper, Open Questions, and Analytics with DocViewer-safe routes', () => {
    render(<ResearchCrossLinks />);
    expect(screen.getByTestId('research-crosslink-theory-paper')).toHaveAttribute(
      'href',
      CLOSURE_SURFACE_LINKS.theory_paper_route,
    );
    expect(screen.getByTestId('research-crosslink-open-questions')).toHaveAttribute(
      'href',
      CLOSURE_SURFACE_LINKS.virtual_lab_route,
    );
    expect(screen.getByTestId('research-crosslink-analytics')).toHaveAttribute(
      'href',
      CLOSURE_SURFACE_LINKS.analytics_route,
    );
    expect(screen.getByText(/Eligible\/AFFIRM ≠ EQ-OPEN closed/i)).toBeInTheDocument();
  });

  it('omits the current surface from the link row', () => {
    render(<ResearchCrossLinks current="analytics" />);
    expect(screen.queryByTestId('research-crosslink-analytics')).not.toBeInTheDocument();
    expect(screen.getByTestId('research-crosslink-theory-paper')).toBeInTheDocument();
    expect(screen.getByTestId('research-crosslink-open-questions')).toBeInTheDocument();
  });
});
