import { GAS_DATA } from './data';
import { addedMassFactors, clamp, isaAtmosphere } from './physics';
import type { AirshipDesign, DesignMetrics } from './types';

/**
 * Reduced-order 6-DOF ("6-DOF-lite") flight dynamics for the flight simulator
 * (GAME.md Phase 10). Frames follow the three.js world: right-handed, y up,
 * x east, z south (north is -z). Body axes: +x nose, +y dorsal (up),
 * +z starboard. State is plain data so it can be serialised for photo-mode
 * shot descriptors and replayed deterministically.
 *
 * Sources: Khoury & Gillett (1999) via library/Airship_Technology.md Ch.3
 * (slender-body, added mass, Munk moment), Ch.4 (Cook: buoyancy + virtual
 * mass in the equations of motion), Ch.5 (actuator disc), Ch.12 (vectoring).
 * All coefficients not taken from the book are labelled heuristics below.
 */

const G = 9.80665;
const MAX_SUBSTEP_S = 1 / 120;

// Thrust-vector ranges (Khoury & Gillett Ch.12; same ranges as the
// heaviness/lightness authority in physics.ts).
const VECTOR_UP_RAD = (70 * Math.PI) / 180;
const VECTOR_DOWN_RAD = (45 * Math.PI) / 180;

// Control-surface travel is capped at the ~0.3 rad flap-stall limit (AT §5).
export const FIN_STALL_RAD = 0.3;
// Reverse thrust for docking/ground handling, as a fraction of static thrust.
// Reversible propellers are standard airship practice (AT Ch.9-11 docking).
export const REVERSE_THRUST_LIMIT = 0.35;
// Ground contact above this speed counts as a crash (heuristic): a normal
// airship landing is under ~2 m/s, while a hard drop or a hillside strike is
// far faster. Total contact speed is used, so flying into a slope at speed
// also fails.
export const GROUND_CRASH_SPEED_MPS = 6;
// Tail arm as a fraction of hull length (matches the 3D model's fin station).
const FIN_ARM_FRACTION = 0.43;
// heuristic: fin lift slope, thin-airfoil 2*pi per radian.
const FIN_LIFT_SLOPE = 2 * Math.PI;
// heuristic: cross-flow drag coefficient of the hull (slender body, AT Ch.3).
const HULL_CROSSFLOW_CD = 0.9;
// heuristic: CG sits this fraction of the diameter below CB (pendulum).
const CG_BELOW_CB_FRACTION = 0.08;
// heuristic: roll damping from hull skin friction and fin offsets.
const ROLL_DAMPING_FACTOR = 0.05;

export interface Vec3 {
  x: number;
  y: number;
  z: number;
}

export interface Quat {
  x: number;
  y: number;
  z: number;
  w: number;
}

export interface FlightControls {
  /** Engine telegraph 0..1. */
  throttle: number;
  /** Thrust vector -1..1 (down..up), scaled by the design's Ch.12 ranges. */
  vector: number;
  /** Rudder -1..1 (left..right). */
  rudder: number;
  /** Elevator -1..1 (nose down..nose up). */
  elevator: number;
  /** Ballast release rate 0..1. */
  ballast: number;
  /** Gas valve 0..1. */
  vent: number;
}

export interface FlightEnvironment {
  windEastMps: number;
  windNorthMps: number;
  /** 0..1 gust intensity; deterministic harmonics, no RNG. */
  gust: number;
  timeSeconds: number;
  groundHeightM?: number;
}

export interface FlightWeather {
  id: string;
  name: string;
  windEastMps: number;
  windNorthMps: number;
  gust: number;
}

// Level-ladder wind direction (unit vector, east-north-east), matching the
// direction the old calm preset used.
const LEVEL_WIND_DIRECTION = (() => {
  const length = Math.hypot(0.4, 0.2);
  return { east: 0.4 / length, north: 0.2 / length };
})();

/**
 * Weather for a level of the mooring ladder. Level 1 stays below 1 m/s of
 * total wind (steady + gust harmonics); every further level adds exactly
 * 1 m/s of steady wind and strengthens the gusts (capped at 0.7).
 */
