import { useMemo, useState } from 'react';
import {
  FlightView,
  type CameraMode,
  type FlightHudSnapshot,
} from '../three/FlightView';
import { CockpitPanel } from '../components/CockpitPanel';
import { weatherForLevel, GROUND_CRASH_SPEED_MPS } from '../flight';
import type { AirshipDesign, DesignMetrics, SavedDesign } from '../types';

interface Props {
  design: AirshipDesign;
  metrics: DesignMetrics;
  savedDesigns: SavedDesign[];
  onLoadDesign: (saved: SavedDesign) => void;
}

const INITIAL_HUD: FlightHudSnapshot = {
  altitudeM: 0,
  airspeedMps: 0,
  groundSpeedMps: 0,
  verticalSpeedMps: 0,
  headingDeg: 0,
  pitchDeg: 0,
  rollDeg: 0,
  heavinessKg: 0,
  ballastKg: 0,
  gasMassKg: 0,
  throttle: 0,
  vectorDeg: 0,
  elevator: 0,
  rudder: 0,
  cameraMode: 'chase',
  pressureHeightM: 0,
  abovePressureHeight: false,
  windMps: 0,
  windDirectionDeg: 0,
  dockingDistanceM: 0,
  dockingSpeedMps: 0,
  dockingState: 'free',
  dockingScore: 0,
  dockingAutopilot: false,
  photoMode: false,
  demoMode: false,
  mastDistanceM: 0,
  mastBearingDeg: 0,
  mastHeightDeltaM: 0,
  dockingReady: false,
  groundImpactMps: 0,
  crashed: false,
  recentEvents: [],
};

const CAMERA_LABELS: Record<CameraMode, string> = {
  chase: 'Chase',
  orbit: 'Free orbit',
  orbital: 'Orbital',
  cockpit: 'Cockpit',
};

const CAMERA_MODES: CameraMode[] = ['chase', 'orbit', 'orbital', 'cockpit'];

/** Sector glyph for the mast bearing: which way to turn, at a glance. */
function mastArrowGlyph(bearingDeg: number): string {
  const normalized = ((bearingDeg % 360) + 360) % 360;
  if (normalized <= 45 || normalized > 315) return '▲';
  if (normalized <= 135) return '▶';
  if (normalized <= 225) return '▼';
  return '◀';
}

const TUTORIAL_KEY = 'open-airship-lab.tutorial.v1';

const TUTORIAL_STEPS: Array<{ title: string; body: string }> = [
  {
    title: 'Welcome to the flight line',
    body:
      'The autopilot is mooring your airship at the tower while we walk through the controls. You can skip this introduction at any time and take over.',
  },
  {
    title: 'Engine telegraph · W / S',
    body:
      'W adds throttle, S reduces it. Hold S below idle for up to 35% reverse thrust: reversible propellers are the normal way to arrest an approach.',
  },
  {
    title: 'Thrust vector · Q / E',
    body:
      'Q tilts the thrust down, E tilts it up (up to 70° up, 45° down on vectored designs). Vectoring is how you climb or hover when the ship is heavy.',
  },
  {
    title: 'Rudder and elevator · A / D and ↑ / ↓',
    body:
      'A / D yaw left and right, the arrow keys pitch the nose down and up. Fins only bite with airflow, so they do almost nothing at low speed.',
  },
  {
    title: 'Buoyancy · B / V',
    body:
      'B releases water ballast (you get lighter), V vents lifting gas (less lift, permanently). Watch heaviness, ballast and pressure height in the console.',
  },
  {
    title: 'Cameras and photo · C / P',
    body:
      'C cycles chase, free orbit, orbital and cockpit views (the buttons below do the same). P enters photo mode: F captures a PNG plus a shot descriptor for offline renders.',
  },
  {
    title: 'Your first level',
    body:
      'Goal: bring the nose to the mooring tower below 3 m/s. The green MAST arrow points at the tower and the range tells you how far. A correct mooring passes the level; the next level adds 1 m/s of wind.',
  },
];

function tutorialSeen(): boolean {
  try {
    return window.localStorage.getItem(TUTORIAL_KEY) === 'done';
  } catch {
    return false;
  }
}

function Bar({ label, value, detail }: { label: string; value: number; detail?: string }) {
  const clamped = Math.min(1, Math.max(-1, value));
  const width = `${Math.abs(clamped) * 50}%`;
  return (
    <div className="flight-bar">
      <span className="flight-bar-label">{label}</span>
      <span className="flight-bar-track">
        <span
          className={`flight-bar-fill ${clamped < 0 ? 'negative' : ''}`}
          style={{ width, left: clamped < 0 ? `${50 - Math.abs(clamped) * 50}%` : '50%' }}
        />
      </span>
      <span className="flight-bar-value">{detail ?? `${(clamped * 100).toFixed(0)}%`}</span>
    </div>
  );
}

