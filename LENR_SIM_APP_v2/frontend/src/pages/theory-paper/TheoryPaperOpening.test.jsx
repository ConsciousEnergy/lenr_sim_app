import React from 'react';
import { render, screen } from '../../tests/test-utils';
import TheoryPaperOpening, {
  THEORY_PAPER_ABSTRACT,
  THEORY_PAPER_MANUSCRIPT_TITLE,
} from './TheoryPaperOpening';
import { APP_VERSION } from '../../config/version';

describe('TheoryPaperOpening', () => {
  test('leads with a plain opening and keeps title, abstract, and contributors', () => {
    render(<TheoryPaperOpening appVersion={APP_VERSION} />);
    expect(screen.getByTestId('theory-paper-page-title')).toHaveTextContent(
      'Theory Paper',
    );
    const lead = screen.getByTestId('theory-paper-plain-lead');
    expect(lead).toHaveTextContent(
      /computational framework that evaluates proposed low-energy nuclear reaction mechanisms/i,
    );
    expect(lead).toHaveTextContent(/All five open questions remain OPEN/i);
    expect(lead).toHaveTextContent(/not laboratory measurements/i);
    expect(lead).not.toHaveTextContent(/EQ-OPEN/i);
    expect(screen.getByTestId('theory-paper-manuscript-title')).toHaveTextContent(
      THEORY_PAPER_MANUSCRIPT_TITLE,
    );
    expect(screen.getByTestId('theory-paper-opening-abstract')).toHaveTextContent(
      THEORY_PAPER_ABSTRACT,
    );
    const contributors = screen.getByTestId('theory-paper-contributors');
    expect(contributors).toHaveTextContent(/Composer \(Cursor\)/);
    expect(contributors).toHaveTextContent(/Grok 4\.6/);
    expect(screen.getByTestId('manuscript-revision-chip')).toHaveTextContent(
      `v${APP_VERSION}`,
    );
  });
});