export function weatherForLevel(level: number): FlightWeather {
  const steps = Math.max(0, Math.floor(level) - 1);
  const speedMps = 0.45 + steps;
  return {
    id: `level-${level}`,
    name: `Level ${level} · ${speedMps.toFixed(1)} m/s wind`,
    windEastMps: LEVEL_WIND_DIRECTION.east * speedMps,
    windNorthMps: LEVEL_WIND_DIRECTION.north * speedMps,
    gust: Math.min(0.05 + steps * 0.08, 0.7),
  };
}

export interface FlightState {
  position: Vec3;
  velocity: Vec3;
  /** Body-to-world orientation. */
  orientation: Quat;
  /** Body-frame angular velocity, rad/s. */
  angularVelocity: Vec3;
  massKg: number;
  ballastKg: number;
  gasMassKg: number;
  /** True while the hull is resting on the ground. */
  grounded: boolean;
  /**
   * Speed at the first ground contact (m/s), kept while grounded so the UI
   * can read it, cleared once the ship has climbed clear.
   */
  groundImpactMps: number;
}

export interface FlightMassProperties {
  /** Physical mass + transverse added mass of displaced air. */
  transverseMassKg: number;
  /** Physical mass + axial added mass of displaced air. */
  axialMassKg: number;
  /** Roll inertia (physical + added), kg m^2. */
  inertiaAxialKgM2: number;
  /** Pitch/yaw inertia (physical + added), kg m^2. */
  inertiaTransverseKgM2: number;
  addedInertiaTransverseKgM2: number;
}

function vadd(a: Vec3, b: Vec3): Vec3 {
  return { x: a.x + b.x, y: a.y + b.y, z: a.z + b.z };
}

function vscale(v: Vec3, s: number): Vec3 {
  return { x: v.x * s, y: v.y * s, z: v.z * s };
}

function vcross(a: Vec3, b: Vec3): Vec3 {
  return {
    x: a.y * b.z - a.z * b.y,
    y: a.z * b.x - a.x * b.z,
    z: a.x * b.y - a.y * b.x,
  };
}

function vdot(a: Vec3, b: Vec3): number {
  return a.x * b.x + a.y * b.y + a.z * b.z;
}

function vlength(v: Vec3): number {
  return Math.sqrt(vdot(v, v));
}

export function quatMultiply(a: Quat, b: Quat): Quat {
  return {
    x: a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y,
    y: a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x,
    z: a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w,
    w: a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z,
  };
}

export function quatConjugate(q: Quat): Quat {
  return { x: -q.x, y: -q.y, z: -q.z, w: q.w };
}

export function quatNormalize(q: Quat): Quat {
  const length = Math.hypot(q.x, q.y, q.z, q.w) || 1;
  return { x: q.x / length, y: q.y / length, z: q.z / length, w: q.w / length };
}

/** Rotates a vector by a quaternion (v' = q v q*). */
export function quatRotate(q: Quat, v: Vec3): Vec3 {
  const u = { x: q.x, y: q.y, z: q.z };
  const t = vscale(vcross(u, v), 2);
  return vadd(vadd(v, vscale(t, q.w)), vcross(u, t));
}

export function quatFromAxisAngle(axis: Vec3, angleRad: number): Quat {
  const half = angleRad / 2;
  const s = Math.sin(half);
  return { x: axis.x * s, y: axis.y * s, z: axis.z * s, w: Math.cos(half) };
}

export interface FlightAttitude {
  /** Compass heading, 0 = north (-z), 90 = east (+x). */
  headingDeg: number;
  /** Nose up positive. */
  pitchDeg: number;
  /** Right wing down positive. */
  rollDeg: number;
}

