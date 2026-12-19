import { useEffect, useState } from 'react';

const DEFAULT_MIN_HEIGHT = 240;
const DEFAULT_MAX_HEIGHT = 560;
const DEFAULT_ASPECT = 16 / 10;

/**
 * Measure a parent element and return CSS pixel size + DPR-scaled backing store dimensions.
 * @param {React.RefObject<HTMLElement>} containerRef
 * @param {{ minHeight?: number, maxHeight?: number, aspectRatio?: number }} options
 */
export function useAdaptiveCanvasSize(containerRef, options = {}) {
  const minHeight = options.minHeight ?? DEFAULT_MIN_HEIGHT;
  const maxHeight = options.maxHeight ?? DEFAULT_MAX_HEIGHT;
  const aspectRatio = options.aspectRatio ?? DEFAULT_ASPECT;

  const [size, setSize] = useState({
    cssWidth: 320,
    cssHeight: 200,
    pixelWidth: 320,
    pixelHeight: 200,
    dpr: 1,
  });

  useEffect(() => {
    const node = containerRef.current;
    if (!node || typeof ResizeObserver === 'undefined') return undefined;

    const measure = () => {
      const cssWidth = Math.max(1, Math.floor(node.clientWidth));
      let cssHeight = Math.round(cssWidth / aspectRatio);
      cssHeight = Math.min(maxHeight, Math.max(minHeight, cssHeight));
      const dpr = typeof window !== 'undefined' ? Math.min(window.devicePixelRatio || 1, 3) : 1;
      setSize({
        cssWidth,
        cssHeight,
        pixelWidth: Math.max(1, Math.round(cssWidth * dpr)),
        pixelHeight: Math.max(1, Math.round(cssHeight * dpr)),
        dpr,
      });
    };

    measure();
    const ro = new ResizeObserver(measure);
    ro.observe(node);
    return () => ro.disconnect();
  }, [containerRef, aspectRatio, maxHeight, minHeight]);

  return size;
}