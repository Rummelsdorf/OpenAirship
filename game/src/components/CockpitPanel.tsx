import { useEffect, useId, useState, type ReactNode } from 'react';
import {
  altimeterPointers,
  clampVerticalSpeed,
  continuousAngleDeg,
  dialAngleDeg,
  normalizeHeadingDeg,
  speedInUnits,
  speedTicks,
  speedUnitLabel,
  type SpeedUnit,
} from '../instruments';
import type { FlightHudSnapshot } from '../three/FlightView';

/**
 * Analog cockpit instrument panel, shown only in the cockpit camera.
 * Everything is hand-rolled SVG (no chart library, per GAME.md §2):
 * engraved dial faces, bezels and glass in CSS, needles animated with CSS
 * transitions so they move like damped mechanical instruments.
 */

const CX = 100;
const CY = 100;
const SPEED_MAX_MPS = 50;
const VSI_MAX_MPS = 10;

function polar(radius: number, angleDeg: number): { x: number; y: number } {
  const radians = ((angleDeg - 90) * Math.PI) / 180;
  return { x: CX + radius * Math.cos(radians), y: CY + radius * Math.sin(radians) };
}

function arcPath(radius: number, startDeg: number, endDeg: number): string {
  const start = polar(radius, startDeg);
  const end = polar(radius, endDeg);
  const large = Math.abs(endDeg - startDeg) > 180 ? 1 : 0;
  return `M ${start.x.toFixed(2)} ${start.y.toFixed(2)} A ${radius} ${radius} 0 ${large} 1 ${end.x.toFixed(2)} ${end.y.toFixed(2)}`;
}

interface DialProps {
  label: string;
  readout: string;
  ariaLabel: string;
  className?: string;
  children: ReactNode;
}

function Dial({ label, readout, ariaLabel, className, children }: DialProps) {
  return (
    <figure className={`cockpit-gauge ${className ?? ''}`} role="img" aria-label={ariaLabel}>
      <div className="gauge-face">
        <svg viewBox="0 0 200 200" aria-hidden="true" focusable="false">
          {children}
        </svg>
        <span className="gauge-glass" aria-hidden="true" />
      </div>
      <figcaption className="gauge-caption">
        <span>{label}</span>
        <strong>{readout}</strong>
      </figcaption>
    </figure>
  );
}

function Tick({
  radius,
  angleDeg,
  length,
  width = 1,
  tone = 'major',
}: {
  radius: number;
  angleDeg: number;
  length: number;
  width?: number;
  tone?: 'major' | 'minor';
}) {
  const outer = polar(radius, angleDeg);
  const inner = polar(radius - length, angleDeg);
  return (
    <line
      className={`gauge-tick ${tone}`}
      x1={outer.x}
      y1={outer.y}
      x2={inner.x}
      y2={inner.y}
      strokeWidth={width}
    />
  );
}

function DialLabel({
  radius,
  angleDeg,
  size = 9,
  dim = false,
  tone,
  bright = false,
  children,
}: {
  radius: number;
  angleDeg: number;
  size?: number;
  dim?: boolean;
  tone?: SpeedUnit;
  bright?: boolean;
  children: ReactNode;
}) {
  const point = polar(radius, angleDeg);
  const classes = ['gauge-text'];
  if (dim) classes.push('dim');
  if (tone) classes.push(`scale-${tone}`);
  if (bright) classes.push('bright');
  return (
    <text
      className={classes.join(' ')}
      x={point.x}
      y={point.y}
      fontSize={size}
      textAnchor="middle"
      dominantBaseline="central"
    >
      {children}
    </text>
  );
}

const NEEDLE_POINTS = {
  long: '100,14 102.3,94 103.8,114 96.2,114 97.7,94',
  short: '100,34 102.8,92 104.2,108 95.8,108 97.2,92',
  triangle: '100,52 104.6,66 95.4,66',
} as const;

function Needle({
  angleDeg,
  kind = 'long',
  lag = false,
}: {
  angleDeg: number;
  kind?: keyof typeof NEEDLE_POINTS;
  lag?: boolean;
}) {
  const points = NEEDLE_POINTS[kind];
  return (
    <g
      className={`gauge-needle ${lag ? 'lag' : ''}`}
      style={{ transform: `rotate(${angleDeg}deg)` }}
    >
      <polygon className="needle-shadow" points={points} transform="translate(1.4 1.8)" />
      <polygon className={`needle-body ${kind}`} points={points} />
    </g>
  );
}