/** Extracts compass-style attitude angles from the body-to-world quaternion. */
export function flightAttitude(orientation: Quat): FlightAttitude {
  const q = quatNormalize(orientation);
  const forward = quatRotate(q, { x: 1, y: 0, z: 0 });
  const up = quatRotate(q, { x: 0, y: 1, z: 0 });
  const right = quatRotate(q, { x: 0, y: 0, z: 1 });
  return {
    headingDeg: ((Math.atan2(forward.x, -forward.z) * 180) / Math.PI + 360) % 360,
    pitchDeg: (Math.asin(clamp(forward.y, -1, 1)) * 180) / Math.PI,
    rollDeg: (-Math.atan2(right.y, up.y) * 180) / Math.PI,
  };
}

/** Steady wind plus deterministic gust harmonics in world coordinates. */
export function windVelocity(environment: FlightEnvironment): Vec3 {
  const t = environment.timeSeconds;
  const gust =
    environment.gust *
    (0.5 * Math.sin(t * 0.7) + 0.3 * Math.sin(t * 1.9 + 1.7) + 0.2 * Math.sin(t * 4.1 + 0.4));
  // Gusts veer slowly and add up to a few m/s at full intensity.
  return {
    x: environment.windEastMps + gust * 4 * Math.cos(t * 0.11),
    y: 0,
    z: -environment.windNorthMps + gust * 4 * Math.sin(t * 0.11),
  };
}

/**
 * Net static lift in kg at an altitude, for a given lifting-gas mass.
 * (1 - phi) * rho * min(V, m_gas / (phi rho)): constant below the pressure
 * height (gas expands, net lift unchanged), falling with density above it.
 * Matches evaluateDesign's netLiftSea / netLiftCruise exactly.
 */
export function staticLiftKg(
  design: AirshipDesign,
  _metrics: DesignMetrics,
  altitudeM: number,
  gasMassKg?: number,
): number {
  const air = isaAtmosphere(altitudeM);
  const densityRatio = GAS_DATA[design.gas].densityRatio;
  const gasMass = gasMassKg ?? _metrics.gasMass;
  const gasVolume = Math.min(design.volume, gasMass / (densityRatio * air.density));
  return (1 - densityRatio) * air.density * gasVolume;
}

function massPropertiesFor(
  design: AirshipDesign,
  metrics: DesignMetrics,
  massKg: number,
  airDensity: number,
): FlightMassProperties {
  const semiLength = metrics.length / 2;
  const semiDiameter = metrics.diameter / 2;
  const factors = addedMassFactors(design.fineness);
  const displacedMass = airDensity * design.volume;
  const addedAxial = factors.axial * displacedMass;
  const addedTransverse = factors.transverse * displacedMass;

  // Solid-ellipsoid inertia as the reduced-order hull estimate (heuristic):
  // I_roll = m b^2 / 5, I_pitch = I_yaw = m (a^2 + b^2) / 5. Added inertia of
  // a slender body about a transverse axis is m_added * a^2 / 5
  // (integral of k2 rho A(x) x^2 dx over the spheroid).
  const inertiaAxial = 0.2 * massKg * semiDiameter ** 2 + 0.2 * addedAxial * semiDiameter ** 2;
  const inertiaTransverse =
    0.2 * massKg * (semiLength ** 2 + semiDiameter ** 2) +
    (addedTransverse * semiLength ** 2) / 5;

  return {
    transverseMassKg: massKg + addedTransverse,
    axialMassKg: massKg + addedAxial,
    inertiaAxialKgM2: inertiaAxial,
    inertiaTransverseKgM2: inertiaTransverse,
    addedInertiaTransverseKgM2: (addedTransverse * semiLength ** 2) / 5,
  };
}

export function flightMassProperties(
  design: AirshipDesign,
  metrics: DesignMetrics,
): FlightMassProperties {
  const air = isaAtmosphere(design.cruiseAltitude);
  return massPropertiesFor(design, metrics, metrics.totalMass, air.density);
}

export function neutralControls(): FlightControls {
  return { throttle: 0, vector: 0, rudder: 0, elevator: 0, ballast: 0, vent: 0 };
}

