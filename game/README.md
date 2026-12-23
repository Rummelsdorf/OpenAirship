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
npm test         # physics, flight, world, wind, scoring, mission, instrument, shader, canopy and 3D-model tests (143)
npm run build    # production build in game/dist
```

Requires Node 20+ (developed on Node 24).

Screens can be linked directly with `#hangar`, `#tunnel`, `#flight`, `#missions`,
`#compare`, and `#help`.

## What is in the MVP

- **Hangar:** 20+ design levers across envelope, structure, fins, propulsion
  (including electrical load and a vectored-thrust toggle), energy, payload,
  and safety systems. Live mass, lift, drag, range, cost, and scorecard, plus
  pressure height (ballonet margin) and the buoyancy fuel budget
  (heaviness + lightness − superheat swing).
- **Wind tunnel:** adjustable test speed with animated flow particles, plus
  drag recomputed at test speed (hull Reynolds factor varies with test
  speed; hull/tail/gondola breakdown), shaft power, Reynolds number and its
  drag factor, disc loading with the Froude efficiency ceiling, apparent
  (added) mass, and expansion-ceiling readouts.
- **Flight:** fly the current design over a deterministic procedural world
  (an island fading into open ocean beyond the play area, with coast, mountains, valleys, lakes, streams, an opaque vertex-coloured forest canopy with non-repeating natural greens and procedural world-space crown-relief bump mapping, layered clouds, distance haze that thins with altitude, and fine ground bump detail that only appears near the surface)
  with a 6-DOF-lite model: buoyancy and added mass, Munk moment, tail fins,
  vectored thrust, reversible propellers (35% reverse for docking), ballast
  and gas venting, and gusts, with a helm-style rudder that holds its setting
  like the throttle, visible wind streaks and a wind-direction arrow. Levels start on final approach 320 m short of the mast, calm
  (Level 1 under 1 m/s), and each successful mooring unlocks the next level
  with 1 m/s more wind; the first visit runs an introduction explaining every
  control while the autopilot demonstrates the mooring. Ground crashes (contact above 6 m/s against terrain or water,
  sampled under nose, centre and tail) fail the level. A flight recorder
  keeps a capped event log and state trace (position, attitude, angular
  rates, controls), flags runaway spins and non-finite states, shows the
  latest events in the console, and exports everything as JSON (L or
  Download log) for debugging. Chase, free-orbit,
  orbital, and cockpit cameras
  (buttons below the view, or C) - the cockpit view adds an analog instrument
  panel below the viewport: three-scale ground speed (m/s, km/h, mph), airspeed, altimeter,
  attitude, heading and vertical speed with damped needles; the airport has a hangar scaled to the ship
  and a mooring tower for docking practice (capture when the nose is close
  and slow). A mooring demo hands control to the autopilot, and a model
  picker flies any saved design. Photo mode (P)
  captures a supersampled PNG plus a shot descriptor JSON (world seed,
  flight state, camera pose); `tools/render_gallery.sh` re-renders every
  descriptor offline with Blender (see `tools/README.md`). Keyboard controls
  only for now.
- **Missions:** four contracts with payload, range, altitude, headwind, crew, and
  budget requirements. Success also requires the 20% lift-margin target,
  altitude margin, structural margin, stability, volume limits, energy, the
  buoyancy fuel budget, and winds at or below the 12.9 m/s (25 kt)
  ground-handling limit — all evaluated at mission altitude. Results include
  pass/fail, stars, flight time, energy, and delivered payload.
- **Compare:** nine historical airships with a normalized comparison against the
  current design.
