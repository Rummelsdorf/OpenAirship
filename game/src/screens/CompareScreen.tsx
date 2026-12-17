import { HISTORICAL_AIRSHIPS } from '../data';
import { formatNumber } from '../format';
import type { AirshipDesign, DesignMetrics, Scorecard } from '../types';

interface Props {
  design: AirshipDesign;
  metrics: DesignMetrics;
  scorecard: Scorecard;
}

interface Row {
  id: string;
  name: string;
  year: number;
  type: string;
  volume: number;
  length: number;
  speedKmh: number;
  rangeKm: number;
  payload: number;
  gas: string;
  player?: boolean;
  source?: string;
}

function relativeBar(value: number, best: number): number {
  if (best <= 0) return 0;
  return Math.max(2, Math.min(100, (value / best) * 100));
}

export function CompareScreen({ design, metrics, scorecard }: Props) {
  const playerRow: Row = {
    id: 'player',
    name: design.name || 'Current design',
    year: 2026,
    type:
      design.frame === 'rigid'
        ? 'Rigid'
        : design.frame === 'semirigid'
          ? 'Semi-rigid'
          : 'Non-rigid',
    volume: design.volume,
    length: metrics.length,
    speedKmh: metrics.cruiseSpeed * 3.6,
    rangeKm: metrics.rangeKm,
    payload: design.payload,
    gas: design.gas,
    player: true,
  };

  const historyRows: Row[] = HISTORICAL_AIRSHIPS.map((ship) => ({
    id: ship.id,
    name: ship.name,
    year: ship.year,
    type: ship.type,
    volume: ship.volume,
    length: ship.length,
    speedKmh: ship.speedKmh,
    rangeKm: ship.rangeKm,
    payload: ship.payload,
    gas: ship.gas,
    source: ship.source,
  }));

  const rows = [...historyRows, playerRow];
  const bestSpeed = Math.max(...rows.map((row) => row.speedKmh), 1);
  const bestRange = Math.max(...rows.map((row) => row.rangeKm), 1);
  const bestPayload = Math.max(...rows.map((row) => row.payload), 1);

  return (
    <div className="compare-layout">
      <section className="panel compare-table-panel">
        <div className="panel-title">
          <span>Historical fleet</span>
          <span className="panel-kicker">{historyRows.length} references</span>
        </div>
        <p className="panel-intro">
          Public, rounded specifications for context. Values are approximate and not
          certification data. Your current design is highlighted at the bottom.
        </p>
        <div className="table-scroll">
          <table className="compare-table">
            <thead>
              <tr>
                <th>Airship</th>
                <th>Year</th>
                <th>Type</th>
                <th>Gas</th>
                <th>Volume</th>
                <th>Length</th>
                <th>Speed</th>
                <th>Range</th>
                <th>Payload</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.id} className={row.player ? 'is-player' : ''}>
                  <td>
                    <span className="row-name">{row.name}</span>
                    {row.player ? <span className="you-pill">You</span> : null}
                  </td>
                  <td>{row.year}</td>
                  <td>{row.type}</td>
                  <td className="gas-cell">{row.gas}</td>
                  <td>{formatNumber(row.volume, 0)} m³</td>
                  <td>{formatNumber(row.length, 1)} m</td>
                  <td>{formatNumber(row.speedKmh, 0)} km/h</td>
                  <td>{formatNumber(row.rangeKm, 0)} km</td>
                  <td>{formatNumber(row.payload, 0)} kg</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <aside className="panel compare-side">
        <div className="panel-title">
          <span>Your design vs. the field</span>
          <span className="panel-kicker">normalized</span>
        </div>

        <div className="compare-grade">
          <span
            className={`compare-grade-letter grade-${scorecard.grade.toLowerCase()}`}
          >
            {scorecard.grade}
          </span>
          <span className="compare-grade-meta">
            <strong>{scorecard.overall.toFixed(0)}/100</strong>
            overall design grade
          </span>
        </div>

        <div className="compare-bars">
          <div className="compare-bar-row">
            <span>Speed</span>
            <div className="compare-track">
              <div
                className="compare-fill"
                style={{ width: `${relativeBar(playerRow.speedKmh, bestSpeed)}%` }}
              />
            </div>
            <span className="compare-value">
              {formatNumber(playerRow.speedKmh, 0)} / {formatNumber(bestSpeed, 0)}
            </span>
          </div>
          <div className="compare-bar-row">
            <span>Range</span>
            <div className="compare-track">
              <div
                className="compare-fill"
                style={{ width: `${relativeBar(playerRow.rangeKm, bestRange)}%` }}
              />
            </div>
            <span className="compare-value">
              {formatNumber(playerRow.rangeKm, 0)} / {formatNumber(bestRange, 0)}
            </span>
          </div>
          <div className="compare-bar-row">
            <span>Payload</span>
            <div className="compare-track">
              <div
                className="compare-fill"
                style={{ width: `${relativeBar(playerRow.payload, bestPayload)}%` }}
              />
            </div>
            <span className="compare-value">
              {formatNumber(playerRow.payload, 0)} / {formatNumber(bestPayload, 0)}
            </span>
          </div>
          <div className="compare-bar-row">
            <span>Volume</span>
            <div className="compare-track">
              <div
                className="compare-fill"
                style={{
                  width: `${relativeBar(
                    playerRow.volume,
                    Math.max(...rows.map((row) => row.volume), 1),
                  )}%`,
                }}
              />
            </div>
            <span className="compare-value">
              {formatNumber(playerRow.volume / 1000, 0)}k m³
            </span>
          </div>
        </div>

        <div className="compare-note">
          <h3>Reading the comparison</h3>
          <p>
            Speed is cruise or maximum airspeed in km/h. Range is total range —
            published/estimated for historical ships, predicted still-air range
            for your design; it is not operating radius. Payload is useful lift, which mixes cargo,
            passengers, crew, and stores across sources, so treat close values as
            equivalent.
          </p>
          <p>
            Hydrogen ships carry more lift per cubic metre but need a much stronger
            safety case. Helium designs like yours trade lift for non-flammability.
          </p>
        </div>

        <div className="source-list">
          <h3>Sources</h3>
          <ul>
            {HISTORICAL_AIRSHIPS.map((ship) => (
              <li key={ship.id}>
                <strong>
                  {ship.sourceUrl ? (
                    <a href={ship.sourceUrl} target="_blank" rel="noreferrer">
                      {ship.name}
                    </a>
                  ) : (
                    ship.name
                  )}
                </strong>
                : {ship.source}
              </li>
            ))}
          </ul>
        </div>
      </aside>
    </div>
  );
}