/**
 * Rudder-helm slew rate: full deflection takes one second of turning the
 * wheel. Heuristic for keyboard play; a ship's helm, like the engine
 * telegraph, is a persistent control, not a spring-return key.
 */
export const RUDDER_WHEEL_RATE_PER_S = 1;

/**
 * Steering-wheel rudder: A/D turn the helm at a constant rate and it holds
 * its setting when released (press the opposite key to steer back toward
 * midships). Both keys together hold the wheel where it is.
 */
export function steerRudderWheel(
  current: number,
  left: boolean,
  right: boolean,
  dtSeconds: number,
): number {
  const direction = (right ? 1 : 0) - (left ? 1 : 0);
  if (direction === 0 || dtSeconds <= 0) return clamp(current, -1, 1);
  return clamp(current + direction * RUDDER_WHEEL_RATE_PER_S * dtSeconds, -1, 1);
}

/**
 * Fin lift coefficient with the ~0.3 rad flap-stall cap (AT §5): linear at
 * 2*pi per radian up to the cap, then flat.
 */
export function finLiftCoefficient(incidenceRad: number): number {
  return FIN_LIFT_SLOPE * clamp(incidenceRad, -FIN_STALL_RAD, FIN_STALL_RAD);
}

export interface FlightSpawnOptions {
  altitudeM?: number;
  /**
   * Convert the design's lift margin into water ballast so the ship starts
   * neutrally buoyant (default true: the 20% design margin is a reserve, not
   * excess buoyancy in flight). Dumpable later with the ballast control.
   */
  trimToNeutral?: boolean;
}

export function createFlightState(
  design: AirshipDesign,
  metrics: DesignMetrics,
  options: FlightSpawnOptions = {},
): FlightState {
  const altitudeM = options.altitudeM ?? 500;
  const trimToNeutral = options.trimToNeutral ?? true;
  const liftKg = staticLiftKg(design, metrics, altitudeM);
  const trimKg = trimToNeutral ? Math.max(0, liftKg - metrics.totalMass) : 0;
  return {
    position: { x: 0, y: altitudeM, z: 0 },
    velocity: { x: 0, y: 0, z: 0 },
    orientation: { x: 0, y: 0, z: 0, w: 1 },
    angularVelocity: { x: 0, y: 0, z: 0 },
    massKg: metrics.totalMass + trimKg,
    ballastKg: metrics.ballastMass + trimKg,
    gasMassKg: metrics.gasMass,
    grounded: false,
    groundImpactMps: 0,
  };
}

function ballastRateKgS(metrics: DesignMetrics): number {
  // heuristic: 0.05% of the ship's mass per second, 2..50 kg/s.
  return clamp(0.0005 * metrics.totalMass, 2, 50);
}

function ventRateKgS(metrics: DesignMetrics): number {
  // heuristic: 0.05% of the lifting-gas mass per second, 0.5..10 kg/s.
  return clamp(0.0005 * metrics.gasMass, 0.5, 10);
}

