/**
 * Deterministic procedural world for the flight simulator.
 *
 * Everything here is a pure function of the world seed: terrain, water,
 * biomes, streams, trees and cloud layers. The photo-mode shot descriptor
 * stores the seed, so an offline renderer can rebuild the exact same scene.
 *
 * Coordinates follow the three.js world used by flight.ts: right-handed,
 * y up, x east, z south, origin at the centre of the map.
 *
 * Terrain is a low-poly value-noise landscape: a continental shelf around sea
 * level, rolling hills, ridged mountain ranges with carved valleys, and a
 * locally raised water table inland that fills depressions as lakes.
 * No external noise library is used (the game avoids heavy dependencies).
 */

export type Biome = 'sea' | 'shore' | 'meadow' | 'forest' | 'rock' | 'snow';

export interface WorldConfig {
  seed: number;
  /** Full map extent in metres (square). */
  sizeM: number;
  /** Inland water-table height above sea level for lakes, metres. */
  lakeLevelM: number;
}

export const DEFAULT_WORLD_CONFIG: WorldConfig = {
  seed: 20_261_219,
  sizeM: 12_000,
  lakeLevelM: 24,
};

/** Altitude where trees stop growing (heuristic for a temperate range). */
export const TREE_LINE_M = 950;

/**
 * Realistic cloud-layer altitudes (metres). Typical ranges: stratus
 * 0.3-1 km, cumulus 1-2.5 km, altocumulus 2.5-5 km, cirrus 6-10 km.
 */
export const CLOUD_LAYER_HEIGHTS_M = {
  stratus: { base: 450, thickness: 300 },
  cumulus: { base: 1_150, thickness: 650 },
  altocumulus: { base: 3_300, thickness: 900 },
  cirrus: { base: 8_000, thickness: 1_400 },
} as const;

export type CloudLayer = keyof typeof CLOUD_LAYER_HEIGHTS_M;

export interface StreamPoint {
  x: number;
  y: number;
  z: number;
}

export interface StreamPath {
  source: StreamPoint;
  points: StreamPoint[];
}

export interface TreeInstance {
  x: number;
  y: number;
  z: number;
  scale: number;
  kind: 'conifer' | 'broadleaf';
}

export interface CloudInstance {
  x: number;
  y: number;
  z: number;
  scale: number;
  opacity: number;
  layer: CloudLayer;
}

export interface SiteMarker {
  x: number;
  z: number;
  groundM: number;
}

export interface World {
  config: WorldConfig;
  airport: SiteMarker;
  tower: SiteMarker;
  streams: StreamPath[];
  trees: TreeInstance[];
  clouds: CloudInstance[];
  terrainHeightM(x: number, z: number): number;
  waterLevelM(x: number, z: number): number;
  slopeAt(x: number, z: number): number;
  biomeAt(x: number, z: number): Biome;
  /** Square grid of terrain heights, row-major, resolution x resolution. */
  heightField(resolution: number): Float32Array;
}

function clamp01(value: number): number {
  return Math.min(1, Math.max(0, value));
}

function smoothstep(edge0: number, edge1: number, value: number): number {
  const t = clamp01((value - edge0) / (edge1 - edge0));
  return t * t * (3 - 2 * t);
}

/** Integer hash in [0, 1); the only source of variation in the world. */
function hash2(ix: number, iz: number, seed: number): number {
  let h =
    Math.imul(ix, 374761393) + Math.imul(iz, 668265263) + Math.imul(seed, 1442695041);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}

function valueNoise(x: number, z: number, seed: number): number {
  const ix = Math.floor(x);
  const iz = Math.floor(z);
  const fx = x - ix;
  const fz = z - iz;
  const u = fx * fx * (3 - 2 * fx);
  const v = fz * fz * (3 - 2 * fz);
  const a = hash2(ix, iz, seed);
  const b = hash2(ix + 1, iz, seed);
  const c = hash2(ix, iz + 1, seed);
  const d = hash2(ix + 1, iz + 1, seed);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}

function fbm(x: number, z: number, seed: number, octaves = 4): number {
  let sum = 0;
  let amplitude = 0.5;
  let frequency = 1;
  let normalisation = 0;
  for (let octave = 0; octave < octaves; octave += 1) {
    sum += amplitude * valueNoise(x * frequency, z * frequency, seed + octave * 101);
    normalisation += amplitude;
    amplitude *= 0.5;
    frequency *= 2;
  }
  return sum / normalisation;
}

