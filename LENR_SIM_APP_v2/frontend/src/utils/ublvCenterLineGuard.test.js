import * as THREE from 'three';
import {
  UBLV_FORBIDDEN_CENTER_LINE_OBJECT_NAMES,
  findUblvCenterLineArtifactNames,
  ublvCenterLineArtifactPresent,
} from './ublvCenterLineGuard';
import { createPhononWaveguideRibbon } from './phononElectronViz';

describe('ublvCenterLineGuard', () => {
  test('flags PhononWaveguideRibbon as a forbidden center-line artifact', () => {
    const scene = new THREE.Scene();
    const ribbon = createPhononWaveguideRibbon({ span: 4, y: -5 });
    scene.add(ribbon);

    expect(UBLV_FORBIDDEN_CENTER_LINE_OBJECT_NAMES).toContain('PhononWaveguideRibbon');
    expect(ublvCenterLineArtifactPresent(scene)).toBe(true);
    expect(findUblvCenterLineArtifactNames(scene)).toEqual(['PhononWaveguideRibbon']);

    ribbon.geometry.dispose();
    ribbon.material.dispose();
  });

  test('empty scene passes guard', () => {
    const scene = new THREE.Scene();
    expect(ublvCenterLineArtifactPresent(scene)).toBe(false);
  });

  test('non-gold lattice bonds do not trip guard', () => {
    const scene = new THREE.Scene();
    const geometry = new THREE.BufferGeometry().setFromPoints([
      new THREE.Vector3(-2, -3.5, 0),
      new THREE.Vector3(2, -3.5, 0),
    ]);
    const line = new THREE.Line(
      geometry,
      new THREE.LineBasicMaterial({ color: 0x667788 }),
    );
    line.name = 'LatticeBonds';
    scene.add(line);
    expect(ublvCenterLineArtifactPresent(scene)).toBe(false);
    geometry.dispose();
    line.material.dispose();
  });
});