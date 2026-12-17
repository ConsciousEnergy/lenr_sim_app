import React from 'react';
import { render, screen } from '../../tests/test-utils';
import OrthographicScalePanel from './OrthographicScalePanel';

describe('OrthographicScalePanel', () => {
  let originalRO;

  beforeEach(() => {
    originalRO = global.ResizeObserver;
    global.ResizeObserver = class {
      constructor(callback) {
        this.callback = callback;
      }
      observe() {
        this.callback([{ contentRect: { width: 240, height: 240 } }]);
      }
      disconnect() {}
      unobserve() {}
    };
  });

  afterEach(() => {
    global.ResizeObserver = originalRO;
  });

  test('draws a circle when the projected diameter is above one CSS pixel', () => {
    render(
      <OrthographicScalePanel
        samples={[{ radius_um: 10 }, { radius_um: 8 }, { radius_um: 11 }]}
        radiusUm={10}
      />,
    );
    expect(screen.getByTestId('physical-inspector-ortho-circle')).toBeInTheDocument();
    expect(screen.getByTestId('physical-inspector-ortho-ruler')).toBeInTheDocument();
    expect(screen.queryByTestId('physical-inspector-subpixel-warning')).not.toBeInTheDocument();
    expect(screen.getByTestId('physical-inspector-ortho')).toHaveTextContent(
      /Glow and flashes stay off/i,
    );
  });

  test('warns below one CSS pixel and keeps the numeric radius', () => {
    render(
      <OrthographicScalePanel
        samples={[{ radius_um: 150 }, { radius_um: 0.1 }]}
        radiusUm={0.1}
      />,
    );
    expect(screen.getByTestId('physical-inspector-subpixel-warning')).toHaveTextContent(
      /0\.123.*CSS pixels/i,
    );
    expect(screen.getByTestId('physical-inspector-ortho-radius')).toHaveTextContent('0.100000 µm');
    expect(screen.getByTestId('physical-inspector-ortho-subpixel-mark')).toBeInTheDocument();
    expect(screen.queryByTestId('physical-inspector-ortho-circle')).not.toBeInTheDocument();
  });
});
