import {
  ORTHOGRAPHIC_EXTENT_FACTOR,
  chooseRulerLengthUm,
  maxStoredRadiusUm,
  orthographicPanelMetrics,
  orthographicScaleUmPerPx,
  physicalLengthToPx,
  projectedDiameterPx,
  subpixelWarningText,
} from './metricReplayScale';

describe('metricReplayScale orthographic panel', () => {
  test('uses s = 2.6 R_max / min(W, H) and matches the Review 06 worked example', () => {
    // 240×240 CSS px, R_max = 150 µm → s = 1.625 µm/px;
    // R = 0.1 µm → d_px = 0.123 CSS pixels.
    const scale = orthographicScaleUmPerPx({
      rMaxUm: 150,
      widthPx: 240,
      heightPx: 240,
    });
    expect(scale.ok).toBe(true);
    expect(scale.scaleUmPerPx).toBeCloseTo(
      (ORTHOGRAPHIC_EXTENT_FACTOR * 150) / 240,
      12,
    );
    expect(scale.scaleUmPerPx).toBeCloseTo(1.625, 12);

    const diameter = projectedDiameterPx(0.1, scale.scaleUmPerPx);
    expect(diameter).toBeCloseTo(0.123076923076923, 12);
    expect(diameter).toBeLessThan(1);

    const metrics = orthographicPanelMetrics({
      radiusUm: 0.1,
      rMaxUm: 150,
      widthPx: 240,
      heightPx: 240,
    });
    expect(metrics.ok).toBe(true);
    expect(metrics.isSubpixel).toBe(true);
    expect(metrics.diameterPx).toBeCloseTo(0.123076923076923, 12);
    expect(subpixelWarningText(metrics)).toMatch(/below one CSS pixel/i);
    expect(subpixelWarningText(metrics)).toMatch(/0\.100000 µm/);
  });

  test('ruler and projected diameter share the same scale s', () => {
    const scale = orthographicScaleUmPerPx({
      rMaxUm: 10,
      widthPx: 300,
      heightPx: 200,
    });
    expect(scale.ok).toBe(true);
    expect(scale.minSidePx).toBe(200);
    expect(scale.scaleUmPerPx).toBeCloseTo((2.6 * 10) / 200, 12);

    const diameter = projectedDiameterPx(10, scale.scaleUmPerPx);
    const radiusPx = physicalLengthToPx(10, scale.scaleUmPerPx);
    expect(diameter).toBeCloseTo(2 * radiusPx, 12);

    const rulerUm = chooseRulerLengthUm({
      rMaxUm: 10,
      scaleUmPerPx: scale.scaleUmPerPx,
      minSidePx: scale.minSidePx,
    });
    const rulerPx = physicalLengthToPx(rulerUm, scale.scaleUmPerPx);
    expect(rulerPx).toBeCloseTo(rulerUm / scale.scaleUmPerPx, 12);
  });

  test('keeps a constant extent from maximum stored radius across samples', () => {
    expect(maxStoredRadiusUm([
      { radius_um: 10 },
      { radius_um: 8.2 },
      { radius_um: 11.2 },
    ])).toBe(11.2);

    const atMax = orthographicPanelMetrics({
      radiusUm: 11.2,
      rMaxUm: 11.2,
      widthPx: 240,
      heightPx: 240,
    });
    const atMin = orthographicPanelMetrics({
      radiusUm: 8.2,
      rMaxUm: 11.2,
      widthPx: 240,
      heightPx: 240,
    });
    expect(atMax.scaleUmPerPx).toBe(atMin.scaleUmPerPx);
    expect(atMax.isSubpixel).toBe(false);
    expect(subpixelWarningText(atMax)).toBeNull();
  });

  test('refuses non-positive panel size or radius', () => {
    expect(orthographicScaleUmPerPx({
      rMaxUm: 0,
      widthPx: 240,
      heightPx: 240,
    }).ok).toBe(false);
    expect(orthographicScaleUmPerPx({
      rMaxUm: 10,
      widthPx: 0,
      heightPx: 240,
    }).ok).toBe(false);
    expect(projectedDiameterPx(-1, 1)).toBeNull();
    expect(maxStoredRadiusUm([])).toBeNull();
  });
});
