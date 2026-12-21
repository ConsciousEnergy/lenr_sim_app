import React from 'react';
import { screen, fireEvent } from '@testing-library/react';
import { render } from '../tests/test-utils';
import DashboardNew from './DashboardNew';

jest.mock('../components/physics/TheoryTestbedCard', () => () => (
  <div data-testid="theory-testbed-card-stub">Theory Testbed card</div>
));

jest.mock('../components/dashboard/DashboardSystemStatusCard', () => () => (
  <div data-testid="dashboard-system-status-stub">System status</div>
));

describe('DashboardNew first-visit path', () => {
  it('leads with a named case and keeps peer simulations under More simulations', () => {
    render(<DashboardNew />);

    expect(screen.getByRole('button', { name: /Run a named case/i })).toBeInTheDocument();
    expect(screen.getByText('Named case')).toBeInTheDocument();
    expect(screen.getByText('Model result')).toBeInTheDocument();
    expect(screen.getByText('Literature comparison')).toBeInTheDocument();
    expect(screen.getByText('Open questions')).toBeInTheDocument();

    const path = screen.getByTestId('dashboard-researcher-path');
    expect(path).toHaveTextContent('1. Case');
    expect(path).toHaveTextContent('2. Result');
    expect(path).toHaveTextContent('3. Literature');
    expect(path).toHaveTextContent('4. Open Questions');
    expect(path.textContent.indexOf('1. Case')).toBeLessThan(path.textContent.indexOf('2. Result'));
    expect(path.textContent.indexOf('2. Result')).toBeLessThan(path.textContent.indexOf('3. Literature'));
    expect(path.textContent.indexOf('3. Literature')).toBeLessThan(path.textContent.indexOf('4. Open Questions'));

    expect(screen.getByLabelText('Unified LENR Theory')).toBeInTheDocument();
    expect(screen.getByLabelText('Analytics')).toBeInTheDocument();
    expect(screen.getByTestId('dashboard-research-guide')).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Research guide' })).toBeInTheDocument();
    const namedCase = screen.getByRole('button', { name: /Run a named case/i });
    const guide = screen.getByTestId('dashboard-research-guide');
    expect(namedCase.compareDocumentPosition(guide) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(screen.queryByLabelText('Quantum Tunneling')).not.toBeInTheDocument();
    expect(screen.queryByLabelText('Bubble Fusion')).not.toBeInTheDocument();
    expect(screen.queryByTestId('theory-testbed-card-stub')).not.toBeInTheDocument();

    fireEvent.click(screen.getByTestId('dashboard-advanced-tools').querySelector('button'));
    expect(screen.getByLabelText('Quantum Tunneling')).toBeVisible();
    expect(screen.getByLabelText('Bubble Fusion')).toBeVisible();
    expect(screen.getByTestId('theory-testbed-card-stub')).toBeVisible();
  });
});
