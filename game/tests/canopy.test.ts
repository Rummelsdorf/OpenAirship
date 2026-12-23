import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { createWorld } from '../src/world';
import { buildCanopy } from '../src/three/flightScene';

const world = createWorld();
const extent = world.config.sizeM * 2;
const resolution = 385;
const field = world.heightField(resolution, extent);
const canopy = buildCanopy(world, field, resolution, extent, 2);

describe('forest canopy mesh', () => {
  it('builds a canopy mass above the ground over forest regions', () => {
    expect(canopy).not.toBeNull();
    const positions = canopy!.geometry.getAttribute('position');
    expect(positions.count).toBeGreaterThan(100);

    let lifted = 0;
    for (let i = 0; i < positions.count; i += 1) {
      const x = positions.getX(i);
      const y = positions.getY(i);
      const z = positions.getZ(i);
      const ground = world.terrainHeightM(x, z);
      expect(y).toBeGreaterThanOrEqual(ground - 0.01);
      expect(y - ground).toBeLessThanOrEqual(12.01);
      if (y - ground > 1) lifted += 1;
    }
    // Most canopy vertices sit meaningfully above the terrain, not on it.
    expect(lifted).toBeGreaterThan(positions.count / 2);
  });

  it('is opaque and untextured, without alpha discard or double-sided overdraw', () => {
    const material = canopy!.material as THREE.MeshStandardMaterial;
    expect(material.map).toBeNull();
    expect(material.transparent).toBe(false);
    expect(material.alphaTest).toBe(0);
    expect(material.side).toBe(THREE.FrontSide);
    expect(material.vertexColors).toBe(true);
  });

  it('uses varied natural greens instead of one tiled canopy colour', () => {
    const colors = canopy!.geometry.getAttribute('color');
    expect(colors).toBeDefined();
    const quantised = new Set<string>();
    let greenDominant = 0;
    let minGreenOverRed = Infinity;
    let maxGreenOverRed = -Infinity;
    for (let i = 0; i < colors.count; i += 1) {
      const r = colors.getX(i);
      const g = colors.getY(i);
      const b = colors.getZ(i);
      if (g > r && g > b) greenDominant += 1;
      const ratio = g / Math.max(r, 1e-4);
      minGreenOverRed = Math.min(minGreenOverRed, ratio);
      maxGreenOverRed = Math.max(maxGreenOverRed, ratio);
      quantised.add(
        `${Math.round(r * 255)},${Math.round(g * 255)},${Math.round(b * 255)}`,
      );
    }
    // Every vertex is a green (not grey), with many distinct shades and a
    // real spread between deep conifer green and lighter sunlit foliage.
    expect(greenDominant).toBeGreaterThan(colors.count * 0.95);
    expect(quantised.size).toBeGreaterThan(20);
    expect(maxGreenOverRed - minGreenOverRed).toBeGreaterThan(0.3);
  });
});