function ridged(x: number, z: number, seed: number, octaves = 4): number {
  let sum = 0;
  let amplitude = 0.5;
  let frequency = 1;
  let normalisation = 0;
  for (let octave = 0; octave < octaves; octave += 1) {
    const n = 1 - Math.abs(2 * valueNoise(x * frequency, z * frequency, seed + octave * 131) - 1);
    sum += amplitude * n * n;
    normalisation += amplitude;
    amplitude *= 0.5;
    frequency *= 2;
  }
  return sum / normalisation;
}

/** Terrain before the airport pad is levelled. */
function baseTerrainHeightM(x: number, z: number, config: WorldConfig): number {
  const seed = config.seed;
  // Continental shelf: large-scale noise around sea level.
  const continent = (fbm(x / 9_000, z / 9_000, seed) - 0.42) * 260;
  // Rolling lowland hills.
  const hills = (fbm(x / 2_400, z / 2_400, seed + 11) - 0.3) * 110;
  // Mountain ranges where the large-scale mask is high.
  const mountainMask = smoothstep(0.35, 0.65, fbm(x / 5_000, z / 5_000, seed + 23));
  const ridges = ridged(x / 2_800, z / 2_800, seed + 37);
  const mountains = Math.pow(ridges, 1.5) * 1_800 * mountainMask;
  // Valleys carved between ridges.
  const valleys = smoothstep(0.55, 0.95, fbm(x / 3_200, z / 3_200, seed + 53)) * 160 * mountainMask;
  // Fine relief.
  const detail = (fbm(x / 180, z / 180, seed + 71, 3) - 0.5) * 16;
  return continent + hills + mountains - valleys + detail;
}

/**
 * Local water-table height: 0 at the sea coast, rising to the lake level well
 * inland. Depressions below it render as lakes.
 */
function waterLevelAt(x: number, z: number, config: WorldConfig): number {
  const inland = smoothstep(0.52, 0.72, fbm(x / 7_000, z / 7_000, config.seed + 91));
  return config.lakeLevelM * inland;
}

interface PaddedTerrain {
  heightM(x: number, z: number): number;
}

function makePaddedTerrain(
  config: WorldConfig,
  airport: SiteMarker,
): PaddedTerrain {
  const padRadiusM = 320;
  const flatRadiusM = 200;
  return {
    heightM(x, z) {
      const base = baseTerrainHeightM(x, z, config);
      const distance = Math.hypot(x - airport.x, z - airport.z);
      if (distance >= padRadiusM) return base;
      const blend = 1 - smoothstep(flatRadiusM, padRadiusM, distance);
      return base * (1 - blend) + airport.groundM * blend;
    },
  };
}

function slopeOf(heightM: (x: number, z: number) => number, x: number, z: number): number {
  const e = 10;
  const dx = (heightM(x + e, z) - heightM(x - e, z)) / (2 * e);
  const dz = (heightM(x, z + e) - heightM(x, z - e)) / (2 * e);
  return Math.hypot(dx, dz);
}

function findAirportSite(config: WorldConfig): SiteMarker {
  const half = config.sizeM / 2;
  let best: SiteMarker | null = null;
  let bestScore = Number.NEGATIVE_INFINITY;
  const steps = 12;
  for (let ix = -steps; ix <= steps; ix += 1) {
    for (let iz = -steps; iz <= steps; iz += 1) {
      const x = (ix / steps) * half * 0.75;
      const z = (iz / steps) * half * 0.75;
      const h = baseTerrainHeightM(x, z, config);
      const water = waterLevelAt(x, z, config);
      if (h < water + 8) continue;
      const slope = slopeOf((px, pz) => baseTerrainHeightM(px, pz, config), x, z);
      // Flat, low-lying, near the coast (so the sea is reachable), not at the
      // very edge of the map.
      const score =
        -slope * 400 -
        Math.abs(h - 60) * 0.02 -
        (Math.hypot(x, z) / half) * 4 +
        hash2(ix, iz, config.seed + 401) * 0.01;
      if (score > bestScore) {
        bestScore = score;
        best = { x, z, groundM: h };
      }
    }
  }
  if (!best) {
    const h = Math.max(0, baseTerrainHeightM(0, 0, config));
    best = { x: 0, z: 0, groundM: h };
  }
  return best;
}

