import React from 'react';
import { screen, fireEvent } from '@testing-library/react';
import { render } from '../../tests/test-utils';
import UnifiedWayfinding from './UnifiedWayfinding';

describe('UnifiedWayfinding', () => {
  it('renders What to do next with Visual / Models / Open Q legend and honesty line', () => {
    render(<UnifiedWayfinding />);
    expect(screen.getByTestId('unified-wayfinding')).toBeInTheDocument();
    expect(screen.getByText('What to do next')).toBeInTheDocument();
    expect(screen.getByText(/Named case → Run → result → literature → Open Q/i)).toBeInTheDocument();
    expect(screen.queryByText(/research preview of model outputs/i)).not.toBeInTheDocument();
    expect(screen.getByLabelText(/Visual:/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/Models:/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/Open Q:/i)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: /Theory Paper/i })).toHaveAttribute('href', '/theory-paper');
  });

  it('invokes onSelectTab for legend buttons', () => {
    const onSelectTab = jest.fn();
    render(<UnifiedWayfinding onSelectTab={onSelectTab} />);
    fireEvent.click(screen.getByLabelText(/Open Q:/i));
    expect(onSelectTab).toHaveBeenCalledWith('open-questions');
  });
});
