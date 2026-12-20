import {
  ENERGY_DENSITY_KWH_PER_KG,
  ENVELOPE_MATERIALS,
  FRAME_CONCEPTS,
  GAS_DATA,
  REFERENCE_BUDGET_USD,
  STRUCTURE_MATERIALS,
} from './data';
import type {
  AirshipDesign,
  DesignMetrics,
  GasType,
  Mission,
  MissionResult,
  Scorecard,
} from './types';

const G = 9.80665;
const R_AIR = 287.05287;

// Reduced-order game heuristics (NO direct book rule — labelled as such in
// game/README.md "Model coefficients and heuristics"):
const CREW_MASS_KG_PER_PERSON = 100;
const FRAME_STRESS_DIVISOR = 10; // combined load-concentration + safety divisor on yield/stress
const AERO_LIGHTNESS_FRACTION = 0.01; // of net cruise lift at 30 m/s, scales with (v/30)^2
// Attached engine car/nacelle interference, fraction of hull drag per car.
// Rigid Airship Design (Wallis 1930) via NEWRESEARCH.md §5: R 100's three
// cars added 18% of total resistance, R 33's four 23%. Low end of 6-10%.
const ENGINE_CAR_INTERFERENCE = 0.06;

/**
 * Effective density ratio of the lifting gas. Impurity is air, so
 * rho_mix = purity*rho_gas + (1-purity)*rho_air (PV-SIZING-2018 form in
 * NEWRESEARCH.md §3). Net lift scales linearly with purity.
 */
export function gasDensityRatio(gas: GasType, purity: number): number {
  const p = Math.min(1, Math.max(0, purity));
  return p * GAS_DATA[gas].densityRatio + (1 - p);
}

export function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

export function isaAtmosphere(altitudeM: number): {
  density: number;
  pressure: number;
  temperature: number;
} {
  const h = Math.max(0, altitudeM);
  let temperature: number;
  let pressure: number;

  if (h <= 11_000) {
    temperature = 288.15 - 0.0065 * h;
    pressure = 101_325 * Math.pow(temperature / 288.15, 5.25588);
  } else if (h <= 20_000) {
    temperature = 216.65;
    pressure = 22_632.06 * Math.exp((-G * (h - 11_000)) / (R_AIR * temperature));
  } else {
    temperature = 216.65 + 0.001 * (h - 20_000);
    pressure = 5_474.89 * Math.pow(temperature / 216.65, -34.1632);
  }

  return {
    density: pressure / (R_AIR * temperature),
    pressure,
    temperature,
  };
}

/** Prolate-spheroid approximation: V = (pi/6) L D^2, with L = fineness * D. */
export function hullGeometry(volume: number, fineness: number): {
  length: number;
  diameter: number;
  area: number;
} {
  const length = Math.cbrt((6 * volume * fineness * fineness) / Math.PI);
  const diameter = length / fineness;
  const a = length / 2;
  const b = diameter / 2;
  const eccentricity = Math.sqrt(Math.max(0, 1 - (b * b) / (a * a)));
  const area =
    eccentricity > 1e-6
      ? 2 * Math.PI * b * b * (1 + (a / (b * eccentricity)) * Math.asin(eccentricity))
      : 4 * Math.PI * b * b;

  return { length, diameter, area };
}

/**
 * Sea-level ballonet fraction needed for the given pressure height:
 * f = 1 - rho(h_ph)/rho_0 (Khoury & Gillett Ch.2/8; derived from ISA).
 * Book anchor: f = 0.40 gives a pressure height of about 5,010 m.
 */
export function requiredBallonetFraction(altitudeM: number): number {
  const rho0 = isaAtmosphere(0).density;
  const rho = isaAtmosphere(Math.max(0, altitudeM)).density;
  return clamp(1 - rho / rho0, 0, 0.95);
}

/**
 * Bare-hull volume-based drag coefficient vs fineness (Ch.3).
 * Flat optimum between fineness 4.6 (wetted-Cd minimum) and 5.5
 * (volume-Cd minimum); rises quadratically outside that band.
 */
