import {
  buildStaticFccReference,
  FCC_CONVENTIONAL_SITES,
  FCC_REFERENCE_COPY,
  formatNm,
  metersToNm,
  projectFccIsometric,
} from './fccReference';

describe('fccReference static geometric helpers', () => {
  test('exposes Review 06 static FCC contract copy', () => {
    expect(FCC_REFERENCE_COPY.title).toMatch(/Static geometric FCC reference/i);
    expect(FCC_REFERENCE_COPY.contract).toMatch(/no simulated occupancy/i);
    expect(FCC_REFERENCE_COPY.contract).toMatch(/no atomic motion/i);
    expect(FCC_REFERENCE_COPY.contract).toMatch(/not the animated lattice/i);
  });

  test('converts palladium lattice spacing to nm only', () => {
    const reference = buildStaticFccReference({ hostMaterial: 'palladium' });
    expect(reference.ok).toBe(true);
    expect(reference.hostIsFcc).toBe(true);
    expect(reference.latticeConstantNm).toBeCloseTo(0.389, 6);
    expect(reference.nearestNeighborNm).toBeCloseTo(0.389 / Math.sqrt(2), 6);
    expect(formatNm(reference.latticeConstantNm)).toBe('0.3890 nm');
    expect(metersToNm(3.89e-10)).toBeCloseTo(0.389, 10);
  });

  test('keeps an ideal FCC cell for non-FCC hosts using Pd spacing', () => {
    const reference = buildStaticFccReference({ hostMaterial: 'titanium' });
    expect(reference.ok).toBe(true);
    expect(reference.hostIsFcc).toBe(false);
    expect(reference.hostStructure).toBe('hcp');
    expect(reference.spacingSourceKey).toBe('palladium');
    expect(reference.latticeConstantNm).toBeCloseTo(0.389, 6);
    expect(reference.note).toMatch(/Ideal FCC geometric spacing/i);
    expect(reference.note).toMatch(/not the animated lattice/i);
  });

  test('lists conventional FCC sites with no occupancy or motion fields', () => {
    const reference = buildStaticFccReference({ hostMaterial: 'nickel' });
    expect(reference.sites).toHaveLength(FCC_CONVENTIONAL_SITES.length);
    expect(reference.sites.some((site) => site.role === 'face')).toBe(true);
    reference.sites.forEach((site) => {
      expect(site).not.toHaveProperty('occupancy');
      expect(site).not.toHaveProperty('velocity');
      expect(site).not.toHaveProperty('isActive');
      expect(site).not.toHaveProperty('element');
    });
  });

  test('projects isometric coordinates without animation state', () => {
    const origin = projectFccIsometric([0, 0, 0], {
      originX: 100,
      originY: 100,
      cellPx: 80,
    });
    const far = projectFccIsometric([1, 0, 0], {
      originX: 100,
      originY: 100,
      cellPx: 80,
    });
    expect(origin).toEqual({ x: 100, y: 100 });
    expect(far.x).toBeGreaterThan(origin.x);
    expect(far.y).toBeLessThan(origin.y);
  });
});
