import * as THREE from 'three';
import { forestCanopyDensity, terrainSurfaceLayers, terrainTint, type World } from '../world';

/**
 * Builds the flight-simulator world into a three.js scene: terrain with
 * vertex colours, water at the local water table, the opaque forest canopy
 * shell, cloud sprite layers, the airport (hangar, apron, tower, windsock)
 * and the Empire-State-style mooring tower. Everything derives from the
 * deterministic World so a seed reproduces the scene.
 */

export interface FlightSceneRefs {
  airship: THREE.Group | null;
  clouds: THREE.Sprite[];
  sun: THREE.DirectionalLight;
  fog: THREE.FogExp2;
  terrain: THREE.Mesh;
  /** Centre of the near-observer bump sphere; update to the camera position. */
  bumpCenter: THREE.Vector3;
  windStreaks: WindStreaks;
}

/** Drifting air streaks that make the wind and airspeed visible. */
export interface WindStreaks {
  object: THREE.LineSegments;
  count: number;
  halfExtent: THREE.Vector3;
  particles: Float32Array;
  positions: Float32Array;
}

export function buildWindStreaks(
  count = 700,
  halfExtent = new THREE.Vector3(520, 220, 520),
): WindStreaks {
  const particles = new Float32Array(count * 3);
  // Deterministic scatter (no RNG): the streaks are reproducible per seed of
  // the index alone, matching the no-RNG-surprises rule.
  const scatter = (index: number) => {
    const value = Math.sin(index * 12.9898 + 78.233) * 43758.5453;
    return (value - Math.floor(value)) * 2 - 1;
  };
  for (let i = 0; i < particles.length; i += 1) {
    particles[i] = scatter(i + 1) * halfExtent.getComponent(i % 3);
  }
  const positions = new Float32Array(count * 6);
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  const material = new THREE.LineBasicMaterial({
    color: '#9fd8ff',
    transparent: true,
    opacity: 0.28,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
  });
  const object = new THREE.LineSegments(geometry, material);
  object.frustumCulled = false;
  return { object, count, halfExtent, particles, positions };
}

/**
 * Advances the streaks with the air velocity relative to the ship and wraps
 * them in a box that follows the ship, so they read as airflow even when the
 * airship itself is drifting with the wind.
 */
export function updateWindStreaks(
  streaks: WindStreaks,
  center: THREE.Vector3,
  relativeAirVelocity: THREE.Vector3,
  dt: number,
): void {
  const { particles, positions, count, halfExtent } = streaks;
  const speed = relativeAirVelocity.length();
  const direction =
    speed > 1e-4
      ? relativeAirVelocity.clone().normalize()
      : new THREE.Vector3(1, 0, 0);
  const streakLength = Math.min(16, Math.max(2, speed * 0.5));
  const wrap = (value: number, origin: number, extent: number): number => {
    const span = extent * 2;
    let shifted = value - (origin - extent);
    shifted = ((shifted % span) + span) % span;
    return origin - extent + shifted;
  };

  for (let i = 0; i < count; i += 1) {
    const base = i * 3;
    const px = wrap(particles[base] + relativeAirVelocity.x * dt, center.x, halfExtent.x);
    const py = wrap(particles[base + 1] + relativeAirVelocity.y * dt, center.y, halfExtent.y);
    const pz = wrap(particles[base + 2] + relativeAirVelocity.z * dt, center.z, halfExtent.z);
    particles[base] = px;
    particles[base + 1] = py;
    particles[base + 2] = pz;

    const out = i * 6;
    positions[out] = px;
    positions[out + 1] = py;
    positions[out + 2] = pz;
    positions[out + 3] = px - direction.x * streakLength;
    positions[out + 4] = py - direction.y * streakLength;
    positions[out + 5] = pz - direction.z * streakLength;
  }
  (streaks.object.geometry.getAttribute('position') as THREE.BufferAttribute).needsUpdate =
    true;
}

const TERRAIN_PALETTE = {
  shore: new THREE.Color('#c9b98d'),
  meadow: new THREE.Color('#6f9e5a'),
  forest: new THREE.Color('#3f6b3d'),
  rock: new THREE.Color('#8a8578'),
  snow: new THREE.Color('#eef2f4'),
};

const SEA_SHALLOW = new THREE.Color('#2e6b84');
const SEA_DEEP = new THREE.Color('#16323f');

