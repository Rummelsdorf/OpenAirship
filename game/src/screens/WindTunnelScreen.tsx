import { evaluateWindTunnel } from '../physics';
import { formatNumber } from '../format';
import type { AirshipDesign, DesignMetrics } from '../types';
import { AirshipView } from '../three/AirshipView';
import { Stat, PassPill, WarningList } from '../components/Telemetry';

interface Props {
  design: AirshipDesign;
  metrics: DesignMetrics;
  windSpeed: number;
  running: boolean;
  onWindSpeedChange: (value: number) => void;
  onRunningChange: (value: boolean) => void;
}

export function WindTunnelScreen({
  design,
  metrics,
  windSpeed,
  running,
  onWindSpeedChange,
  onRunningChange,
}: Props) {
  // Drag at the tunnel test speed: hull Reynolds factor recomputed there.
  const tunnel = evaluateWindTunnel(design, metrics, windSpeed);
  const drag = tunnel.dragN;
  const shaftPower = tunnel.shaftPowerKw;
  const reynolds = tunnel.reynoldsNumber;

  return (
    <div className="tunnel-layout">
      <section className="viewport-panel tunnel-viewport">
        <AirshipView
          design={design}
          mode="tunnel"
          windSpeed={windSpeed}
          running={running}
        />
        <div className="viewport-overlay">
          <span>Wind tunnel · {formatNumber(windSpeed, 1)} m/s</span>
          <span>{formatNumber(design.cruiseAltitude, 0)} m ISA</span>
        </div>
        <div className="tunnel-legend">
          <span><i className="legend-dot" /> Flow particles</span>
          <span><i className="legend-line" /> Test-section frame</span>
        </div>
      </section>

      <aside className="panel tunnel-panel">
        <div className="panel-title">
          <span>Test section</span>
          <span className="panel-kicker">WT-01</span>
        </div>

        <label className="control">
          <span className="control-head">
            <span>Wind speed</span>
            <span className="control-value">{windSpeed.toFixed(0)} m/s</span>
          </span>
          <input
            type="range"
            min={0}
            max={60}
            step={1}
            value={windSpeed}
            onChange={(event) => onWindSpeedChange(Number(event.target.value))}
          />
          <span className="control-hint">
            Test speed is independent of the design cruise speed.
          </span>
        </label>

        <div className="button-row">
          <button
            type="button"
            className={`button ${running ? 'danger' : 'primary'}`}
            onClick={() => onRunningChange(!running)}
          >
            {running ? 'Stop test' : 'Start test'}
          </button>
        </div>

        <div className="stat-grid">
          <Stat
            label="Drag coefficient at test speed"
            value={tunnel.dragCoefficient.toFixed(4)}
            sub={`hull ${tunnel.hullDragCoefficient.toFixed(4)} · tail ${metrics.tailDragCoefficient.toFixed(4)} · gondola ${metrics.gondolaDragCoefficient.toFixed(4)} · engines ${metrics.engineCarDragCoefficient.toFixed(4)} · cruise ${metrics.dragCoefficient.toFixed(4)}`}
            tone="accent"
          />
          <Stat
            label="Drag force"
            value={`${formatNumber(drag, 0)} N`}
            sub="at tunnel test speed and cruise altitude"
          />
          <Stat
            label="Shaft power"
            value={`${formatNumber(shaftPower, 0)} kW`}
            sub={`at ${formatNumber(design.propEfficiency * 100, 0)}% prop efficiency`}
            tone={shaftPower <= metrics.availablePower ? 'good' : 'bad'}
          />
          <Stat
            label="Reynolds number"
            value={reynolds.toExponential(2)}
            sub={`hull-length based at test speed · Cd factor x${tunnel.reynoldsDragFactor.toFixed(2)}`}
          />
          <Stat
            label="Disc loading (cruise)"
            value={`${formatNumber(metrics.discLoadingNPerM2, 0)} N/m²`}
            sub={`Froude ideal efficiency ${metrics.froudeEfficiency.toFixed(2)}`}
          />
          <Stat
            label="Apparent mass, transverse"
            value={`${formatNumber(metrics.apparentMassTransverseKg / 1000, 1)} t`}
            sub={`physical mass ${formatNumber(metrics.totalMass / 1000, 1)} t + added air mass`}
          />
          <Stat
            label="Maximum speed"
            value={`${formatNumber(metrics.maxSpeed, 1)} m/s`}
            sub="power-limited estimate"
            tone={metrics.maxSpeed >= design.cruiseSpeed ? 'good' : 'bad'}
          />
          <Stat
            label="Expansion ceiling"
            value={`${formatNumber(metrics.maxAltitude, 0)} m`}
            sub={`cruise at ${formatNumber(design.cruiseAltitude, 0)} m`}
            tone={metrics.passesAltitude ? 'good' : 'bad'}
          />
        </div>

        <div className="pass-grid">
          <PassPill label="Lift margin" pass={metrics.passesLift} />
          <PassPill label="Structure" pass={metrics.passesStructure} />
          <PassPill label="Stability" pass={metrics.passesStability} />
          <PassPill label="Altitude" pass={metrics.passesAltitude} />
          <PassPill label="Volume limits" pass={metrics.passesVolume} />
          <PassPill label="Budget" pass={metrics.withinBudget} />
        </div>

        <div className="warning-panel">
          <h3>Test findings</h3>
          <WarningList warnings={metrics.warnings} />
        </div>

        <p className="model-note">
          Reduced-order model: buoyancy from the standard atmosphere, component
          volume-based drag (hull/tail/gondola/engine cars) with a Reynolds correction,
          fin static/damping/control stability with apparent mass, and a
          thin-wall envelope stress estimate. Predictive for trade-offs, not a
          substitute for CFD or a structural test.
        </p>
      </aside>
    </div>
  );
}
