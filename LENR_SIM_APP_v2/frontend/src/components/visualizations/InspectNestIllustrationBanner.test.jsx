import React from 'react';
import { render, screen } from '../../tests/test-utils';
import InspectNestIllustrationBanner from './InspectNestIllustrationBanner';
import { INSPECT_NEST_ILLUSTRATION_NOTE } from '../../utils/vizPresentationMode';

describe('InspectNestIllustrationBanner', () => {
  test('labels the 3-D nest as illustration, not nested physical geometry', () => {
    render(<InspectNestIllustrationBanner />);
    expect(screen.getByTestId('inspect-nest-illustration-banner')).toHaveTextContent(
      INSPECT_NEST_ILLUSTRATION_NOTE,
    );
    expect(screen.getByTestId('inspect-nest-illustration-chip')).toHaveTextContent(
      /Illustration only/i,
    );
    expect(screen.getByTestId('inspect-nest-illustration-banner')).toHaveTextContent(
      /cannot be drawn to scale/i,
    );
    expect(screen.getByTestId('inspect-nest-illustration-banner')).toHaveTextContent(
      /not evidence of lattice-confined fusion/i,
    );
  });
});