function colorForVertex(
  world: World,
  x: number,
  z: number,
  height: number,
  slope: number,
): THREE.Color {
  const water = world.waterLevelM(x, z);
  if (height < water - 0.5) {
    const depth = Math.min(1, (water - height) / 120);
    return SEA_SHALLOW.clone().lerp(SEA_DEEP, depth);
  }
  // Continuous surface classes: grass fades into forest, rock and snow
  // instead of switching at threshold lines (no mosaic patches).
  const layers = terrainSurfaceLayers(height, water, slope, world.moistureAt(x, z));
  const color = TERRAIN_PALETTE.meadow.clone();
  color.lerp(TERRAIN_PALETTE.forest, layers.forest);
  color.lerp(TERRAIN_PALETTE.rock, layers.rock);
  color.lerp(TERRAIN_PALETTE.snow, layers.snow);
  color.lerp(TERRAIN_PALETTE.shore, layers.shore);
  // Organic patchiness (value noise, not a periodic lattice) plus slope
  // shading keeps the facets legible without a checkerboard look.
  const variation = 0.88 + 0.24 * terrainTint(x, z, world.config.seed);
  color.multiplyScalar(variation * (1 - Math.min(0.35, slope * 0.3)));
  return color;
}

/** Tile size for the fine ground bump texture, metres. */
const BUMP_TILE_M = 60;
/** Full bump scale near the ground (faded out with height in FlightView). */
export const TERRAIN_BUMP_MAX = 0.6;

/** Deterministic value noise; integer frequencies make it tile seamlessly. */
function valueNoise2D(x: number, y: number, seed: number): number {
  const hash = (ix: number, iy: number) => {
    let h =
      Math.imul(ix, 374761393) + Math.imul(iy, 668265263) + Math.imul(seed, 1442695041);
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    h ^= h >>> 16;
    return (h >>> 0) / 4294967296;
  };
  const ix = Math.floor(x);
  const iy = Math.floor(y);
  const fx = x - ix;
  const fy = y - iy;
  const u = fx * fx * (3 - 2 * fx);
  const v = fy * fy * (3 - 2 * fy);
  const a = hash(ix, iy);
  const b = hash(ix + 1, iy);
  const c = hash(ix, iy + 1);
  const d = hash(ix + 1, iy + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}

/** Deterministic seamless value-noise tile used as the terrain bump map. */
function bumpTexture(size = 256): THREE.DataTexture {
  const data = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y += 1) {
    for (let x = 0; x < size; x += 1) {
      let value = 0;
      let amplitude = 0.55;
      let frequency = 4;
      for (let octave = 0; octave < 4; octave += 1) {
        // Integer frequencies keep the tile seamless where it repeats.
        value +=
          amplitude *
          valueNoise2D((x / size) * frequency, (y / size) * frequency, 17 + octave * 31);
        amplitude *= 0.5;
        frequency *= 2;
      }
      const level = Math.round(Math.min(1, Math.max(0, value)) * 255);
      const index = (y * size + x) * 4;
      data[index] = level;
      data[index + 1] = level;
      data[index + 2] = level;
      data[index + 3] = 255;
    }
  }
  const texture = new THREE.DataTexture(data, size, size, THREE.RGBAFormat);
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.needsUpdate = true;
  return texture;
}

function periodicHash(ix: number, iy: number, period: number, seed: number): number {
  const wx = ((ix % period) + period) % period;
  const wy = ((iy % period) + period) % period;
  let h =
    Math.imul(wx, 374761393) + Math.imul(wy, 668265263) + Math.imul(seed, 1442695041);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}

/**
 * Seamless value noise on a periodic square lattice: both axes wrap every
 * `period` cells, so a texture built from it repeats without a visible seam.
 */
function periodicValueNoise2D(
  x: number,
  y: number,
  period: number,
  seed: number,
): number {
  const ix = Math.floor(x);
  const iy = Math.floor(y);
  const fx = x - ix;
  const fy = y - iy;
  const u = fx * fx * (3 - 2 * fx);
  const v = fy * fy * (3 - 2 * fy);
  const a = periodicHash(ix, iy, period, seed);
  const b = periodicHash(ix + 1, iy, period, seed);
  const c = periodicHash(ix, iy + 1, period, seed);
  const d = periodicHash(ix + 1, iy + 1, period, seed);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}

/** World-space tile size for the canopy crown bump map, metres. */
const CANOPY_BUMP_TILE_M = 220;
/** Bump strength: deep enough to read crown clumps from flight altitude. */
const CANOPY_BUMP_SCALE = 8;

/**
 * Seamless crown-relief bump tile: rounded multi-scale clumps (broad crowns
 * plus smaller sub-crowns) stored as opaque greyscale. The alpha channel is
 * unused and fully opaque; there are no leaf gaps or cut-outs.
 */
