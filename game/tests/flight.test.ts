import { describe, expect, it } from 'vitest';
import { DEFAULT_DESIGN } from '../src/data';
import { evaluateDesign } from '../src/physics';
import {
  assessDocking,
  autopilotControls,
  createFlightState,
  DOCKING_SPEED_LIMIT_MPS,
  dockingCaptureRadiusM,
  finLiftCoefficient,
  flightAttitude,
  flightMassProperties,
  GROUND_CRASH_SPEED_MPS,
  isFiniteFlightState,
  neutralControls,
  nosePosition,
  quatFromAxisAngle,
  RUDDER_WHEEL_RATE_PER_S,
  staticLiftKg,
  steerRudderWheel,
  stepFlight,
  weatherForLevel,
  windVelocity,
  type FlightControls,
  type FlightEnvironment,
  type FlightState,
} from '../src/flight';

const CALM: FlightEnvironment = {
  windEastMps: 0,
  windNorthMps: 0,
  gust: 0,
  timeSeconds: 0,
};

const METRICS = evaluateDesign(DEFAULT_DESIGN);
const DT = 1 / 120;

function run(
  state: FlightState,
  controls: FlightControls,
  seconds: number,
  env: FlightEnvironment = CALM,
): FlightState {
  let current = state;
  const steps = Math.round(seconds / DT);
  for (let i = 0; i < steps; i += 1) {
    current = stepFlight(
      current,
      controls,
      { ...env, timeSeconds: env.timeSeconds + i * DT },
      DEFAULT_DESIGN,
      METRICS,
      DT,
    );
  }
  return current;
}

function speed(length: number): FlightState {
  const state = createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 500 });
  return { ...state, velocity: { x: length, y: 0, z: 0 } };
}

describe('static lift', () => {
  it('matches the design model at sea level and cruise altitude', () => {
    expect(staticLiftKg(DEFAULT_DESIGN, METRICS, 0)).toBeCloseTo(METRICS.netLiftSea, 2);
    expect(staticLiftKg(DEFAULT_DESIGN, METRICS, DEFAULT_DESIGN.cruiseAltitude)).toBeCloseTo(
      METRICS.netLiftCruise,
      2,
    );
  });

  it('stays constant below the pressure height and falls above it', () => {
    const low = staticLiftKg(DEFAULT_DESIGN, METRICS, 200);
    const mid = staticLiftKg(DEFAULT_DESIGN, METRICS, METRICS.pressureHeight * 0.5);
    expect(mid).toBeCloseTo(low, 6);
    const above = staticLiftKg(DEFAULT_DESIGN, METRICS, METRICS.pressureHeight + 2_000);
    expect(above).toBeLessThan(low);
  });
});

describe('mass properties', () => {
  it('adds apparent mass of the displaced air to a buoyant hull', () => {
    const props = flightMassProperties(DEFAULT_DESIGN, METRICS);
    expect(props.transverseMassKg).toBeGreaterThan(METRICS.totalMass);
    expect(props.axialMassKg).toBeGreaterThan(METRICS.totalMass);
    expect(props.inertiaTransverseKgM2).toBeGreaterThan(props.inertiaAxialKgM2);
    expect(props.addedInertiaTransverseKgM2).toBeGreaterThan(0);
  });
});

