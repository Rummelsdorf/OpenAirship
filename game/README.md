# Open Airship Lab

A browser-based airship design sandbox. Build a lighter-than-air vehicle, test it
in a wind tunnel, fly contracts, and rate it against historical airships.

The project is a playable companion to the engineering notes in the repository
root. It is **not** a certified design tool and does not replace CFD, structural
analysis, or flight test.

> **Agents:** read [`GAME.md`](GAME.md) before changing the game — it defines
> how to work here and the step-by-step roadmap to a preliminary-design
> engineering dashboard.

## Run it

```bash
cd game
npm install
npm run dev      # http://127.0.0.1:5173
npm test         # physics, scoring, and mission tests
npm run build    # production build in game/dist
```

Requires Node 20+ (developed on Node 24).

Screens can be linked directly with `#hangar`, `#tunnel`, `#missions`,
`#compare`, and `#help`.

## What is in the MVP

- **Hangar:** 20+ design levers across envelope, structure, fins, propulsion,
  energy, payload, and safety systems. Live mass, lift, drag, range, cost, and
  scorecard.
- **Wind tunnel:** adjustable test speed with animated flow particles, plus drag,
  shaft power, Reynolds number, and expansion-ceiling readouts.
- **Missions:** four contracts with payload, range, altitude, headwind, crew, and
  budget requirements. Results include pass/fail, stars, flight time, energy, and
  delivered payload.
- **Compare:** nine historical airships with a normalized comparison against the
  current design.
- **Manual:** controls, scoring weights, and model limits.
- **Local saves:** the current design and up to 12 named saves are stored in
  `localStorage`. No backend, accounts, or network calls.

## Project layout

```
game/
  index.html
  src/
    App.tsx                 app shell, tabs, local saves
    data.ts                 materials, missions, historical ships, defaults
    physics.ts              atmosphere, geometry, mass, drag, stability, scoring
    types.ts                shared types
    format.ts               display formatting
    components/             sliders, selects, toggles, telemetry primitives
    screens/                hangar, wind tunnel, missions, compare, manual
    three/                  procedural airship model and Three.js viewport
  tests/physics.test.ts     Vitest coverage of the reduced-order model
```

## Model summary

- **Atmosphere:** ISA layers from sea level to 20 km.
- **Geometry:** prolate spheroid, `V = (π/6) L D²`, with `L = fineness × D`.
- **Buoyancy:** displaced-air mass minus gas mass; gas expands with altitude until
  the envelope is full. Ballonets reserve volume for expansion, sized by the
  fraction required for a pressure height 300 m above cruise
  (`1 − ρ(h)/ρ₀`, Khoury & Gillett Ch.2/8/13).
- **Mass:** envelope area × areal density, frame factor × structure density,
  fins, engines and propellers (+5% if thrust-vectored), energy storage,
  systems, ballast, and payload.
- **Drag:** volume-based component budget — bare hull (flat optimum at
  fineness 4.6–5.5, plus hull-finish and Reynolds penalties) + tail
  (fin-area scaled) + gondola (frontal-area scaled) — following the
  Skyship-500 build-up in Ch.3.
- **Speed:** propeller thrust power balances drag; cruise speed is capped by the
  power-limited maximum. Disc loading and the Froude ideal-efficiency ceiling
  are reported, and propeller efficiency above the 65–70% book cruise ceiling
  is warned as optimistic.
- **Range:** usable energy ÷ (shaft power + electrical load) gives endurance;
  for fuel-cell designs endurance is also capped by the buoyancy fuel budget
  (max takeoff heaviness + max landing lightness − superheat swing, Ch.13),
  because burned hydrogen lightens the ship. Battery mass does not burn off.
- **Stability:** separate static (fin restoring vs hull Munk moment), damping, and
  control-power scores from the fin index, with apparent (added) mass of the
  displaced air reported alongside physical mass. Hover control needs
  vectored thrust; fins alone give none.
- **Structure:** thin-wall hoop and bending stress against envelope tensile
  strength, reported as a margin.
- **Safety:** gas choice, safety systems, structural margin, stability
  sub-scores, ballonet margin vs required, engine redundancy, altitude
  margin, and UV resistance. Mission winds above 12.9 m/s (25 kt) fail
  ground handling.
- **Cost:** envelope, frame, fins, propulsion, energy, systems, and gas.

These are deliberately simple, transparent relations intended to make trade-offs
legible. They are not validated against flight data.

## Scoring

Axis scores are 0–100. Overall weights:

| Axis | Weight |
| --- | ---: |
| Payload | 20% |
| Range | 20% |
| Speed | 15% |
| Transport efficiency | 15% |
| Stability | 10% |
| Safety | 10% |
| Cost | 10% |

Overall grade: A ≥ 90, B ≥ 80, C ≥ 70, D ≥ 60, otherwise F.

Mission score uses delivered payload, achieved ground range, ground speed,
safety, and budget. Stars: 5 ≥ 90, 4 ≥ 75, 3 ≥ 60, 2 ≥ 45, otherwise 1; failed
missions earn 0.

## Historical data

Nine reference airships are included: LZ 127, LZ 129, LZ 130, R.101, USS Akron,
USS Macon, R.34, Zeppelin NT, and Goodyear GZ-20. Figures are rounded public
specifications from Wikipedia, Airships.net, manufacturer material, and U.S. Navy
records, as noted per row in `src/data.ts` and in the Compare screen. Payload
definitions vary by source, so treat close values as approximate.

## Known limitations

- No 6-DOF flight dynamics or gust model; superheat is a single swing
  reserve, not a diurnal thermal simulation; no detailed propulsive
  (part-power SFC curves, propeller charts) or aero coefficients beyond the
  reduced-order relations above.
- No structural FEA; envelope stress is a thin-wall estimate.
- Historical values are approximate and mix useful lift with payload.
- Local saves are per browser profile and can be lost if site data is cleared.
- The production bundle is currently a single ~720 kB chunk; code-splitting is a
  future improvement.