function Hub() {
  return (
    <>
      <circle className="gauge-hub" cx={CX} cy={CY} r={9} />
      <circle className="gauge-hub-cap" cx={CX} cy={CY} r={3.4} />
    </>
  );
}

function SpeedRing({
  maxMps,
  unit,
  step,
  radius,
  labelRadius,
  tickLength,
}: {
  maxMps: number;
  unit: SpeedUnit;
  step: number;
  radius: number;
  labelRadius: number;
  tickLength: number;
}) {
  const major = speedTicks(maxMps, unit, step);
  const minor = speedTicks(maxMps, unit, step / 5);
  return (
    <g>
      {minor.map((tick) => (
        <Tick
          key={`minor-${tick.value}`}
          radius={radius}
          angleDeg={tick.angleDeg}
          length={3}
          width={0.6}
          tone="minor"
        />
      ))}
      {major.map((tick) => (
        <g key={`major-${tick.value}`}>
          <Tick radius={radius} angleDeg={tick.angleDeg} length={tickLength} width={1.25} />
          <DialLabel radius={labelRadius} angleDeg={tick.angleDeg} size={10} tone={unit}>
            {Math.round(tick.value)}
          </DialLabel>
        </g>
      ))}
      <DialLabel radius={radius - tickLength - 6} angleDeg={180} size={8} tone={unit}>
        {speedUnitLabel(unit)}
      </DialLabel>
    </g>
  );
}

function GroundSpeedGauge({ mps }: { mps: number }) {
  const speed = speedInUnits(mps);
  return (
    <Dial
      className="primary"
      label="Ground speed"
      readout={`${speed.mps.toFixed(1)} m/s`}
      ariaLabel={`Ground speed ${speed.mps.toFixed(1)} metres per second, ${speed.kmh.toFixed(0)} kilometres per hour, ${speed.mph.toFixed(0)} miles per hour`}
    >
      <circle className="gauge-ring" cx={CX} cy={CY} r={93} />
      <SpeedRing maxMps={SPEED_MAX_MPS} unit="mps" step={10} radius={88} labelRadius={74} tickLength={8} />
      <SpeedRing maxMps={SPEED_MAX_MPS} unit="kmh" step={40} radius={64} labelRadius={52} tickLength={7} />
      <SpeedRing maxMps={SPEED_MAX_MPS} unit="mph" step={20} radius={42} labelRadius={31} tickLength={6} />
      <Needle angleDeg={dialAngleDeg(speed.mps, 0, SPEED_MAX_MPS)} />
      <Hub />
    </Dial>
  );
}

function AirspeedGauge({ mps }: { mps: number }) {
  const speed = speedInUnits(mps);
  return (
    <Dial
      label="Airspeed"
      readout={`${speed.mps.toFixed(1)} m/s`}
      ariaLabel={`Airspeed ${speed.mps.toFixed(1)} metres per second, ${speed.kmh.toFixed(0)} kilometres per hour`}
    >
      <circle className="gauge-ring" cx={CX} cy={CY} r={93} />
      <SpeedRing maxMps={SPEED_MAX_MPS} unit="mps" step={10} radius={88} labelRadius={73} tickLength={9} />
      <Needle angleDeg={dialAngleDeg(speed.mps, 0, SPEED_MAX_MPS)} />
      <Hub />
    </Dial>
  );
}