describe('flight dynamics', () => {
  it('holds a hover when trimmed to neutral buoyancy', () => {
    const state = createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 500 });
    const after = run(state, neutralControls(), 10);
    expect(Math.abs(after.velocity.y)).toBeLessThan(0.1);
    expect(Math.abs(after.velocity.x)).toBeLessThan(0.1);
    expect(Math.abs(after.velocity.z)).toBeLessThan(0.1);
  });

  it('sinks when heavy and rises when light', () => {
    const base = createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 500 });
    const heavy = run({ ...base, massKg: base.massKg + 2_000 }, neutralControls(), 10);
    const light = run({ ...base, massKg: base.massKg - 2_000 }, neutralControls(), 10);
    expect(heavy.velocity.y).toBeLessThan(-1);
    expect(light.velocity.y).toBeGreaterThan(1);
  });

  it('scales rudder authority with the square of airspeed', () => {
    const controls = { ...neutralControls(), rudder: 1 };
    const slow = run(speed(15), controls, 0.15);
    const fast = run(speed(30), controls, 0.15);
    const ratio = Math.abs(fast.angularVelocity.y) / Math.abs(slow.angularVelocity.y);
    expect(ratio).toBeGreaterThan(3.3);
    expect(ratio).toBeLessThan(4.7);
  });

  it('climbs on vectored thrust while heavy', () => {    const base = createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 500 });
    const heavy = { ...base, massKg: base.massKg + 800 };
    const climbing = run(
      heavy,
      { ...neutralControls(), throttle: 1, vector: 1 },
      15,
    );
    expect(climbing.velocity.y).toBeGreaterThan(0.5);
  });

  it('brakes with reverse thrust', () => {
    const moving: FlightState = {
      ...createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 500 }),
      velocity: { x: 5, y: 0, z: 0 },
    };
    const coasted = run(moving, neutralControls(), 0.5);
    const braked = run(moving, { ...neutralControls(), throttle: -0.35 }, 0.5);
    expect(braked.velocity.x).toBeLessThan(coasted.velocity.x - 0.05);
  });

  it('is deterministic for identical inputs', () => {
    const controls = { ...neutralControls(), throttle: 0.5, rudder: 0.4, elevator: -0.3 };
    const a = run(createFlightState(DEFAULT_DESIGN, METRICS), controls, 5);
    const b = run(createFlightState(DEFAULT_DESIGN, METRICS), controls, 5);
    expect(a).toEqual(b);
  });

  it('does not mutate the input state', () => {
    const state = createFlightState(DEFAULT_DESIGN, METRICS);
    const snapshot = JSON.parse(JSON.stringify(state));
    stepFlight(state, neutralControls(), CALM, DEFAULT_DESIGN, METRICS, DT);
    expect(state).toEqual(snapshot);
  });

  it('settles on the ground instead of sinking through it', () => {
    const base = createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 10 });
    const falling = run({ ...base, massKg: base.massKg + 5_000 }, neutralControls(), 30);
    expect(falling.position.y).toBeGreaterThanOrEqual(0);
    expect(falling.velocity.y).toBeGreaterThanOrEqual(-0.01);
  });

  it('records a crash-level impact when hitting the ground at speed', () => {
    const base = createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 1 });
    const hit = run(
      { ...base, velocity: { x: 20, y: -8, z: 0 } },
      neutralControls(),
      0.25,
    );
    expect(hit.grounded).toBe(true);
    expect(hit.groundImpactMps).toBeGreaterThan(GROUND_CRASH_SPEED_MPS);
  });

  it('keeps a soft landing below the crash threshold', () => {
    const base = createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 5 });
    const soft = run({ ...base, massKg: base.massKg + 2_000 }, neutralControls(), 30);
    expect(soft.position.y).toBe(0);
    expect(soft.grounded).toBe(true);
    expect(soft.groundImpactMps).toBeGreaterThan(0);
    expect(soft.groundImpactMps).toBeLessThan(GROUND_CRASH_SPEED_MPS);
  });

  it('clears the recorded impact after climbing away from the ground', () => {
    const base = createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 5 });
    const landed = run({ ...base, massKg: base.massKg + 2_000 }, neutralControls(), 30);
    expect(landed.groundImpactMps).toBeGreaterThan(0);
    const lifted = run(
      { ...landed, massKg: landed.massKg - 2_000 },
      { ...neutralControls(), throttle: 1, vector: 1 },
      20,
    );
    expect(lifted.position.y).toBeGreaterThan(2);
    expect(lifted.groundImpactMps).toBe(0);
  });
});

describe('state validity', () => {
  it('rejects non-finite states', () => {
    const base = createFlightState(DEFAULT_DESIGN, METRICS);
    expect(isFiniteFlightState(base)).toBe(true);
    expect(
      isFiniteFlightState({ ...base, velocity: { x: Number.NaN, y: 0, z: 0 } }),
    ).toBe(false);
    expect(
      isFiniteFlightState({
        ...base,
        orientation: { ...base.orientation, w: Number.POSITIVE_INFINITY },
      }),
    ).toBe(false);
  });
});

describe('attitude', () => {  const identity = { x: 0, y: 0, z: 0, w: 1 };

  it('reads east as heading 90 when level', () => {
    const attitude = flightAttitude(identity);
    expect(attitude.headingDeg).toBeCloseTo(90, 6);
    expect(attitude.pitchDeg).toBeCloseTo(0, 6);
    expect(attitude.rollDeg).toBeCloseTo(0, 6);
  });

  it('turns the heading right when yawed right', () => {
    const yawed = quatFromAxisAngle({ x: 0, y: 1, z: 0 }, -Math.PI / 2);
    expect(flightAttitude(yawed).headingDeg).toBeCloseTo(180, 6);
  });

  it('reports nose-up pitch and right-wing-down roll positively', () => {
    const pitched = quatFromAxisAngle({ x: 0, y: 0, z: 1 }, Math.PI / 6);
    expect(flightAttitude(pitched).pitchDeg).toBeCloseTo(30, 6);
    const banked = quatFromAxisAngle({ x: 1, y: 0, z: 0 }, Math.PI / 9);
    expect(flightAttitude(banked).rollDeg).toBeCloseTo(20, 6);
  });
});

