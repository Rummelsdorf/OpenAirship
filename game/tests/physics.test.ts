import { describe, expect, it } from 'vitest';
import { DEFAULT_DESIGN, MISSIONS } from '../src/data';
import {
  evaluateDesign,
  evaluateWindTunnel,
  hullGeometry,
  isaAtmosphere,
  requiredBallonetFraction,
  scoreDesign,
  simulateMission,
} from '../src/physics';
import { formatHours } from '../src/format';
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

  it('breaks drag into hull, tail, gondola and engine-car components that sum to the total', () => {
    const metrics = evaluateDesign(DEFAULT_DESIGN);
    const sum =
      metrics.hullDragCoefficient +
      metrics.tailDragCoefficient +
      metrics.gondolaDragCoefficient +
      metrics.engineCarDragCoefficient;
    expect(sum).toBeCloseTo(metrics.dragCoefficient, 6);
    expect(metrics.hullDragCoefficient).toBeGreaterThan(0);
    expect(metrics.tailDragCoefficient).toBeGreaterThan(0);
    expect(metrics.gondolaDragCoefficient).toBeGreaterThan(0);
    expect(metrics.engineCarDragCoefficient).toBeGreaterThan(0);
    expect(metrics.reynoldsNumber).toBeGreaterThan(0);
  });

  it('has a flat drag optimum in the book fineness range 4.6-5.5', () => {
    const at = (fineness: number) => evaluateDesign({ ...DEFAULT_DESIGN, fineness });
    expect(at(5).dragCoefficient).toBeLessThan(at(3).dragCoefficient);
    expect(at(5).dragCoefficient).toBeLessThan(at(7).dragCoefficient);
    expect(at(4.6).dragCoefficient).toBeCloseTo(at(5.5).dragCoefficient, 2);
  });

  it('penalises low Reynolds number for small ships at altitude', () => {
    const small = evaluateDesign({
      ...DEFAULT_DESIGN,
      volume: 5_000,
      cruiseAltitude: 4_000,
      finArea: 41,
    });
    const large = evaluateDesign({ ...DEFAULT_DESIGN, cruiseAltitude: 4_000 });
    expect(small.reynoldsNumber).toBeLessThan(large.reynoldsNumber);
    expect(small.dragCoefficient).toBeGreaterThan(large.dragCoefficient);
  });

  it('counts transverse apparent mass above the physical mass', () => {
    const metrics = evaluateDesign(DEFAULT_DESIGN);
    expect(metrics.apparentMassTransverseKg).toBeGreaterThan(metrics.totalMass);
    expect(metrics.apparentMassAxialKg).toBeGreaterThan(metrics.totalMass);
    expect(metrics.apparentMassAxialKg).toBeLessThan(metrics.apparentMassTransverseKg);
  });

  it('warns when propeller efficiency exceeds the book cruise ceiling', () => {
    const metrics = evaluateDesign({ ...DEFAULT_DESIGN, propEfficiency: 0.82 });
    expect(metrics.warnings.join(' ')).toMatch(/propeller efficiency.*ceiling|ceiling.*propeller/i);
    const defaultMetrics = evaluateDesign(DEFAULT_DESIGN);
    expect(defaultMetrics.warnings.join(' ')).not.toMatch(/propeller efficiency.*ceiling/i);
  });

  it('warns when chosen efficiency beats the Froude disc ideal (high disc loading)', () => {
    const metrics = evaluateDesign({
      ...DEFAULT_DESIGN,
      propDiameter: 2,
      propEfficiency: 0.85,
      engineCount: 6,
      enginePower: 1_200,
    });
    expect(metrics.froudeEfficiency).toBeGreaterThan(0);
    expect(metrics.discLoadingNPerM2).toBeGreaterThan(0);
    expect(metrics.warnings.join(' ')).toMatch(/Froude|disc loading/i);
  });

  it('adds electrical load to the power draw and shortens endurance', () => {
    const noLoad = evaluateDesign({ ...DEFAULT_DESIGN, electricalLoadKw: 0 });
    const loaded = evaluateDesign({ ...DEFAULT_DESIGN, electricalLoadKw: 200 });
    expect(loaded.totalPowerDrawKw).toBeCloseTo(loaded.requiredPower + 200, 6);
    expect(loaded.enduranceHours).toBeLessThan(noLoad.enduranceHours);
  });

  it('locks the default-design baseline anchors from GAME.md §3', () => {
    const metrics = evaluateDesign(DEFAULT_DESIGN);
    // Updated with the engine-car interference term (Wallis 1930): Cd rises
    // from 0.0302 to 0.0334 and power-limited cruise falls from 27.8 to 26.9 m/s.
    expect(metrics.dragCoefficient).toBeCloseTo(0.0334, 3);
    expect(metrics.cruiseSpeed).toBeCloseTo(26.9, 0);
    expect(metrics.enduranceHours).toBeCloseTo(11.6, 0);
    expect(metrics.rangeKm).toBeCloseTo(1_120, -1);
    expect(metrics.costUsd).toBeGreaterThan(0);
    expect(metrics.passesLift).toBe(true);
    expect(metrics.passesVolume).toBe(true);
  });

  it('lets structure-material yield strength limit a strong-envelope frame', () => {
    const base = { ...DEFAULT_DESIGN, envelopeMaterial: 'vectran-tpu' as const };
    const aluminium = evaluateDesign({ ...base, structureMaterial: 'aluminum' });
    const titanium = evaluateDesign({ ...base, structureMaterial: 'titanium' });
    expect(titanium.frameStructuralMargin).toBeGreaterThan(aluminium.frameStructuralMargin);
    expect(titanium.structuralMargin).toBeGreaterThan(aluminium.structuralMargin);
  });

  it('flags volumes beyond the selected envelope/frame practical limits', () => {
    const metrics = evaluateDesign({
      ...DEFAULT_DESIGN,
      volume: 400_000,
      envelopeMaterial: 'cotton',
      frame: 'nonrigid',
    });
    expect(metrics.passesVolume).toBe(false);
    expect(metrics.warnings.join(' ')).toMatch(/volume/i);
  });

  it('gives a non-vectored design aerodynamic lightness only, scaling with speed squared', () => {
    const fast = evaluateDesign({
      ...DEFAULT_DESIGN,
      vectoredThrust: false,
      enginePower: 1_200,
      cruiseSpeed: 30,
    });
    const slow = evaluateDesign({
      ...DEFAULT_DESIGN,
      vectoredThrust: false,
      enginePower: 1_200,
      cruiseSpeed: 10,
    });
    expect(fast.maxLightnessKg).toBeGreaterThan(0);
    expect(slow.maxLightnessKg).toBeGreaterThan(0);
    expect(fast.maxLightnessKg / slow.maxLightnessKg).toBeGreaterThan(8);
  });

  it('splits stability into static, damping and control-power scores', () => {
    const vectored = evaluateDesign(DEFAULT_DESIGN);
    const fixed = evaluateDesign({ ...DEFAULT_DESIGN, vectoredThrust: false });
    for (const value of [vectored.staticStabilityScore, vectored.dampingStabilityScore, vectored.controlPowerScore]) {
      expect(value).toBeGreaterThanOrEqual(0);
      expect(value).toBeLessThanOrEqual(100);
    }
    expect(fixed.controlPowerScore).toBeLessThan(vectored.controlPowerScore);
    expect(fixed.stabilityScore).toBeLessThan(vectored.stabilityScore);
  });
});

