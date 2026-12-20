import { useMemo, useState } from 'react';
import {
  FlightView,
  type CameraMode,
  type FlightHudSnapshot,
} from '../three/FlightView';
import type { AirshipDesign, DesignMetrics, SavedDesign } from '../types';
import { FLIGHT_WEATHER_PRESETS } from '../flight';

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
  photoMode: false,
  demoMode: false,
  mastDistanceM: 0,
  mastBearingDeg: 0,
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
  const [weatherId, setWeatherId] = useState(FLIGHT_WEATHER_PRESETS[0].id);
  const weather =
    FLIGHT_WEATHER_PRESETS.find((preset) => preset.id === weatherId) ??
    FLIGHT_WEATHER_PRESETS[0];

  // Any design change (including loading a save) restarts the flight with
  // the new model instead of flying stale mass properties.
  const designKey = useMemo(() => JSON.stringify(design), [design]);

  const heavy = hud.heavinessKg > 0;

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
          demo={demo}
          weather={weather}
        />

        {cameraMode === 'cockpit' && !hud.photoMode ? (
          <div className="cockpit-frame" aria-hidden="true" />
        ) : null}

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
              </span>
              {hud.demoMode ? (
                <span className="flight-strip-item demo">
                  <small>AUTO</small>
                  mooring demo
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
                    <div className="flight-readout">
                      <span>Capture</span>
                      <strong>close &amp; &lt; 3 m/s</strong>
                    </div>
                  </>
                )}
              </section>
            </div>

            <div className="flight-actions">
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
                {demo ? 'Stop demo' : 'Demo: mooring'}
              </button>
              <label className="flight-model-picker">
                <span>Weather</span>
                <select
                  value={weatherId}
                  onChange={(event) => setWeatherId(event.target.value)}
                >
                  {FLIGHT_WEATHER_PRESETS.map((preset) => (
                    <option key={preset.id} value={preset.id}>
                      {preset.name}
                    </option>
                  ))}
                </select>
              </label>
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
                V vent · C camera · P photo · U undock
              </span>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