function findTowerSite(config: WorldConfig, airport: SiteMarker): SiteMarker {
  let best: SiteMarker | null = null;
  let bestSlope = Number.POSITIVE_INFINITY;
  for (const radius of [2_600, 2_900, 3_200]) {
    for (let i = 0; i < 16; i += 1) {
      const angle = (i / 16) * Math.PI * 2;
      const x = airport.x + Math.cos(angle) * radius;
      const z = airport.z + Math.sin(angle) * radius;
      const half = config.sizeM / 2 - 200;
      if (Math.abs(x) > half || Math.abs(z) > half) continue;
      const h = baseTerrainHeightM(x, z, config);
      if (h < waterLevelAt(x, z, config) + 5) continue;
      const slope = slopeOf((px, pz) => baseTerrainHeightM(px, pz, config), x, z);
      if (slope < bestSlope) {
        bestSlope = slope;
        best = { x, z, groundM: h };
      }
    }
  }
  return best ?? { x: airport.x + 2_800, z: airport.z, groundM: airport.groundM };
}

function traceStream(
  heightM: (x: number, z: number) => number,
  waterLevelM: (x: number, z: number) => number,
  sourceX: number,
  sourceZ: number,
  stepM: number,
  maxSteps: number,
): StreamPath | null {
  let x = sourceX;
  let z = sourceZ;
  let y = heightM(x, z);
  const points: StreamPoint[] = [{ x, y, z }];
  const directions = 8;
  for (let step = 0; step < maxSteps; step += 1) {
    const water = waterLevelM(x, z);
    if (y <= water + 0.5) return { source: points[0], points };
    let nextX = x;
    let nextZ = z;
    let nextY = y;
    for (let i = 0; i < directions; i += 1) {
      const angle = (i / directions) * Math.PI * 2;
      const candidateX = x + Math.cos(angle) * stepM;
      const candidateZ = z + Math.sin(angle) * stepM;
      const candidateY = heightM(candidateX, candidateZ);
      if (candidateY < nextY) {
        nextY = candidateY;
        nextX = candidateX;
        nextZ = candidateZ;
      }
    }
    // A local pit with no lower neighbour: discard the stream rather than
    // drawing water flowing uphill.
    if (nextY >= y) return null;
    x = nextX;
    z = nextZ;
    y = nextY;
    points.push({ x, y, z });
  }
  return null;
}

function buildStreams(
  config: WorldConfig,
  heightM: (x: number, z: number) => number,
  waterLevelM: (x: number, z: number) => number,
): StreamPath[] {
  const half = config.sizeM / 2;
  const candidates: Array<{ x: number; z: number; rank: number }> = [];
  const grid = 8;
  for (let ix = 0; ix <= grid; ix += 1) {
    for (let iz = 0; iz <= grid; iz += 1) {
      const x = -half * 0.85 + (ix / grid) * half * 1.7;
      const z = -half * 0.85 + (iz / grid) * half * 1.7;
      if (heightM(x, z) < 320) continue;
      candidates.push({ x, z, rank: hash2(ix, iz, config.seed + 501) });
    }
  }
  candidates.sort((a, b) => a.rank - b.rank);

  const streams: StreamPath[] = [];
  const minSpacingM = Math.max(600, config.sizeM * 0.09);
  for (const candidate of candidates) {
    if (streams.length >= 8) break;
    if (
      streams.some(
        (stream) =>
          Math.hypot(stream.source.x - candidate.x, stream.source.z - candidate.z) <
          minSpacingM,
      )
    ) {
      continue;
    }
    const traced = traceStream(heightM, waterLevelM, candidate.x, candidate.z, 45, 400);
    if (traced) streams.push(traced);
  }
  return streams;
}