function integrateOnce(
  state: FlightState,
  controls: FlightControls,
  environment: FlightEnvironment,
  design: AirshipDesign,
  metrics: DesignMetrics,
  h: number,
): FlightState {
  const control: FlightControls = {
    throttle: clamp(controls.throttle, -REVERSE_THRUST_LIMIT, 1),
    vector: clamp(controls.vector, -1, 1),
    rudder: clamp(controls.rudder, -1, 1),
    elevator: clamp(controls.elevator, -1, 1),
    ballast: clamp(controls.ballast, 0, 1),
    vent: clamp(controls.vent, 0, 1),
  };

  // Consumables: ballast drop and gas venting change mass in flight.
  const ballastDropped = Math.min(state.ballastKg, control.ballast * ballastRateKgS(metrics) * h);
  const gasVented = Math.min(state.gasMassKg, control.vent * ventRateKgS(metrics) * h);
  const massKg = state.massKg - ballastDropped;
  const ballastKg = state.ballastKg - ballastDropped;
  const gasMassKg = state.gasMassKg - gasVented;

  const air = isaAtmosphere(state.position.y);
  const airDensity = air.density;
  const liftKg = staticLiftKg(design, metrics, state.position.y, gasMassKg);

  const orientation = quatNormalize(state.orientation);
  const inverse = quatConjugate(orientation);

  const wind = windVelocity(environment);
  const airVelocityWorld = vadd(state.velocity, vscale(wind, -1));
  const airVelocityBody = quatRotate(inverse, airVelocityWorld);

  // --- Aerodynamic forces and moments in the body frame. ---
  let forceBody: Vec3 = { x: 0, y: 0, z: 0 };
  let torqueBody: Vec3 = { x: 0, y: 0, z: 0 };

  // Axial hull drag from the design's CdVol budget (AT Ch.3).
  const axialSpeed = airVelocityBody.x;
  forceBody.x +=
    -0.5 * airDensity * metrics.dragCoefficient * metrics.refArea * Math.abs(axialSpeed) * axialSpeed;

  // Transverse hull drag distributed at two stations: it damps translation
  // and rotation (AT Ch.3 slender-body cross-flow, heuristic Cd).
  const sideArea = (Math.PI / 4) * metrics.length * metrics.diameter;
  for (const station of [-metrics.length / 4, metrics.length / 4]) {
    const arm: Vec3 = { x: station, y: 0, z: 0 };
    const local = vadd(airVelocityBody, vcross(state.angularVelocity, arm));
    const perpendicular: Vec3 = { x: 0, y: local.y, z: local.z };
    const magnitude = vlength(perpendicular);
    const force = vscale(
      perpendicular,
      -0.5 * airDensity * HULL_CROSSFLOW_CD * (sideArea / 2) * magnitude,
    );
    forceBody = vadd(forceBody, force);
    torqueBody = vadd(torqueBody, vcross(arm, force));
  }

  // Munk moment: destabilising pitch/yaw couple of an inclined slender body
  // (AT §4.3): M = (k2 - k1) rho V (v_x e_x x v).
  const factors = addedMassFactors(design.fineness);
  const munkCoefficient = (factors.transverse - factors.axial) * airDensity * design.volume;
  torqueBody = vadd(torqueBody, {
    x: 0,
    y: -munkCoefficient * airVelocityBody.x * airVelocityBody.z,
    z: munkCoefficient * airVelocityBody.x * airVelocityBody.y,
  });

  // Tail fins: horizontal pair = elevator, vertical pair = rudder, with the
  // flap-stall cap. Local airflow includes the rotation rate, so fin damping
  // falls out of the same term.
  const finArm = metrics.length * FIN_ARM_FRACTION;
  const halfFinArea = design.finArea / 2;
  const finArmVector: Vec3 = { x: -finArm, y: 0, z: 0 };
  // Airflow over the fin = -(ship velocity relative to the air + fin velocity
  // from rotation, omega x r). Using the ship's velocity with a positive sign
  // would invert the fin's restoring moment and spin the ship up.
  const finLocal = vscale(
    vadd(airVelocityBody, vcross(state.angularVelocity, finArmVector)),
    -1,
  );
  const finAxial = Math.max(Math.abs(finLocal.x), 0.5);
  const finDynamicPressure = 0.5 * airDensity * vdot(finLocal, finLocal);

  const elevatorIncidence =
    Math.atan2(finLocal.y, finAxial) - control.elevator * FIN_STALL_RAD;
  const elevatorForce: Vec3 = {
    x: 0,
    y: finDynamicPressure * halfFinArea * finLiftCoefficient(elevatorIncidence),
    z: 0,
  };
  forceBody = vadd(forceBody, elevatorForce);
  torqueBody = vadd(torqueBody, vcross(finArmVector, elevatorForce));

  const rudderIncidence = Math.atan2(finLocal.z, finAxial) - control.rudder * FIN_STALL_RAD;
  const rudderForce: Vec3 = {
    x: 0,
    y: 0,
    z: finDynamicPressure * halfFinArea * finLiftCoefficient(rudderIncidence),
  };
  forceBody = vadd(forceBody, rudderForce);
  torqueBody = vadd(torqueBody, vcross(finArmVector, rudderForce));

  // --- Propulsion (AT Ch.5 actuator disc, Ch.12 vectoring). ---
  const vectorAngle = design.vectoredThrust
    ? control.vector >= 0
      ? control.vector * VECTOR_UP_RAD
      : control.vector * VECTOR_DOWN_RAD
    : 0;
  const thrustDirection: Vec3 = {
    x: Math.cos(vectorAngle),
    y: Math.sin(vectorAngle),
    z: 0,
  };
  const discArea = design.engineCount * Math.PI * (design.propDiameter / 2) ** 2;
  const propulsivePowerW = metrics.availablePower * 1000 * design.propEfficiency;
  const staticThrustN =
    discArea > 0 ? Math.cbrt(2 * airDensity * discArea * propulsivePowerW ** 2) : 0;
  const thrustSpeed = Math.max(0.5, vdot(airVelocityBody, thrustDirection));
  const thrustN =
    control.throttle * Math.min(staticThrustN, propulsivePowerW / thrustSpeed);
  const thrustForce = vscale(thrustDirection, thrustN);
  forceBody = vadd(forceBody, thrustForce);
  // Propulsors sit below the CG on the gondola line: thrust pitches the nose
  // up. Arm matches airshipModel.ts engine positions.
  torqueBody = vadd(
    torqueBody,
    vcross({ x: metrics.length * 0.02, y: -metrics.diameter * 0.26, z: 0 }, thrustForce),
  );

  // --- Weight, buoyancy and pendulum restoring moment. ---
  const weightWorld: Vec3 = { x: 0, y: -massKg * G, z: 0 };
  const liftWorld: Vec3 = { x: 0, y: liftKg * G, z: 0 };
  const staticForceBody = quatRotate(inverse, vadd(weightWorld, liftWorld));
  forceBody = vadd(forceBody, staticForceBody);

  const weightBody = quatRotate(inverse, weightWorld);
  const cgArm: Vec3 = { x: 0, y: -CG_BELOW_CB_FRACTION * metrics.diameter, z: 0 };
  torqueBody = vadd(torqueBody, vcross(cgArm, weightBody));

  // heuristic: roll damping (skin friction, fin offsets) on the roll axis.
  const props = massPropertiesFor(design, metrics, massKg, airDensity);
  torqueBody.x -=
    state.angularVelocity.x * ROLL_DAMPING_FACTOR * props.transverseMassKg * (metrics.diameter / 2) ** 2;

  // --- Integrate (semi-implicit Euler in the body frame). ---
  const accelerationBody: Vec3 = {
    x: forceBody.x / props.axialMassKg,
    y: forceBody.y / props.transverseMassKg,
    z: forceBody.z / props.transverseMassKg,
  };
  const accelerationWorld = quatRotate(orientation, accelerationBody);

  const angularAcceleration: Vec3 = {
    x: torqueBody.x / props.inertiaAxialKgM2,
    y: torqueBody.y / props.inertiaTransverseKgM2,
    z: torqueBody.z / props.inertiaTransverseKgM2,
  };

  const velocity = vadd(state.velocity, vscale(accelerationWorld, h));
  const angularVelocity = vadd(state.angularVelocity, vscale(angularAcceleration, h));

  const omega: Quat = {
    x: angularVelocity.x,
    y: angularVelocity.y,
    z: angularVelocity.z,
    w: 0,
  };
  const derivative = quatMultiply(orientation, omega);
  const nextOrientation = quatNormalize({
    x: orientation.x + 0.5 * derivative.x * h,
    y: orientation.y + 0.5 * derivative.y * h,
    z: orientation.z + 0.5 * derivative.z * h,
    w: orientation.w + 0.5 * derivative.w * h,
  });

  let position = vadd(state.position, vscale(velocity, h));
  const groundHeight = environment.groundHeightM ?? 0;
  let groundedVelocity = velocity;
  let groundedAngular = angularVelocity;
  let grounded = state.grounded;
  let groundImpactMps = state.groundImpactMps;
  if (position.y <= groundHeight) {
    // Keep the worst contact speed while resting on the ground; it is
    // cleared only after climbing 2 m clear.
    groundImpactMps = Math.max(
      groundImpactMps,
      Math.hypot(velocity.x, velocity.y, velocity.z),
    );
    grounded = true;
    position = { x: position.x, y: groundHeight, z: position.z };
    groundedVelocity = {
      x: velocity.x * 0.98,
      y: Math.max(0, velocity.y),
      z: velocity.z * 0.98,
    };
    groundedAngular = vscale(angularVelocity, 0.9);
  } else if (position.y > groundHeight + 2) {
    grounded = false;
    groundImpactMps = 0;
  }

  return {
    position,
    velocity: groundedVelocity,
    orientation: nextOrientation,
    angularVelocity: groundedAngular,
    massKg,
    ballastKg,
    gasMassKg,
    grounded,
    groundImpactMps,
  };
}

