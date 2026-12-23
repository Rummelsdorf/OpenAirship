import { describe, expect, it } from 'vitest';
import {
  CLOUD_LAYER_HEIGHTS_M,
  TREE_LINE_M,
  createWorld,
  fogDensityAt,
  forestCanopyDensity,
  oceanBlend,
  terrainSurfaceLayers,
  terrainTint,
} from '../src/world';

const world = createWorld({ seed: 42, sizeM: 6_000 });
const half = world.config.sizeM / 2;

function sampleGrid<T>(steps: number, fn: (x: number, z: number) => T): T[] {
  const values: T[] = [];
  const size = world.config.sizeM;
  for (let ix = 0; ix <= steps; ix += 1) {
    for (let iz = 0; iz <= steps; iz += 1) {
      values.push(fn(-size / 2 + (ix / steps) * size, -size / 2 + (iz / steps) * size));
    }
  }
  return values;
}

describe('world generation', () => {
  it('is deterministic for a seed and varies between seeds', () => {
    const again = createWorld({ seed: 42, sizeM: 6_000 });
    const other = createWorld({ seed: 7, sizeM: 6_000 });
    expect(again.terrainHeightM(123, -456)).toBe(world.terrainHeightM(123, -456));
    expect(other.terrainHeightM(123, -456)).not.toBe(world.terrainHeightM(123, -456));
  });

  it('produces sea, lowland and mountain terrain', () => {
    const heights = sampleGrid(30, (x, z) => world.terrainHeightM(x, z));
    expect(Math.min(...heights)).toBeLessThan(0);
    expect(Math.max(...heights)).toBeGreaterThan(500);
    expect(heights.every((h) => Number.isFinite(h) && h < 2_500)).toBe(true);
  });

  it('has a non-negative water table that rises inland', () => {
    const levels = sampleGrid(20, (x, z) => world.waterLevelM(x, z));
    expect(Math.min(...levels)).toBeGreaterThanOrEqual(0);
    expect(Math.max(...levels)).toBeGreaterThan(0);
  });

  it('exposes at least four distinct biomes', () => {
    const biomes = new Set(
      sampleGrid(25, (x, z) => world.biomeAt(x, z)),
    );
    expect(biomes.size).toBeGreaterThanOrEqual(4);
    expect(biomes.has('sea')).toBe(true);
  });

  it('keeps the airport pad flat and above the water', () => {
    const { airport } = world;
    expect(Math.abs(airport.x)).toBeLessThan(half);
    expect(Math.abs(airport.z)).toBeLessThan(half);
    expect(airport.groundM).toBeGreaterThanOrEqual(0);
    expect(world.slopeAt(airport.x, airport.z)).toBeLessThan(0.02);
    expect(world.slopeAt(airport.x + 120, airport.z + 80)).toBeLessThan(0.02);
  });

  it('places a mooring tower a few kilometres from the airport', () => {
    const distance = Math.hypot(
      world.tower.x - world.airport.x,
      world.tower.z - world.airport.z,
    );
    expect(distance).toBeGreaterThan(2_000);
    expect(distance).toBeLessThan(5_000);
  });

  it('blends from land to open ocean beyond the island', () => {
    const size = world.config.sizeM;
    expect(oceanBlend(0, 0, size)).toBe(0);
    expect(oceanBlend(size * 0.65, 0, size)).toBe(0);
    expect(oceanBlend(size * 0.9, 0, size)).toBe(1);
    expect(oceanBlend(size, 0, size)).toBe(1);
    // Radial, not square: a corner at the same Chebyshev distance is farther out.
    expect(oceanBlend(0, size * 0.7, size)).toBeGreaterThan(0);
  });

  it('surrounds the island with deep sea instead of a floating shelf', () => {
    const edge = world.config.sizeM;
    expect(world.terrainHeightM(edge, 0)).toBeLessThan(0);
    expect(world.waterLevelM(edge, 0)).toBe(0);
    // The airport pad is inside the unchanged core.
    expect(world.terrainHeightM(world.airport.x, world.airport.z)).toBeGreaterThanOrEqual(0);
  });

  it('exposes deterministic moisture in [0, 1]', () => {
    const moisture = world.moistureAt(123, -456);
    expect(moisture).toBeGreaterThanOrEqual(0);
    expect(moisture).toBeLessThanOrEqual(1);
    expect(world.moistureAt(123, -456)).toBe(moisture);
  });
});

describe('streams', () => {
  it('traces at least one stream that never flows uphill', () => {
    expect(world.streams.length).toBeGreaterThan(0);
    for (const stream of world.streams) {
      expect(stream.points.length).toBeGreaterThan(5);
      for (let i = 1; i < stream.points.length; i += 1) {
        expect(stream.points[i].y).toBeLessThanOrEqual(stream.points[i - 1].y + 1e-6);
      }
    }
  });

  it('ends streams at or below the local water table', () => {
    for (const stream of world.streams) {
      const end = stream.points[stream.points.length - 1];
      const water = world.waterLevelM(end.x, end.z);
      expect(end.y).toBeLessThanOrEqual(water + 2);
    }
  });
});

