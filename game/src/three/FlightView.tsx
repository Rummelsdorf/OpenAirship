import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import {
  assessDocking,
  autopilotControls,
  createFlightState,
  DOCKING_SPEED_LIMIT_MPS,
  dockingCaptureRadiusM,
  flightAttitude,
  GROUND_CRASH_SPEED_MPS,
  isFiniteFlightState,
  nosePosition,
  quatRotate,
  REVERSE_THRUST_LIMIT,
  staticLiftKg,
  stepFlight,
  windVelocity,
  type FlightControls,
  type FlightEnvironment,
  type FlightState,
  type FlightWeather,
  type ShotDescriptor,
} from '../flight';
import { clamp } from '../physics';
import { createWorld, fogDensityAt, groundBumpStrength, type World } from '../world';
import type { AirshipDesign, DesignMetrics } from '../types';
import { createFlightRecorder, type FlightLogEvent } from '../flightLog';
import { buildAirship, disposeObject } from './airshipModel';
import {
  buildFlightScene,
  disposeFlightScene,
  mooringMastPoint,
  TERRAIN_BUMP_MAX,
  updateWindStreaks,
} from './flightScene';

export type CameraMode = 'chase' | 'orbit' | 'orbital' | 'cockpit';

export interface FlightHudSnapshot {
  altitudeM: number;
  airspeedMps: number;
  groundSpeedMps: number;
  verticalSpeedMps: number;
  headingDeg: number;
  pitchDeg: number;
  rollDeg: number;
  heavinessKg: number;
  ballastKg: number;
  gasMassKg: number;
  throttle: number;
  vectorDeg: number;
  elevator: number;
  rudder: number;
  cameraMode: CameraMode;
  pressureHeightM: number;
  abovePressureHeight: boolean;
  windMps: number;
  /** Compass direction the wind blows toward, degrees. */
  windDirectionDeg: number;
  dockingDistanceM: number;
  dockingSpeedMps: number;
  dockingState: 'free' | 'docked';
  dockingScore: number;
  /** True when the current docking was made by the autopilot demo. */
  dockingAutopilot: boolean;
  photoMode: boolean;
  demoMode: boolean;
  /** Range to the mooring mast, metres. */
  mastDistanceM: number;
  /** Bearing to the mast relative to the ship's heading, -180..180 deg. */
  mastBearingDeg: number;
  /** Mast height above (+)/below (-) the ship, metres. */
  mastHeightDeltaM: number;
  /** True when a mooring capture would succeed right now. */
  dockingReady: boolean;
  /** Worst speed at ground contact, m/s (0 when clear). */
  groundImpactMps: number;
  crashed: boolean;
  /** Newest first, for the console's flight log panel. */
  recentEvents: FlightLogEvent[];
}

interface Props {
  design: AirshipDesign;
  metrics: DesignMetrics;
  onHud: (snapshot: FlightHudSnapshot) => void;
  paused?: boolean;
  cameraMode: CameraMode;
  onCameraModeChange: (mode: CameraMode) => void;
  demo?: boolean;
  weather: FlightWeather;
  /** Where a level starts: on the apron or on final approach to the mast. */
  spawnMode?: 'airport' | 'approach';
  level: number;
  /** Increment to export the flight log (the console's Download log button). */
  logExportSignal?: number;
}

const PHYSICS_DT = 1 / 120;
const CAMERA_MODES: CameraMode[] = ['chase', 'orbit', 'orbital', 'cockpit'];

// The world is immutable and deterministic; cache it so React StrictMode's
// double mount does not regenerate it.
let cachedWorld: World | null = null;
function getWorld(): World {
  if (!cachedWorld) cachedWorld = createWorld({ sizeM: 12_000 });
  return cachedWorld;
}

