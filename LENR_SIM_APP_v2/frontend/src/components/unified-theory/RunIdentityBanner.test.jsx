import React from 'react';
import { fireEvent, render, screen } from '../../tests/test-utils';
import RunIdentityBanner from './RunIdentityBanner';

describe('RunIdentityBanner', () => {
  test('shows inputs changed copy and action buttons', () => {
    const onRunAgain = jest.fn();
    const onRestore = jest.fn();
    render(
      <RunIdentityBanner
        inputsChanged
        lastRunLabel="20 kHz"
        runId="run-123"
        onRunAgain={onRunAgain}
        onRestoreInputs={onRestore}
        isLoading={false}
      />,
    );
    expect(screen.getByTestId('run-identity-changed')).toHaveTextContent('last run 20 kHz');
    fireEvent.click(screen.getByTestId('run-identity-run-again'));
    fireEvent.click(screen.getByTestId('run-identity-restore'));
    expect(onRunAgain).toHaveBeenCalled();
    expect(onRestore).toHaveBeenCalled();
  });
});