function canopyBumpTexture(size = 256): THREE.DataTexture {
  const data = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y += 1) {
    for (let x = 0; x < size; x += 1) {
      const u = x / size;
      const v = y / size;
      let value = 0;
      let amplitude = 0.55;
      let frequency = 4;
      for (let octave = 0; octave < 4; octave += 1) {
        value +=
          amplitude *
          periodicValueNoise2D(
            u * frequency,
            v * frequency,
            frequency,
            811 + octave * 37,
          );
        amplitude *= 0.5;
        frequency *= 2;
      }
      // Round the peaks into crown-like domes instead of flat noise.
      const crown = Math.pow(Math.min(1, Math.max(0, value)), 1.35);
      const level = Math.round(crown * 255);
      const index = (y * size + x) * 4;
      data[index] = level;
      data[index + 1] = level;
      data[index + 2] = level;
      data[index + 3] = 255;
    }
  }
  const texture = new THREE.DataTexture(data, size, size, THREE.RGBAFormat);
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.generateMipmaps = true;
  texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.magFilter = THREE.LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

/**
 * Natural temperate forest palette (sRGB hex): deep cool conifers through
 * broadleaf greens to warm sunlit crowns and paler forest-edge growth.
 */
const CANOPY_PALETTE = {
  coniferDeep: new THREE.Color('#284430'),
  conifer: new THREE.Color('#35573a'),
  broadleaf: new THREE.Color('#506e3f'),
  sunlit: new THREE.Color('#81934b'),
  edge: new THREE.Color('#7d8750'),
};

/**
 * Non-periodic crown/stand-scale canopy variation in [0,1]. Combines the
 * world-space terrain tint with value noise on a world-sized grid, so the
 * canopy has no repeating tile and never lines up with the terrain facets.
 */
function canopyVariation(x: number, z: number, seed: number): number {
  return 0.5 * terrainTint(x, z, seed) + 0.5 * valueNoise2D(x / 115, z / 115, seed + 977);
}

/** Blends a canopy vertex colour from moisture, altitude and local patch. */
function canopyColor(
  x: number,
  z: number,
  groundM: number,
  density: number,
  moisture: number,
  patch: number,
): THREE.Color {
  const wet = Math.min(1, Math.max(0, (moisture - 0.5) / 0.22));
  const high = Math.min(1, Math.max(0, (groundM - 150) / 600));
  // Higher and wetter stands lean conifer; lower/drier ones stay broadleaf.
  const coniferMix = Math.min(1, high * 0.7 + wet * 0.3);
  const color = CANOPY_PALETTE.broadleaf
    .clone()
    .lerp(CANOPY_PALETTE.conifer, coniferMix);
  // Sunlit crowns pick up warm yellow-green; dense dark patches cool down.
  const light = Math.min(1, Math.max(0, (patch - 0.42) / 0.36));
  color.lerp(CANOPY_PALETTE.sunlit, light * 0.5);
  color.lerp(CANOPY_PALETTE.coniferDeep, Math.max(0, 0.35 - patch) * 1.1);
  // Thin forest edges are paler and drier than the closed canopy core.
  color.lerp(CANOPY_PALETTE.edge, (1 - density) * 0.55);
  color.multiplyScalar(0.82 + 0.32 * patch);
  return color;
}

export const BUMP_SPHERE_RADIUS_M = 260;

export interface BumpMaskShader {
  vertexShader: string;
  fragmentShader: string;
  uniforms: Record<string, THREE.IUniform>;
}

/**
 * Injects the near-observer bump mask into a MeshStandardMaterial shader:
 * the bump perturbation fades with 3D distance from `center`, so only ground
 * inside the sphere around the observer shows the fine relief.
 */
export function injectBumpSphereMask(
  shader: BumpMaskShader,
  center: THREE.Vector3,
  radiusM: number,
): void {
  shader.uniforms.uBumpCenter = { value: center };
  shader.uniforms.uBumpRadius = { value: radiusM };
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vBumpWorldPos;')
    .replace(
      '#include <begin_vertex>',
      '#include <begin_vertex>\nvBumpWorldPos = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;',
    );
  shader.fragmentShader = shader.fragmentShader
    .replace(
      '#include <common>',
      '#include <common>\nvarying vec3 vBumpWorldPos;\nuniform vec3 uBumpCenter;\nuniform float uBumpRadius;',
    )
    .replace(
      '#include <normal_fragment_maps>',
      THREE.ShaderChunk.normal_fragment_maps.replace(
        'dHdxy_fwd()',
        'dHdxy_fwd() * ( 1.0 - smoothstep( uBumpRadius * 0.55, uBumpRadius, distance( vBumpWorldPos, uBumpCenter ) ) )',
      ),
    );
}