export function FlightView({
  design,
  metrics,
  onHud,
  paused = false,
  cameraMode,
  onCameraModeChange,
  demo = false,
  weather,
  spawnMode = 'airport',
  level,
  logExportSignal = 0,
}: Props) {
  const hostRef = useRef<HTMLDivElement>(null);
  const hudRef = useRef(onHud);
  hudRef.current = onHud;
  const pausedRef = useRef(paused);
  pausedRef.current = paused;
  const metricsRef = useRef(metrics);
  metricsRef.current = metrics;
  const designRef = useRef(design);
  designRef.current = design;
  const cameraModeRef = useRef(cameraMode);
  cameraModeRef.current = cameraMode;
  const cameraCallbackRef = useRef(onCameraModeChange);
  cameraCallbackRef.current = onCameraModeChange;
  const demoRef = useRef(demo);
  demoRef.current = demo;
  const weatherRef = useRef(weather);
  weatherRef.current = weather;
  const spawnModeRef = useRef(spawnMode);
  spawnModeRef.current = spawnMode;
  const levelRef = useRef(level);
  levelRef.current = level;
  const logExportSignalRef = useRef(logExportSignal);
  logExportSignalRef.current = logExportSignal;
  const [ready, setReady] = useState(false);
  const [viewError, setViewError] = useState<string | null>(null);

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return undefined;

    const world = getWorld();
    const mooringPoint = mooringMastPoint(world);
    const recorder = createFlightRecorder();
    recorder.record(0, 'spawn', 'Flight started', {
      mode: spawnModeRef.current,
      level: levelRef.current,
    });
    let lastGoodState: FlightState | null = null;
    let lastImpact = 0;
    let lastDocked = false;
    let lastBallast = 0;
    let lastVent = 0;
    let handledLogSignal = logExportSignalRef.current;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(
      55,
      Math.max(host.clientWidth, 1) / Math.max(host.clientHeight, 1),
      1,
      40_000,
    );

    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({ antialias: true });
    } catch (error) {
      setViewError(error instanceof Error ? error.message : 'WebGL is unavailable.');
      return undefined;
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.05;
    host.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.enabled = false;
    controls.maxDistance = 12_000;

    const refs = buildFlightScene(
      scene,
      world,
      metricsRef.current.length,
      metricsRef.current.diameter,
    );

    // Spawn trimmed to neutral buoyancy: either above the airport apron or
    // on final approach, 320 m short of the mast at its height.
    let flightState: FlightState;
    if (spawnModeRef.current === 'approach') {
      const approachAltitude = mooringPoint.y - 25;
      flightState = {
        ...createFlightState(designRef.current, metricsRef.current, {
          altitudeM: approachAltitude,
        }),
        position: {
          x: mooringPoint.x - 320 - metricsRef.current.length / 2,
          y: approachAltitude,
          z: mooringPoint.z,
        },
      };
    } else {
      const spawnAltitude = world.airport.groundM + 150;
      flightState = {
        ...createFlightState(designRef.current, metricsRef.current, {
          altitudeM: spawnAltitude,
        }),
        position: { x: world.airport.x + 120, y: spawnAltitude, z: world.airport.z + 60 },
      };
    }

    const ship = buildAirship(designRef.current);
    refs.airship = ship;
    scene.add(ship);

    const controlState = { throttle: 0.2, vector: 0, rudder: 0, elevator: 0 };
    const pressed = new Set<string>();
    let demoActive = false;
    let elapsed = 0;

    const dockingLimits = {
      captureRadiusM: dockingCaptureRadiusM(metricsRef.current),
      maxSpeedMps: DOCKING_SPEED_LIMIT_MPS,
    };
    let docked = false;
    let dockedByAutopilot = false;
    let dockingScore = 0;
    let dockingAssessment = assessDocking(
      flightState,
      metricsRef.current.length,
      mooringPoint,
      dockingLimits,
    );
    let photoMode = false;

    // Contact surface under the hull: terrain or water, sampled under the
    // nose, centre and tail so a mountainside strike is detected before the
    // centre of the hull reaches it.
    const groundUnderShip = (): number => {
      const forward = quatRotate(flightState.orientation, { x: 1, y: 0, z: 0 });
      const half = metricsRef.current.length / 2;
      let ground = Number.NEGATIVE_INFINITY;
      for (const offset of [-half, 0, half]) {
        const x = flightState.position.x + forward.x * offset;
        const z = flightState.position.z + forward.z * offset;
        ground = Math.max(
          ground,
          world.terrainHeightM(x, z),
          world.waterLevelM(x, z),
        );
      }
      return ground;
    };

    const environment = (): FlightEnvironment => ({
      windEastMps: weatherRef.current.windEastMps,
      windNorthMps: weatherRef.current.windNorthMps,
      gust: weatherRef.current.gust,
      timeSeconds: elapsed,
      groundHeightM: groundUnderShip(),
    });

    const onKeyDown = (event: KeyboardEvent) => {
      if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].includes(event.code)) {
        event.preventDefault();
      }
      if (event.code === 'KeyP' && !event.repeat) togglePhotoMode();
      if (event.code === 'KeyF' && !event.repeat && photoMode) captureShot();
      if (event.code === 'KeyU' && !event.repeat) {
        docked = false;
        dockedByAutopilot = false;
      }
      if (event.code === 'KeyL' && !event.repeat) exportLog();
      if (event.code === 'KeyC' && !event.repeat && !photoMode) {
        const index = CAMERA_MODES.indexOf(cameraModeRef.current);
        cameraCallbackRef.current(CAMERA_MODES[(index + 1) % CAMERA_MODES.length]);
      }
      pressed.add(event.code);
    };
    const onKeyUp = (event: KeyboardEvent) => pressed.delete(event.code);
    const onBlur = () => pressed.clear();
    window.addEventListener('keydown', onKeyDown);
    window.addEventListener('keyup', onKeyUp);
    window.addEventListener('blur', onBlur);

    function togglePhotoMode() {
      photoMode = !photoMode;
      if (photoMode) {
        controls.enabled = true;
        controls.target.set(
          flightState.position.x,
          flightState.position.y,
          flightState.position.z,
        );
      }
    }

    const downloadUrl = (url: string, filename: string) => {
      const anchor = document.createElement('a');
      anchor.href = url;
      anchor.download = filename;
      anchor.click();
    };

    function exportLog() {
      const payload = recorder.toJSON({
        level: levelRef.current,
        spawnMode: spawnModeRef.current,
        design: designRef.current,
        world: {
          seed: world.config.seed,
          sizeM: world.config.sizeM,
          lakeLevelM: world.config.lakeLevelM,
        },
        weather: weatherRef.current,
      });
      const blob = new Blob([payload], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const stamp = new Date().toISOString().replace(/[:.]/g, '-');
      downloadUrl(url, `open-airship-log-${stamp}.json`);
      setTimeout(() => URL.revokeObjectURL(url), 1_000);
    }

    function captureShot() {
      const width = Math.max(host?.clientWidth ?? 1, 1);
      const height = Math.max(host?.clientHeight ?? 1, 1);
      // Supersampled capture: render 2x, restore before the next frame.
      renderer.setPixelRatio(1);
      renderer.setSize(width * 2, height * 2, false);
      renderer.render(scene, camera);
      const dataUrl = renderer.domElement.toDataURL('image/png');
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      renderer.setSize(width, height);

      const stamp = new Date().toISOString().replace(/[:.]/g, '-');
      downloadUrl(dataUrl, `open-airship-${stamp}.png`);

      const descriptor: ShotDescriptor = {
        version: 1,
        app: 'open-airship-lab',
        capturedAt: new Date().toISOString(),
        world: {
          seed: world.config.seed,
          sizeM: world.config.sizeM,
          lakeLevelM: world.config.lakeLevelM,
        },
        design: designRef.current,
        flight: flightState,
        environment: environment(),
        camera: {
          position: { x: camera.position.x, y: camera.position.y, z: camera.position.z },
          quaternion: {
            x: camera.quaternion.x,
            y: camera.quaternion.y,
            z: camera.quaternion.z,
            w: camera.quaternion.w,
          },
          fovDeg: camera.fov,
        },
        elapsedSeconds: elapsed,
      };
      const blob = new Blob([JSON.stringify(descriptor, null, 2)], {
        type: 'application/json',
      });
      const url = URL.createObjectURL(blob);
      downloadUrl(url, `open-airship-${stamp}.json`);
      setTimeout(() => URL.revokeObjectURL(url), 1_000);
    }

    const resize = () => {
      const width = Math.max(host.clientWidth, 1);
      const height = Math.max(host.clientHeight, 1);
      renderer.setSize(width, height);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
    };
    const observer = new ResizeObserver(resize);
    observer.observe(host);
    resize();

    const controlsFromKeys = (dt: number): FlightControls => {
      const rate = (value: number, target: number, speed: number) =>
        value + clamp(target - value, -speed * dt, speed * dt);
      controlState.throttle = clamp(
        controlState.throttle +
          (pressed.has('KeyW') ? 1 : 0) * 0.4 * dt -
          (pressed.has('KeyS') ? 1 : 0) * 0.4 * dt,
        -REVERSE_THRUST_LIMIT,
        1,
      );
      controlState.vector = clamp(
        controlState.vector +
          (pressed.has('KeyE') ? 1 : 0) * 0.9 * dt -
          (pressed.has('KeyQ') ? 1 : 0) * 0.9 * dt,
        -1,
        1,
      );
      const rudderTarget = pressed.has('KeyD') ? 1 : pressed.has('KeyA') ? -1 : 0;
      const elevatorTarget = pressed.has('ArrowUp')
        ? 1
        : pressed.has('ArrowDown')
          ? -1
          : 0;
      controlState.rudder = rate(controlState.rudder, rudderTarget, 2.5);
      controlState.elevator = rate(controlState.elevator, elevatorTarget, 2.5);
      return {
        throttle: controlState.throttle,
        vector: controlState.vector,
        rudder: controlState.rudder,
        elevator: controlState.elevator,
        ballast: pressed.has('KeyB') ? 1 : 0,
        vent: pressed.has('KeyV') ? 1 : 0,
      };
    };

    let lastHudAt = 0;
    const emitHud = (now: number, controls: FlightControls, mode: CameraMode) => {
      if (now - lastHudAt < 100) return;
      lastHudAt = now;
      const attitude = flightAttitude(flightState.orientation);
      const wind = windVelocity(environment());
      const airspeed = Math.hypot(
        flightState.velocity.x - wind.x,
        flightState.velocity.y - wind.y,
        flightState.velocity.z - wind.z,
      );
      const lift = staticLiftKg(
        designRef.current,
        metricsRef.current,
        flightState.position.y,
        flightState.gasMassKg,
      );
      hudRef.current({
        altitudeM: flightState.position.y,
        airspeedMps: airspeed,
        groundSpeedMps: Math.hypot(flightState.velocity.x, flightState.velocity.z),
        verticalSpeedMps: flightState.velocity.y,
        headingDeg: attitude.headingDeg,
        pitchDeg: attitude.pitchDeg,
        rollDeg: attitude.rollDeg,
        heavinessKg: flightState.massKg - lift,
        ballastKg: flightState.ballastKg,
        gasMassKg: flightState.gasMassKg,
        throttle: controls.throttle,
        vectorDeg: controls.vector >= 0 ? controls.vector * 70 : controls.vector * 45,
        elevator: controls.elevator,
        rudder: controls.rudder,
        cameraMode: mode,
        pressureHeightM: metricsRef.current.pressureHeight,
        abovePressureHeight: flightState.position.y > metricsRef.current.pressureHeight,
        windMps: Math.hypot(wind.x, wind.z),
        windDirectionDeg:
          ((Math.atan2(wind.x, -wind.z) * 180) / Math.PI + 360) % 360,
        dockingDistanceM: dockingAssessment.noseDistanceM,
        dockingSpeedMps: dockingAssessment.speedMps,
        dockingState: docked ? 'docked' : 'free',
        dockingScore: docked ? dockingScore : 0,
        dockingAutopilot: docked ? dockedByAutopilot : false,
        photoMode,
        demoMode: demoActive,
        mastDistanceM: Math.hypot(
          mooringPoint.x - flightState.position.x,
          mooringPoint.y - flightState.position.y,
          mooringPoint.z - flightState.position.z,
        ),
        mastHeightDeltaM: mooringPoint.y - flightState.position.y,
        dockingReady: dockingAssessment.canDock && !docked,
        mastBearingDeg:
          ((Math.atan2(
            mooringPoint.x - flightState.position.x,
            -(mooringPoint.z - flightState.position.z),
          ) *
            180) /
            Math.PI -
            attitude.headingDeg +
            540) %
            360 -
          180,
        groundImpactMps: flightState.groundImpactMps,
        crashed: flightState.groundImpactMps > GROUND_CRASH_SPEED_MPS,
        recentEvents: recorder.events().slice(-6).reverse(),
      });
    };

    let lastTime = performance.now();
    let accumulator = 0;
    let frameId = 0;
    let hasRendered = false;
    let lastEffectiveMode: CameraMode | null = null;
    const chaseTarget = new THREE.Vector3();
    const desired = new THREE.Vector3();
    const shipPosition = new THREE.Vector3();
    const shipQuaternion = new THREE.Quaternion();

    const animate = (now: number) => {
      frameId = requestAnimationFrame(animate);
      const frameDt = Math.min(0.1, (now - lastTime) / 1000);
      lastTime = now;
      const currentMetrics = metricsRef.current;

      if (demoRef.current !== demoActive) {
        demoActive = demoRef.current;
        if (demoActive) {
          // Start the demonstration a few hundred metres short of the mast,
          // slightly below it, nose pointing at the tower.
          const startAltitude = mooringPoint.y - 40;
          flightState = {
            ...createFlightState(designRef.current, currentMetrics, {
              altitudeM: startAltitude,
            }),
            position: {
              x: mooringPoint.x - 180 - currentMetrics.length / 2,
              y: startAltitude,
              z: mooringPoint.z,
            },
          };
          docked = false;
          accumulator = 0;
        }
      }

      let flightControls: FlightControls = {
        throttle: controlState.throttle,
        vector: controlState.vector,
        rudder: controlState.rudder,
        elevator: controlState.elevator,
        ballast: 0,
        vent: 0,
      };
      if (!pausedRef.current && !docked) {
        elapsed += frameDt;
        flightControls = demoActive
          ? autopilotControls(
              flightState,
              mooringPoint,
              designRef.current,
              currentMetrics,
            )
          : controlsFromKeys(frameDt);
        accumulator += frameDt;
        while (accumulator >= PHYSICS_DT) {
          flightState = stepFlight(
            flightState,
            flightControls,
            environment(),
            designRef.current,
            currentMetrics,
            PHYSICS_DT,
          );
          accumulator -= PHYSICS_DT;
        }
      }

      dockingAssessment = assessDocking(
        flightState,
        currentMetrics.length,
        mooringPoint,
        dockingLimits,
      );
      if (!docked && !pausedRef.current && dockingAssessment.canDock) {
        docked = true;
        dockedByAutopilot = demoActive;
        dockingScore = clamp(
          100 * (1 - dockingAssessment.speedMps / dockingLimits.maxSpeedMps),
          0,
          100,
        );
        const nose = nosePosition(flightState, currentMetrics.length);
        flightState = {
          ...flightState,
          position: {
            x: flightState.position.x - (nose.x - mooringPoint.x),
            y: flightState.position.y - (nose.y - mooringPoint.y),
            z: flightState.position.z - (nose.z - mooringPoint.z),
          },
          velocity: { x: 0, y: 0, z: 0 },
          angularVelocity: { x: 0, y: 0, z: 0 },
        };
      }
      if (docked) {
        flightState = {
          ...flightState,
          velocity: { x: 0, y: 0, z: 0 },
          angularVelocity: { x: 0, y: 0, z: 0 },
        };
      }

      // --- Flight recorder: validity, events and trace. ---
      if (isFiniteFlightState(flightState)) {
        lastGoodState = flightState;
      } else {
        recorder.record(elapsed, 'nan-state', 'Non-finite flight state; restored last good sample');
        if (lastGoodState) {
          flightState = {
            ...lastGoodState,
            angularVelocity: { x: 0, y: 0, z: 0 },
          };
        }
      }

      if (flightState.groundImpactMps === 0) {
        lastImpact = 0;
      } else if (flightState.groundImpactMps > lastImpact + 0.05) {
        lastImpact = flightState.groundImpactMps;
        const crashed = lastImpact > GROUND_CRASH_SPEED_MPS;
        recorder.record(
          elapsed,
          crashed ? 'crash' : 'ground-contact',
          `${crashed ? 'Crash' : 'Ground contact'} at ${lastImpact.toFixed(1)} m/s`,
          {
            impactMps: Number(lastImpact.toFixed(2)),
            altitudeM: Number(flightState.position.y.toFixed(1)),
          },
        );
      }

      if (docked !== lastDocked) {
        lastDocked = docked;
        recorder.record(
          elapsed,
          docked ? 'dock' : 'undock',
          docked
            ? `Moored at the mast (score ${dockingScore.toFixed(0)})`
            : 'Released the mast',
          docked ? { score: Number(dockingScore.toFixed(1)) } : undefined,
        );
      }

      if (flightControls.ballast > 0 && lastBallast === 0) {
        recorder.record(elapsed, 'ballast-release', 'Ballast release started', {
          massKg: Number(flightState.massKg.toFixed(0)),
        });
      } else if (flightControls.ballast === 0 && lastBallast > 0) {
        recorder.record(elapsed, 'ballast-stop', 'Ballast release stopped', {
          massKg: Number(flightState.massKg.toFixed(0)),
        });
      }
      lastBallast = flightControls.ballast;

      if (flightControls.vent > 0 && lastVent === 0) {
        recorder.record(elapsed, 'vent', 'Gas venting started', {
          gasMassKg: Number(flightState.gasMassKg.toFixed(0)),
        });
      } else if (flightControls.vent === 0 && lastVent > 0) {
        recorder.record(elapsed, 'vent-stop', 'Gas venting stopped', {
          gasMassKg: Number(flightState.gasMassKg.toFixed(0)),
        });
      }
      lastVent = flightControls.vent;

      const liftKgNow = staticLiftKg(
        designRef.current,
        currentMetrics,
        flightState.position.y,
        flightState.gasMassKg,
      );
      const anomaly = recorder.sample(
        elapsed,
        flightState,
        flightControls,
        flightState.massKg - liftKgNow,
      );
      if (anomaly) {
        recorder.record(elapsed, 'anomaly', anomaly, {
          angularRateRadS: Number(
            Math.hypot(
              flightState.angularVelocity.x,
              flightState.angularVelocity.y,
              flightState.angularVelocity.z,
            ).toFixed(3),
          ),
          altitudeM: Number(flightState.position.y.toFixed(1)),
        });
      }
      if (logExportSignalRef.current !== handledLogSignal) {
        handledLogSignal = logExportSignalRef.current;
        exportLog();
      }

      shipPosition.set(
        flightState.position.x,
        flightState.position.y,
        flightState.position.z,
      );
      shipQuaternion.set(
        flightState.orientation.x,
        flightState.orientation.y,
        flightState.orientation.z,
        flightState.orientation.w,
      );
      ship.position.copy(shipPosition);
      ship.quaternion.copy(shipQuaternion);

      const airWind = windVelocity(environment());
      const relativeAir = new THREE.Vector3(
        airWind.x - flightState.velocity.x,
        airWind.y - flightState.velocity.y,
        airWind.z - flightState.velocity.z,
      );
      updateWindStreaks(refs.windStreaks, shipPosition, relativeAir, frameDt);
      (refs.windStreaks.object.material as THREE.LineBasicMaterial).opacity =
        clamp(relativeAir.length() / 25, 0.06, 0.4);

      const forward = new THREE.Vector3(1, 0, 0).applyQuaternion(shipQuaternion);
      const up = new THREE.Vector3(0, 1, 0).applyQuaternion(shipQuaternion);
      const length = currentMetrics.length;
      camera.up.set(0, 1, 0);
      const effectiveMode: CameraMode = photoMode ? 'orbit' : cameraModeRef.current;
      controls.enabled = effectiveMode === 'orbit';
      if (effectiveMode !== lastEffectiveMode) {
        lastEffectiveMode = effectiveMode;
        if (effectiveMode === 'orbit') {
          camera.position
            .copy(shipPosition)
            .add(new THREE.Vector3(length * 1.2, length * 0.5, length * 1.2));
          controls.target.copy(shipPosition);
          controls.update();
        }
      }

      if (effectiveMode === 'chase') {
        desired
          .copy(shipPosition)
          .addScaledVector(forward, -length * 1.8)
          .add(new THREE.Vector3(0, length * 0.5, 0));
        if (camera.position.distanceTo(desired) > length * 8) camera.position.copy(desired);
        else camera.position.lerp(desired, 1 - Math.exp(-frameDt * 3));
        chaseTarget.copy(shipPosition).addScaledVector(forward, length * 0.2);
        camera.lookAt(chaseTarget);
        camera.near = 1;
      } else if (effectiveMode === 'orbit') {
        controls.target.copy(shipPosition);
        controls.update();
      } else if (effectiveMode === 'orbital') {
        desired.copy(shipPosition).add(new THREE.Vector3(0, 2_600, 1_800));
        if (camera.position.distanceTo(desired) > 20_000) camera.position.copy(desired);
        else camera.position.lerp(desired, 1 - Math.exp(-frameDt * 2));
        camera.up.set(0, 1, 0);
        camera.lookAt(shipPosition);
      } else {
        // Cockpit: at the front of the gondola, just below the hull underside
        // so the envelope does not clip the view. Geometry matches
        // airshipModel.ts (gondola capsule at 0.18L, -0.42D, width 0.32D).
        const gondolaRadius = Math.max(currentMetrics.diameter * 0.32, 2.5) / 2;
        const gondolaLength = Math.max(currentMetrics.length * 0.12, 8);
        const cockpitOffset = new THREE.Vector3(
          currentMetrics.length * 0.18 + gondolaLength / 2 + gondolaRadius,
          -currentMetrics.diameter * 0.42 - gondolaRadius * 0.3,
          0,
        ).applyQuaternion(shipQuaternion);
        camera.position.copy(shipPosition).add(cockpitOffset);
        camera.up.copy(up);
        camera.lookAt(
          shipPosition.clone().add(cockpitOffset).addScaledVector(forward, 400),
        );
        camera.near = 0.5;
      }
      camera.updateProjectionMatrix();

      refs.fog.density = fogDensityAt(camera.position.y) * 0.8;
      // Ground bump detail only reads close to the surface.
      const heightAboveGround = Math.max(
        0,
        camera.position.y - world.terrainHeightM(camera.position.x, camera.position.z),
      );
      (refs.terrain.material as THREE.MeshStandardMaterial).bumpScale =
        TERRAIN_BUMP_MAX * groundBumpStrength(heightAboveGround);
      const propellerSpin = 6 + controlState.throttle * 30;
      const propellers = ship.userData.propellers as THREE.Object3D[] | undefined;
      propellers?.forEach((propeller) => {
        propeller.rotation.x += frameDt * propellerSpin;
      });
      // Vectored pods follow the actual thrust-vector control (up positive),
      // not a fixed pose.
      if (designRef.current.vectoredThrust) {
        const vectorDeg =
          flightControls.vector >= 0 ? flightControls.vector * 70 : flightControls.vector * 45;
        const enginePods = ship.userData.enginePods as THREE.Object3D[] | undefined;
        enginePods?.forEach((pod) => {
          pod.rotation.z = (vectorDeg * Math.PI) / 180;
        });
      }

      emitHud(now, flightControls, effectiveMode);
      renderer.render(scene, camera);
      if (!hasRendered) {
        hasRendered = true;
        setReady(true);
      }
    };

    frameId = requestAnimationFrame(animate);

    return () => {
      cancelAnimationFrame(frameId);
      observer.disconnect();
      window.removeEventListener('keydown', onKeyDown);
      window.removeEventListener('keyup', onKeyUp);
      window.removeEventListener('blur', onBlur);
      controls.dispose();
      disposeObject(ship);
      disposeFlightScene(scene);
      renderer.dispose();
      if (renderer.domElement.parentElement === host) host.removeChild(renderer.domElement);
    };
  }, []);

  return (
    <>
      <div className="airship-view flight-view" ref={hostRef} aria-label="3D flight viewport" />
      {!ready && !viewError ? <div className="view-state">Initialising flight world…</div> : null}
      {viewError ? (
        <div className="view-state view-error">
          <strong>3D view unavailable</strong>
          <span>{viewError}</span>
        </div>
      ) : null}
    </>
  );
}