export interface DockingLimits {
  captureRadiusM: number;
  maxSpeedMps: number;
}

/** Nose-to-mast speed limit for a mooring capture, m/s. */
export const DOCKING_SPEED_LIMIT_MPS = 3;

/**
 * Nose-to-mast capture radius. heuristic: 1.1 hull diameters (min 35 m) so
 * the tolerated approach speed is actually stoppable with reverse thrust
 * (from 3 m/s the stopping distance is ~15 m for the default design).
 */
export function dockingCaptureRadiusM(metrics: DesignMetrics): number {
  return Math.max(35, metrics.diameter * 1.1);
}

export interface DockingAssessment {
  /** Distance from the nose to the mooring point. */
  noseDistanceM: number;
  speedMps: number;
  canDock: boolean;
}

/** Position of the hull nose in world coordinates. */
export function nosePosition(state: FlightState, hullLengthM: number): Vec3 {
  const forward = quatRotate(quatNormalize(state.orientation), { x: 1, y: 0, z: 0 });
  return vadd(state.position, vscale(forward, hullLengthM / 2));
}

/** Docking check for the mooring mast: close enough and slow enough. */
export function assessDocking(
  state: FlightState,
  hullLengthM: number,
  point: Vec3,
  limits: DockingLimits,
): DockingAssessment {
  const nose = nosePosition(state, hullLengthM);
  const noseDistanceM = Math.hypot(nose.x - point.x, nose.y - point.y, nose.z - point.z);
  const speedMps = Math.hypot(state.velocity.x, state.velocity.y, state.velocity.z);
  return {
    noseDistanceM,
    speedMps,
    canDock: noseDistanceM <= limits.captureRadiusM && speedMps <= limits.maxSpeedMps,
  };
}

