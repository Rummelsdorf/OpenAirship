/**
 * Cockpit instrument math: unit conversions, dial angles, compass unwrapping
 * and altimeter pointer decomposition. Pure functions only so they can be
 * tested without a DOM; the analog gauges in `components/CockpitPanel.tsx`
 * render these values.
 */

export const MPS_TO_KMH = 3.6;
export const MPS_TO_MPH = 2.2369362920544;

export type SpeedUnit = 'mps' | 'kmh' | 'mph';

export interface SpeedInUnits {
  mps: number;
  kmh: number;
  mph: number;
}

function finiteOrZero(value: number): number {
  return Number.isFinite(value) ? value : 0;
}

export function unitFactor(unit: SpeedUnit): number {
  if (unit === 'kmh') return MPS_TO_KMH;
  if (unit === 'mph') return MPS_TO_MPH;
  return 1;
}

export function speedUnitLabel(unit: SpeedUnit): string {
  if (unit === 'kmh') return 'km/h';
  if (unit === 'mph') return 'mph';
  return 'm/s';
}

/** Speed in m/s converted to all three cockpit units (never negative). */
export function speedInUnits(mps: number): SpeedInUnits {
  const safe = Math.max(0, finiteOrZero(mps));
  return { mps: safe, kmh: safe * MPS_TO_KMH, mph: safe * MPS_TO_MPH };
}

/** Speed in m/s expressed in one unit (never negative). */
export function speedUnitValue(mps: number, unit: SpeedUnit): number {
  return Math.max(0, finiteOrZero(mps)) * unitFactor(unit);
}

/**
 * Needle angle in degrees clockwise from 12 o'clock for a value on a dial
 * sweeping `sweepDeg` centred on the top (-sweep/2 at min, +sweep/2 at max).
 * Values are clamped to [min, max]; non-finite input reads as min.
 */
export function dialAngleDeg(
  value: number,
  min: number,
  max: number,
  sweepDeg = 240,
): number {
  const start = -sweepDeg / 2;
  if (!Number.isFinite(value) || !(max > min)) return start;
  const fraction = Math.min(1, Math.max(0, (value - min) / (max - min)));
  return start + fraction * sweepDeg;
}

export interface SpeedTick {
  unit: SpeedUnit;
  /** Tick value in the ring's own unit. */
  value: number;
  /** Equivalent speed in m/s. */
  mps: number;
  angleDeg: number;
}

/**
 * Ticks from 0 to the dial maximum for one speed-scale ring. Index-based so
 * repeated addition cannot drift (e.g. 0.30000000000000004).
 */
export function speedTicks(
  maxMps: number,
  unit: SpeedUnit,
  step: number,
  sweepDeg = 240,
): SpeedTick[] {
  const ticks: SpeedTick[] = [];
  if (!(maxMps > 0) || !(step > 0)) return ticks;
  const factor = unitFactor(unit);
  const maxUnit = maxMps * factor;
  for (let index = 0; ; index += 1) {
    const value = index * step;
    if (value > maxUnit + 1e-9) break;
    const mps = value / factor;
    ticks.push({ unit, value, mps, angleDeg: dialAngleDeg(mps, 0, maxMps, sweepDeg) });
  }
  return ticks;
}

/** Wrap any heading into [0, 360). */
export function normalizeHeadingDeg(headingDeg: number): number {
  if (!Number.isFinite(headingDeg)) return 0;
  return ((headingDeg % 360) + 360) % 360;
}

/** Shortest signed turn from `fromDeg` to `toDeg`, in (-180, 180]. */
export function shortestAngleDelta(fromDeg: number, toDeg: number): number {
  const diff = normalizeHeadingDeg(toDeg) - normalizeHeadingDeg(fromDeg);
  if (diff > 180) return diff - 360;
  if (diff <= -180) return diff + 360;
  return diff;
}

/**
 * Unwrap a wrapped angle onto the previous continuous angle, so a compass
 * card crossing north (359 -> 1) turns 2 degrees instead of 358 backwards.
 */
export function continuousAngleDeg(currentDeg: number, targetDeg: number): number {
  return currentDeg + shortestAngleDelta(currentDeg, targetDeg);
}

export interface AltimeterPointers {
  /** 0..1 turn of the 100 m pointer (one revolution per 1,000 m). */
  hundredM: number;
  /** 0..1 turn of the 1,000 m pointer (one revolution per 10,000 m). */
  thousandM: number;
  /** 0..1 turn of the 10,000 m pointer (one revolution per 100,000 m). */
  tenThousandM: number;
  /** Whole-metre value for the digital window. */
  digitalM: number;
}

export function altimeterPointers(altitudeM: number): AltimeterPointers {
  const safe = Math.max(0, finiteOrZero(altitudeM));
  return {
    hundredM: (safe % 1_000) / 1_000,
    thousandM: (safe % 10_000) / 10_000,
    tenThousandM: (safe % 100_000) / 100_000,
    digitalM: Math.round(safe),
  };
}

/** Vertical speed clamped to the VSI dial (non-finite reads as zero). */
export function clampVerticalSpeed(vsiMps: number, maxMps = 10): number {
  const safe = finiteOrZero(vsiMps);
  const limit = Math.abs(maxMps);
  return Math.min(limit, Math.max(-limit, safe));
}

/**
 * VSI needle angle: horizontal (9 o'clock) at zero, swinging upward for a
 * climb and downward for a descent - the classic vertical-speed layout.
 */
export function vsiAngleDeg(vsiMps: number, maxMps = 10): number {
  const limit = Math.abs(maxMps);
  return dialAngleDeg(clampVerticalSpeed(vsiMps, limit), -limit, limit) - 90;
}
