import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { buildWindStreaks, updateWindStreaks } from '../src/three/flightScene';

describe('wind streaks', () => {
  it('is deterministic for the same index scatter', () => {
    const a = buildWindStreaks(50);
    const b = buildWindStreaks(50);
    expect(Array.from(a.particles)).toEqual(Array.from(b.particles));
  });

  it('advances the streaks with the relative airflow', () => {
    const streaks = buildWindStreaks(10);
    const before = Float32Array.from(streaks.particles);
    updateWindStreaks(streaks, new THREE.Vector3(), new THREE.Vector3(10, 0, 0), 1);
    expect(streaks.particles[0]).not.toBe(before[0]);
    // Streak endpoints trail the particle along the flow direction.
    expect(streaks.positions[3]).toBeLessThan(streaks.positions[0]);
    expect(streaks.positions[4]).toBeCloseTo(streaks.positions[1], 6);
  });

  it('keeps particles inside the box that follows the ship', () => {
    const streaks = buildWindStreaks(200, new THREE.Vector3(100, 50, 100));
    const center = new THREE.Vector3(1_000, 500, -2_000);
    for (let i = 0; i < 100; i += 1) {
      updateWindStreaks(streaks, center, new THREE.Vector3(40, -6, 25), 0.1);
    }
    for (let i = 0; i < streaks.count; i += 1) {
      expect(Math.abs(streaks.particles[i * 3] - center.x)).toBeLessThanOrEqual(100.001);
      expect(Math.abs(streaks.particles[i * 3 + 1] - center.y)).toBeLessThanOrEqual(50.001);
      expect(Math.abs(streaks.particles[i * 3 + 2] - center.z)).toBeLessThanOrEqual(100.001);
    }
  });
});
