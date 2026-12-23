import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { DEFAULT_DESIGN } from '../src/data';
import { hullGeometry } from '../src/physics';
import { buildAirship } from '../src/three/airshipModel';

describe('procedural airship model', () => {
  it('builds a hull with the expected overall dimensions', () => {
    const group = buildAirship(DEFAULT_DESIGN);
    const box = new THREE.Box3().setFromObject(group);
    const size = box.getSize(new THREE.Vector3());
    const { length, diameter } = hullGeometry(DEFAULT_DESIGN.volume, DEFAULT_DESIGN.fineness);

    expect(size.x).toBeGreaterThan(length * 0.95);
    expect(size.x).toBeLessThan(length * 1.05);
    expect(size.y).toBeGreaterThan(diameter * 0.8);
    expect(size.z).toBeGreaterThan(diameter * 0.8);
  });

  it('creates one propeller per engine and keeps the model centred', () => {
    const group = buildAirship(DEFAULT_DESIGN);
    const propellers = group.userData.propellers as THREE.Object3D[];
    const dimensions = group.userData.dimensions as {
      length: number;
      diameter: number;
    };

    expect(propellers).toHaveLength(DEFAULT_DESIGN.engineCount);
    expect(dimensions.length).toBeGreaterThan(0);
    expect(dimensions.diameter).toBeGreaterThan(0);

    const box = new THREE.Box3().setFromObject(group);
    const center = box.getCenter(new THREE.Vector3());
    expect(Math.abs(center.x)).toBeLessThan(1);
  });

  it('sizes the gondola to the physics width and tilts pods when thrust vectoring is on', () => {
    const vectored = buildAirship(DEFAULT_DESIGN);
    const fixed = buildAirship({ ...DEFAULT_DESIGN, vectoredThrust: false });
    const { diameter } = hullGeometry(DEFAULT_DESIGN.volume, DEFAULT_DESIGN.fineness);
    expect(vectored.userData.gondolaWidth).toBeCloseTo(diameter * 0.32, 1);
    const tilted = vectored.userData.enginePods as THREE.Object3D[];
    const untilted = fixed.userData.enginePods as THREE.Object3D[];
    expect(tilted).toHaveLength(DEFAULT_DESIGN.engineCount);
    // Positive z-rotation tilts the pusher axis upward.
    expect(tilted.every((pod) => pod.rotation.z > 0.1)).toBe(true);
    expect(untilted.every((pod) => pod.rotation.z === 0)).toBe(true);
  });

  it('mounts every engine pod outside the hull so it stays visible', () => {
    const group = buildAirship(DEFAULT_DESIGN);
    const pods = group.userData.enginePods as THREE.Object3D[];
    const { length, diameter } = hullGeometry(DEFAULT_DESIGN.volume, DEFAULT_DESIGN.fineness);
    for (const pod of pods) {
      const t = (pod.position.x + length / 2) / length;
      const hullRadius = (diameter / 2) * Math.sqrt(Math.max(0, 1 - (2 * t - 1) ** 2));
      const radial = Math.hypot(pod.position.y, pod.position.z);
      expect(radial).toBeGreaterThan(hullRadius + diameter * 0.02);
    }
  });
});