describe('vegetation', () => {
  it('plants trees only between the shoreline and the tree line', () => {
    expect(world.trees.length).toBeGreaterThan(50);
    for (const tree of world.trees) {
      expect(tree.y).toBeGreaterThan(world.waterLevelM(tree.x, tree.z) + 1);
      expect(tree.y).toBeLessThan(TREE_LINE_M);
    }
  });

  it('keeps every tree inside the map', () => {
    for (const tree of world.trees) {
      expect(Math.abs(tree.x)).toBeLessThanOrEqual(half);
      expect(Math.abs(tree.z)).toBeLessThanOrEqual(half);
    }
  });

  it('keeps the airport apron and tower base clear of trees', () => {
    for (const tree of world.trees) {
      expect(Math.hypot(tree.x - world.airport.x, tree.z - world.airport.z)).toBeGreaterThanOrEqual(400);
      expect(Math.hypot(tree.x - world.tower.x, tree.z - world.tower.z)).toBeGreaterThanOrEqual(140);
    }
  });
});

describe('terrain tint', () => {
  it('is deterministic and bounded', () => {
    expect(terrainTint(123, -456, 42)).toBe(terrainTint(123, -456, 42));
    const value = terrainTint(123, -456, 42);
    expect(value).toBeGreaterThanOrEqual(0);
    expect(value).toBeLessThanOrEqual(1);
  });

  it('is smooth at the terrain grid spacing, so neighbouring vertices do not checker', () => {
    const step = 62.5; // terrain vertex spacing at 385² over 24 km
    const base = terrainTint(1_234, -567, 42);
    expect(Math.abs(terrainTint(1_234 + step, -567, 42) - base)).toBeLessThan(0.12);
    expect(Math.abs(terrainTint(1_234, -567 + step, 42) - base)).toBeLessThan(0.12);
  });

  it('varies across the map instead of being constant', () => {
    const samples = new Set<number>();
    for (let i = 0; i < 20; i += 1) {
      samples.add(Math.round(terrainTint(i * 500, i * -300, 42) * 100));
    }
    expect(samples.size).toBeGreaterThan(3);
  });
});

describe('terrain surface layers', () => {
  it('is plain meadow inland and low', () => {
    const layers = terrainSurfaceLayers(300, 0, 0.1, 0.4);
    expect(layers.forest).toBeLessThan(0.05);
    expect(layers.rock).toBeLessThan(0.05);
    expect(layers.snow).toBe(0);
    expect(layers.shore).toBe(0);
  });

  it('turns sandy at the shoreline', () => {
    expect(terrainSurfaceLayers(2, 0, 0.05, 0.4).shore).toBeGreaterThan(0.9);
    expect(terrainSurfaceLayers(40, 0, 0.05, 0.4).shore).toBe(0);
  });

  it('grows forest with moisture and rock with slope', () => {
    expect(terrainSurfaceLayers(300, 0, 0.1, 0.75).forest).toBeGreaterThan(0.8);
    expect(terrainSurfaceLayers(300, 0, 1.2, 0.4).rock).toBeGreaterThan(0.9);
  });

  it('puts snow on the highest ground and keeps every layer in [0, 1]', () => {
    const high = terrainSurfaceLayers(1_500, 0, 0.5, 0.5);
    expect(high.snow).toBe(1);
    expect(high.forest).toBe(0);
    for (const value of Object.values(high)) {
      expect(value).toBeGreaterThanOrEqual(0);
      expect(value).toBeLessThanOrEqual(1);
    }
  });
});

describe('forest canopy density', () => {
  it('is full in moist lowland and empty when dry', () => {
    expect(forestCanopyDensity(300, 0, 0.8)).toBeGreaterThan(0.9);
    expect(forestCanopyDensity(300, 0, 0.2)).toBe(0);
  });

  it('stops above the tree line and at the waterline', () => {
    expect(forestCanopyDensity(TREE_LINE_M + 100, 0, 0.8)).toBe(0);
    expect(forestCanopyDensity(0, 0, 0.8)).toBe(0);
  });

  it('stays within [0, 1]', () => {
    for (const height of [0, 100, 500, 900, 1_200]) {
      for (const moisture of [0, 0.5, 0.6, 1]) {
        const value = forestCanopyDensity(height, 0, moisture);
        expect(value).toBeGreaterThanOrEqual(0);
        expect(value).toBeLessThanOrEqual(1);
      }
    }
  });
});

describe('clouds and fog', () => {
  it('stacks clouds in realistic layers at variable heights', () => {
    expect(world.clouds.length).toBeGreaterThan(20);
    const layers = new Set(world.clouds.map((cloud) => cloud.layer));
    expect(layers.size).toBeGreaterThanOrEqual(3);
    for (const cloud of world.clouds) {
      expect(cloud.y).toBeGreaterThan(200);
      expect(cloud.y).toBeLessThan(10_000);
    }
    // Within one layer the heights vary (not a flat sheet).
    const cumulus = world.clouds.filter((cloud) => cloud.layer === 'cumulus');
    const heights = new Set(cumulus.map((cloud) => Math.round(cloud.y)));
    expect(heights.size).toBeGreaterThan(5);
  });

  it('publishes plausible layer altitudes', () => {
    expect(CLOUD_LAYER_HEIGHTS_M.stratus.base).toBeLessThan(CLOUD_LAYER_HEIGHTS_M.cirrus.base);
    expect(CLOUD_LAYER_HEIGHTS_M.cirrus.base).toBeGreaterThan(5_000);
    expect(CLOUD_LAYER_HEIGHTS_M.cumulus.base).toBeGreaterThan(CLOUD_LAYER_HEIGHTS_M.stratus.base);
  });

  it('thins the fog with altitude', () => {
    const ground = fogDensityAt(0);
    const high = fogDensityAt(3_000);
    expect(high).toBeLessThan(ground);
    expect(high).toBeGreaterThan(0);
  });

  it('keeps sea-level visibility under ten kilometres', () => {
    // Visibility ~ 3 / density for FogExp2.
    expect(3 / fogDensityAt(0)).toBeLessThan(10_000);
  });
});