function AltimeterGauge({ altitudeM }: { altitudeM: number }) {
  const pointers = altimeterPointers(altitudeM);
  return (
    <Dial
      label="Altimeter"
      readout={`${pointers.digitalM.toLocaleString()} m`}
      ariaLabel={`Altimeter ${pointers.digitalM.toLocaleString()} metres`}
    >
      <circle className="gauge-ring" cx={CX} cy={CY} r={93} />
      {Array.from({ length: 50 }, (_, index) => (
        <Tick
          key={index}
          radius={88}
          angleDeg={index * 7.2}
          length={index % 5 === 0 ? 8 : 4}
          width={index % 5 === 0 ? 1.25 : 0.6}
          tone={index % 5 === 0 ? 'major' : 'minor'}
        />
      ))}
      {Array.from({ length: 10 }, (_, index) => (
        <DialLabel key={index} radius={72} angleDeg={index * 36} size={12}>
          {index}
        </DialLabel>
      ))}
      <DialLabel radius={68} angleDeg={180} size={8} dim>
        ×100 m
      </DialLabel>
      <g
        className="gauge-needle"
        style={{ transform: `rotate(${pointers.thousandM * 360}deg)` }}
      >
        <polygon className="needle-shadow" points={NEEDLE_POINTS.short} transform="translate(1.4 1.8)" />
        <polygon className="needle-body short" points={NEEDLE_POINTS.short} />
      </g>
      <g className="gauge-needle" style={{ transform: `rotate(${pointers.hundredM * 360}deg)` }}>
        <polygon className="needle-shadow" points={NEEDLE_POINTS.long} transform="translate(1.4 1.8)" />
        <polygon className="needle-body long thin" points={NEEDLE_POINTS.long} />
      </g>
      <g style={{ transform: `rotate(${pointers.tenThousandM * 360}deg)`, transformBox: 'view-box', transformOrigin: '100px 100px' }}>
        <polygon className="needle-body triangle" points={NEEDLE_POINTS.triangle} />
      </g>
      <Hub />
      <g>
        <rect className="digital-window" x={64} y={137} width={72} height={20} rx={3} />
        <text className="digital-text" x={CX} y={147} textAnchor="middle" dominantBaseline="central">
          {pointers.digitalM.toLocaleString()} m
        </text>
      </g>
    </Dial>
  );
}

function VerticalSpeedGauge({ vsiMps }: { vsiMps: number }) {
  const clamped = clampVerticalSpeed(vsiMps, VSI_MAX_MPS);
  return (
    <Dial
      label="Vertical speed"
      readout={`${clamped >= 0 ? '+' : ''}${clamped.toFixed(1)} m/s`}
      ariaLabel={`Vertical speed ${clamped.toFixed(1)} metres per second`}
    >
      <circle className="gauge-ring" cx={CX} cy={CY} r={93} />
      {Array.from({ length: 21 }, (_, index) => {
        const value = -10 + index;
        return (
          <Tick
            key={value}
            radius={88}
            angleDeg={dialAngleDeg(value, -VSI_MAX_MPS, VSI_MAX_MPS)}
            length={value % 5 === 0 ? 8 : 4}
            width={value % 5 === 0 ? 1.25 : 0.6}
            tone={value % 5 === 0 ? 'major' : 'minor'}
          />
        );
      })}
      {[-10, -5, 0, 5, 10].map((value) => (
        <DialLabel
          key={value}
          radius={70}
          angleDeg={dialAngleDeg(value, -VSI_MAX_MPS, VSI_MAX_MPS)}
          size={11}
        >
          {value > 0 ? `+${value}` : value}
        </DialLabel>
      ))}
      <DialLabel radius={46} angleDeg={-62} size={8.5} dim>
        DN
      </DialLabel>
      <DialLabel radius={46} angleDeg={62} size={8.5} dim>
        UP
      </DialLabel>
      <DialLabel radius={30} angleDeg={180} size={8} dim>
        m/s
      </DialLabel>
      <Needle angleDeg={dialAngleDeg(clamped, -VSI_MAX_MPS, VSI_MAX_MPS)} lag />
      <Hub />
    </Dial>
  );
}

const COMPASS_LABELS: Array<[number, string]> = [
  [0, 'N'],
  [30, '3'],
  [60, '6'],
  [90, 'E'],
  [120, '12'],
  [150, '15'],
  [180, 'S'],
  [210, '21'],
  [240, '24'],
  [270, 'W'],
  [300, '30'],
  [330, '33'],
];

function HeadingGauge({ headingDeg }: { headingDeg: number }) {
  const target = normalizeHeadingDeg(headingDeg);
  const [continuous, setContinuous] = useState(target);
  useEffect(() => {
    setContinuous((current) => continuousAngleDeg(current, target));
  }, [target]);
  return (
    <Dial
      label="Heading"
      readout={`${Math.round(target).toString().padStart(3, '0')}°`}
      ariaLabel={`Heading ${Math.round(target)} degrees`}
    >
      <circle className="gauge-ring" cx={CX} cy={CY} r={93} />
      <g
        className="compass-card"
        style={{ transform: `rotate(${-continuous}deg)` }}
      >
        {Array.from({ length: 72 }, (_, index) => (
          <Tick
            key={index}
            radius={88}
            angleDeg={index * 5}
            length={index % 6 === 0 ? 8 : index % 2 === 0 ? 5 : 3}
            width={index % 6 === 0 ? 1.25 : 0.6}
            tone={index % 6 === 0 ? 'major' : 'minor'}
          />
        ))}
        {COMPASS_LABELS.map(([angle, text]) => (
          <DialLabel
            key={angle}
            radius={71}
            angleDeg={angle}
            size={text.length > 1 ? 10.5 : 14}
            bright={text === 'N' || text === 'E' || text === 'S' || text === 'W'}
          >
            {text}
          </DialLabel>
        ))}
      </g>
      <polygon className="lubber" points="100,8 94.5,22 105.5,22" />
      <line className="gauge-crosshair" x1={92} y1={100} x2={108} y2={100} />
      <line className="gauge-crosshair" x1={100} y1={92} x2={100} y2={108} />
      <circle className="gauge-crosshair-dot" cx={CX} cy={CY} r={2.4} />
    </Dial>
  );
}