describe('ballonet sizing (Khoury & Gillett Ch.2/8/13)', () => {
  it('requires more ballonet volume for higher pressure heights', () => {
    expect(requiredBallonetFraction(300)).toBeLessThan(requiredBallonetFraction(1_800));
    expect(requiredBallonetFraction(1_800)).toBeGreaterThan(0.12);
    expect(requiredBallonetFraction(1_800)).toBeLessThan(0.2);
    // 6 km needs more than the book-typical 40% maximum ballonet.
    expect(requiredBallonetFraction(6_000)).toBeGreaterThan(0.4);
  });

  it('flags a ballonet too small for the cruise altitude plus margin', () => {
    const metrics = evaluateDesign({
      ...DEFAULT_DESIGN,
      ballonetFraction: 0.05,
      cruiseAltitude: 4_000,
    });
    expect(metrics.ballonetRequiredFraction).toBeGreaterThan(metrics.ballonetMarginFraction + 0.05);
    expect(metrics.warnings.join(' ')).toMatch(/ballonet/i);
  });

  it('default design carries enough ballonet for cruise plus 300 m', () => {
    const metrics = evaluateDesign(DEFAULT_DESIGN);
    expect(metrics.ballonetMarginFraction).toBeGreaterThanOrEqual(0);
    expect(metrics.pressureHeight).toBeCloseTo(metrics.maxAltitude, 6);
  });
});

