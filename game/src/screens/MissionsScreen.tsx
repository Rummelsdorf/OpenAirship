import { useMemo } from 'react';
import { MISSIONS } from '../data';
import { formatHours, formatNumber, formatUsd } from '../format';
import { evaluateDesign, isaAtmosphere } from '../physics';
import type { AirshipDesign, DesignMetrics, MissionResult } from '../types';
import { Stat, Stars, WarningList } from '../components/Telemetry';

interface Props {
  design: AirshipDesign;
  metrics: DesignMetrics;
  selectedMissionId: string;
  result: MissionResult | null;
  onSelect: (id: string) => void;
  onRun: () => void;
}

export function MissionsScreen({
  design,
  selectedMissionId,
  result,
  onSelect,
  onRun,
}: Props) {
  const selected = MISSIONS.find((mission) => mission.id === selectedMissionId) ?? MISSIONS[0];
  // Preview at mission altitude — the same evaluation simulateMission runs.
  const previewMetrics = useMemo(
    () => evaluateDesign({ ...design, cruiseAltitude: selected.altitude }),
    [design, selected.altitude],
  );

  return (
    <div className="missions-layout">
      <aside className="panel mission-list">
        <div className="panel-title">
          <span>Contracts</span>
          <span className="panel-kicker">{MISSIONS.length} available</span>
        </div>
        {MISSIONS.map((mission) => (
          <button
            key={mission.id}
            type="button"
            className={`mission-card ${mission.id === selected.id ? 'selected' : ''}`}
            onClick={() => onSelect(mission.id)}
          >
            <span className="mission-top">
              <strong>{mission.name}</strong>
              <span className={`difficulty difficulty-${mission.difficulty.toLowerCase()}`}>
                {mission.difficulty}
              </span>
            </span>
            <span className="mission-desc">{mission.description}</span>
            <span className="mission-req">
              {formatNumber(mission.payload, 0)} kg · {formatNumber(mission.rangeKm, 0)} km ·{' '}
              {formatNumber(mission.altitude, 0)} m
            </span>
          </button>
        ))}
      </aside>

      <section className="panel mission-detail">
        <div className="panel-title">
          <span>{selected.name}</span>
          <span className="panel-kicker">{formatUsd(selected.budgetUsd)} budget</span>
        </div>
        <p className="mission-brief">{selected.description}</p>

        <div className="mission-requirements">
          <Stat label="Required payload" value={`${formatNumber(selected.payload, 0)} kg`} />
          <Stat label="Required range" value={`${formatNumber(selected.rangeKm, 0)} km`} />
          <Stat label="Cruise altitude" value={`${formatNumber(selected.altitude, 0)} m`} />
          <Stat label="Headwind" value={`${formatNumber(selected.windSpeed, 0)} m/s`} />
          <Stat label="Crew" value={`${selected.crew}`} />
          <Stat
            label="Design payload"
            value={`${formatNumber(design.payload, 0)} kg`}
            tone={design.payload >= selected.payload ? 'good' : 'bad'}
          />
          <Stat
            label="Design crew"
            value={`${design.crew}`}
            tone={design.crew >= selected.crew ? 'good' : 'bad'}
          />
        </div>

        <div className="environment-strip">
          <span>
            Air density at mission altitude:{' '}
            <strong>{isaAtmosphere(selected.altitude).density.toFixed(3)} kg/m³</strong>
          </span>
          <span>
            Design ground range at mission altitude:{' '}
            <strong>{formatNumber(Math.max(0, previewMetrics.cruiseSpeed - selected.windSpeed) * 3.6 * previewMetrics.enduranceHours, 0)} km</strong>
          </span>
          <span>
            Buoyancy fuel budget:{' '}
            <strong>{formatNumber(previewMetrics.buoyancyFuelBudgetKg, 0)} kg</strong>
          </span>
        </div>

        <button type="button" className="button primary big" onClick={onRun}>
          Run mission simulation
        </button>

        {result ? (
          <div className={`mission-result ${result.success ? 'success' : 'failure'}`}>
            <div className="result-head">
              <div>
                <span className="result-kicker">
                  {result.success ? 'Mission complete' : 'Mission failed'}
                </span>
                <h2>{result.mission.name}</h2>
              </div>
              <div className="result-stars">
                <Stars count={result.stars} />
                <span>{result.score.toFixed(0)}/100</span>
              </div>
            </div>

            <div className="stat-grid">
              <Stat
                label="Flight time"
                value={formatHours(result.timeHours)}
                sub={`${formatNumber(result.groundRangeKm, 0)} km ground range`}
              />
              <Stat
                label="Payload delivered"
                value={`${formatNumber(result.payloadDelivered, 0)} kg`}
              />
              <Stat
                label="Energy used"
                value={`${formatNumber(result.energyUsedKWh, 0)} kWh`}
                sub={`of ${formatNumber(result.metrics.energyCapacityKWh * 0.9, 0)} kWh usable`}
              />
              <Stat
                label="Lift margin"
                value={`${result.metrics.liftMargin.toFixed(2)}×`}
                tone={result.metrics.passesLift ? 'good' : 'bad'}
              />
            </div>

            <WarningList warnings={result.warnings} />
          </div>
        ) : (
          <div className="empty-state">
            <span className="empty-mark">◎</span>
            <p>
              Select a contract and run the simulation to see whether the current design
              can complete it. Success requires payload and crew headcount, the 20%
              lift-margin target, altitude margin, structure, stability, volume
              limits, budget, usable energy, and the buoyancy fuel budget — all
              evaluated at mission altitude. Surface winds above 12.9 m/s (25 kt)
              fail ground handling.
            </p>
          </div>
        )}
      </section>
    </div>
  );
}
