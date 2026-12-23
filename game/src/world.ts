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
 * The island fades into open ocean outside the play area: no blend at 65% of
 * the map size, fully ocean by 90%. The airport and mooring tower search
 * (within ~0.75 of the half-size) stays on unchanged land.
 */
export const OCEAN_BLEND_START_FRACTION = 0.65;
export const OCEAN_BLEND_END_FRACTION = 0.9;

/** Sea-floor depth the terrain blends to outside the island, metres. */
export const OCEAN_SEABED_M = -80;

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
  /** Large-scale moisture field in [0,1] (drives forests and terrain colour). */
  moistureAt(x: number, z: number): number;
  /** Square grid of terrain heights, row-major, resolution x resolution. */
  heightField(resolution: number, extentM?: number): Float32Array;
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
  const land = continent + hills + mountains - valleys + detail;
  // Beyond the island the land slopes away into deep ocean, so the rendered
  // map has a real coastline instead of ending as a floating square.
  const ocean = oceanBlend(x, z, config.sizeM);
  return land * (1 - ocean) + OCEAN_SEABED_M * ocean;
}

/**
 * Ocean blend for a point: 0 inside the island core, 1 out in open sea.
 * Radial (not square), so the coastline reads as an island.
 */
export function oceanBlend(x: number, z: number, sizeM: number): number {
  const distance = Math.hypot(x, z);
  return smoothstep(
    sizeM * OCEAN_BLEND_START_FRACTION,
    sizeM * OCEAN_BLEND_END_FRACTION,
    distance,
  );
}

/**
 * Local water-table height: 0 at the sea coast, rising to the lake level well
 * inland. Depressions below it render as lakes. Fades to sea level offshore.
 */
function waterLevelAt(x: number, z: number, config: WorldConfig): number {
  const inland = smoothstep(0.52, 0.72, fbm(x / 7_000, z / 7_000, config.seed + 91));
  return config.lakeLevelM * inland * (1 - oceanBlend(x, z, config.sizeM));
}

interface PaddedTerrain {
  heightM(x: number, z: number): number;
}