function AttitudeGauge({ pitchDeg, rollDeg }: { pitchDeg: number; rollDeg: number }) {
  const clipId = `attitude-${useId().replace(/[^a-zA-Z0-9_-]/g, '')}`;
  const pitchScale = 2.1;
  return (
    <Dial
      label="Attitude"
      readout={`${pitchDeg.toFixed(0)}° / ${rollDeg.toFixed(0)}°`}
      ariaLabel={`Attitude ${pitchDeg.toFixed(0)} degrees pitch, ${rollDeg.toFixed(0)} degrees roll`}
    >
      <defs>
        <clipPath id={clipId}>
          <circle cx={CX} cy={CY} r={86} />
        </clipPath>
      </defs>
      <circle className="gauge-ring" cx={CX} cy={CY} r={93} />
      <g clipPath={`url(#${clipId})`}>
        <g transform={`rotate(${-rollDeg} 100 100) translate(0 ${pitchDeg * pitchScale})`}>
          <rect x={-100} y={-200} width={400} height={300} fill="#2a5f8a" />
          <rect x={-100} y={100} width={400} height={300} fill="#5d4426" />
          <line x1={-100} y1={100} x2={300} y2={100} stroke="#e9f1f5" strokeWidth={2} />
          {[-30, -20, -10, 10, 20, 30].map((degree) => {
            const half = 36 - Math.abs(degree) * 0.45;
            const y = 100 - degree * pitchScale;
            return (
              <g key={degree}>
                <line
                  x1={CX - half}
                  y1={y}
                  x2={CX + half}
                  y2={y}
                  stroke="#dce8ee"
                  strokeWidth={1.2}
                  strokeDasharray={degree < 0 ? '6 5' : undefined}
                />
                <text
                  className="gauge-text"
                  x={CX - half - 8}
                  y={y}
                  fontSize={9}
                  textAnchor="end"
                  dominantBaseline="central"
                >
                  {Math.abs(degree)}
                </text>
              </g>
            );
          })}
        </g>
      </g>
      <g>
        {[-60, -45, -30, -20, -10, 0, 10, 20, 30, 45, 60].map((angle) => (
          <Tick key={angle} radius={82} angleDeg={angle} length={angle === 0 ? 7 : 4} width={angle % 30 === 0 ? 1.3 : 0.8} />
        ))}
        <polygon
          className="bank-pointer"
          points="100,26 96,34 104,34"
          transform={`rotate(${-rollDeg} 100 100)`}
        />
      </g>
      <g className="attitude-symbol">
        <line x1={62} y1={100} x2={94} y2={100} />
        <line x1={106} y1={100} x2={138} y2={100} />
        <circle cx={CX} cy={CY} r={3} />
      </g>
      <path className="gauge-inner-shadow" d={arcPath(86, -179.9, 179.9)} />
    </Dial>
  );
}

export function CockpitPanel({ hud }: { hud: FlightHudSnapshot }) {
  return (
    <div className="cockpit-panel" role="group" aria-label="Cockpit instruments">
      <span className="cockpit-placard" aria-hidden="true">
        Open Airship Lab · flight deck
      </span>
      <AirspeedGauge mps={hud.airspeedMps} />
      <AttitudeGauge pitchDeg={hud.pitchDeg} rollDeg={hud.rollDeg} />
      <AltimeterGauge altitudeM={hud.altitudeM} />
      <GroundSpeedGauge mps={hud.groundSpeedMps} />
      <HeadingGauge headingDeg={hud.headingDeg} />
      <VerticalSpeedGauge vsiMps={hud.verticalSpeedMps} />
    </div>
  );
}