function buildTerrain(
  world: World,
  field: Float32Array,
  resolution: number,
  extentM: number,
  bumpCenter: THREE.Vector3,
): THREE.Mesh {
  const half = extentM / 2;
  const step = extentM / (resolution - 1);

  const positions = new Float32Array(resolution * resolution * 3);
  const colors = new Float32Array(resolution * resolution * 3);
  const uvs = new Float32Array(resolution * resolution * 2);
  const indices: number[] = [];

  for (let iz = 0; iz < resolution; iz += 1) {
    for (let ix = 0; ix < resolution; ix += 1) {
      const i = iz * resolution + ix;
      const x = -half + ix * step;
      const z = -half + iz * step;
      const h = field[i];
      positions[i * 3] = x;
      positions[i * 3 + 1] = h;
      positions[i * 3 + 2] = z;
      // World-space UVs: one bump tile every BUMP_TILE_M metres.
      uvs[i * 2] = x / BUMP_TILE_M;
      uvs[i * 2 + 1] = z / BUMP_TILE_M;

      const left = field[iz * resolution + Math.max(0, ix - 1)];
      const right = field[iz * resolution + Math.min(resolution - 1, ix + 1)];
      const back = field[Math.max(0, iz - 1) * resolution + ix];
      const front = field[Math.min(resolution - 1, iz + 1) * resolution + ix];
      const slope = Math.hypot((right - left) / (2 * step), (front - back) / (2 * step));

      const color = colorForVertex(world, x, z, h, slope);
      colors[i * 3] = color.r;
      colors[i * 3 + 1] = color.g;
      colors[i * 3 + 2] = color.b;
    }
  }

  for (let iz = 0; iz < resolution - 1; iz += 1) {
    for (let ix = 0; ix < resolution - 1; ix += 1) {
      const a = iz * resolution + ix;
      const b = a + 1;
      const c = a + resolution;
      const d = c + 1;
      // Upward winding (see coordinate notes in world.ts).
      indices.push(a, c, b, b, c, d);
    }
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  geometry.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();

  const material = new THREE.MeshStandardMaterial({
    vertexColors: true,
    roughness: 0.95,
    metalness: 0,
    // Fine surface relief that only reads near the observer; the shader
    // mask below fades it out with 3D distance from the camera.
    bumpMap: bumpTexture(),
    bumpScale: TERRAIN_BUMP_MAX,
  });
  material.onBeforeCompile = (shader) => {
    injectBumpSphereMask(shader, bumpCenter, BUMP_SPHERE_RADIUS_M);
  };
  material.customProgramCacheKey = () => 'terrain-bump-sphere';
  const mesh = new THREE.Mesh(geometry, material);
  mesh.name = 'terrain';
  return mesh;
}

/**
 * Flat ocean surface ringing the playable map, so the island sits in a sea
 * that runs to the horizon instead of ending as a floating square. The inner
 * hole matches the local water mesh exactly (edge to edge, no overlap and no
 * z-fighting).
 */
function buildOceanSurface(halfInnerM: number, halfOuterM: number): THREE.Mesh {
  const positions: number[] = [];
  const indices: number[] = [];
  const quad = (x0: number, z0: number, x1: number, z1: number) => {
    const base = positions.length / 3;
    positions.push(x0, 0, z0, x1, 0, z0, x0, 0, z1, x1, 0, z1);
    indices.push(base, base + 2, base + 1, base + 1, base + 2, base + 3);
  };
  quad(-halfOuterM, -halfOuterM, halfOuterM, -halfInnerM);
  quad(-halfOuterM, halfInnerM, halfOuterM, halfOuterM);
  quad(-halfOuterM, -halfInnerM, -halfInnerM, halfInnerM);
  quad(halfInnerM, -halfInnerM, halfOuterM, halfInnerM);

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  const material = new THREE.MeshStandardMaterial({
    color: '#245f7d',
    roughness: 0.22,
    metalness: 0.2,
    side: THREE.DoubleSide,
  });
  const mesh = new THREE.Mesh(geometry, material);
  mesh.name = 'ocean';
  return mesh;
}

function buildWater(world: World, resolution: number): THREE.Mesh | null {
  const size = world.config.sizeM;
  const half = size / 2;
  const step = size / (resolution - 1);
  const field = world.heightField(resolution);

  const positions: number[] = [];
  const indices: number[] = [];
  const vertexIndex = new Map<number, number>();

  const vertexAt = (ix: number, iz: number): number => {
    const key = iz * resolution + ix;
    const existing = vertexIndex.get(key);
    if (existing !== undefined) return existing;
    const x = -half + ix * step;
    const z = -half + iz * step;
    const index = positions.length / 3;
    positions.push(x, world.waterLevelM(x, z), z);
    vertexIndex.set(key, index);
    return index;
  };

  for (let iz = 0; iz < resolution - 1; iz += 1) {
    for (let ix = 0; ix < resolution - 1; ix += 1) {
      const corners = [
        field[iz * resolution + ix],
        field[iz * resolution + ix + 1],
        field[(iz + 1) * resolution + ix],
        field[(iz + 1) * resolution + ix + 1],
      ];
      const x = -half + (ix + 0.5) * step;
      const z = -half + (iz + 0.5) * step;
      const water = world.waterLevelM(x, z);
      if (!corners.some((corner) => corner < water)) continue;
      const a = vertexAt(ix, iz);
      const b = vertexAt(ix + 1, iz);
      const c = vertexAt(ix, iz + 1);
      const d = vertexAt(ix + 1, iz + 1);
      indices.push(a, c, b, b, c, d);
    }
  }

  if (indices.length === 0) return null;
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  const material = new THREE.MeshStandardMaterial({
    color: '#2f7fa8',
    transparent: true,
    opacity: 0.78,
    roughness: 0.12,
    metalness: 0.25,
    side: THREE.DoubleSide,
  });
  const mesh = new THREE.Mesh(geometry, material);
  mesh.name = 'water';
  return mesh;
}

/** Canopy shell heuristics: lift above the ground and minimum coverage. */
const CANOPY_LIFT_M = 12;
const CANOPY_MIN_DENSITY = 0.03;

/**
 * Forest canopy shell: a coarse terrain-offset surface over forest regions,
 * coloured per vertex with non-repeating variation. It is a single opaque,
 * front-sided mesh with no texture or alpha test: no transparency sorting,
 * no discard overdraw, and nothing that tiles. Reads as a forest mass from
 * above for a fraction of the cost of thousands of individual crowns.
 */
export function buildCanopy(
  world: World,
  field: Float32Array,
  resolution: number,
  extentM: number,
  stride: number,
): THREE.Mesh | null {
  const half = extentM / 2;
  const step = extentM / (resolution - 1);
  const canopyRes = Math.floor((resolution - 1) / stride) + 1;
  const seed = world.config.seed;

  interface Corner {
    x: number;
    z: number;
    groundM: number;
    density: number;
    moisture: number;
  }
  const cornerCache = new Map<number, Corner>();
  const cornerAt = (cx: number, cz: number): Corner => {
    const key = cz * canopyRes + cx;
    const cached = cornerCache.get(key);
    if (cached) return cached;
    const ix = Math.min(resolution - 1, cx * stride);
    const iz = Math.min(resolution - 1, cz * stride);
    const x = -half + ix * step;
    const z = -half + iz * step;
    const groundM = field[iz * resolution + ix];
    const moisture = world.moistureAt(x, z);
    const corner: Corner = {
      x,
      z,
      groundM,
      moisture,
      density: forestCanopyDensity(groundM, world.waterLevelM(x, z), moisture),
    };
    cornerCache.set(key, corner);
    return corner;
  };

  const positions: number[] = [];
  const uvs: number[] = [];
  const colors: number[] = [];
  const indices: number[] = [];
  const vertexIndex = new Map<number, number>();
  const vertexAt = (cx: number, cz: number): number => {
    const key = cz * canopyRes + cx;
    const existing = vertexIndex.get(key);
    if (existing !== undefined) return existing;
    const corner = cornerAt(cx, cz);
    const index = positions.length / 3;
    // Rolling crown relief (still capped at CANOPY_LIFT_M) breaks up the
    // sheet without adding vertices; both scales are world-space noise.
    const relief =
      0.6 * valueNoise2D(corner.x / 140, corner.z / 140, seed + 971) +
      0.4 * valueNoise2D(corner.x / 57, corner.z / 57, seed + 983);
    const lift = CANOPY_LIFT_M * corner.density * (0.62 + 0.38 * relief);
    positions.push(corner.x, corner.groundM + lift, corner.z);
    uvs.push(corner.x / CANOPY_BUMP_TILE_M, corner.z / CANOPY_BUMP_TILE_M);
    const patch = canopyVariation(corner.x, corner.z, seed);
    const color = canopyColor(
      corner.x,
      corner.z,
      corner.groundM,
      corner.density,
      corner.moisture,
      patch,
    );
    colors.push(color.r, color.g, color.b);
    vertexIndex.set(key, index);
    return index;
  };

  for (let cz = 0; cz < canopyRes - 1; cz += 1) {
    for (let cx = 0; cx < canopyRes - 1; cx += 1) {
      const density = Math.max(
        cornerAt(cx, cz).density,
        cornerAt(cx + 1, cz).density,
        cornerAt(cx, cz + 1).density,
        cornerAt(cx + 1, cz + 1).density,
      );
      if (density < CANOPY_MIN_DENSITY) continue;
      const a = vertexAt(cx, cz);
      const b = vertexAt(cx + 1, cz);
      const c = vertexAt(cx, cz + 1);
      const d = vertexAt(cx + 1, cz + 1);
      indices.push(a, c, b, b, c, d);
    }
  }

  if (indices.length === 0) return null;
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  const material = new THREE.MeshStandardMaterial({
    vertexColors: true,
    side: THREE.FrontSide,
    roughness: 0.94,
    metalness: 0,
    // Seamless crown-relief bump map with world-space UVs: it never moves
    // with the camera and mipmaps let the relief fade naturally at distance.
    bumpMap: canopyBumpTexture(),
    bumpScale: CANOPY_BUMP_SCALE,
  });
  const mesh = new THREE.Mesh(geometry, material);
  mesh.name = 'forest-canopy';
  return mesh;
}

function buildStreams(world: World): THREE.Group {
  const group = new THREE.Group();
  group.name = 'streams';
  const material = new THREE.MeshStandardMaterial({
    color: '#3f93b5',
    roughness: 0.15,
    metalness: 0.2,
    transparent: true,
    opacity: 0.85,
    side: THREE.DoubleSide,
  });
  for (const stream of world.streams) {
    const points = stream.points;
    if (points.length < 2) continue;
    const positions: number[] = [];
    const indices: number[] = [];
    const width = 5;
    for (let i = 0; i < points.length; i += 1) {
      const previous = points[Math.max(0, i - 1)];
      const next = points[Math.min(points.length - 1, i + 1)];
      const dx = next.x - previous.x;
      const dz = next.z - previous.z;
      const length = Math.hypot(dx, dz) || 1;
      const nx = -dz / length;
      const nz = dx / length;
      const point = points[i];
      positions.push(point.x + nx * width, point.y + 0.4, point.z + nz * width);
      positions.push(point.x - nx * width, point.y + 0.4, point.z - nz * width);
      if (i > 0) {
        const base = (i - 1) * 2;
        indices.push(base, base + 2, base + 1, base + 1, base + 2, base + 3);
      }
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    geometry.setIndex(indices);
    geometry.computeVertexNormals();
    group.add(new THREE.Mesh(geometry, material));
  }
  return group;
}

function cloudTexture(): THREE.Texture {
  const canvas = document.createElement('canvas');
  canvas.width = 128;
  canvas.height = 128;
  const context = canvas.getContext('2d');
  if (context) {
    const gradient = context.createRadialGradient(64, 64, 4, 64, 64, 62);
    gradient.addColorStop(0, 'rgba(255,255,255,0.95)');
    gradient.addColorStop(0.45, 'rgba(255,255,255,0.55)');
    gradient.addColorStop(1, 'rgba(255,255,255,0)');
    context.fillStyle = gradient;
    context.fillRect(0, 0, 128, 128);
  }
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

function buildClouds(world: World): THREE.Sprite[] {
  const texture = cloudTexture();
  const materials = new Map<string, THREE.SpriteMaterial>();
  const sprites: THREE.Sprite[] = [];
  for (const cloud of world.clouds) {
    let material = materials.get(cloud.layer);
    if (!material) {
      material = new THREE.SpriteMaterial({
        map: texture,
        transparent: true,
        opacity: cloud.layer === 'cirrus' ? 0.35 : 0.6,
        depthWrite: false,
        fog: true,
      });
      materials.set(cloud.layer, material);
    }
    const sprite = new THREE.Sprite(material);
    sprite.position.set(cloud.x, cloud.y, cloud.z);
    sprite.scale.set(cloud.scale * 2.6, cloud.scale * 1.1, 1);
    sprites.push(sprite);
  }
  return sprites;
}

function buildAirport(world: World, shipLength: number, shipDiameter: number): THREE.Group {
  const group = new THREE.Group();
  group.name = 'airport';
  const { x, z, groundM } = world.airport;

  const hangarLength = Math.max(shipLength * 1.4, 120);
  const hangarWidth = Math.max(shipDiameter * 2.8, 70);
  const hangarHeight = Math.max(shipDiameter * 2.3, 50);
  const hangarCenterX = x - hangarLength / 2 - 60;

  const apron = new THREE.Mesh(
    new THREE.PlaneGeometry(760, 520),
    new THREE.MeshStandardMaterial({ color: '#4b4f52', roughness: 0.95 }),
  );
  apron.rotation.x = -Math.PI / 2;
  apron.position.set(x + 130, groundM + 0.4, z);
  group.add(apron);

  const concrete = new THREE.MeshStandardMaterial({ color: '#6b7075', roughness: 0.85 });
  const darkConcrete = new THREE.MeshStandardMaterial({ color: '#3d4247', roughness: 0.9 });

  const floor = new THREE.Mesh(
    new THREE.BoxGeometry(hangarLength + 20, 2, hangarWidth + 20),
    darkConcrete,
  );
  floor.position.set(hangarCenterX, groundM + 1, z);
  group.add(floor);

  // Arched shell: half cylinder, axis along x (see CylinderGeometry notes).
  const shellGeometry = new THREE.CylinderGeometry(
    hangarWidth / 2,
    hangarWidth / 2,
    hangarLength,
    28,
    1,
    true,
    0,
    Math.PI,
  );
  shellGeometry.rotateZ(Math.PI / 2);
  const shell = new THREE.Mesh(
    shellGeometry,
    new THREE.MeshStandardMaterial({
      color: '#9aa3a8',
      roughness: 0.7,
      metalness: 0.2,
      side: THREE.DoubleSide,
    }),
  );
  shell.position.set(hangarCenterX, groundM, z);
  group.add(shell);

  // Back wall.
  const backWall = new THREE.Mesh(
    new THREE.BoxGeometry(2, hangarHeight, hangarWidth),
    concrete,
  );
  backWall.position.set(hangarCenterX - hangarLength / 2, groundM + hangarHeight / 2, z);
  group.add(backWall);

  // Ribs and door frame at the open end.
  const ribMaterial = new THREE.MeshStandardMaterial({ color: '#7d868c', roughness: 0.6 });
  for (let i = 0; i <= 5; i += 1) {
    const rib = new THREE.Mesh(
      new THREE.TorusGeometry(hangarWidth / 2, 1.2, 6, 24, Math.PI),
      ribMaterial,
    );
    rib.rotation.y = Math.PI / 2;
    rib.position.set(
      hangarCenterX - hangarLength / 2 + (i / 5) * hangarLength,
      groundM,
      z,
    );
    group.add(rib);
  }

  // Control tower and windsock on the apron.
  const towerBase = new THREE.Mesh(new THREE.BoxGeometry(18, 26, 18), concrete);
  towerBase.position.set(x + 90, groundM + 13, z - 170);
  group.add(towerBase);
  const towerCab = new THREE.Mesh(
    new THREE.BoxGeometry(22, 8, 22),
    new THREE.MeshStandardMaterial({
      color: '#12304a',
      metalness: 0.6,
      roughness: 0.2,
      emissive: '#0a2a3a',
      emissiveIntensity: 0.5,
    }),
  );
  towerCab.position.set(x + 90, groundM + 30, z - 170);
  group.add(towerCab);

  const pole = new THREE.Mesh(
    new THREE.CylinderGeometry(0.4, 0.4, 24, 6),
    new THREE.MeshStandardMaterial({ color: '#c9ced2' }),
  );
  pole.position.set(x + 190, groundM + 12, z - 120);
  group.add(pole);
  const sock = new THREE.Mesh(
    new THREE.ConeGeometry(2.2, 9, 8, 1, true),
    new THREE.MeshStandardMaterial({ color: '#e8734a', side: THREE.DoubleSide }),
  );
  sock.rotation.z = Math.PI / 2;
  sock.position.set(x + 196, groundM + 22, z - 120);
  group.add(sock);

  return group;
}

/** Empire-State-style stepped mooring tower with a mast at the top. */
const TOWER_LEVELS = [
  { width: 92, height: 56 },
  { width: 70, height: 50 },
  { width: 52, height: 48 },
  { width: 36, height: 46 },
  { width: 24, height: 42 },
  { width: 15, height: 40 },
  { width: 9, height: 38 },
];
const TOWER_MAST_HEIGHT_M = 34;

export function mooringTowerHeightM(): number {
  return (
    TOWER_LEVELS.reduce((sum, level) => sum + level.height, 0) + TOWER_MAST_HEIGHT_M
  );
}

/** World position of the mooring cone at the top of the mast. */
export function mooringMastPoint(world: World): { x: number; y: number; z: number } {
  return {
    x: world.tower.x,
    y: world.tower.groundM + mooringTowerHeightM(),
    z: world.tower.z,
  };
}

function buildMooringTower(world: World): THREE.Group {
  const group = new THREE.Group();
  group.name = 'mooring-tower';
  const { x, z, groundM } = world.tower;

  const stone = new THREE.MeshStandardMaterial({ color: '#b8b2a4', roughness: 0.8 });
  const trim = new THREE.MeshStandardMaterial({ color: '#8f8a7d', roughness: 0.7 });
  const levels = TOWER_LEVELS;
  let y = groundM;
  levels.forEach((level, index) => {
    const box = new THREE.Mesh(new THREE.BoxGeometry(level.width, level.height, level.width), stone);
    box.position.set(x, y + level.height / 2, z);
    group.add(box);
    y += level.height;
    if (index < levels.length - 1) {
      const ledge = new THREE.Mesh(
        new THREE.BoxGeometry(level.width * 0.86, 2, level.width * 0.86),
        trim,
      );
      ledge.position.set(x, y, z);
      group.add(ledge);
    }
  });

  const mast = new THREE.Mesh(
    new THREE.CylinderGeometry(1.4, 2.2, TOWER_MAST_HEIGHT_M, 8),
    new THREE.MeshStandardMaterial({ color: '#c9ced2', metalness: 0.5, roughness: 0.4 }),
  );
  mast.position.set(x, y + TOWER_MAST_HEIGHT_M / 2, z);
  group.add(mast);

  const mooringCone = new THREE.Mesh(
    new THREE.ConeGeometry(7, 12, 10),
    new THREE.MeshStandardMaterial({ color: '#4cc9f0', emissive: '#0b3b4a', emissiveIntensity: 0.6 }),
  );
  mooringCone.position.set(x, y + TOWER_MAST_HEIGHT_M, z);
  group.add(mooringCone);

  // Green beacon ring and a faint light column so the target mast can be
  // spotted from the air (matching the HUD bearing arrow).
  const beaconMaterial = new THREE.MeshBasicMaterial({
    color: '#4ade80',
    transparent: true,
    opacity: 0.85,
    depthWrite: false,
  });
  const beacon = new THREE.Mesh(new THREE.TorusGeometry(10, 1.2, 6, 28), beaconMaterial);
  beacon.rotation.x = Math.PI / 2;
  beacon.position.set(x, y + TOWER_MAST_HEIGHT_M, z);
  group.add(beacon);
  const beam = new THREE.Mesh(
    new THREE.CylinderGeometry(2.4, 2.4, 140, 8, 1, true),
    new THREE.MeshBasicMaterial({
      color: '#4ade80',
      transparent: true,
      opacity: 0.16,
      depthWrite: false,
      side: THREE.DoubleSide,
    }),
  );
  beam.position.set(x, y + TOWER_MAST_HEIGHT_M + 70, z);
  group.add(beam);

  const platform = new THREE.Mesh(
    new THREE.CylinderGeometry(22, 22, 2, 24),
    trim,
  );
  platform.position.set(x, y - 4, z);
  group.add(platform);

  return group;
}

export function buildFlightScene(
  scene: THREE.Scene,
  world: World,
  shipLength: number,
  shipDiameter: number,
  terrainResolution = 385,
  terrainExtentM = world.config.sizeM * 2,
): FlightSceneRefs {
  const skyColor = '#8fc3e8';
  const fog = new THREE.FogExp2(skyColor, 0.00016);
  scene.fog = fog;
  scene.background = new THREE.Color(skyColor);

  const hemisphere = new THREE.HemisphereLight('#bfe7ff', '#4c5a45', 1.15);
  scene.add(hemisphere);
  const sun = new THREE.DirectionalLight('#fff2dd', 2.1);
  sun.position.set(4_000, 6_000, 2_000);
  scene.add(sun);

  const bumpCenter = new THREE.Vector3();
  const terrainField = world.heightField(terrainResolution, terrainExtentM);
  const terrain = buildTerrain(
    world,
    terrainField,
    terrainResolution,
    terrainExtentM,
    bumpCenter,
  );
  scene.add(terrain);
  const canopy = buildCanopy(world, terrainField, terrainResolution, terrainExtentM, 2);
  if (canopy) scene.add(canopy);
  // Water keeps the original map extent at half the terrain resolution: the
  // facet size then matches the terrain grid exactly.
  const water = buildWater(world, 193);
  if (water) scene.add(water);
  scene.add(buildOceanSurface(world.config.sizeM / 2, 200_000));
  scene.add(buildStreams(world));

  const clouds = buildClouds(world);
  for (const cloud of clouds) scene.add(cloud);

  const windStreaks = buildWindStreaks();
  scene.add(windStreaks.object);

  scene.add(buildAirport(world, shipLength, shipDiameter));
  scene.add(buildMooringTower(world));

  return { airship: null, clouds, sun, fog, windStreaks, terrain, bumpCenter };
}

export function disposeFlightScene(scene: THREE.Scene): void {
  scene.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (mesh.geometry) mesh.geometry.dispose();
    const materials = Array.isArray(mesh.material)
      ? mesh.material
      : mesh.material
        ? [mesh.material]
        : [];
    materials.forEach((material) => {
      const map = (material as THREE.MeshStandardMaterial).map;
      if (map) map.dispose();
      material.dispose();
    });
  });
  scene.clear();
}