function buildTrees(
  config: WorldConfig,
  heightM: (x: number, z: number) => number,
  waterLevelM: (x: number, z: number) => number,
  spacingM = 40,
  maxTrees = 12_000,
): TreeInstance[] {
  const half = config.sizeM / 2;
  const steps = Math.floor(config.sizeM / spacingM);
  const trees: TreeInstance[] = [];
  for (let ix = 0; ix <= steps; ix += 1) {
    for (let iz = 0; iz <= steps; iz += 1) {
      if (trees.length >= maxTrees) return trees;
      const jitterX = hash2(ix, iz, config.seed + 301);
      const jitterZ = hash2(ix, iz, config.seed + 302);
      const x = -half + ix * spacingM + (jitterX - 0.5) * spacingM * 0.9;
      const z = -half + iz * spacingM + (jitterZ - 0.5) * spacingM * 0.9;
      if (Math.abs(x) > half || Math.abs(z) > half) continue;
      const h = heightM(x, z);
      const water = waterLevelM(x, z);
      if (h < water + 3 || h > TREE_LINE_M) continue;
      const moisture = fbm(x / 900, z / 900, config.seed + 311, 3);
      if (moisture < 0.5) continue;
      // Clustered forests rather than an even lawn of trees.
      const density = fbm(x / 260, z / 260, config.seed + 313, 2);
      if (hash2(ix, iz, config.seed + 317) > density * 0.95) continue;
      if (slopeOf(heightM, x, z) > 0.5) continue;
      const kind: TreeInstance['kind'] =
        h > 650 || moisture > 0.62 ? 'conifer' : 'broadleaf';
      trees.push({
        x,
        y: h,
        z,
        scale: 0.7 + hash2(ix, iz, config.seed + 323) * 0.8,
        kind,
      });
    }
  }
  return trees;
}

function buildClouds(config: WorldConfig): CloudInstance[] {
  const clouds: CloudInstance[] = [];
  const layers = Object.entries(CLOUD_LAYER_HEIGHTS_M) as Array<
    [CloudLayer, { base: number; thickness: number }]
  >;
  const spread = config.sizeM * 1.4; // clouds extend past the map edge
  layers.forEach(([layer, { base, thickness }], layerIndex) => {
    const count = 40 - layerIndex * 6;
    for (let i = 0; i < count; i += 1) {
      const rx = hash2(i, layerIndex, config.seed + 601);
      const rz = hash2(i, layerIndex, config.seed + 602);
      const ry = hash2(i, layerIndex, config.seed + 603);
      const ro = hash2(i, layerIndex, config.seed + 604);
      clouds.push({
        x: (rx - 0.5) * spread,
        y: base + ry * thickness,
        z: (rz - 0.5) * spread,
        scale: 160 + ro * 260 + layerIndex * 60,
        opacity: 0.35 + ro * 0.4,
        layer,
      });
    }
  });
  return clouds;
}

/**
 * Exponential haze density (1/m) for a FlightEnvironment altitude, thinning
 * with height above sea level. Humid air is denser. Heuristic scale height
 * 2.2 km, tuned for the three.js FogExp2 in the flight view.
 */
export function fogDensityAt(altitudeM: number, humidity = 0.5): number {
  return 0.00035 * (0.4 + 0.6 * humidity) * Math.exp(-Math.max(0, altitudeM) / 2_200);
}

export function createWorld(partial: Partial<WorldConfig> = {}): World {
  const config: WorldConfig = { ...DEFAULT_WORLD_CONFIG, ...partial };
  const airport = findAirportSite(config);
  const tower = findTowerSite(config, airport);
  const padded = makePaddedTerrain(config, airport);

  const heightM = (x: number, z: number) => padded.heightM(x, z);
  const waterLevelM = (x: number, z: number) => waterLevelAt(x, z, config);

  const biomeAt = (x: number, z: number): Biome => {
    const h = heightM(x, z);
    const water = waterLevelM(x, z);
    if (h < water) return 'sea';
    const slope = slopeOf(heightM, x, z);
    if (h > 1_250) return 'snow';
    if (h < water + 8) return 'shore';
    if (slope > 0.5 || h > 1_100) return 'rock';
    const moisture = fbm(x / 900, z / 900, config.seed + 311, 3);
    if (moisture > 0.55 && h < TREE_LINE_M) return 'forest';
    return 'meadow';
  };

  return {
    config,
    airport,
    tower,
    streams: buildStreams(config, heightM, waterLevelM),
    trees: buildTrees(config, heightM, waterLevelM),
    clouds: buildClouds(config),
    terrainHeightM: heightM,
    waterLevelM,
    slopeAt: (x, z) => slopeOf(heightM, x, z),
    biomeAt,
    heightField(resolution: number): Float32Array {
      const field = new Float32Array(resolution * resolution);
      const half = config.sizeM / 2;
      for (let iz = 0; iz < resolution; iz += 1) {
        for (let ix = 0; ix < resolution; ix += 1) {
          const x = -half + (ix / (resolution - 1)) * config.sizeM;
          const z = -half + (iz / (resolution - 1)) * config.sizeM;
          field[iz * resolution + ix] = heightM(x, z);
        }
      }
      return field;
    },
  };
}
