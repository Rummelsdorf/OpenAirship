import type { FlightControls, FlightState, Quat, Vec3 } from './flight';

/**
 * Lightweight flight recorder ("black box") for debugging the simulator.
 * Keeps a capped event list and a capped state trace sampled at a fixed
 * interval, and flags runaway spin rates. Pure data in, plain JSON out, so a
 * downloaded log can be shared and inspected offline.
 */

export interface FlightLogEvent {
  t: number;
  kind: string;
  message: string;
  data?: Record<string, number | string | boolean>;
}

export interface FlightLogSample {
  t: number;
  position: Vec3;
  velocity: Vec3;
  orientation: Quat;
  angularVelocity: Vec3;
  throttle: number;
  vector: number;
  rudder: number;
  elevator: number;
  altitudeM: number;
  heavinessKg: number;
  groundImpactMps: number;
}

export interface FlightRecorderOptions {
  maxEvents?: number;
  maxSamples?: number;
  sampleIntervalS?: number;
  /** Angular-rate magnitude that counts as a spin, rad/s. */
  spinRateRadS?: number;
}

export interface FlightRecorder {
  record(
    t: number,
    kind: string,
    message: string,
    data?: Record<string, number | string | boolean>,
  ): void;
  /**
   * Adds a trace sample when the interval elapsed. Returns an anomaly message
   * the first time a spin threshold is crossed (re-armed once it subsides).
   */
  sample(
    t: number,
    state: FlightState,
    controls: FlightControls,
    heavinessKg: number,
  ): string | null;
  events(): FlightLogEvent[];
  samples(): FlightLogSample[];
  toJSON(meta: Record<string, unknown>): string;
}

export function createFlightRecorder(options: FlightRecorderOptions = {}): FlightRecorder {
  const maxEvents = options.maxEvents ?? 400;
  const maxSamples = options.maxSamples ?? 600;
  const sampleIntervalS = options.sampleIntervalS ?? 0.25;
  const spinRateRadS = options.spinRateRadS ?? 0.8;

  const eventList: FlightLogEvent[] = [];
  const sampleList: FlightLogSample[] = [];
  let lastSampleT = Number.NEGATIVE_INFINITY;
  let spinArmed = true;

  return {
    record(t, kind, message, data) {
      eventList.push({ t: Number(t.toFixed(3)), kind, message, ...(data ? { data } : {}) });
      if (eventList.length > maxEvents) eventList.shift();
    },

    sample(t, state, controls, heavinessKg) {
      if (t - lastSampleT < sampleIntervalS) return null;
      lastSampleT = t;
      sampleList.push({
        t: Number(t.toFixed(3)),
        position: { ...state.position },
        velocity: { ...state.velocity },
        orientation: { ...state.orientation },
        angularVelocity: { ...state.angularVelocity },
        throttle: controls.throttle,
        vector: controls.vector,
        rudder: controls.rudder,
        elevator: controls.elevator,
        altitudeM: state.position.y,
        heavinessKg,
        groundImpactMps: state.groundImpactMps,
      });
      if (sampleList.length > maxSamples) sampleList.shift();

      const rate = Math.hypot(
        state.angularVelocity.x,
        state.angularVelocity.y,
        state.angularVelocity.z,
      );
      if (spinArmed && rate > spinRateRadS) {
        spinArmed = false;
        return `Runaway rotation: |omega| = ${rate.toFixed(2)} rad/s`;
      }
      if (!spinArmed && rate < spinRateRadS * 0.4) spinArmed = true;
      return null;
    },

    events() {
      return eventList.map((event) => ({ ...event }));
    },

    samples() {
      return sampleList.map((entry) => ({ ...entry }));
    },

    toJSON(meta) {
      return JSON.stringify(
        {
          version: 1,
          app: 'open-airship-lab',
          exportedAt: new Date().toISOString(),
          ...meta,
          events: eventList,
          trace: sampleList,
        },
        null,
        2,
      );
    },
  };
}
