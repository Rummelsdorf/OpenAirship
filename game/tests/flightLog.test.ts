import { describe, expect, it } from 'vitest';
import { createFlightRecorder } from '../src/flightLog';
import { createFlightState, neutralControls, type FlightState } from '../src/flight';
import { DEFAULT_DESIGN } from '../src/data';
import { evaluateDesign } from '../src/physics';

const METRICS = evaluateDesign(DEFAULT_DESIGN);
const BASE: FlightState = createFlightState(DEFAULT_DESIGN, METRICS);

function withSpin(state: FlightState, rate: number): FlightState {
  return { ...state, angularVelocity: { x: 0, y: rate, z: 0 } };
}

describe('flight recorder', () => {
  it('samples at the configured interval', () => {
    const recorder = createFlightRecorder({ sampleIntervalS: 0.5 });
    for (const t of [0, 0.2, 0.5, 0.7, 1.0]) {
      recorder.sample(t, BASE, neutralControls(), 0);
    }
    expect(recorder.samples().map((sample) => sample.t)).toEqual([0, 0.5, 1]);
  });

  it('keeps only the newest samples and events', () => {
    const recorder = createFlightRecorder({
      maxSamples: 3,
      maxEvents: 2,
      sampleIntervalS: 0,
    });
    for (let i = 0; i < 6; i += 1) {
      recorder.sample(i, BASE, neutralControls(), 0);
      recorder.record(i, 'tick', `event ${i}`);
    }
    expect(recorder.samples().map((sample) => sample.t)).toEqual([3, 4, 5]);
    expect(recorder.events().map((event) => event.message)).toEqual(['event 4', 'event 5']);
  });

  it('flags a runaway spin once and re-arms after it subsides', () => {
    const recorder = createFlightRecorder({ spinRateRadS: 0.8, sampleIntervalS: 0 });
    expect(recorder.sample(0, withSpin(BASE, 0.2), neutralControls(), 0)).toBeNull();
    const first = recorder.sample(1, withSpin(BASE, 1.5), neutralControls(), 0);
    expect(first).toMatch(/runaway rotation/i);
    expect(recorder.sample(2, withSpin(BASE, 2.0), neutralControls(), 0)).toBeNull();
    expect(recorder.sample(3, withSpin(BASE, 0.1), neutralControls(), 0)).toBeNull();
    const again = recorder.sample(4, withSpin(BASE, 1.2), neutralControls(), 0);
    expect(again).toMatch(/runaway rotation/i);
  });

  it('exports metadata, events and trace as JSON', () => {
    const recorder = createFlightRecorder({ sampleIntervalS: 0 });
    recorder.record(1.5, 'dock', 'Moored at the mast', { score: 87 });
    recorder.sample(1.5, BASE, neutralControls(), 12);
    const parsed = JSON.parse(recorder.toJSON({ level: 2, seed: 42 }));
    expect(parsed.level).toBe(2);
    expect(parsed.seed).toBe(42);
    expect(parsed.events[0].kind).toBe('dock');
    expect(parsed.events[0].data.score).toBe(87);
    expect(parsed.trace).toHaveLength(1);
    expect(parsed.trace[0].heavinessKg).toBe(12);
    expect(parsed.app).toBe('open-airship-lab');
  });
});