export function hullBaseCdVol(fineness: number): number {
  const outside = Math.max(0, Math.abs(fineness - 5.05) - 0.45);
  return 0.0175 + 0.0045 * outside * outside;
}

/** Reynolds drag-rise factor: Cd rises ~55% per decade of Re drop below 1e8 (Ch.3). */
export function reynoldsDragFactor(reynoldsNumber: number): number {
  if (!Number.isFinite(reynoldsNumber) || reynoldsNumber <= 0) return 1;
  const decades = clamp(Math.log10(1e8 / reynoldsNumber), 0, 1);
  return 1 + 0.55 * decades;
}

/**
 * Added-mass factors (Ch.3 anchors): sphere = 0.5 displaced mass (both axes),
 * transverse cylinder = 1.0 per unit length, slender axial -> small.
 * Reduced-order interpolation between those anchors; the book's Table 3.5
 * numeric factors are not legible in the scan, so these are labelled estimates.
 */
export function addedMassFactors(fineness: number): {
  axial: number;
  transverse: number;
} {
  const f = Math.max(1, fineness);
  return { axial: 0.5 / f, transverse: 1 - 0.5 / f };
}

function findMaxAltitude(volume: number, gasVolumeSea: number, densityRatio: number): number {
  const gasMass = isaAtmosphere(0).density * densityRatio * gasVolumeSea;
  let low = 0;
  let high = 40_000;

  for (let i = 0; i < 64; i += 1) {
    const mid = (low + high) / 2;
    const gasVolumeAtAltitude = gasMass / (isaAtmosphere(mid).density * densityRatio);
    if (gasVolumeAtAltitude < volume) low = mid;
    else high = mid;
  }

  return high;
}

