#!/usr/bin/env node
/**
 * Expands an Open Airship photo-mode shot descriptor into a scene bundle for
 * the Blender renderer (render_shot.py).
 *
 * The world is regenerated with the same deterministic `createWorld()` the
 * game uses, so the offline scene matches the in-browser one for the stored
 * seed. The airship hull is derived from the design's volume and fineness with
 * the same prolate-spheroid formula as `hullGeometry()` in physics.ts.
 *
 * Usage: node tools/export-shot.mjs <shot.json> <bundle.json> [--resolution N]
 *
 * Resolution is the terrain grid size (default 385; 193 was the old value,
 * 62 m facets on a 12 km map. 385 gives ~31 m facets).
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { createWorld } from '../src/world.ts';

const args = process.argv.slice(2);
let inputPath = '';
let outputPath = '';
let RESOLUTION = 385;
for (let i = 0; i < args.length; i += 1) {
  if (args[i] === '--resolution') {
    RESOLUTION = Number(args[i + 1]);
    i += 1;
  } else if (!inputPath) {
    inputPath = args[i];
  } else {
    outputPath = args[i];
  }
}
if (!inputPath || !outputPath || !Number.isFinite(RESOLUTION) || RESOLUTION < 33) {
  console.error('usage: node tools/export-shot.mjs <shot.json> <bundle.json> [--resolution N]');
  process.exit(1);
}

const BIOME_IDS = ['sea', 'shore', 'meadow', 'forest', 'rock', 'snow'];

// Same prolate-spheroid geometry as hullGeometry() in src/physics.ts.
function hullGeometry(volume, fineness) {
  const length = Math.cbrt((6 * volume * fineness * fineness) / Math.PI);
  return { length, diameter: length / fineness };
}

function round(value, digits) {
  const factor = 10 ** digits;
  return Math.round(value * factor) / factor;
}

const descriptor = JSON.parse(readFileSync(inputPath, 'utf8'));
const worldConfig = descriptor.world ?? {};
const world = createWorld({
  seed: worldConfig.seed,
  sizeM: worldConfig.sizeM,
  lakeLevelM: worldConfig.lakeLevelM,
});

const size = world.config.sizeM;
const half = size / 2;
const step = size / (RESOLUTION - 1);
const heights = new Array(RESOLUTION * RESOLUTION);
const waters = new Array(RESOLUTION * RESOLUTION);
const biomes = new Array(RESOLUTION * RESOLUTION);
for (let iz = 0; iz < RESOLUTION; iz += 1) {
  for (let ix = 0; ix < RESOLUTION; ix += 1) {
    const x = -half + ix * step;
    const z = -half + iz * step;
    const index = iz * RESOLUTION + ix;
    heights[index] = round(world.terrainHeightM(x, z), 1);
    waters[index] = round(world.waterLevelM(x, z), 1);
    biomes[index] = BIOME_IDS.indexOf(world.biomeAt(x, z));
  }
}

// The renderer does not need every tree; keep a deterministic subset.
const MAX_TREES = 6_000;
const treeStride = Math.max(1, Math.ceil(world.trees.length / MAX_TREES));
const trees = world.trees.filter((_, index) => index % treeStride === 0).map((tree) => ({
  x: round(tree.x, 1),
  y: round(tree.y, 1),
  z: round(tree.z, 1),
  s: round(tree.scale, 3),
  k: tree.kind === 'conifer' ? 0 : 1,
}));

const design = descriptor.design ?? {};
const geometry = hullGeometry(design.volume ?? 80_000, design.fineness ?? 5);

const bundle = {
  meta: {
    descriptor: inputPath,
    capturedAt: descriptor.capturedAt ?? null,
    seed: world.config.seed,
    sizeM: size,
    generatedAt: new Date().toISOString(),
    note:
      'World regenerated from the stored seed with the current generator; trees are a deterministic subset.',
  },
  design,
  ship: {
    position: descriptor.flight?.position ?? { x: 0, y: 500, z: 0 },
    orientation: descriptor.flight?.orientation ?? { x: 0, y: 0, z: 0, w: 1 },
    lengthM: round(geometry.length, 2),
    diameterM: round(geometry.diameter, 2),
  },
  camera: descriptor.camera,
  environment: descriptor.environment ?? {},
  terrain: {
    resolution: RESOLUTION,
    sizeM: size,
    heights,
    waters,
    biomes,
  },
  trees,
  clouds: world.clouds.map((cloud) => ({
    x: round(cloud.x, 1),
    y: round(cloud.y, 1),
    z: round(cloud.z, 1),
    s: round(cloud.scale, 1),
    o: round(cloud.opacity, 2),
    layer: cloud.layer,
  })),
  streams: world.streams.map((stream) =>
    stream.points.map((point) => [round(point.x, 1), round(point.y, 1), round(point.z, 1)]),
  ),
  sites: { airport: world.airport, tower: world.tower },
};

mkdirSync(dirname(outputPath), { recursive: true });
writeFileSync(outputPath, JSON.stringify(bundle));
console.log(
  `wrote ${outputPath}: ${trees.length} trees, ${bundle.clouds.length} clouds, ${bundle.streams.length} streams, ship ${geometry.length.toFixed(1)} m`,
);
