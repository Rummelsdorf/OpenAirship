import {
  ENVELOPE_MATERIALS,
  FRAME_CONCEPTS,
  STRUCTURE_MATERIALS,
} from '../data';
import { formatNumber, formatUsd } from '../format';
import type {
  AirshipDesign,
  DesignMetrics,
  SavedDesign,
  Scorecard,
} from '../types';
import { AirshipView } from '../three/AirshipView';
import {
  ControlSection,
  Select,
  Slider,
  Toggle,
} from '../components/Controls';
import {
  GradeBadge,
  ScoreBar,
  Stat,
  WarningList,
} from '../components/Telemetry';

interface Props {
  design: AirshipDesign;
  metrics: DesignMetrics;
  scorecard: Scorecard;
  savedDesigns: SavedDesign[];
  onChange: <K extends keyof AirshipDesign>(key: K, value: AirshipDesign[K]) => void;
  onSave: () => void;
  onLoad: (saved: SavedDesign) => void;
  onDelete: (id: string) => void;
  onReset: () => void;
}

export function HangarScreen({
  design,
  metrics,
  scorecard,
  savedDesigns,
  onChange,
  onSave,
  onLoad,
  onDelete,
  onReset,
}: Props) {
  const volumeMax = Math.min(
    ENVELOPE_MATERIALS[design.envelopeMaterial].maxVolume,
    FRAME_CONCEPTS[design.frame].maxVolume,
  );
  return (
    <div className="hangar-layout">
      <aside className="panel controls-panel">
        <div className="panel-title">
          <span>Design bench</span>
          <span className="panel-kicker">Hangar 01</span>
        </div>

        <label className="control">
          <span className="control-head">
            <span>Airship name</span>
          </span>
          <input
            className="text-input"
            value={design.name}
            maxLength={40}
            onChange={(event) => onChange('name', event.target.value)}
          />
        </label>

        <ControlSection title="Envelope">
          <Slider
            label="Gas volume"
            value={design.volume}
            min={5_000}
            max={volumeMax}
            step={1_000}
            unit="m³"
            digits={0}
            hint={`Length ${formatNumber(metrics.length, 1)} m · diameter ${formatNumber(metrics.diameter, 1)} m · practical limit ${formatNumber(volumeMax, 0)} m³ for this envelope/frame`}
            onChange={(value) => onChange('volume', value)}
          />
          <Slider
            label="Fineness ratio (L/D)"
            value={design.fineness}
            min={3}
            max={7}
            step={0.1}
            digits={1}
            hint="4–6 is the efficient range for conventional airships."
            onChange={(value) => onChange('fineness', value)}
          />
          <Select
            label="Lifting gas"
            value={design.gas}
            options={[
              { value: 'helium', label: 'Helium — safe baseline' },
              { value: 'hydrogen', label: 'Hydrogen — more lift, flammable' },
            ]}
            onChange={(value) => onChange('gas', value)}
          />
          <Select
            label="Frame concept"
            value={design.frame}
            options={Object.values(FRAME_CONCEPTS).map((frame) => ({
              value: frame.id,
              label: frame.name,
            }))}
            hint={FRAME_CONCEPTS[design.frame].note}
            onChange={(value) => onChange('frame', value)}
          />
          <Select
            label="Envelope material"
            value={design.envelopeMaterial}
            options={Object.values(ENVELOPE_MATERIALS).map((material) => ({
              value: material.id,
              label: material.name,
            }))}
            hint={ENVELOPE_MATERIALS[design.envelopeMaterial].note}
            onChange={(value) => onChange('envelopeMaterial', value)}
          />
          <Slider
            label="Ballonet volume"
            value={design.ballonetFraction * 100}
            min={5}
            max={40}
            step={1}
            unit="%"
            digits={0}
            hint={`Required ${(metrics.ballonetRequiredFraction * 100).toFixed(0)}% for pressure height = cruise + 300 m · margin ${(metrics.ballonetMarginFraction * 100).toFixed(0)} points`}
            onChange={(value) => onChange('ballonetFraction', value / 100)}
          />
          <Slider
            label="Gas purity"
            value={design.gasPurity * 100}
            min={90}
            max={100}
            step={0.5}
            unit="%"
            digits={1}
            hint="Impurity is air: net lift scales with purity (97.5% costs ~2.5% lift). Dried, high-purity gas slows ageing."
            onChange={(value) => onChange('gasPurity', value / 100)}
          />
        </ControlSection>

        <ControlSection title="Structure and fins">
          <Select
            label="Structure material"
            value={design.structureMaterial}
            options={Object.values(STRUCTURE_MATERIALS).map((material) => ({
              value: material.id,
              label: material.name,
            }))}
            hint={`${STRUCTURE_MATERIALS[design.structureMaterial].note} Yield ${STRUCTURE_MATERIALS[design.structureMaterial].yieldStrength} MPa limits the frame margin.`}
            onChange={(value) => onChange('structureMaterial', value)}
          />
          <Slider
            label="Total fin area"
            value={design.finArea}
            min={50}
            max={1_200}
            step={10}
            unit="m²"
            digits={0}
            hint={`Fin index ${metrics.finIndex.toFixed(3)} · static ${metrics.staticStabilityScore.toFixed(0)} · damping ${metrics.dampingStabilityScore.toFixed(0)} · control ${metrics.controlPowerScore.toFixed(0)}`}
            onChange={(value) => onChange('finArea', value)}
          />
          <Select
            label="Hull finish"
            value={design.hullFinish}
            options={[
              { value: 'rough', label: 'Rough — high drag' },
              { value: 'standard', label: 'Standard' },
              { value: 'smooth', label: 'Smooth — low drag' },
            ]}
            onChange={(value) => onChange('hullFinish', value)}
          />
        </ControlSection>

        <ControlSection title="Propulsion and energy">
          <Slider
            label="Engine count"
            value={design.engineCount}
            min={1}
            max={6}
            step={1}
            digits={0}
            onChange={(value) => onChange('engineCount', value)}
          />
          <Slider
            label="Power per engine"
            value={design.enginePower}
            min={50}
            max={1_200}
            step={10}
            unit="kW"
            digits={0}
            hint={`${formatNumber(metrics.availablePower, 0)} kW usable (95% of nameplate)`}
            onChange={(value) => onChange('enginePower', value)}
          />
          <Slider
            label="Propeller efficiency"
            value={design.propEfficiency}
            min={0.45}
            max={0.85}
            step={0.01}
            digits={2}
            hint="Fraction of shaft power converted into thrust power. Book cruise ceiling is 65-70% for geared airship propellers."
            onChange={(value) => onChange('propEfficiency', value)}
          />
          <Slider
            label="Propeller diameter"
            value={design.propDiameter}
            min={2}
            max={8}
            step={0.1}
            unit="m"
            digits={1}
            onChange={(value) => onChange('propDiameter', value)}
          />
          <Select
            label="Energy storage"
            value={design.energyType}
            options={[
              { value: 'fuel-cell', label: 'Hydrogen fuel cell' },
              { value: 'battery', label: 'Battery pack' },
            ]}
            onChange={(value) => onChange('energyType', value)}
          />
          <Slider
            label="Energy mass"
            value={design.energyMass}
            min={500}
            max={30_000}
            step={250}
            unit="kg"
            digits={0}
            hint={`Usable ${formatNumber(metrics.energyCapacityKWh * 0.9, 0)} kWh`}
            onChange={(value) => onChange('energyMass', value)}
          />
          <Slider
            label="Electrical load"
            value={design.electricalLoadKw}
            min={0}
            max={300}
            step={5}
            unit="kW"
            digits={0}
            hint="Auxiliary off-take (fans, avionics, sensors) drawn from the same energy store."
            onChange={(value) => onChange('electricalLoadKw', value)}
          />
          <Toggle
            label="Vectored thrust"
            checked={design.vectoredThrust}
            hint="Main propulsors rotate for hover/low-speed control (+70/-45 deg book ranges). Adds ~5% propulsion mass."
            onChange={(value) => onChange('vectoredThrust', value)}
          />
        </ControlSection>

        <ControlSection title="Payload and operations">
          <Slider
            label="Payload"
            value={design.payload}
            min={0}
            max={20_000}
            step={250}
            unit="kg"
            digits={0}
            hint={`Payload fraction ${(metrics.payloadFraction * 100).toFixed(1)}% of total mass`}
            onChange={(value) => onChange('payload', value)}
          />
          <Slider
            label="Crew aboard"
            value={design.crew}
            min={0}
            max={12}
            step={1}
            digits={0}
            hint="100 kg per person is included in the mass budget; contracts require at least their listed crew."
            onChange={(value) => onChange('crew', value)}
          />
          <Slider
            label="Cruise altitude"
            value={design.cruiseAltitude}
            min={0}
            max={8_000}
            step={100}
            unit="m"
            digits={0}
            hint={`Envelope expansion ceiling ${formatNumber(metrics.maxAltitude, 0)} m`}
            onChange={(value) => onChange('cruiseAltitude', value)}
          />
          <Slider
            label="Design cruise speed"
            value={design.cruiseSpeed}
            min={10}
            max={60}
            step={1}
            unit="m/s"
            digits={0}
            hint={`Power-limited maximum ${formatNumber(metrics.maxSpeed, 1)} m/s`}
            onChange={(value) => onChange('cruiseSpeed', value)}
          />
          <Slider
            label="Systems mass"
            value={design.systemsMass}
            min={500}
            max={10_000}
            step={250}
            unit="kg"
            digits={0}
            onChange={(value) => onChange('systemsMass', value)}
          />
          <Toggle
            label="Safety systems"
            checked={design.safetySystems}
            hint="Fire suppression, pressure relief, redundancy, and emergency venting."
            onChange={(value) => onChange('safetySystems', value)}
          />
        </ControlSection>

        <div className="button-row">
          <button type="button" className="button primary" onClick={onSave}>
            Save design
          </button>
          <button type="button" className="button" onClick={onReset}>
            Reset
          </button>
        </div>

        {savedDesigns.length > 0 ? (
          <div className="saved-list">
            <h3>Saved designs</h3>
            {savedDesigns.map((saved) => (
              <div className="saved-item" key={saved.id}>
                <button type="button" onClick={() => onLoad(saved)}>
                  {saved.design.name}
                  <span>{new Date(saved.savedAt).toLocaleDateString()}</span>
                </button>
                <button
                  type="button"
                  className="icon-button"
                  aria-label={`Delete ${saved.design.name}`}
                  onClick={() => onDelete(saved.id)}
                >
                  ×
                </button>
              </div>
            ))}
          </div>
        ) : null}
      </aside>

      <section className="viewport-panel">
        <AirshipView design={design} mode="hangar" windSpeed={0} running={false} />
        <div className="viewport-overlay">
          <span>{design.name || 'Untitled airship'}</span>
          <span>
            {formatNumber(metrics.length, 1)} m × {formatNumber(metrics.diameter, 1)} m
          </span>
        </div>
        <div className="viewport-hint">Drag to orbit · scroll to zoom</div>
      </section>

      <aside className="panel telemetry-panel">
        <GradeBadge scorecard={scorecard} />
        <div className="stat-grid">
          <Stat
            label="Net lift"
            value={`${formatNumber(metrics.netLiftCruise / 1000, 1)} t`}
            sub={`at ${formatNumber(design.cruiseAltitude, 0)} m`}
            tone="accent"
          />
          <Stat
            label="Total mass"
            value={`${formatNumber(metrics.totalMass / 1000, 1)} t`}
            sub={`margin ${metrics.liftMargin.toFixed(2)}×`}
            tone={metrics.passesLift ? 'good' : 'bad'}
          />
          <Stat
            label="Range"
            value={`${formatNumber(metrics.rangeKm, 0)} km`}
            sub={`${formatNumber(metrics.enduranceHours, 1)} h endurance${
              design.energyType === 'fuel-cell' &&
              metrics.enduranceHours <
                (metrics.energyCapacityKWh * 0.9) / Math.max(metrics.totalPowerDrawKw, 1)
                ? ' · buoyancy-limited'
                : ''
            }`}
          />
          <Stat
            label="Cruise speed"
            value={`${formatNumber(metrics.cruiseSpeed, 1)} m/s`}
            sub={`${formatNumber(metrics.cruiseSpeed * 3.6, 0)} km/h`}
          />
          <Stat
            label="Required power"
            value={`${formatNumber(metrics.requiredPower, 0)} kW`}
            sub={`of ${formatNumber(metrics.availablePower, 0)} kW installed · +${formatNumber(metrics.electricalLoadKw, 0)} kW electrical`}
            tone={metrics.requiredPower <= metrics.availablePower ? 'good' : 'bad'}
          />
          <Stat
            label="Pressure height"
            value={`${formatNumber(metrics.pressureHeight, 0)} m`}
            sub={`ballonet margin ${(metrics.ballonetMarginFraction * 100).toFixed(0)} pts vs cruise + 300 m`}
            tone={metrics.passesAltitude ? 'good' : 'bad'}
          />
          <Stat
            label="Buoyancy fuel budget"
            value={`${formatNumber(metrics.buoyancyFuelBudgetKg, 0)} kg`}
            sub={`heaviness ${formatNumber(metrics.maxHeavinessKg, 0)} + lightness ${formatNumber(metrics.maxLightnessKg, 0)} - superheat ${formatNumber(metrics.superheatSwingKg, 0)}`}
          />
          <Stat
            label="Estimated cost"
            value={formatUsd(metrics.costUsd)}
            sub={`reference budget ${formatUsd(12_000_000)}`}
            tone={metrics.withinBudget ? 'good' : 'bad'}
          />
        </div>

        <div className="score-panel">
          <h3>Rating axes</h3>
          <ScoreBar label="Payload" value={scorecard.payload} />
          <ScoreBar label="Range" value={scorecard.range} />
          <ScoreBar label="Speed" value={scorecard.speed} />
          <ScoreBar label="Transport efficiency" value={scorecard.efficiency} />
          <ScoreBar label="Stability" value={scorecard.stability} />
          <ScoreBar label="Safety" value={scorecard.safety} />
          <ScoreBar label="Cost" value={scorecard.cost} />
        </div>

        <div className="warning-panel">
          <h3>Design checks</h3>
          <WarningList warnings={metrics.warnings} />
        </div>
      </aside>
    </div>
  );
}