/**
 * Serializable description of a photo-mode shot. The world is regenerated
 * from the seed, and the flight state is plain data, so an offline renderer
 * can reproduce the exact frame later.
 */
export interface ShotDescriptor {
  version: 1;
  app: 'open-airship-lab';
  capturedAt: string;
  world: { seed: number; sizeM: number; lakeLevelM: number };
  design: AirshipDesign;
  flight: FlightState;
  environment: FlightEnvironment;
  camera: { position: Vec3; quaternion: Quat; fovDeg: number };
  elapsedSeconds: number;
}

export interface AutopilotOptions {
  /** Cruise cap on the approach speed, m/s. */
  maxSpeedMps?: number;
  /** Speed shed per metre of remaining distance, 1/s. */
  slowdownPerM?: number;
  /** Distance at which the target speed reaches its floor, m. */
  arrivalRadiusM?: number;
}

/**
 * Mooring-approach autopilot used by the demo mode. Proportional guidance:
 * steer the nose at the target, trade altitude with the thrust vector, and
 * throttle on the forward velocity error, slowing as the mast nears.
 * Reduced-order and deterministic; not a certified control law.
 */
export function autopilotControls(
  state: FlightState,
  target: Vec3,
  design: AirshipDesign,
  metrics: DesignMetrics,
  options: AutopilotOptions = {},
): FlightControls {
  const maxSpeed = options.maxSpeedMps ?? 3;
  const slowdown = options.slowdownPerM ?? 0.12;
  const arrivalRadius = options.arrivalRadiusM ?? 5;

  const nose = nosePosition(state, metrics.length);
  const delta = { x: target.x - nose.x, y: target.y - nose.y, z: target.z - nose.z };
  const distance = Math.hypot(delta.x, delta.y, delta.z);
  const direction =
    distance > 1e-6 ? vscale(delta, 1 / distance) : { x: 0, y: 0, z: 0 };
  // Stopping-distance speed profile: v = sqrt(2 a s), capped at maxSpeed.
  const desiredSpeed = clamp(
    Math.sqrt(2 * slowdown * Math.max(0, distance - arrivalRadius)),
    0.2,
    maxSpeed,
  );
  const desiredVelocity = vscale(direction, desiredSpeed);

  const orientation = quatNormalize(state.orientation);
  const velocityErrorBody = quatRotate(quatConjugate(orientation), {
    x: desiredVelocity.x - state.velocity.x,
    y: desiredVelocity.y - state.velocity.y,
    z: desiredVelocity.z - state.velocity.z,
  });

  const attitude = flightAttitude(orientation);
  const headingRad = (attitude.headingDeg * Math.PI) / 180;
  const desiredHeadingRad = Math.atan2(direction.x, -direction.z);
  let headingError = desiredHeadingRad - headingRad;
  headingError = Math.atan2(Math.sin(headingError), Math.cos(headingError));

  const horizontalDistance = Math.hypot(delta.x, delta.z);
  const desiredPitch = clamp(
    Math.atan2(delta.y, Math.max(horizontalDistance, 1)),
    -0.35,
    0.35,
  );
  const pitchRad = (attitude.pitchDeg * Math.PI) / 180;

  const vector = design.vectoredThrust
    ? clamp(velocityErrorBody.y * 0.25, -1, 1)
    : 0;
  // Vectoring only works with the engines turning: keep a thrust floor while
  // climbing or descending, but never while braking.
  const vectorFloor = velocityErrorBody.x > 0 ? Math.abs(vector) * 0.45 : 0;

  return {
    throttle: clamp(
      Math.max(velocityErrorBody.x * 0.08, vectorFloor),
      -REVERSE_THRUST_LIMIT,
      1,
    ),
    vector,
    rudder: clamp(headingError * 2 + velocityErrorBody.z * 0.05, -1, 1),
    elevator: clamp((desiredPitch - pitchRad) * 1, -1, 1),
    ballast: 0,
    vent: 0,
  };
}

