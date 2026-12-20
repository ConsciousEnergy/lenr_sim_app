import React from 'react';
import { fireEvent, screen, within } from '@testing-library/react';
import { render } from '../../tests/test-utils';
import ResearchStart from './ResearchStart';

describe('ResearchStart', () => {
  it('shows a saved model minimum and updates when the drive changes', () => {
    render(<ResearchStart />);
    expect(screen.getByRole('region', { name: 'Research guide' })).toBeInTheDocument();
    expect(screen.getByTestId('research-guide-bubble-status')).toHaveTextContent('8.18 µm at 61.05 µs');
    expect(screen.getByTestId('research-guide-bubble-status')).toHaveTextContent(
      'not a laboratory measurement',
    );
    fireEvent.click(screen.getByRole('button', { name: '1.0 bar' }));
    expect(screen.getByTestId('research-guide-bubble-status')).toHaveTextContent('5.05 µm at 58.22 µs');
    expect(screen.getByRole('link', { name: /Open 1.0 bar in simulator/i })).toHaveAttribute(
      'href',
      expect.stringContaining('pressure=1.0'),
    );
    expect(screen.getByRole('link', { name: /Open 1.0 bar in simulator/i }).getAttribute('href')).not.toContain(
      'guide=',
    );
  });

  it('keeps heat blank until a fraction is chosen and labels a required rate', () => {
    render(<ResearchStart />);
    fireEvent.click(screen.getByRole('button', { name: 'Heat balance' }));
    expect(screen.getByTestId('research-guide-heat-status')).toHaveTextContent('Choose a fraction');
    expect(screen.getByText(/not the Miles literature peak 0.52 W/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '50%' }));
    expect(screen.getByTestId('research-guide-heat-status')).toHaveTextContent('523.4 billion');
    expect(screen.getByTestId('research-guide-heat-status')).toHaveTextContent('required rate');
    expect(screen.getByTestId('research-guide-heat-status')).toHaveTextContent('not a predicted rate');
    fireEvent.click(screen.getByRole('button', { name: '100%' }));
    expect(screen.getByTestId('research-guide-heat-status')).toHaveTextContent('261.7 billion');
    expect(screen.getByRole('link', { name: /Open full calculator/i })).toHaveAttribute(
      'href',
      '/consistency-calculator',
    );
  });

  it('shows a testable plan question and a local download control', () => {
    render(<ResearchStart />);
    fireEvent.click(screen.getByRole('button', { name: 'Experiment plan' }));
    fireEvent.click(
      within(screen.getByRole('group', { name: 'Measurement' })).getByRole('button', {
        name: 'Particle counts',
      }),
    );
    expect(screen.getByTestId('research-guide-plan-question')).toHaveTextContent(
      'Are counts above the matched background?',
    );
    expect(screen.getByRole('button', { name: 'Download plan' })).toBeInTheDocument();
    expect(screen.getByText(/no laboratory results and submits nothing/i)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /experimental criteria/i })).toHaveAttribute(
      'href',
      '/lab-experiments',
    );
  });
});
