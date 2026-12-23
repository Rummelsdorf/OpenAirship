import { describe, expect, it } from 'vitest';
import {
  MPS_TO_KMH,
  MPS_TO_MPH,
  altimeterPointers,
  clampVerticalSpeed,
  continuousAngleDeg,
  dialAngleDeg,
  normalizeHeadingDeg,
  shortestAngleDelta,
  speedInUnits,
  speedTicks,
  speedUnitValue,
  vsiAngleDeg,
} from '../src/instruments';

describe('speed units', () => {
  it('converts m/s to km/h and mph', () => {
    const speed = speedInUnits(10);
    expect(speed.mps).toBe(10);
    expect(speed.kmh).toBeCloseTo(36, 6);
    expect(speed.mph).toBeCloseTo(22.369, 3);
  });

  it('treats negative and non-finite speeds as zero', () => {
    expect(speedInUnits(-4)).toEqual({ mps: 0, kmh: 0, mph: 0 });
    expect(speedInUnits(Number.NaN).mps).toBe(0);
  });

  it('exposes the same value in each unit', () => {
    expect(speedUnitValue(10, 'mps')).toBe(10);
    expect(speedUnitValue(10, 'kmh')).toBeCloseTo(10 * MPS_TO_KMH, 6);
    expect(speedUnitValue(10, 'mph')).toBeCloseTo(10 * MPS_TO_MPH, 6);
  });
});

describe('dial angles', () => {
  it('maps the range across the sweep, centred on top', () => {
    expect(dialAngleDeg(0, 0, 50)).toBe(-120);
    expect(dialAngleDeg(25, 0, 50)).toBe(0);
    expect(dialAngleDeg(50, 0, 50)).toBe(120);
  });

  it('clamps out-of-range and non-finite values', () => {
    expect(dialAngleDeg(-5, 0, 50)).toBe(-120);
    expect(dialAngleDeg(80, 0, 50)).toBe(120);
    expect(dialAngleDeg(Number.NaN, 0, 50)).toBe(-120);
  });
});

describe('speed scale ticks', () => {
  it('labels the m/s ring at round values', () => {
    const ticks = speedTicks(50, 'mps', 10);
    expect(ticks.map((tick) => tick.value)).toEqual([0, 10, 20, 30, 40, 50]);
    expect(ticks[3].angleDeg).toBe(24); // 30 m/s of 50
  });

  it('places the same physical speed at the same angle on every ring', () => {
    const mps = speedTicks(50, 'mps', 10).find((tick) => tick.value === 10);
    const kmh = speedTicks(50, 'kmh', 36).find((tick) => tick.value === 36);
    expect(mps?.angleDeg).toBeCloseTo(kmh?.angleDeg ?? NaN, 9);
  });

  it('ignores a non-positive step', () => {
    expect(speedTicks(50, 'mph', 0)).toEqual([]);
  });
});

describe('heading angles', () => {
  it('normalizes headings into [0, 360)', () => {
    expect(normalizeHeadingDeg(370)).toBe(10);
    expect(normalizeHeadingDeg(-10)).toBe(350);
    expect(normalizeHeadingDeg(Number.NaN)).toBe(0);
  });

  it('takes the shortest turn across north', () => {
    expect(shortestAngleDelta(359, 1)).toBe(2);
    expect(shortestAngleDelta(1, 359)).toBe(-2);
    expect(shortestAngleDelta(90, 90)).toBe(0);
  });

  it('unwraps continuous card rotation instead of spinning the long way', () => {
    expect(continuousAngleDeg(359, 1)).toBe(361);
    expect(continuousAngleDeg(1, 359)).toBe(-1);
    expect(continuousAngleDeg(720, 10)).toBe(730);
  });
});

describe('altimeter pointers', () => {
  it('splits altitude into the three pointer turns', () => {
    const pointers = altimeterPointers(1234);
    expect(pointers.hundredM).toBeCloseTo(0.234, 9);
    expect(pointers.thousandM).toBeCloseTo(0.1234, 9);
    expect(pointers.tenThousandM).toBeCloseTo(0.01234, 9);
    expect(pointers.digitalM).toBe(1234);
  });

  it('wraps the 100 m pointer at 1,000 m and the 1 km pointer at 10,000 m', () => {
    expect(altimeterPointers(1000).hundredM).toBeCloseTo(0, 9);
    expect(altimeterPointers(10_000).thousandM).toBeCloseTo(0, 9);
    expect(altimeterPointers(999).hundredM).toBeCloseTo(0.999, 9);
  });

  it('treats negative and non-finite altitudes as zero', () => {
    expect(altimeterPointers(-20).digitalM).toBe(0);
    expect(altimeterPointers(Number.NaN).digitalM).toBe(0);
  });
});

describe('vertical speed', () => {
  it('clamps to the VSI dial', () => {
    expect(clampVerticalSpeed(12)).toBe(10);
    expect(clampVerticalSpeed(-12)).toBe(-10);
    expect(clampVerticalSpeed(1.5)).toBe(1.5);
    expect(clampVerticalSpeed(Number.NaN)).toBe(0);
  });

  it('rests horizontal and swings up for climb, down for descent', () => {
    expect(vsiAngleDeg(0)).toBe(-90);
    expect(vsiAngleDeg(5)).toBe(-30);
    expect(vsiAngleDeg(10)).toBe(30);
    expect(vsiAngleDeg(-5)).toBe(-150);
    expect(vsiAngleDeg(-10)).toBe(-210);
  });

  it('clamps the VSI needle beyond the dial', () => {
    expect(vsiAngleDeg(30)).toBe(30);
    expect(vsiAngleDeg(-30)).toBe(-210);
  });
});