export function evaluateDesign(design: AirshipDesign): DesignMetrics {
  const gas = GAS_DATA[design.gas];
  const envelopeMaterial = ENVELOPE_MATERIALS[design.envelopeMaterial];
  const structureMaterial = STRUCTURE_MATERIALS[design.structureMaterial];
  const frame = FRAME_CONCEPTS[design.frame];

  const geometry = hullGeometry(design.volume, design.fineness);
  const seaLevel = isaAtmosphere(0);
  const cruiseAir = isaAtmosphere(design.cruiseAltitude);
  const gasVolumeSea = design.volume * (1 - design.ballonetFraction);
  // Impure lifting gas is treated as a gas/air mixture (see gasDensityRatio).
  const gasRatio = gasDensityRatio(design.gas, design.gasPurity ?? 1);
  const gasDensitySea = seaLevel.density * gasRatio;
  const gasDensityCruise = cruiseAir.density * gasRatio;
  const gasMass = gasDensitySea * gasVolumeSea;
  const gasVolumeCruise = gasMass / gasDensityCruise;
  const effectiveGasVolumeCruise = Math.min(design.volume, gasVolumeCruise);

  const netLiftSea = (seaLevel.density - gasDensitySea) * gasVolumeSea;
  const netLiftCruise = (cruiseAir.density - gasDensityCruise) * effectiveGasVolumeCruise;
  const maxAltitude = findMaxAltitude(design.volume, gasVolumeSea, gasRatio);

  const envelopeMass = geometry.area * envelopeMaterial.arealDensity * 1.15;
  const structureDensityRatio = structureMaterial.density / 2810;
  const frameMass = envelopeMass * frame.frameFactor * structureDensityRatio;
  const finMass = design.finArea * 4 * Math.sqrt(structureDensityRatio);
  const engineMass = design.engineCount * design.enginePower * 2.2;
  const propellerMass = design.engineCount * design.propDiameter ** 2 * 1.2;
  // Vectoring the main propulsors costs ~4-6% of propulsion-system mass (Ch.10).
  const propulsionMass =
    (engineMass + propellerMass) * (design.vectoredThrust ? 1.05 : 1);
  const ballastMass = Math.max(0, netLiftSea * 0.02);
  const crewMassKg = Math.max(0, design.crew ?? 6) * CREW_MASS_KG_PER_PERSON;

  const totalMass =
    envelopeMass +
    frameMass +
    finMass +
    propulsionMass +
    design.energyMass +
    design.systemsMass +
    crewMassKg +
    ballastMass +
    design.payload;

  const liftMargin = totalMass > 0 ? netLiftCruise / totalMass : 0;
  const payloadFraction = totalMass > 0 ? design.payload / totalMass : 0;

  const refArea = Math.pow(design.volume, 2 / 3);
  const finIndex = design.finArea / refArea;

  // --- Drag component budget (Ch.3): hull + tail + gondola, volume-based. ---
  // Bare hull ~0.017 CdVol in the flat optimum (fineness 4.6-5.5); tail adds
  // ~29% of hull at the reference fin index; gondola by frontal area
  // (Hoerner smooth-model Cd,frontal 0.09, about twice that as built = 0.18).
  const finishPenalty =
    design.hullFinish === 'rough' ? 0.008 : design.hullFinish === 'standard' ? 0.003 : 0;
  const hullCdAtRe1 = hullBaseCdVol(design.fineness) + finishPenalty;
  const tailDragCoefficient = 0.0051 * (finIndex / 0.14);
  const gondolaWidth = 0.32 * geometry.diameter;
  const gondolaFrontalArea = Math.PI * (gondolaWidth / 2) ** 2;
  const gondolaDragCoefficient = (0.18 * gondolaFrontalArea) / refArea;

  const availablePower = design.engineCount * design.enginePower * 0.95;
  const speedForPower = (cd: number) =>
    availablePower > 0 && cd > 0
      ? Math.cbrt(
          (availablePower * 1000 * design.propEfficiency) /
            (0.5 * cruiseAir.density * cd * refArea),
        )
      : 0;

  // Two-pass Reynolds correction: Cd depends on cruise Re, which depends on
  // the power-limited cruise speed. First pass assumes no Re penalty.
  const engineCarCdAtRe1 = hullCdAtRe1 * ENGINE_CAR_INTERFERENCE * design.engineCount;
  const dragCoefficientPass1 =
    hullCdAtRe1 + tailDragCoefficient + gondolaDragCoefficient + engineCarCdAtRe1;
  const provisionalCruiseSpeed = Math.min(
    design.cruiseSpeed,
    speedForPower(dragCoefficientPass1) * 0.95,
  );
  const reynoldsNumber =
    (cruiseAir.density * provisionalCruiseSpeed * geometry.length) / 1.81e-5;
  const hullDragCoefficient = hullCdAtRe1 * reynoldsDragFactor(reynoldsNumber);
  const engineCarDragCoefficient =
    hullDragCoefficient * ENGINE_CAR_INTERFERENCE * design.engineCount;
  const dragCoefficient =
    hullDragCoefficient + tailDragCoefficient + gondolaDragCoefficient + engineCarDragCoefficient;

  const maxSpeed = speedForPower(dragCoefficient);
  const cruiseSpeed = Math.min(design.cruiseSpeed, maxSpeed * 0.95);
  const dragAtCruise =
    0.5 * cruiseAir.density * cruiseSpeed ** 2 * dragCoefficient * refArea;
  const requiredPower =
    design.propEfficiency > 0 ? (dragAtCruise * cruiseSpeed) / design.propEfficiency / 1000 : 0;

  // Actuator-disc bookkeeping at cruise (Ch.5): disc loading and the Froude
  // ideal-efficiency ceiling. Low disc loading (large, slow props) wins.
  const totalDiscArea =
    design.engineCount * Math.PI * (design.propDiameter / 2) ** 2;
  const discLoadingNPerM2 = totalDiscArea > 0 ? dragAtCruise / totalDiscArea : 0;
  const froudeEfficiency =
    cruiseSpeed > 0 && totalDiscArea > 0
      ? 2 /
        (1 +
          Math.sqrt(
            1 + (2 * dragAtCruise) / (cruiseAir.density * totalDiscArea * cruiseSpeed ** 2),
          ))
      : 0;

  // --- Energy draw and the buoyancy fuel budget (Ch.10/13). ---
  // Electrical off-take draws from the same energy store as propulsion.
  const electricalLoadKw = Math.max(0, design.electricalLoadKw);
  const totalPowerDrawKw = requiredPower + electricalLoadKw;

  // Static thrust from actuator-disc momentum theory (Ch.5):
  // T = (2 * rho * A_disc * P_propulsive^2)^(1/3). Vertical components at the
  // Ch.12 vector ranges (+70 deg up / -45 deg down) give heaviness/lightness
  // authority; without vectoring only ballast (heaviness) counts.
  const propulsivePowerW = availablePower * 1000 * design.propEfficiency;
  const approxThrustN =
    totalDiscArea > 0
      ? Math.cbrt(2 * cruiseAir.density * totalDiscArea * propulsivePowerW ** 2)
      : 0;
  const vectoredHeavinessKg = design.vectoredThrust
    ? (approxThrustN * Math.sin((70 * Math.PI) / 180)) / G
    : 0;
  // Without vectoring there is no hover lightness authority; at cruise speed
  // aerodynamic lift gives a small allowance instead, scaling with v^2.
  const vectoredLightnessKg = design.vectoredThrust
    ? (approxThrustN * Math.sin((45 * Math.PI) / 180)) / G
    : AERO_LIGHTNESS_FRACTION * netLiftCruise * clamp(cruiseSpeed / 30, 0, 1) ** 2;
  const maxHeavinessKg = ballastMass + vectoredHeavinessKg;
  const maxLightnessKg = vectoredLightnessKg;
  // Superheat swing: ~+1% lift per 3 C; a typical 8 C day/night swing
  // reserves about 2.6% of cruise lift (Ch.2/12).
  const superheatSwingKg = netLiftCruise * 0.0033 * 8;
  const buoyancyFuelBudgetKg = Math.max(
    0,
    maxHeavinessKg + maxLightnessKg - superheatSwingKg,
  );

  const energyCapacityKWh =
    design.energyMass * ENERGY_DENSITY_KWH_PER_KG[design.energyType];
  const usableEnergyKWh = energyCapacityKWh * 0.9;
  const energyEnduranceHours =
    totalPowerDrawKw > 0 ? usableEnergyKWh / totalPowerDrawKw : 0;
  // Fuel-cell hydrogen burns off and lightens the ship, so endurance is also
  // capped by the heaviness+lightness budget. Battery mass stays aboard.
  const buoyancyEnduranceHours =
    design.energyType === 'fuel-cell' && totalPowerDrawKw > 0
      ? (buoyancyFuelBudgetKg * ENERGY_DENSITY_KWH_PER_KG['fuel-cell']) / totalPowerDrawKw
      : Number.POSITIVE_INFINITY;
  const enduranceHours = Math.min(energyEnduranceHours, buoyancyEnduranceHours);
  const rangeKm = cruiseSpeed * 3.6 * enduranceHours;

  // --- Stability sub-scores (Ch.3/4): static (fin vs Munk hull), damping,
  // and control power (capped by flap stall; hover needs vectored thrust).
  // finIndex thresholds remain a labelled game heuristic (no book rule). ---
  const finenessExtremePenalty = Math.max(0, Math.abs(design.fineness - 5.05) - 0.45) * 12;
  const staticStabilityScore = clamp(
    clamp(finIndex / 0.15, 0, 1) * 100 - finenessExtremePenalty,
    0,
    100,
  );
  const dampingStabilityScore = clamp(
    clamp(finIndex / 0.15, 0, 1) *
      100 *
      clamp(0.55 + 0.45 * (cruiseSpeed / 30), 0.55, 1) -
      finenessExtremePenalty,
    0,
    100,
  );
  const controlPowerScore = clamp(
    clamp(finIndex / 0.13, 0, 1) * 100 * (design.vectoredThrust ? 1 : 0.55) -
      finenessExtremePenalty,
    0,
    100,
  );
  const stabilityScore = clamp(
    0.4 * staticStabilityScore + 0.3 * dampingStabilityScore + 0.3 * controlPowerScore,
    0,
    100,
  );

  // Apparent mass (Ch.3/4): physical mass + added mass of displaced air.
  const addedFactors = addedMassFactors(design.fineness);
  const displacedAirMassKg = cruiseAir.density * design.volume;
  const apparentMassAxialKg = totalMass + addedFactors.axial * displacedAirMassKg;
  const apparentMassTransverseKg = totalMass + addedFactors.transverse * displacedAirMassKg;

  // Ballonet required for a pressure height 300 m above cruise (Ch.13 rule).
  const ballonetRequiredFraction = requiredBallonetFraction(design.cruiseAltitude + 300);
  const ballonetMarginFraction = design.ballonetFraction - ballonetRequiredFraction;

  const thickness = Math.max(0.00008, envelopeMaterial.arealDensity / 1400);
  const hoopStressMPa = (frame.pressurePa * geometry.diameter) / (2 * thickness) / 1e6;
  const dynamicPressure = 0.5 * cruiseAir.density * cruiseSpeed ** 2;
  const bendingStressMPa =
    (dynamicPressure * geometry.diameter * 0.08) / (2 * thickness) / 1e6;
  const stressMPa = (hoopStressMPa + bendingStressMPa) * 1.5;
  const envelopeStructuralMargin =
    envelopeMaterial.tensileStrength / Math.max(stressMPa, 0.001) / 2;
  // Frame members carry concentrated loads the membrane estimate does not
  // see, so the yield margin uses a larger combined divisor (heuristic).
  const frameStructuralMargin =
    structureMaterial.yieldStrength / Math.max(stressMPa, 0.001) / FRAME_STRESS_DIVISOR;
  const structuralMargin = Math.min(envelopeStructuralMargin, frameStructuralMargin);
  const structuralScore = clamp(structuralMargin / 2.5, 0, 1) * 100;

  let safetyScore = 100;
  safetyScore -= gas.safetyPenalty;
  if (!design.safetySystems) safetyScore -= 20;
  if (structuralMargin < 1.2) safetyScore -= 20;
  if (stabilityScore < 50) safetyScore -= 15;
  if (ballonetMarginFraction < 0) safetyScore -= 10;
  if (design.engineCount < 2) safetyScore -= 10;
  if (maxAltitude < design.cruiseAltitude + 300) safetyScore -= 15;
  if (envelopeMaterial.uvResistance < 0.5) safetyScore -= 10;
  safetyScore = clamp(safetyScore, 0, 100);

  const envelopeCost =
    geometry.area * envelopeMaterial.arealDensity * envelopeMaterial.costPerKg * 1.15;
  const frameCost = frameMass * structureMaterial.costPerKg * frame.costFactor;
  const finCost = finMass * structureMaterial.costPerKg;
  const propulsionCost = design.engineCount * design.enginePower * 350;
  const energyCost =
    design.energyMass * (design.energyType === 'battery' ? 180 : 250);
  const systemsCost = design.systemsMass * 200;
  const gasCost = design.volume * gas.costPerM3;
  const costUsd =
    envelopeCost + frameCost + finCost + propulsionCost + energyCost + systemsCost + gasCost;
  const costScore = clamp(1 - costUsd / (REFERENCE_BUDGET_USD * 1.25), 0, 1) * 100;

  const warnings: string[] = [];
  if (liftMargin < 1.2) warnings.push('Lift margin is below the 20% design target.');
  if (maxAltitude < design.cruiseAltitude + 300) {
    warnings.push('Cruise altitude leaves too little ballonet/venting margin.');
  }
  if (maxSpeed < design.cruiseSpeed * 0.9) {
    warnings.push(
      `Power-limited: estimated maximum speed is ${maxSpeed.toFixed(1)} m/s.`,
    );
  }
  if (structuralMargin < 1.1) warnings.push('Envelope structural margin is below 1.1.');
  if (stabilityScore < 45) warnings.push('Stability is below the safe threshold.');
  if (costUsd > REFERENCE_BUDGET_USD) warnings.push('Design exceeds the reference budget.');
  if (design.volume > envelopeMaterial.maxVolume) {
    warnings.push('Volume exceeds the practical limit of the selected envelope material.');
  }
  if (design.volume > frame.maxVolume) {
    warnings.push('Volume exceeds the practical limit of the selected frame concept.');
  }
  if (ballonetMarginFraction < 0) {
    warnings.push(
      `Ballonet ${(design.ballonetFraction * 100).toFixed(0)}% is below the ${(ballonetRequiredFraction * 100).toFixed(0)}% required for a pressure height 300 m above cruise.`,
    );
  }
  if (ballonetRequiredFraction > 0.4) {
    warnings.push(
      'Required ballonet exceeds the book-typical 40% maximum; expect venting or lift loss above pressure height.',
    );
  }
  if (design.fineness < 4 || design.fineness > 6) {
    warnings.push('Fineness ratio is outside the efficient 4–6 range.');
  }
  if (design.energyMass / Math.max(totalMass, 1) > 0.4) {
    warnings.push('Energy storage dominates the mass budget.');
  }
  if (design.gas === 'hydrogen') warnings.push('Hydrogen requires a rigorous safety case.');
  if (design.propEfficiency < 0.6) warnings.push('Propeller efficiency is low.');
  if (design.propEfficiency > 0.7) {
    warnings.push(
      'Propeller efficiency is above the 65-70% airship cruise ceiling (Khoury & Gillett Ch.13); treat range as optimistic.',
    );
  }
  if (froudeEfficiency > 0 && design.propEfficiency > froudeEfficiency + 0.02) {
    warnings.push(
      `Chosen propeller efficiency exceeds the Froude disc ideal (${froudeEfficiency.toFixed(2)}): disc loading is too high - use larger/slower propellers.`,
    );
  }
  if (!design.vectoredThrust) {
    warnings.push(
      'No vectored thrust: aerodynamic fins give no hover control; low-speed handling relies on thrust and ballast alone.',
    );
  }
  if (totalPowerDrawKw > 0 && electricalLoadKw / totalPowerDrawKw > 0.65) {
    warnings.push(
      'Electrical off-take dominates the power budget (book military-surveillance case over 65%).',
    );
  }
  if (design.energyType === 'fuel-cell' && buoyancyEnduranceHours < energyEnduranceHours) {
    warnings.push(
      'Endurance is buoyancy-limited: fuel burn runs from max heaviness to max lightness before the tanks are empty.',
    );
  }

  return {
    length: geometry.length,
    diameter: geometry.diameter,
    envelopeArea: geometry.area,
    gasVolumeSea,
    gasMass,
    netLiftSea,
    netLiftCruise,
    maxAltitude,
    envelopeMass,
    frameMass,
    finMass,
    propulsionMass,
    systemsMass: design.systemsMass,
    ballastMass,
    payload: design.payload,
    totalMass,
    liftMargin,
    payloadFraction,
    dragCoefficient,
    refArea,
    dragAtCruise,
    requiredPower,
    availablePower,
    maxSpeed,
    cruiseSpeed,
    energyCapacityKWh,
    enduranceHours,
    rangeKm,
    totalPowerDrawKw,
    electricalLoadKw,
    buoyancyFuelBudgetKg,
    maxHeavinessKg,
    maxLightnessKg,
    superheatSwingKg,
    ballonetRequiredFraction,
    ballonetMarginFraction,
    pressureHeight: maxAltitude,
    hullDragCoefficient,
    tailDragCoefficient,
    gondolaDragCoefficient,
    engineCarDragCoefficient,
    reynoldsNumber,
    discLoadingNPerM2,
    froudeEfficiency,
    finIndex,
    stabilityScore,
    staticStabilityScore,
    dampingStabilityScore,
    controlPowerScore,
    apparentMassTransverseKg,
    apparentMassAxialKg,
    crewMassKg,
    frameStructuralMargin,
    structuralMargin,
    structuralScore,
    safetyScore,
    costUsd,
    costScore,
    warnings,
    passesLift: liftMargin >= 1.2,
    passesStructure: structuralMargin >= 1.1,
    passesStability: stabilityScore >= 45,
    passesAltitude: maxAltitude >= design.cruiseAltitude + 300,
    passesVolume:
      design.volume <= envelopeMaterial.maxVolume && design.volume <= frame.maxVolume,
    withinBudget: costUsd <= REFERENCE_BUDGET_USD,
  };
}