export function FlightScreen({ design, metrics, savedDesigns, onLoadDesign }: Props) {
  const [hud, setHud] = useState<FlightHudSnapshot>(INITIAL_HUD);
  const [paused, setPaused] = useState(false);
  const [sortie, setSortie] = useState(0);
  const [cameraMode, setCameraMode] = useState<CameraMode>('chase');
  const [demo, setDemo] = useState(false);
  const [level, setLevel] = useState(1);
  const [tutorialStep, setTutorialStep] = useState<number | null>(() =>
    tutorialSeen() ? null : 0,
  );
  const [successDismissed, setSuccessDismissed] = useState(false);
  const [failureDismissed, setFailureDismissed] = useState(false);
  const [logExportSignal, setLogExportSignal] = useState(0);

  // Any design change (including loading a save) restarts the flight with
  // the new model instead of flying stale mass properties.
  const designKey = useMemo(() => JSON.stringify(design), [design]);

  const weather = weatherForLevel(level);
  const tutorialActive = tutorialStep !== null;
  const viewDemo = tutorialActive || demo;
  const levelComplete =
    hud.dockingState === 'docked' &&
    !hud.demoMode &&
    !hud.dockingAutopilot &&
    !tutorialActive &&
    !successDismissed;
  const levelFailed =
    hud.crashed &&
    !hud.demoMode &&
    !tutorialActive &&
    !failureDismissed &&
    !levelComplete;
  const heavy = hud.heavinessKg > 0;

  const markTutorialSeen = () => {
    try {
      window.localStorage.setItem(TUTORIAL_KEY, 'done');
    } catch {
      /* storage may be unavailable; the intro just repeats */
    }
  };

  const endTutorial = () => {
    markTutorialSeen();
    setTutorialStep(null);
    setSuccessDismissed(false);
    setSortie((value) => value + 1);
  };

  const nextLevel = () => {
    setLevel((value) => value + 1);
    setSuccessDismissed(false);
    setFailureDismissed(false);
    setSortie((value) => value + 1);
  };

  const retryLevel = () => {
    setFailureDismissed(false);
    setSuccessDismissed(false);
    setSortie((value) => value + 1);
  };

  const replayIntro = () => {
    setTutorialStep(0);
    setSuccessDismissed(false);
    setFailureDismissed(false);
    setDemo(false);
    setSortie((value) => value + 1);
  };

  const step = tutorialStep !== null ? TUTORIAL_STEPS[tutorialStep] : null;
  const stepIndex = tutorialStep ?? 0;

  return (
    <div className="flight-layout">
      <div className="viewport-panel flight-screen">
        <FlightView
          key={`${sortie}:${designKey}`}
          design={design}
          metrics={metrics}
          onHud={setHud}
          paused={paused}
          cameraMode={cameraMode}
          onCameraModeChange={setCameraMode}
          demo={viewDemo}
          weather={weather}
          spawnMode={tutorialActive ? 'airport' : 'approach'}
          level={level}
          logExportSignal={logExportSignal}
        />

        <div className="flight-overlay">
          {hud.photoMode ? (
            <span className="flight-photo-bar">
              Photo mode · drag to orbit · scroll to zoom · F capture PNG + shot
              descriptor · P exit
            </span>
          ) : (
            <div className="flight-strip">
              <span className="flight-strip-item">
                <small>ALT</small>
                {hud.altitudeM.toFixed(0)} m
              </span>
              <span className="flight-strip-item">
                <small>IAS</small>
                {hud.airspeedMps.toFixed(1)} m/s
              </span>
              <span className="flight-strip-item">
                <small>V/S</small>
                {hud.verticalSpeedMps >= 0 ? '+' : ''}
                {hud.verticalSpeedMps.toFixed(1)} m/s
              </span>
              <span className="flight-strip-item">
                <small>HDG</small>
                {hud.headingDeg.toFixed(0)}°
              </span>
              <span className="flight-strip-item">
                <small>WIND</small>
                {hud.windMps.toFixed(1)} m/s
                <span
                  className="flight-wind-arrow"
                  style={{ transform: `rotate(${hud.windDirectionDeg - 90}deg)` }}
                  aria-hidden="true"
                >
                  ➤
                </span>
              </span>
              <span className="flight-strip-item">
                <small>CAM</small>
                {CAMERA_LABELS[hud.cameraMode]}
              </span>
              <span className="flight-strip-item mast">
                <small>MAST</small>
                <span className="mast-arrow" aria-hidden="true">
                  {mastArrowGlyph(hud.mastBearingDeg)}
                </span>
                {hud.mastDistanceM >= 1_000
                  ? `${(hud.mastDistanceM / 1_000).toFixed(1)} km`
                  : `${hud.mastDistanceM.toFixed(0)} m`}
                <small className={hud.mastHeightDeltaM >= 0 ? 'climb' : 'descend'}>
                  {hud.mastHeightDeltaM >= 0 ? '↑' : '↓'}
                  {Math.abs(hud.mastHeightDeltaM).toFixed(0)} m
                </small>
              </span>
              {hud.demoMode ? (
                <span className="flight-strip-item demo">
                  <small>AUTO</small>
                  {tutorialActive ? 'intro' : 'mooring demo'}
                </span>
              ) : null}
              {hud.abovePressureHeight ? (
                <span className="flight-strip-item warning">
                  <small>GAS</small>
                  above pressure height
                </span>
              ) : null}
            </div>
          )}
        </div>

        {hud.cameraMode === 'cockpit' && !hud.photoMode ? (
          <div className="cockpit-frame" aria-hidden="true" />
        ) : null}

        {hud.cameraMode === 'cockpit' &&
        !hud.photoMode &&
        !tutorialActive &&
        !levelComplete &&
        !levelFailed ? (
          <CockpitPanel hud={hud} />
        ) : null}

        {step ? (
          <div className="flight-tutorial">
            <span className="tutorial-kicker">
              Introduction · {stepIndex + 1}/{TUTORIAL_STEPS.length}
            </span>
            <h3>{step.title}</h3>
            <p>{step.body}</p>
            <div className="button-row">
              <button
                type="button"
                className="button"
                disabled={stepIndex === 0}
                onClick={() =>
                  setTutorialStep((value) => Math.max(0, (value ?? 0) - 1))
                }
              >
                Back
              </button>
              {stepIndex < TUTORIAL_STEPS.length - 1 ? (
                <button
                  type="button"
                  className="button primary"
                  onClick={() => setTutorialStep((value) => (value ?? 0) + 1)}
                >
                  Next
                </button>
              ) : (
                <button type="button" className="button primary" onClick={endTutorial}>
                  Start Level 1
                </button>
              )}
              <button type="button" className="button" onClick={endTutorial}>
                Skip intro
              </button>
            </div>
          </div>
        ) : null}

        {levelFailed ? (
          <div className="flight-success flight-failure">
            <span className="tutorial-kicker">Level {level} failed</span>
            <h3>Crashed into the ground</h3>
            <p>
              Impact {hud.groundImpactMps.toFixed(1)} m/s (limit{' '}
              {GROUND_CRASH_SPEED_MPS} m/s). Approach the mast slowly, keep
              terrain clearance, and use reverse thrust to arrest the descent.
            </p>
            <div className="button-row">
              <button type="button" className="button primary" onClick={retryLevel}>
                Retry level
              </button>
              <button
                type="button"
                className="button"
                onClick={() => setFailureDismissed(true)}
              >
                Keep flying
              </button>
            </div>
          </div>
        ) : null}

        {levelComplete ? (
          <div className="flight-success">
            <span className="tutorial-kicker">Level {level} passed</span>
            <h3>Mooring complete</h3>
            <p>
              Approach score {hud.dockingScore.toFixed(0)} · wind {hud.windMps.toFixed(1)} m/s.
              The next level adds 1 m/s of wind.
            </p>
            <div className="button-row">
              <button type="button" className="button primary" onClick={nextLevel}>
                Next level
              </button>
              <button
                type="button"
                className="button"
                onClick={() => setSuccessDismissed(true)}
              >
                Keep flying here
              </button>
            </div>
          </div>
        ) : null}
      </div>

      <div className="flight-console">
        {hud.photoMode ? null : (
          <>
            <div className="flight-panels">
              <section className="flight-panel">
                <h4>Propulsion</h4>
                <Bar label="Throttle" value={hud.throttle} />
                <Bar
                  label="Vector"
                  value={hud.vectorDeg / 70}
                  detail={`${hud.vectorDeg.toFixed(0)}°`}
                />
                <Bar label="Elevator" value={hud.elevator} />
                <Bar label="Rudder" value={hud.rudder} />
              </section>

              <section className="flight-panel">
                <h4>Attitude</h4>
                <div className="flight-readout">
                  <span>Pitch</span>
                  <strong>{hud.pitchDeg.toFixed(1)}°</strong>
                </div>
                <div className="flight-readout">
                  <span>Roll</span>
                  <strong>{hud.rollDeg.toFixed(1)}°</strong>
                </div>
                <div className="flight-readout">
                  <span>Ground speed</span>
                  <strong>{hud.groundSpeedMps.toFixed(1)} m/s</strong>
                </div>
              </section>

              <section className="flight-panel">
                <h4>Buoyancy</h4>
                <div className={`flight-readout ${heavy ? 'negative' : 'positive'}`}>
                  <span>Heaviness</span>
                  <strong>
                    {heavy ? '+' : ''}
                    {hud.heavinessKg.toFixed(0)} kg
                  </strong>
                </div>
                <div className="flight-readout">
                  <span>Ballast</span>
                  <strong>{hud.ballastKg.toFixed(0)} kg</strong>
                </div>
                <div className="flight-readout">
                  <span>Pressure height</span>
                  <strong>{hud.pressureHeightM.toFixed(0)} m</strong>
                </div>
              </section>

              <section className="flight-panel">
                <h4>Mooring mast</h4>
                {hud.dockingState === 'docked' ? (
                  <div className="flight-readout positive">
                    <span>Status</span>
                    <strong>Docked · {hud.dockingScore.toFixed(0)} pts</strong>
                  </div>
                ) : (
                  <>
                    <div className="flight-readout">
                      <span>Nose distance</span>
                      <strong>{hud.dockingDistanceM.toFixed(0)} m</strong>
                    </div>
                    <div className="flight-readout">
                      <span>Approach speed</span>
                      <strong>{hud.dockingSpeedMps.toFixed(1)} m/s</strong>
                    </div>
                    <div className={`flight-readout ${hud.dockingReady ? 'positive' : ''}`}>
                      <span>Capture</span>
                      <strong>
                        {hud.dockingReady ? 'READY' : 'close & < 3 m/s'}
                      </strong>
                    </div>
                  </>
                )}
              </section>
              <section className="flight-panel flight-log">
                <h4>Flight log</h4>
                {hud.recentEvents.length === 0 ? (
                  <div className="flight-readout">
                    <span>No events yet</span>
                  </div>
                ) : (
                  hud.recentEvents.map((event, index) => (
                    <div key={`${event.t}-${event.kind}-${index}`} className="flight-readout">
                      <span>
                        {event.t.toFixed(0)} s · {event.kind}
                      </span>
                      <strong>{event.message}</strong>
                    </div>
                  ))
                )}
              </section>
            </div>

            <div className="flight-actions">
              <span className="flight-level">{weather.name}</span>
              <button
                type="button"
                className="button"
                onClick={() => setPaused((value) => !value)}
              >
                {paused ? 'Resume' : 'Pause'}
              </button>
              <button
                type="button"
                className="button"
                onClick={() => setSortie((value) => value + 1)}
              >
                Reset flight
              </button>
              <button
                type="button"
                className={`button ${demo ? 'primary' : ''}`}
                onClick={() => setDemo((value) => !value)}
              >
                {demo ? 'Stop demo' : 'Watch mooring demo'}
              </button>
              <button type="button" className="button" onClick={replayIntro}>
                Replay intro
              </button>
              <button
                type="button"
                className="button"
                onClick={() => setLogExportSignal((value) => value + 1)}
              >
                Download log
              </button>
              <label className="flight-model-picker">
                <span>Model</span>
                <select
                  value=""
                  onChange={(event) => {
                    const saved = savedDesigns.find(
                      (entry) => entry.id === event.target.value,
                    );
                    if (saved) onLoadDesign(saved);
                  }}
                >
                  <option value="">{design.name || 'Current design'}</option>
                  {savedDesigns.map((entry) => (
                    <option key={entry.id} value={entry.id}>
                      {entry.design.name || 'Untitled'} ·{' '}
                      {new Date(entry.savedAt).toLocaleDateString()}
                    </option>
                  ))}
                </select>
              </label>
              <div className="flight-cameras" role="group" aria-label="Camera">
                {CAMERA_MODES.map((mode) => (
                  <button
                    key={mode}
                    type="button"
                    className={`button ${cameraMode === mode ? 'primary' : ''}`}
                    onClick={() => setCameraMode(mode)}
                  >
                    {CAMERA_LABELS[mode]}
                  </button>
                ))}
              </div>
              <span className="flight-keys">
                W/S throttle · A/D rudder · ↑/↓ elevator · Q/E vector · B ballast ·
                V vent · C camera · P photo · U undock · L log
              </span>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
