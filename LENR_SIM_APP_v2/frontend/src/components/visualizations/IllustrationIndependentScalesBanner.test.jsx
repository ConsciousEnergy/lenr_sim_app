import React from 'react';
import { render, screen } from '../../tests/test-utils';
import IllustrationIndependentScalesBanner from './IllustrationIndependentScalesBanner';
import { ILLUSTRATION_INDEPENDENT_SCALES_NOTE } from '../../utils/vizPresentationMode';

describe('IllustrationIndependentScalesBanner', () => {
  test('labels independent bubble and lattice scales', () => {
    render(<IllustrationIndependentScalesBanner parameters={{ hostMaterial: 'palladium' }} />);
    expect(screen.getByTestId('illustration-independent-scales-banner')).toHaveTextContent(
      ILLUSTRATION_INDEPENDENT_SCALES_NOTE,
    );
    expect(screen.getByTestId('illustration-lattice-scale-label')).toHaveTextContent(/lattice regime/i);
    expect(screen.getByText(/Bubble display: R\/R₀ clamped/)).toBeInTheDocument();
  });
});