describe('fin stability', () => {
  it('damps rotation instead of amplifying it', () => {
    const base = createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 500 });
    const spinning: FlightState = {
      ...base,
      angularVelocity: { x: 0, y: 0.3, z: 0 },
    };
    const after = run(spinning, neutralControls(), 2);
    expect(Math.abs(after.angularVelocity.y)).toBeLessThan(0.3);
  });

  it('does not spin up under sustained full rudder', () => {
    // Regression for the reported runaway spin (flight log 22:18): full
    // right rudder at ~12 m/s with reverse thrust must settle, not diverge.
    const base = speed(12);
    const after = run(base, { ...neutralControls(), rudder: 1, throttle: -0.35 }, 30);
    const rate = Math.hypot(
      after.angularVelocity.x,
      after.angularVelocity.y,
      after.angularVelocity.z,
    );
    expect(Number.isFinite(rate)).toBe(true);
    expect(rate).toBeLessThan(1);
  });

  it('weathercocks: sliding sideways turns the nose into the wind', () => {
    const base = createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 500 });
    const sliding: FlightState = { ...base, velocity: { x: 0, y: 0, z: 3 } };
    const after = run(sliding, neutralControls(), 0.5);
    // Sliding toward +z (starboard) means wind from the right; the nose
    // should yaw toward it, i.e. right = negative rotation about body y.
    expect(after.angularVelocity.y).toBeLessThan(0);
  });
});

describe('docking', () => {
  const base = createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 500 });
  const length = METRICS.length;

  it('puts the nose half a hull length ahead of the centre', () => {
    const nose = nosePosition(base, length);
    expect(nose.x).toBeCloseTo(length / 2, 6);
    expect(nose.y).toBeCloseTo(500, 6);
    expect(nose.z).toBeCloseTo(0, 6);
  });

  it('allows docking only when close and slow', () => {
    const point = nosePosition(base, length);
    const limits = {
      captureRadiusM: dockingCaptureRadiusM(METRICS),
      maxSpeedMps: DOCKING_SPEED_LIMIT_MPS,
    };
    expect(assessDocking(base, length, point, limits).canDock).toBe(true);

    const far = assessDocking(base, length, { ...point, x: point.x + 100 }, limits);
    expect(far.canDock).toBe(false);

    const fast: FlightState = { ...base, velocity: { x: 8, y: 0, z: 0 } };
    expect(assessDocking(fast, length, point, limits).canDock).toBe(false);
  });

  it('gives a capture radius large enough to stop inside at the speed limit', () => {
    expect(dockingCaptureRadiusM(METRICS)).toBeGreaterThanOrEqual(35);
    expect(dockingCaptureRadiusM({ ...METRICS, diameter: 60 })).toBeGreaterThan(
      dockingCaptureRadiusM(METRICS),
    );
    expect(DOCKING_SPEED_LIMIT_MPS).toBeGreaterThan(0);
  });
});

describe('autopilot', () => {
  it('flies a mooring approach until docking conditions are met', () => {
    const target = { x: 0, y: 600, z: 0 };
    let state: FlightState = {
      ...createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 560 }),
      position: { x: -180 - METRICS.length / 2, y: 560, z: 0 },
    };
    const limits = {
      captureRadiusM: dockingCaptureRadiusM(METRICS),
      maxSpeedMps: DOCKING_SPEED_LIMIT_MPS,
    };
    let docked = false;
    for (let i = 0; i < 120 * 300 && !docked; i += 1) {
      const controls = autopilotControls(state, target, DEFAULT_DESIGN, METRICS);
      state = stepFlight(state, controls, CALM, DEFAULT_DESIGN, METRICS, 1 / 120);
      if (assessDocking(state, METRICS.length, target, limits).canDock) docked = true;
    }
    expect(docked).toBe(true);
  });
});

describe('fin lift', () => {  it('is linear at small incidence and saturates at the flap-stall cap', () => {
    expect(finLiftCoefficient(0.1)).toBeCloseTo(2 * Math.PI * 0.1, 9);
    expect(finLiftCoefficient(0.35)).toBe(finLiftCoefficient(0.3));
    expect(finLiftCoefficient(-0.5)).toBe(finLiftCoefficient(-0.3));
    expect(finLiftCoefficient(0.35)).toBeGreaterThan(0);
  });
});

