import React from 'react';
import { render, screen } from '../../tests/test-utils';
import StaticFccReference from './StaticFccReference';

describe('StaticFccReference panel', () => {
  test('labels the panel as a static geometric FCC reference with nm spacing', () => {
    render(<StaticFccReference parameters={{ hostMaterial: 'palladium' }} />);

    expect(screen.getByTestId('static-fcc-reference')).toBeInTheDocument();
    expect(screen.getByTestId('static-fcc-reference-contract')).toHaveTextContent(
      /no simulated occupancy/i,
    );
    expect(screen.getByTestId('static-fcc-reference-contract')).toHaveTextContent(
      /no atomic motion/i,
    );
    expect(screen.getByTestId('static-fcc-reference-contract')).toHaveTextContent(
      /not the animated lattice/i,
    );
    expect(screen.getByTestId('static-fcc-reference-lattice-constant')).toHaveTextContent(
      /0\.3890 nm/,
    );
    expect(screen.getByTestId('static-fcc-reference-nearest-neighbor')).toHaveTextContent(/nm/);
    expect(screen.getByTestId('static-fcc-reference-svg')).toBeInTheDocument();
    expect(screen.getByTestId('static-fcc-site-c000')).toBeInTheDocument();
    expect(screen.getByTestId('static-fcc-site-fxy0')).toBeInTheDocument();
    expect(screen.getByTestId('static-fcc-reference-contract')).toHaveTextContent(
      /Geometric reference — no simulated occupancy/,
    );
  });

  test('flags non-FCC hosts while keeping ideal FCC geometry', () => {
    render(<StaticFccReference parameters={{ hostMaterial: 'titanium' }} />);

    expect(screen.getByTestId('static-fcc-reference-non-fcc')).toHaveTextContent(
      /Host is not FCC/i,
    );
    expect(screen.getByTestId('static-fcc-reference-material')).toHaveTextContent(/Titanium/);
    expect(screen.getByTestId('static-fcc-reference-material')).toHaveTextContent(/HCP/);
    expect(screen.getByTestId('static-fcc-reference-lattice-constant')).toHaveTextContent(
      /0\.3890 nm/,
    );
  });

  test('defaults to palladium when host material is omitted', () => {
    render(<StaticFccReference parameters={{}} />);
    expect(screen.getByTestId('static-fcc-reference-material')).toHaveTextContent(/Palladium/);
    expect(screen.getByTestId('static-fcc-reference-claim-tier')).toHaveTextContent(
      /Established reference/i,
    );
  });
});
