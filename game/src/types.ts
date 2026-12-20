export type GasType = 'helium' | 'hydrogen';
export type FrameType = 'nonrigid' | 'semirigid' | 'rigid';
export type EnvelopeMaterialId =
  | 'cotton'
  | 'polyester-pvc'
  | 'polyester-tpu'
  | 'vectran-tpu'
  | 'high-altitude';
export type StructureMaterialId = 'aluminum' | 'cfrp' | 'titanium';
export type HullFinish = 'rough' | 'standard' | 'smooth';
export type EnergyType = 'battery' | 'fuel-cell';
export type TabId = 'hangar' | 'tunnel' | 'flight' | 'missions' | 'compare' | 'help';

export interface AirshipDesign {
  name: string;
  volume: number;
  fineness: number;
  gas: GasType;
  frame: FrameType;
  envelopeMaterial: EnvelopeMaterialId;
  structureMaterial: StructureMaterialId;
  ballonetFraction: number;
  /** Fraction of pure lifting gas in the envelope (1 = pure; impurity is air). */
  gasPurity: number;
  engineCount: number;
  enginePower: number;
  propEfficiency: number;
  propDiameter: number;
  finArea: number;
  hullFinish: HullFinish;
  payload: number;
  /** Crew carried aboard; missions require at least their contract crew. */
  crew: number;
  cruiseAltitude: number;
  cruiseSpeed: number;
  energyType: EnergyType;
  energyMass: number;
  systemsMass: number;
  safetySystems: boolean;
  /** Mission electrical/auxiliary load in kW (Khoury & Gillett Ch.10/13 off-take). */
  electricalLoadKw: number;
  /** Whether main propulsors can vector (hover/low-speed control, Ch.4/10/12). */
  vectoredThrust: boolean;
}

export interface EnvelopeMaterial {
  id: EnvelopeMaterialId;
  name: string;
  arealDensity: number;
  tensileStrength: number;
  permeability: number;
  costPerKg: number;
  uvResistance: number;
  maxVolume: number;
  note: string;
}

export interface StructureMaterial {
  id: StructureMaterialId;
  name: string;
  density: number;
  yieldStrength: number;
  costPerKg: number;
  note: string;
}

export interface FrameConcept {
  id: FrameType;
  name: string;
  frameFactor: number;
  pressurePa: number;
  maxVolume: number;
  costFactor: number;
  note: string;
}

export interface Mission {
  id: string;
  name: string;
  description: string;
  payload: number;
  rangeKm: number;
  altitude: number;
  windSpeed: number;
  crew: number;
  budgetUsd: number;
  difficulty: 'Intro' | 'Standard' | 'Hard';
}

export interface HistoricalAirship {
  id: string;
  name: string;
  year: number;
  country: string;
  type: 'Rigid' | 'Semi-rigid' | 'Non-rigid';
  volume: number;
  length: number;
  diameter: number;
  gas: GasType;
  payload: number;
  speedKmh: number;
  rangeKm: number;
  powerKw: number;
  source: string;
  sourceUrl?: string;
  note?: string;
}

export interface DesignMetrics {
  length: number;
  diameter: number;
  envelopeArea: number;
  gasVolumeSea: number;
  gasMass: number;
  netLiftSea: number;
  netLiftCruise: number;
  maxAltitude: number;

  envelopeMass: number;
  frameMass: number;
  finMass: number;
  propulsionMass: number;
  systemsMass: number;
  ballastMass: number;
  payload: number;
  totalMass: number;
  liftMargin: number;
  payloadFraction: number;

  dragCoefficient: number;
  refArea: number;
  dragAtCruise: number;
  requiredPower: number;
  availablePower: number;
  maxSpeed: number;
  cruiseSpeed: number;

  energyCapacityKWh: number;
  enduranceHours: number;
  rangeKm: number;

  /** Total energy-store draw: propulsion shaft power + electrical load. */
  totalPowerDrawKw: number;
  electricalLoadKw: number;
  /** Fuel that can burn between max takeoff heaviness and max landing
   * lightness, less the superheat swing reserve (Ch.13). */
  buoyancyFuelBudgetKg: number;
  maxHeavinessKg: number;
  maxLightnessKg: number;
  superheatSwingKg: number;

  /** Ballonet fraction required for pressure height = cruise + 300 m. */
  ballonetRequiredFraction: number;
  /** design.ballonetFraction minus ballonetRequiredFraction. */
  ballonetMarginFraction: number;
  /** Alias of maxAltitude: altitude where ballonets empty (gas fills envelope). */
  pressureHeight: number;

  /** Volume-based drag components; the four sum to dragCoefficient. */
  hullDragCoefficient: number;
  tailDragCoefficient: number;
  gondolaDragCoefficient: number;
  /** Drag of attached engine cars/nacelles (interference, Wallis 1930). */
  engineCarDragCoefficient: number;
  /** Reynolds number at the provisional (first-pass) cruise speed, hull-length based. */
  reynoldsNumber: number;
  /** Thrust per unit total propeller disc area at cruise. */
  discLoadingNPerM2: number;
  /** Ideal actuator-disc (Froude) efficiency ceiling at cruise. */
  froudeEfficiency: number;

  finIndex: number;
  stabilityScore: number;
  staticStabilityScore: number;
  dampingStabilityScore: number;
  controlPowerScore: number;
  /** Physical mass + transverse added mass of displaced air (Ch.3/4). */
  apparentMassTransverseKg: number;
  apparentMassAxialKg: number;
  /** Mass allowance for crew aboard (100 kg/person heuristic, see physics.ts). */
  crewMassKg: number;
  /** Frame margin from structure-material yield strength (heuristic divisor). */
  frameStructuralMargin: number;
  structuralMargin: number;
  structuralScore: number;
  safetyScore: number;
  costUsd: number;
  costScore: number;

  warnings: string[];
  passesLift: boolean;
  passesStructure: boolean;
  passesStability: boolean;
  passesAltitude: boolean;
  /** Volume within both the envelope-material and frame-concept practical limits. */
  passesVolume: boolean;
  withinBudget: boolean;
}

export interface Scorecard {
  payload: number;
  range: number;
  speed: number;
  efficiency: number;
  stability: number;
  safety: number;
  cost: number;
  overall: number;
  grade: string;
}

export interface MissionResult {
  mission: Mission;
  success: boolean;
  stars: number;
  score: number;
  timeHours: number;
  groundRangeKm: number;
  payloadDelivered: number;
  energyUsedKWh: number;
  warnings: string[];
  metrics: DesignMetrics;
}

export interface SavedDesign {
  id: string;
  savedAt: string;
  design: AirshipDesign;
}
