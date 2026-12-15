# Open Airship Lab

A browser-based airship design sandbox. Build a lighter-than-air vehicle, test it
in a wind tunnel, fly contracts, and rate it against historical airships.

The project is a playable companion to the engineering notes in the repository
root. It is **not** a certified design tool and does not replace CFD, structural
analysis, or flight test.

> **Agents:** read [`GAME.md`](GAME.md) before changing the game — it defines
> how to work here and the step-by-step roadmap to a preliminary-design
> engineering dashboard. This README is the user-facing summary of the same
> baseline and roadmap; keep the two in sync (see GAME.md §6, definition of
> done).

## Run it

```bash
cd game
npm install
npm run dev      # http://127.0.0.1:5173
npm test         # physics, scoring, mission, and 3D-model tests (29)
npm run build    # production build in game/dist
```

Requires Node 20+ (developed on Node 24).

Screens can be linked directly with `#hangar`, `#tunnel`, `#missions`,
`#compare`, and `#help`.

## What is in the MVP

- **Hangar:** 20+ design levers across envelope, structure, fins, propulsion
  (including electrical load and a vectored-thrust toggle), energy, payload,
  and safety systems. Live mass, lift, drag, range, cost, and scorecard, plus
  pressure height (ballonet margin) and the buoyancy fuel budget
  (heaviness + lightness − superheat swing).
- **Wind tunnel:** adjustable test speed with animated flow particles, plus
  drag (hull/tail/gondola breakdown), shaft power, Reynolds number and its
  drag factor, disc loading with the Froude efficiency ceiling, apparent
  (added) mass, and expansion-ceiling readouts.
- **Missions:** four contracts with payload, range, altitude, headwind, crew, and
  budget requirements. Success also requires altitude margin, structural
  margin, stability, energy, the buoyancy fuel budget, and winds at or below
  the 12.9 m/s (25 kt) ground-handling limit. Results include pass/fail,
  stars, flight time, energy, and delivered payload.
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
  tests/physics.test.ts     reduced-order physics, scoring, and mission tests (27)
  tests/model.test.ts       procedural 3D model dimensions/centring tests (2)
  GAME.md                   agent instructions + roadmap to an engineering dashboard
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
legible. They are not validated against flight data. Terms and symbols follow
[`../NOMENCLATURE.md`](../NOMENCLATURE.md); relations are traced to Khoury &
Gillett, *Airship Technology* (1999), as extracted in
[`../library/Airship_Technology.md`](../library/Airship_Technology.md).

## Direction: toward an engineering dashboard

The long-term goal (see [`GAME.md`](GAME.md) for the authoritative, step-by-step
plan) is a preliminary-design dashboard: mass-closed designs, decomposable
numbers, trade/sensitivity plots, stress scenarios, validation against
historical airships, and exportable design reports — still playable, still
local-only, still reduced-order.

Roadmap phases (GAME.md §5; `T…` = `../checklist.md` item):

| Phase | Work | Status |
|---|---|---:|
| P0 | Foundation hygiene (bundle splitting, save-schema versioning) | next |
| P1 | Bottom-up mass budget, contingency (+30% growth case), CG/CB + counterweight (T1.6) | next |
| P2 | Aerostatics completion: lift-vs-altitude chart, helium purity, off-ISA days, superheat timeline, permeation ageing (T1.5/T2.6) | planned |
| P3 | Aero v2: Munk-vs-tail fin sizing, drag polar/power curves, at-speed Reynolds in tunnel (T1.3/T2.2) | planned |
| P4 | Stability/control v2: pendulum estimate, vector-angle lever, flap-stall test, free-ballooning event (T2.4) | planned |
| P5 | Propulsion/energy v2: sourced propeller maps, part-power curves, modern solar sizing, water recovery (T3.1) | planned |
| P6 | Structure/materials v2: kink-pressure & load-case checks, catalogue sync (T2.1/T4.5) | planned |
| P7 | Missions v2: separate handling vs en-route wind, weather scenarios, T-item gates (T3.5) | planned |
| P8 | Validation: historical-ship backtest through the same physics, residuals, uncertainty (T2.2/T4.4) | planned |
| P9 | Exploration/export: carpet plots, constrained search, JSON/report export, shareable designs (Ch.18) | planned |
| P10 | Gated advanced: 6-DOF-lite, CFD import, hybrid/Scope-B — human decision first | gated |

Terminology collisions to respect when reading the model (GAME.md §2,
`../NOMENCLATURE.md` §6): book "gross lift" is this game's `(ρa−ρg)V` term;
"L/D" here means fineness ratio unless "lift-to-drag" is written.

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

Scores are heuristic game aids, not engineering pass/fail criteria: mission
success and design warnings come from the physics gates above, regardless of
grade.

## Historical data

Nine reference airships are included: LZ 127, LZ 129, LZ 130, R.101, USS Akron,
USS Macon, R.34, Zeppelin NT, and Goodyear GZ-20. Figures are rounded public
specifications from Wikipedia, Airships.net, manufacturer material, and U.S. Navy
records, as noted per row in `src/data.ts` and in the Compare screen. Payload
definitions vary by source, so treat close values as approximate. These
figures are **not yet backtested** through the game physics — that validation
dashboard is roadmap Phase 8 (GAME.md §5) — so do not read agreement between
the Compare bars and predicted range/speed as validation.

## Known limitations

- No 6-DOF flight dynamics or gust model; superheat is a single swing
  reserve, not a diurnal thermal simulation; no detailed propulsive
  (part-power SFC curves, propeller charts) or aero coefficients beyond the
  reduced-order relations above.
- No structural FEA; envelope stress is a thin-wall estimate, and the
  kink-pressure/load-case checks are roadmap Phase 6.
- Mass budget is aggregated, not yet shown bottom-up with contingency and
  CG/CB margins (Phase 1); envelope `permeability` data exists in
  `src/data.ts` but is not yet used for helium-loss ageing (Phase 2).
- Fin sizing still uses the labelled `finIndex` heuristic (no book sizing
  rule exists — see `../library/Airship_Technology.md` §13); Munk-vs-tail
  sizing is Phase 3. Heaviness/lightness authority and added-mass factors
  are labelled reduced-order heuristics built from book anchors.
- Mission wind doubles as the handling-wind proxy (separate surface/en-route
  winds are Phase 7); handling-crew numbers are a sourced-data gap.
- No trade charts/sweeps, constrained optimisation, or design export yet
  (Phase 9); no CFD import or 6-DOF-lite sim (Phase 10, gated).
- Historical values are approximate and mix useful lift with payload.
- Local saves are per browser profile and can be lost if site data is cleared.
- The production bundle is currently a single ~0.71 MB JS chunk;
  code-splitting is roadmap Phase 0.
