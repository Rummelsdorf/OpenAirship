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

  it('bump-maps the canopy with seamless repeating crown relief', () => {
    const material = canopy!.material as THREE.MeshStandardMaterial;
    expect(material.bumpMap).not.toBeNull();
    expect(material.bumpScale).toBeGreaterThan(0.5);
    expect(material.bumpMap!.wrapS).toBe(THREE.RepeatWrapping);
    expect(material.bumpMap!.wrapT).toBe(THREE.RepeatWrapping);
    const uvs = canopy!.geometry.getAttribute('uv');
    expect(uvs).toBeDefined();
    expect(uvs.count).toBe(canopy!.geometry.getAttribute('position').count);

    const image = material.bumpMap!.image as {
      data: Uint8Array;
      width: number;
      height: number;
    };
    const levels = new Set<number>();
    for (let i = 0; i < image.data.length; i += 4) {
      levels.add(image.data[i]);
      expect(image.data[i + 3]).toBe(255);
    }
    expect(levels.size).toBeGreaterThan(20);
    // The noise must wrap seamlessly across the texture seam, not jump.
    const size = image.width;
    let seam = 0;
    let interior = 0;
    for (let row = 0; row < size; row += 1) {
      const at = (x: number) => image.data[(row * size + x) * 4];
      seam += Math.abs(at(0) - at(size - 1));
      interior += Math.abs(at(size / 2 - 1) - at(size / 2));
    }
    expect(seam).toBeLessThan(interior * 2 + size * 2);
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