- **Flight manual:** controls, scoring weights, and model limits.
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
    flight.ts               6-DOF-lite flight dynamics (buoyancy, added mass, fins, gusts)
    world.ts                deterministic procedural world (terrain, water, forests, cloud layers)
    types.ts                shared types
    format.ts               display formatting
    components/             sliders, selects, toggles, telemetry primitives
    screens/                hangar, wind tunnel, flight, missions, compare, help (flight manual)
    three/                  procedural airship model and Three.js viewport
  tools/                    offline render pipeline for photo-mode descriptors
                            (export-shot.mjs, render_shot.py, render_gallery.sh)
  tests/physics.test.ts     reduced-order physics, scoring, and mission tests (43)
  tests/flight.test.ts      6-DOF-lite flight dynamics tests (37)
  tests/world.test.ts       procedural world determinism/terrain/ocean/tint/blending/canopy/cloud tests (28)
  tests/canopy.test.ts      opaque canopy geometry, material, procedural bump and colour tests (4)
  tests/windstreaks.test.ts wind-streak flow visualisation tests (3)
  tests/model.test.ts       procedural 3D model dimensions/centring/mounting tests (4)
  tests/flightLog.test.ts    flight-recorder sampling/event-log tests (4)
  tests/instruments.test.ts cockpit instrument scales, dial angles, altimeter pointers, VSI angle (17)
  GAME.md                   agent instructions + roadmap to an engineering dashboard