describe('wind', () => {
  it('keeps the first level below 1 m/s of total wind', () => {
    const calm = weatherForLevel(1);
    for (let t = 0; t < 180; t += 0.5) {
      const wind = windVelocity({
        windEastMps: calm.windEastMps,
        windNorthMps: calm.windNorthMps,
        gust: calm.gust,
        timeSeconds: t,
      });
      expect(Math.hypot(wind.x, wind.y, wind.z)).toBeLessThan(1);
    }
  });

  it('adds exactly 1 m/s of steady wind per level', () => {
    for (let level = 1; level <= 5; level += 1) {
      const current = weatherForLevel(level);
      const next = weatherForLevel(level + 1);
      const speed = (weather: ReturnType<typeof weatherForLevel>) =>
        Math.hypot(weather.windEastMps, weather.windNorthMps);
      expect(speed(next) - speed(current)).toBeCloseTo(1, 6);
    }
  });

  it('strengthens gusts with the level', () => {
    expect(weatherForLevel(1).gust).toBeLessThan(weatherForLevel(3).gust);
    expect(weatherForLevel(20).gust).toBeLessThanOrEqual(0.7);
  });

  it('maps east to +x and north to -z in the three.js world frame', () => {
    const wind = windVelocity({ ...CALM, windEastMps: 8, windNorthMps: 5 });
    expect(wind.x).toBeCloseTo(8, 9);
    expect(wind.y).toBe(0);
    expect(wind.z).toBeCloseTo(-5, 9);
  });

  it('adds deterministic gust variation over time', () => {
    const env = { ...CALM, windEastMps: 8, gust: 1 };
    const a = windVelocity({ ...env, timeSeconds: 3.2 });
    const b = windVelocity({ ...env, timeSeconds: 3.2 });
    const c = windVelocity({ ...env, timeSeconds: 7.9 });
    expect(a).toEqual(b);
    expect(a.x).not.toBeCloseTo(c.x, 6);
  });

  it('carries an unpowered airship downwind', () => {
    const state = createFlightState(DEFAULT_DESIGN, METRICS, { altitudeM: 500 });
    const after = run(state, neutralControls(), 60, {
      ...CALM,
      windEastMps: 10,
    });
    expect(after.velocity.x).toBeGreaterThan(0.5);
    expect(after.velocity.x).toBeLessThan(10);
  });
});

describe('helm-style rudder control', () => {
  it('turns at a fixed rate and holds its setting when released', () => {
    expect(RUDDER_WHEEL_RATE_PER_S).toBe(1);
    let rudder = steerRudderWheel(0, false, true, 0.25);
    expect(rudder).toBeCloseTo(0.25, 6);
    // Releasing the key leaves the helm where it was set, like the throttle.
    rudder = steerRudderWheel(rudder, false, false, 5);
    expect(rudder).toBeCloseTo(0.25, 6);
  });

  it('steers back the other way and clamps at full helm', () => {
    const right = steerRudderWheel(0, false, true, 0.4);
    expect(right).toBeCloseTo(0.4, 6);
    const back = steerRudderWheel(right, true, false, 1);
    expect(back).toBeCloseTo(-0.6, 6);
    expect(steerRudderWheel(0.9, false, true, 5)).toBe(1);
    expect(steerRudderWheel(-0.9, true, false, 5)).toBe(-1);
  });

  it('holds when both keys are pressed or dt is zero', () => {
    expect(steerRudderWheel(0.3, true, true, 1)).toBeCloseTo(0.3, 6);
    expect(steerRudderWheel(0.3, false, true, 0)).toBeCloseTo(0.3, 6);
  });
});

describe('ballast and venting', () => {
  it('drops ballast mass at a finite rate and never below zero', () => {
    const state = createFlightState(DEFAULT_DESIGN, METRICS);
    const controls = { ...neutralControls(), ballast: 1 };
    const oneSecond = run(state, controls, 1);
    expect(oneSecond.massKg).toBeLessThan(state.massKg);
    expect(oneSecond.ballastKg).toBeLessThan(state.ballastKg);
    const small = { ...state, ballastKg: 5, massKg: state.massKg - (state.ballastKg - 5) };
    const empty = run(small, controls, 10);
    expect(empty.ballastKg).toBe(0);
  });

  it('venting gas reduces lift at the same altitude', () => {
    const state = createFlightState(DEFAULT_DESIGN, METRICS);
    const vented = run(state, { ...neutralControls(), vent: 1 }, 10);
    expect(vented.gasMassKg).toBeLessThan(state.gasMassKg);
    expect(staticLiftKg(DEFAULT_DESIGN, METRICS, 500, vented.gasMassKg)).toBeLessThan(
      staticLiftKg(DEFAULT_DESIGN, METRICS, 500),
    );
  });
});
