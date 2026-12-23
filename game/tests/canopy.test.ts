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

  it('keeps a leaf texture with gaps and a distance-forgiving alpha cutoff', () => {
    const material = canopy!.material as THREE.MeshStandardMaterial;
    expect(material.map).not.toBeNull();
    const image = material.map!.image as { data: Uint8Array };
    const alphas = new Set<number>();
    for (let i = 3; i < image.data.length; i += 4) alphas.add(image.data[i]);
    // Transparent spots for the gaps, opaque leaves for the mass.
    expect(alphas.has(0)).toBe(true);
    expect(alphas.has(255)).toBe(true);
    // A hard 0.5 cutoff makes mip-averaged foliage disappear at distance.
    expect(material.alphaTest).toBeLessThanOrEqual(0.25);
  });
});