```

## Model summary

- **Atmosphere:** ISA layers from sea level through 20 km, with the third
  (warming) layer above 20 km; the expansion-ceiling search runs to 40 km.
- **Geometry:** prolate spheroid, `V = (π/6) L D²`, with `L = fineness × D`.
- **Buoyancy:** displaced-air mass minus gas mass; gas expands with altitude until
  the envelope is full. Gas purity mixes the lifting gas with air, so net
  lift scales linearly with purity (97.5% helium costs ~2.5% lift). Ballonets
  reserve volume for expansion, sized by the
  fraction required for a pressure height 300 m above cruise
  (`1 − ρ(h)/ρ₀`, Khoury & Gillett Ch.2/8/13).
- **Mass:** envelope area × areal density, frame factor × structure density,
  fins, engines and propellers (+5% if thrust-vectored), energy storage,
  systems, crew (100 kg/person heuristic), ballast, and payload.
- **Drag:** volume-based component budget — bare hull (flat optimum at
  fineness 4.6–5.5, plus hull-finish and Reynolds penalties) + tail
  (fin-area scaled) + gondola (frontal-area scaled) + attached engine cars
  (interference, per car) — following the
  Skyship-500 build-up in Ch.3 and the 1930 R 100 resistance split.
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
  vectored thrust; fins alone give none at hover. At cruise speed a
  non-vectored design instead gets a small aerodynamic lightness allowance
  (1% of net cruise lift at 30 m/s, scaling with speed squared) and a
  ×0.55 control-power heuristic penalty — see coefficients below.
- **Structure:** reported margin is the minimum of (a) thin-wall hoop and
  bending stress against envelope tensile strength and (b) a frame margin
  from structure-material yield strength (heuristic divisor, below).
- **Safety:** gas choice, safety systems, structural margin, overall
  stability score, ballonet margin vs required, engine redundancy, altitude
  margin, and UV resistance. Mission winds above 12.9 m/s (25 kt) fail
  ground handling.
- **Cost:** envelope, frame, fins, propulsion, energy, systems, and gas.
- **Flight dynamics (6-DOF-lite, core only so far):** buoyancy vs weight with
  gas expansion, apparent (added) mass and inertia, axial + distributed
  transverse hull drag, Munk moment, tail fins with the ~0.3 rad flap-stall
  cap, vectored thrust on the actuator-disc model, ballast release and gas
  venting, and deterministic gust harmonics. State is plain data for
  deterministic replay and photo-mode shot descriptors.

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
| P3 | Aero v2: Munk-vs-tail fin sizing, power-curve chart; at-speed Reynolds in tunnel done (T1.3/T2.2) | planned |
| P4 | Stability/control v2: pendulum estimate, vector-angle lever, flap-stall test, free-ballooning event (T2.4) | planned |
| P5 | Propulsion/energy v2: sourced propeller maps, part-power curves, modern solar sizing, water recovery (T3.1) | planned |
| P6 | Structure/materials v2: kink-pressure & load-case checks, catalogue sync (T2.1/T4.5) | planned |
| P7 | Missions v2: separate handling vs en-route wind, weather scenarios, T-item gates (T3.5) | planned |
| P8 | Validation: historical-ship backtest through the same physics, residuals, uncertainty (T2.2/T4.4) | planned |
| P9 | Exploration/export: carpet plots, constrained search, JSON/report export, shareable designs (Ch.18) | planned |
| P10 | Gated advanced: 6-DOF-lite, CFD import, hybrid-lift/stratospheric-regime modes — human decision first (scope is flexible per design declaration; no Scope-A/B split, see `GAME.md`) | gated |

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

Mission score uses payload and ground-range **headroom** (payload saturates
at 2× the requirement, range at 1.5×), ground speed, safety, and budget.
Stars: 5 ≥ 90, 4 ≥ 75, 3 ≥ 60, 2 ≥ 45, otherwise 1; failed missions earn 0.

Scores are heuristic game aids, not engineering pass/fail criteria: mission
success and design warnings come from the physics gates above, regardless of
grade.

## Model coefficients and heuristics

Labelled reduced-order coefficients used in `src/physics.ts` (book-anchored
where noted in code comments; the rest are game heuristics with **no direct
book rule**, per GAME.md provenance rules):

- Mass: envelope ×1.15 (seams/fittings allowance); engines 2.2 kg/kW,
  propellers 1.2·D² kg each; vectored thrust +5% propulsion mass (Ch.10);
  ballast 2% of sea-level net lift; crew 100 kg/person.
- Gas: purity mixes lifting gas with air at the same density (impurity air),
  so `rho_mix = purity·rho_gas + (1−purity)·rho_air`; net lift is linear in
  purity.
- Power/energy: available shaft power 95% of nameplate; usable energy 90%
  of stored energy.
- Drag: finish penalties +0.008 (rough) / +0.003 (standard) CdVol; tail
  0.0051·(finIndex/0.14); gondola frontal Cd 0.18 on a 0.32·D-wide gondola;
  engine-car interference 6% of hull drag per car (low end of the 6–10%
  measured on 1929–31 rigids, NEWRESEARCH.md §5).
- Speed/stability: cruise capped at 95% of power-limited maximum;
  non-vectored control power ×0.55; non-vectored aero lightness 1% of net
  cruise lift at 30 m/s, ∝ (v/30)².
- Structure: envelope thickness = areal density ÷ 1400 kg/m³; combined
  stress ×1.5; envelope margin ÷2 safety; frame margin = yield strength ÷
  stress ÷ 10 (load-concentration + safety heuristic); reported margin is
  the minimum of the two.
- Safety deductions: gas penalty, −20 no safety systems, −20 structural
  margin <1.2, −15 stability <50, −10 ballonet shortfall, −10 single
  engine, −15 altitude margin shortfall, −10 UV resistance <0.5.
- Cost: propulsion $350/kW; energy $180/kg (battery) / $250/kg (fuel cell);
  systems $200/kg; plus per-material envelope/structure/fin/gas rates.
- Score normalisers: payload vs 15% of net cruise lift, range vs 4,000 km,
  speed vs 40 m/s, efficiency payload·range vs 20M kg·km; cost score vs
  1.25× the $12M reference budget.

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

- The flight screen is a reduced-order 6-DOF-lite sandbox, not a validated
  flight model. Photo descriptors can be re-rendered offline with Blender
  (`tools/render_gallery.sh`), but the result is a higher-quality stylised
  render, not photorealistic; superheat is a single swing reserve, not a
  diurnal thermal simulation; no detailed propulsive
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
  winds are Phase 7); handling-crew numbers are a sourced-data gap. Contract
  crew is enforced as a minimum aboard crew; no handling-crew sizing model.
- Envelope areal densities are bare-laminate values, not installed totals
  (seams, coatings, fittings add mass — finished laminates in
  `../materials_catalogue/README.md` run higher). Catalogue sync is Phase 6.
- Historical volumes cannot all be reproduced from length×diameter spheroid
  geometry (published L, D, V are mutually inconsistent under that model);
  the 3D model uses volume+fineness only. Backtest is Phase 8.
- No trade charts/sweeps, constrained optimisation, or design export yet
  (Phase 9); no CFD import or 6-DOF-lite sim (Phase 10, gated).
- Historical values are approximate and mix useful lift with payload.
- Local saves are per browser profile and can be lost if site data is cleared.
- The production bundle is currently a single ~0.71 MB JS chunk;
  code-splitting is roadmap Phase 0.