function makePaddedTerrain(
  config: WorldConfig,
  airport: SiteMarker,
): PaddedTerrain {
  const padRadiusM = 560;
  const flatRadiusM = 380;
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

function smoothedSample(
  heightM: (x: number, z: number) => number,
  x: number,
  z: number,
  radius: number,
): number {
  // Five-point average: suppresses the micro-pits of fbm detail so a
  // steepest-descent stream can actually reach the sea.
  return (
    (heightM(x, z) * 2 +
      heightM(x + radius, z) +
      heightM(x - radius, z) +
      heightM(x, z + radius) +
      heightM(x, z - radius)) /
    6
  );
}

function buildStreams(
  config: WorldConfig,
  heightM: (x: number, z: number) => number,
  waterLevelM: (x: number, z: number) => number,
): StreamPath[] {
  // Streams are found by climbing uphill from a shoreline point and then
  // reversing the path: the result is guaranteed to flow downhill and to end
  // at the water table, which greedy descent from a mountain cannot promise
  // on basin-heavy fbm terrain.
  const half = config.sizeM / 2;
  const grid = 40;
  const stepM = 45;
  const sample = (x: number, z: number) => smoothedSample(heightM, x, z, stepM * 1.2);
  const minSpacingM = Math.max(600, config.sizeM * 0.08);
  const streams: StreamPath[] = [];

  for (let iz = 0; iz <= grid; iz += 1) {
    for (let ix = 0; ix <= grid; ix += 1) {
      if (streams.length >= 8) return streams;
      const x = -half * 0.92 + (ix / grid) * half * 1.84;
      const z = -half * 0.92 + (iz / grid) * half * 1.84;
      const water = waterLevelM(x, z);
      const start = sample(x, z);
      // Water or the immediate shoreline: the reversed path then ends
      // exactly at the water surface.
      if (start > water + 3) continue;

      const path: StreamPoint[] = [{ x, y: start, z }];
      let cx = x;
      let cz = z;
      let cy = start;
      for (let step = 0; step < 260; step += 1) {
        let bestX = cx;
        let bestZ = cz;
        let bestY = cy;
        for (let i = 0; i < 8; i += 1) {
          const angle = (i / 8) * Math.PI * 2;
          const nx = cx + Math.cos(angle) * stepM;
          const nz = cz + Math.sin(angle) * stepM;
          if (Math.abs(nx) > half || Math.abs(nz) > half) continue;
          const ny = sample(nx, nz);
          if (ny > bestY) {
            bestY = ny;
            bestX = nx;
            bestZ = nz;
          }
        }
        if (bestY <= cy) break;
        cx = bestX;
        cz = bestZ;
        cy = bestY;
        path.push({ x: cx, y: cy, z: cz });
      }
      if (path.length < 5) continue;
      if (
        streams.some((stream) => {
          const source = stream.source;
          return (
            Math.hypot(source.x - path[path.length - 1].x, source.z - path[path.length - 1].z) <
            minSpacingM
          );
        })
      ) {
        continue;
      }
      // Reverse (downhill) and finish exactly at the water surface. Trim any
      // submerged tail first so the mouth point never rises above its
      // predecessor.
      const points = path.reverse();
      while (points.length > 1 && points[points.length - 1].y <= water + 0.5) {
        points.pop();
      }
      if (points.length < 5) continue;
      points.push({ x, y: water, z });
      streams.push({ source: points[0], points });
    }
  }
  return streams;
}

function buildTrees(
  config: WorldConfig,
  heightM: (x: number, z: number) => number,
  waterLevelM: (x: number, z: number) => number,
  airport: SiteMarker,
  tower: SiteMarker,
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
      // Keep the apron, hangar and tower base clear.
      if (Math.hypot(x - airport.x, z - airport.z) < 420) continue;
      if (Math.hypot(x - tower.x, z - tower.z) < 150) continue;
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
 * Smooth organic terrain tint in [0,1] for render-time colour variation.
 * Multi-octave value noise at two scales - deliberately not a periodic
 * function, so the terrain cannot show a lattice/checker pattern.
 */
export function terrainTint(x: number, z: number, seed: number): number {
  return (
    0.75 * fbm(x / 1_000, z / 1_000, seed + 901, 3) +
    0.25 * fbm(x / 340, z / 340, seed + 907, 2)
  );
}

export interface TerrainSurfaceLayers {
  /** Sand at the waterline: 1 at the shore, 0 inland. */
  shore: number;
  /** Tree cover, driven by moisture. */
  forest: number;
  /** Exposed rock on steep or high ground. */
  rock: number;
  /** Snow on the highest ground. */
  snow: number;
}

/**
 * Continuous surface-class weights for terrain colouring: real terrain fades
 * between sand, grass, forest, rock and snow instead of switching at the
 * biome thresholds. Every value is 0..1 and is meant to be applied in order
 * forest, rock, snow, shore.
 */
export function terrainSurfaceLayers(
  heightM: number,
  waterLevelM: number,
  slope: number,
  moisture: number,
): TerrainSurfaceLayers {
  const aboveWater = heightM - waterLevelM;
  const shore = 1 - smoothstep(4, 22, aboveWater);
  const snow = smoothstep(1_150, 1_400, heightM);
  const rock =
    Math.max(smoothstep(0.25, 0.65, slope), 0.7 * smoothstep(950, 1_300, heightM)) *
    (1 - snow);
  const forest = smoothstep(0.5, 0.66, moisture) * (1 - snow) * (1 - rock);
  return { shore, forest, rock, snow };
}

/**
 * 0..1 density of the forest canopy shell: moist, low-altitude land clear of
 * the waterline. Drives the render-only canopy mesh; trees use the same
 * moisture field directly.
 */
export function forestCanopyDensity(
  heightM: number,
  waterLevelM: number,
  moisture: number,
): number {
  const aboveWater = heightM - waterLevelM;
  const moistureFactor = smoothstep(0.5, 0.66, moisture);
  const altitudeFactor =
    1 - smoothstep(TREE_LINE_M - 150, TREE_LINE_M + 50, heightM);
  const shoreFactor = smoothstep(2, 12, aboveWater);
  return moistureFactor * altitudeFactor * shoreFactor;
}

/**
 * Exponential haze density (1/m) for a FlightEnvironment altitude, thinning
 * with height above sea level. Humid air is denser. Heuristic scale height
 * 2.2 km, tuned for the three.js FogExp2 in the flight view: after the view's
 * 0.8 factor this gives roughly 9 km visibility at sea level.
 */
export function fogDensityAt(altitudeM: number, humidity = 0.5): number {
  return 0.0006 * (0.4 + 0.6 * humidity) * Math.exp(-Math.max(0, altitudeM) / 2_200);
}

export function createWorld(partial: Partial<WorldConfig> = {}): World {
  const config: WorldConfig = { ...DEFAULT_WORLD_CONFIG, ...partial };
  const airport = findAirportSite(config);
  const tower = findTowerSite(config, airport);
  const padded = makePaddedTerrain(config, airport);

  const heightM = (x: number, z: number) => padded.heightM(x, z);
  const waterLevelM = (x: number, z: number) => waterLevelAt(x, z, config);
  const moistureAt = (x: number, z: number) =>
    fbm(x / 900, z / 900, config.seed + 311, 3);

  const biomeAt = (x: number, z: number): Biome => {
    const h = heightM(x, z);
    const water = waterLevelM(x, z);
    if (h < water) return 'sea';
    const slope = slopeOf(heightM, x, z);
    if (h > 1_250) return 'snow';
    if (h < water + 8) return 'shore';
    if (slope > 0.5 || h > 1_100) return 'rock';
    const moisture = moistureAt(x, z);
    if (moisture > 0.55 && h < TREE_LINE_M) return 'forest';
    return 'meadow';
  };

  return {
    config,
    airport,
    tower,
    streams: buildStreams(config, heightM, waterLevelM),
    trees: buildTrees(config, heightM, waterLevelM, airport, tower),
    clouds: buildClouds(config),
    terrainHeightM: heightM,
    waterLevelM,
    slopeAt: (x, z) => slopeOf(heightM, x, z),
    biomeAt,
    moistureAt,
    heightField(resolution: number, extentM = config.sizeM): Float32Array {
      const field = new Float32Array(resolution * resolution);
      const half = extentM / 2;
      for (let iz = 0; iz < resolution; iz += 1) {
        for (let ix = 0; ix < resolution; ix += 1) {
          const x = -half + (ix / (resolution - 1)) * extentM;
          const z = -half + (iz / (resolution - 1)) * extentM;
          field[iz * resolution + ix] = heightM(x, z);
        }
      }
      return field;
    },
  };
}
