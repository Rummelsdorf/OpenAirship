import { describe, expect, it } from 'vitest';
import { DEFAULT_DESIGN, MISSIONS } from '../src/data';
import {
  evaluateDesign,
  hullGeometry,
  isaAtmosphere,
  scoreDesign,
  simulateMission,
} from '../src/physics';
import type { AirshipDesign } from '../src/types';

describe('atmosphere', () => {
  it('returns sea-level ISA values', () => {
    const sea = isaAtmosphere(0);
    expect(sea.pressure).toBeCloseTo(101_325, 0);
    expect(sea.temperature).toBeCloseTo(288.15, 1);
    expect(sea.density).toBeCloseTo(1.225, 2);
  });

  it('thins with altitude', () => {
    const high = isaAtmosphere(5_000);
    expect(high.density).toBeLessThan(isaAtmosphere(0).density);
    expect(high.pressure).toBeLessThan(isaAtmosphere(0).pressure);
  });
});

describe('hull geometry', () => {
  it('recovers the prolate-spheroid volume from length and diameter', () => {
    const { length, diameter } = hullGeometry(80_000, 5);
    const volume = (Math.PI / 6) * length * diameter * diameter;
    expect(volume).toBeCloseTo(80_000, -1);
  });

  it('makes longer, thinner hulls as fineness rises', () => {
    const stubby = hullGeometry(80_000, 3);
    const sleek = hullGeometry(80_000, 6);
    expect(sleek.length).toBeGreaterThan(stubby.length);
    expect(sleek.diameter).toBeLessThan(stubby.diameter);
  });
});

describe('design evaluation', () => {
  it('produces a coherent default design', () => {
    const metrics = evaluateDesign(DEFAULT_DESIGN);
    expect(metrics.length).toBeGreaterThan(0);
    expect(metrics.diameter).toBeGreaterThan(0);
    expect(metrics.netLiftSea).toBeGreaterThan(0);
    expect(metrics.netLiftCruise).toBeGreaterThan(0);
    expect(metrics.totalMass).toBeGreaterThan(0);
    expect(metrics.dragCoefficient).toBeGreaterThan(0);
    expect(metrics.maxSpeed).toBeGreaterThan(0);
    expect(metrics.rangeKm).toBeGreaterThan(0);
    expect(metrics.structuralMargin).toBeGreaterThan(0);
    expect(Number.isFinite(metrics.costUsd)).toBe(true);
  });

  it('gives hydrogen more lift than helium for the same envelope', () => {
    const helium = evaluateDesign({ ...DEFAULT_DESIGN, gas: 'helium' });
    const hydrogen = evaluateDesign({ ...DEFAULT_DESIGN, gas: 'hydrogen' });
    expect(hydrogen.netLiftSea).toBeGreaterThan(helium.netLiftSea);
    expect(hydrogen.safetyScore).toBeLessThan(helium.safetyScore);
  });

  it('flags a design whose payload exceeds available lift', () => {
    const overloaded: AirshipDesign = {
      ...DEFAULT_DESIGN,
      payload: 90_000,
    };
    const metrics = evaluateDesign(overloaded);
    expect(metrics.passesLift).toBe(false);
    expect(metrics.warnings.length).toBeGreaterThan(0);
  });

  it('reduces drag with a smoother finish', () => {
    const rough = evaluateDesign({ ...DEFAULT_DESIGN, hullFinish: 'rough' });
    const smooth = evaluateDesign({ ...DEFAULT_DESIGN, hullFinish: 'smooth' });
    expect(rough.dragCoefficient).toBeGreaterThan(smooth.dragCoefficient);
  });
});

describe('scoring', () => {
  it('returns graded axes between 0 and 100', () => {
    const metrics = evaluateDesign(DEFAULT_DESIGN);
    const card = scoreDesign(DEFAULT_DESIGN, metrics);
    for (const value of [
      card.payload,
      card.range,
      card.speed,
      card.efficiency,
      card.stability,
      card.safety,
      card.cost,
      card.overall,
    ]) {
      expect(value).toBeGreaterThanOrEqual(0);
      expect(value).toBeLessThanOrEqual(100);
    }
    expect(['A', 'B', 'C', 'D', 'F']).toContain(card.grade);
  });
});

describe('missions', () => {
  it('completes a short coastal cargo run with the default design', () => {
    const mission = MISSIONS.find((item) => item.id === 'coastal-cargo');
    if (!mission) throw new Error('coastal mission missing');
    const result = simulateMission(DEFAULT_DESIGN, mission);
    expect(result.success).toBe(true);
    expect(result.stars).toBeGreaterThanOrEqual(1);
    expect(result.payloadDelivered).toBe(mission.payload);
  });

  it('fails when the payload requirement is unreachable', () => {
    const mission = {
      ...MISSIONS[0],
      payload: 1_000_000,
    };
    const result = simulateMission(DEFAULT_DESIGN, mission);
    expect(result.success).toBe(false);
    expect(result.stars).toBe(0);
    expect(result.warnings.join(' ')).toMatch(/payload/i);
  });

  it('fails when a headwind exceeds cruise speed', () => {
    const mission = {
      ...MISSIONS[0],
      windSpeed: 200,
    };
    const result = simulateMission(DEFAULT_DESIGN, mission);
    expect(result.success).toBe(false);
    expect(result.warnings.join(' ')).toMatch(/headwind/i);
  });
});