export interface WindTunnelResult {
  dragCoefficient: number;
  hullDragCoefficient: number;
  reynoldsNumber: number;
  reynoldsDragFactor: number;
  dragN: number;
  shaftPowerKw: number;
}

/**
 * Wind-tunnel readouts at the tunnel test speed (GAME.md Phase 3): the hull
 * Reynolds factor is recomputed at that speed instead of frozen at cruise.
 * Tunnel altitude is the design cruise altitude, matching the screen.
 */
export function evaluateWindTunnel(
  design: AirshipDesign,
  metrics: DesignMetrics,
  windSpeedMps: number,
): WindTunnelResult {
  const air = isaAtmosphere(design.cruiseAltitude);
  const reynoldsNumber = (air.density * windSpeedMps * metrics.length) / 1.81e-5;
  const factor = reynoldsDragFactor(reynoldsNumber);
  const cruiseFactor = reynoldsDragFactor(metrics.reynoldsNumber);
  const hullBase =
    cruiseFactor > 0 ? metrics.hullDragCoefficient / cruiseFactor : metrics.hullDragCoefficient;
  const hullDragCoefficient = hullBase * factor;
  const engineCarDragCoefficient =
    hullDragCoefficient * ENGINE_CAR_INTERFERENCE * design.engineCount;
  const dragCoefficient =
    hullDragCoefficient +
    metrics.tailDragCoefficient +
    metrics.gondolaDragCoefficient +
    engineCarDragCoefficient;
  const dragN = 0.5 * air.density * windSpeedMps ** 2 * dragCoefficient * metrics.refArea;
  const shaftPowerKw =
    design.propEfficiency > 0 ? (dragN * windSpeedMps) / design.propEfficiency / 1000 : 0;
  return { dragCoefficient, hullDragCoefficient, reynoldsNumber, reynoldsDragFactor: factor, dragN, shaftPowerKw };
}