describe('buoyancy fuel budget (Khoury & Gillett Ch.13)', () => {
  it('caps fuel-cell endurance at the heaviness-plus-lightness budget', () => {
    const design: AirshipDesign = {
      ...DEFAULT_DESIGN,
      cruiseSpeed: 10,
      electricalLoadKw: 0,
      energyType: 'fuel-cell',
      energyMass: 30_000,
    };
    const metrics = evaluateDesign(design);
    expect(metrics.buoyancyFuelBudgetKg).toBeGreaterThan(0);
    expect(metrics.maxHeavinessKg).toBeGreaterThan(0);
    expect(metrics.maxLightnessKg).toBeGreaterThan(0);
    expect(metrics.superheatSwingKg).toBeGreaterThan(0);
    const buoyancyHours = (metrics.buoyancyFuelBudgetKg * 2.0) / metrics.totalPowerDrawKw;
    expect(metrics.enduranceHours).toBeLessThanOrEqual(buoyancyHours + 1e-6);
    // Energy store alone would last far longer, so the buoyancy cap must bind.
    const energyHours = (metrics.energyCapacityKWh * 0.9) / metrics.totalPowerDrawKw;
    expect(energyHours).toBeGreaterThan(buoyancyHours);
    expect(metrics.enduranceHours).toBeCloseTo(buoyancyHours, 3);
  });

  it('does not buoyancy-cap a battery design (mass does not burn off)', () => {
    const design: AirshipDesign = {
      ...DEFAULT_DESIGN,
      cruiseSpeed: 10,
      electricalLoadKw: 0,
      energyType: 'battery',
      energyMass: 30_000,
    };
    const metrics = evaluateDesign(design);
    const energyHours = (metrics.energyCapacityKWh * 0.9) / metrics.totalPowerDrawKw;
    expect(metrics.enduranceHours).toBeCloseTo(energyHours, 3);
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

describe('wind tunnel', () => {
  it('recomputes the hull Reynolds factor at tunnel speed, not cruise speed', () => {
    const metrics = evaluateDesign(DEFAULT_DESIGN);
    const slow = evaluateWindTunnel(DEFAULT_DESIGN, metrics, 10);
    const fast = evaluateWindTunnel(DEFAULT_DESIGN, metrics, 50);
    expect(slow.reynoldsNumber).toBeLessThan(fast.reynoldsNumber);
    expect(slow.dragCoefficient).toBeGreaterThan(fast.dragCoefficient);
    expect(fast.dragCoefficient).toBeCloseTo(metrics.dragCoefficient, 3);
    expect(slow.dragN).toBeGreaterThan(0);
  });
});

describe('formatHours', () => {
  it('carries a rounded 60 minutes into the hours', () => {
    expect(formatHours(1.999)).toBe('2h 00m');
    expect(formatHours(1.5)).toBe('1h 30m');
    expect(formatHours(0)).toBe('0h 00m');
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

  it('fails ground handling above the 25 kt book limit even with enough cruise speed', () => {
    const mission = {
      ...MISSIONS[0],
      windSpeed: 15,
      rangeKm: 100,
    };
    const result = simulateMission(DEFAULT_DESIGN, mission);
    expect(result.success).toBe(false);
    expect(result.warnings.join(' ')).toMatch(/ground-handling|25 kt/i);
  });

  it('fails a mission when the lift margin is below the 20% design target', () => {
    const mission = MISSIONS[0];
    const result = simulateMission({ ...DEFAULT_DESIGN, payload: 30_000 }, mission);
    expect(result.success).toBe(false);
    expect(result.warnings.join(' ')).toMatch(/lift margin/i);
  });

  it('fails a mission when the design crew is below the contract crew', () => {
    const mission = MISSIONS[0];
    const result = simulateMission({ ...DEFAULT_DESIGN, crew: 1 }, mission);
    expect(result.success).toBe(false);
    expect(result.warnings.join(' ')).toMatch(/crew/i);
  });

  it('rewards payload headroom above the requirement in the mission score', () => {
    const mission = MISSIONS[0];
    const exact = simulateMission({ ...DEFAULT_DESIGN, payload: mission.payload }, mission);
    const generous = simulateMission({ ...DEFAULT_DESIGN, payload: 5_000 }, mission);
    expect(exact.success).toBe(true);
    expect(generous.success).toBe(true);
    expect(generous.score).toBeGreaterThan(exact.score);
  });

  it('fails a mission whose fuel burn exceeds the buoyancy fuel budget', () => {
    const design: AirshipDesign = {
      ...DEFAULT_DESIGN,
      cruiseSpeed: 10,
      electricalLoadKw: 0,
      energyType: 'fuel-cell',
      energyMass: 30_000,
      payload: 100,
    };
    const mission = {
      ...MISSIONS[0],
      payload: 100,
      rangeKm: 20_000,
      altitude: 1_500,
      windSpeed: 0,
      budgetUsd: 100_000_000,
    };
    const result = simulateMission(design, mission);
    expect(result.success).toBe(false);
  });
});

describe('gas purity', () => {
  it('defaults to fully pure lifting gas', () => {
    expect(DEFAULT_DESIGN.gasPurity).toBe(1);
  });

  it('scales net lift linearly with purity (impurity is air)', () => {
    const pure = evaluateDesign({ ...DEFAULT_DESIGN, gasPurity: 1 });
    const impure = evaluateDesign({ ...DEFAULT_DESIGN, gasPurity: 0.975 });
    expect(impure.netLiftSea / pure.netLiftSea).toBeCloseTo(0.975, 6);
    expect(impure.netLiftCruise / pure.netLiftCruise).toBeCloseTo(0.975, 6);
  });

  it('costs roughly 2.5% of lift at 97.5% helium purity', () => {
    const pure = evaluateDesign(DEFAULT_DESIGN);
    const impure = evaluateDesign({ ...DEFAULT_DESIGN, gasPurity: 0.975 });
    const loss = 1 - impure.netLiftSea / pure.netLiftSea;
    expect(loss).toBeGreaterThan(0.02);
    expect(loss).toBeLessThan(0.03);
  });

  it('applies to hydrogen too', () => {
    const pure = evaluateDesign({ ...DEFAULT_DESIGN, gas: 'hydrogen' });
    const impure = evaluateDesign({ ...DEFAULT_DESIGN, gas: 'hydrogen', gasPurity: 0.98 });
    expect(impure.netLiftSea).toBeLessThan(pure.netLiftSea);
    expect(impure.netLiftSea / pure.netLiftSea).toBeCloseTo(0.98, 6);
  });
});

describe('engine-car drag', () => {
  it('charges 6% of the hull component per attached engine car', () => {
    // Rigid Airship Design (Wallis 1930): R 100's three cars added 18% of
    // total resistance; R 33's four cars 23%. Low end of 6-10% per car.
    const metrics = evaluateDesign(DEFAULT_DESIGN);
    expect(metrics.engineCarDragCoefficient).toBeCloseTo(
      metrics.hullDragCoefficient * 0.06 * DEFAULT_DESIGN.engineCount,
      9,
    );
  });

  it('grows with engine count', () => {
    const three = evaluateDesign(DEFAULT_DESIGN);
    const six = evaluateDesign({ ...DEFAULT_DESIGN, engineCount: 6 });
    expect(six.engineCarDragCoefficient).toBeGreaterThan(three.engineCarDragCoefficient);
  });

  it('is part of the total drag budget', () => {
    const metrics = evaluateDesign(DEFAULT_DESIGN);
    expect(metrics.dragCoefficient).toBeCloseTo(
      metrics.hullDragCoefficient +
        metrics.tailDragCoefficient +
        metrics.gondolaDragCoefficient +
        metrics.engineCarDragCoefficient,
      9,
    );
  });
});