/** True when every numeric field of the state is finite (guards blow-ups). */
export function isFiniteFlightState(state: FlightState): boolean {
  const values = [
    state.position.x,
    state.position.y,
    state.position.z,
    state.velocity.x,
    state.velocity.y,
    state.velocity.z,
    state.orientation.x,
    state.orientation.y,
    state.orientation.z,
    state.orientation.w,
    state.angularVelocity.x,
    state.angularVelocity.y,
    state.angularVelocity.z,
    state.massKg,
    state.ballastKg,
    state.gasMassKg,
    state.groundImpactMps,
  ];
  return values.every((value) => Number.isFinite(value));
}

/** Integrates one control step; internally sub-steps at <= 1/120 s. */export function stepFlight(
  state: FlightState,
  controls: FlightControls,
  environment: FlightEnvironment,
  design: AirshipDesign,
  metrics: DesignMetrics,
  dtSeconds: number,
): FlightState {
  const dt = clamp(dtSeconds, 0, 0.25);
  if (dt <= 0) return state;
  const steps = Math.max(1, Math.ceil(dt / MAX_SUBSTEP_S));
  const h = dt / steps;
  let current = state;
  for (let i = 0; i < steps; i += 1) {
    current = integrateOnce(current, controls, environment, design, metrics, h);
  }
  return current;
}