function gradeFor(overall: number): string {
  if (overall >= 90) return 'A';
  if (overall >= 80) return 'B';
  if (overall >= 70) return 'C';
  if (overall >= 60) return 'D';
  return 'F';
}

export function scoreDesign(design: AirshipDesign, metrics: DesignMetrics): Scorecard {
  const payload = clamp(design.payload / Math.max(metrics.netLiftCruise * 0.15, 1), 0, 1) * 100;
  const range = clamp(metrics.rangeKm / 4000, 0, 1) * 100;
  const speed = clamp(metrics.cruiseSpeed / 40, 0, 1) * 100;
  const efficiency =
    clamp((design.payload * metrics.rangeKm) / 20_000_000, 0, 1) * 100;
  const stability = metrics.stabilityScore;
  const safety = metrics.safetyScore;
  const cost = metrics.costScore;
  const overall =
    0.2 * payload +
    0.2 * range +
    0.15 * speed +
    0.15 * efficiency +
    0.1 * stability +
    0.1 * safety +
    0.1 * cost;

  return {
    payload,
    range,
    speed,
    efficiency,
    stability,
    safety,
    cost,
    overall,
    grade: gradeFor(overall),
  };
}

export function simulateMission(
  design: AirshipDesign,
  mission: Mission,
): MissionResult {
  const flightDesign: AirshipDesign = { ...design, cruiseAltitude: mission.altitude };
  const metrics = evaluateDesign(flightDesign);
  const warnings = [...metrics.warnings];
  let success = true;

  if (design.payload < mission.payload) {
    success = false;
    warnings.push(
      `Payload ${design.payload.toLocaleString()} kg is below the ${mission.payload.toLocaleString()} kg requirement.`,
    );
  }

  if (!metrics.passesLift) {
    success = false;
    warnings.push('Lift margin is below the 20% design target at mission altitude.');
  }

  if ((design.crew ?? 0) < mission.crew) {
    success = false;
    warnings.push(
      `Crew ${(design.crew ?? 0)} is below the ${mission.crew} crew requirement.`,
    );
  }

  if (!metrics.passesVolume) {
    success = false;
    warnings.push('Volume exceeds the practical limit of the selected envelope material or frame concept.');
  }

  if (!metrics.passesAltitude) {
    success = false;
    warnings.push('The design cannot reach the mission altitude with adequate margin.');
  }

  if (!metrics.passesStability) {
    success = false;
    warnings.push('Stability is below the mission minimum.');
  }

  if (!metrics.passesStructure) {
    success = false;
    warnings.push('Structural margin is below the mission minimum.');
  }

  if (metrics.costUsd > mission.budgetUsd) {
    success = false;
    warnings.push('The design exceeds the mission budget.');
  }

  // Ground-handling limit ~25 kt (12.9 m/s), crew-limited (Ch.11/12):
  // mission wind is used as the surface/handling wind proxy.
  if (mission.windSpeed > 12.9) {
    success = false;
    warnings.push(
      `Wind ${mission.windSpeed.toFixed(1)} m/s exceeds the 25 kt (12.9 m/s) ground-handling limit.`,
    );
  }

  const groundSpeed = Math.max(0, metrics.cruiseSpeed - mission.windSpeed);
  const groundRangeKm = groundSpeed * 3.6 * metrics.enduranceHours;

  const timeHours =
    groundSpeed > 0.5 ? mission.rangeKm / (groundSpeed * 3.6) : Number.POSITIVE_INFINITY;
  const energyUsedKWh = Number.isFinite(timeHours) ? metrics.totalPowerDrawKw * timeHours : 0;
  if (energyUsedKWh > metrics.energyCapacityKWh * 0.9) {
    success = false;
    warnings.push('Usable energy is insufficient for the mission.');
  }

  // Buoyancy fuel budget (Ch.13): hydrogen burned in a fuel cell lightens
  // the ship from max heaviness toward max lightness (less superheat swing
  // reserve). Battery mass does not burn off, so it is exempt.
  const fuelBurnedKg =
    design.energyType === 'fuel-cell'
      ? energyUsedKWh / ENERGY_DENSITY_KWH_PER_KG['fuel-cell']
      : 0;
  if (fuelBurnedKg > metrics.buoyancyFuelBudgetKg) {
    success = false;
    warnings.push(
      `Fuel burn ${fuelBurnedKg.toFixed(0)} kg exceeds the buoyancy budget ${metrics.buoyancyFuelBudgetKg.toFixed(0)} kg (max heaviness + max lightness - superheat swing).`,
    );
  }

  if (groundSpeed <= 0.5) {
    success = false;
    warnings.push('Headwind is too strong for the design to make progress.');
  } else if (groundRangeKm < mission.rangeKm) {
    success = false;
    warnings.push(
      `Ground range ${groundRangeKm.toFixed(0)} km is below the ${mission.rangeKm.toLocaleString()} km requirement.`,
    );
  }

  // Headroom above the requirement scores higher: payload saturates at
  // 2x the requirement and range at 1.5x, so margins discriminate.
  const payloadScore = clamp(design.payload / (mission.payload * 2), 0, 1) * 100;
  const rangeScore = clamp(groundRangeKm / (mission.rangeKm * 1.5), 0, 1) * 100;
  const speedScore = clamp(groundSpeed / 30, 0, 1) * 100;
  const safetyScore = metrics.safetyScore;
  const costScore = clamp(1 - metrics.costUsd / mission.budgetUsd, 0, 1) * 100;
  const score = success
    ? 0.3 * payloadScore +
      0.3 * rangeScore +
      0.15 * speedScore +
      0.15 * safetyScore +
      0.1 * costScore
    : 0;
  const stars = !success ? 0 : score >= 90 ? 5 : score >= 75 ? 4 : score >= 60 ? 3 : score >= 45 ? 2 : 1;

  return {
    mission,
    success,
    stars,
    score,
    timeHours,
    groundRangeKm,
    payloadDelivered: success ? Math.min(design.payload, mission.payload) : 0,
    energyUsedKWh,
    warnings,
    metrics,
  };
}
