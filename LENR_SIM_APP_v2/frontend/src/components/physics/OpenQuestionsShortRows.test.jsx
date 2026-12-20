import React from 'react';
import { render, screen } from '../../tests/test-utils';
import OpenQuestionsShortRows from './OpenQuestionsShortRows';
import OpenQuestionsLandingPanel from './OpenQuestionsLandingPanel';

describe('OpenQuestionsShortRows', () => {
  test('shows five ID / OPEN / still-missing rows', () => {
    render(<OpenQuestionsShortRows />);
    expect(screen.getAllByText('OPEN')).toHaveLength(5);
    expect(screen.getByText('EQ-OPEN-MEV-01')).toBeInTheDocument();
    expect(screen.getByText('EQ-OPEN-RAD-01')).toBeInTheDocument();
    expect(screen.getByText('EQ-OPEN-RATE-01')).toBeInTheDocument();
    expect(screen.getByText('EQ-OPEN-EC-01')).toBeInTheDocument();
    expect(screen.getByText('EQ-OPEN-YIELD-01')).toBeInTheDocument();
    expect(screen.getByText(/lenr_proved stays false/i)).toBeInTheDocument();
  });
});

describe('OpenQuestionsLandingPanel', () => {
  test('lands on the five OPEN rows before a run', () => {
    render(<OpenQuestionsLandingPanel />);
    expect(screen.getByTestId('open-questions-landing')).toHaveAttribute('id', 'open-questions');
    expect(screen.getByTestId('open-questions-short-row-EQ-OPEN-EC-01')).toHaveTextContent('OPEN');
    expect(screen.getByText(/not a laboratory measurement/i)).toBeInTheDocument();
  });
});
