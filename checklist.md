# Checklist: Airship Design QC Hook — for Agents, All Sizes, and the Design Game

**Project:** New atmospheric airship (dirigible), any size from indoor micro
to gigantic/stratospheric
**Status:** Concept/planning phase (repo-wide); this checklist is the
quality-control (QC) hook every design must pass, whatever its size.
**Revision:** 2026-12-16 — rewritten as a scale-agnostic agent QC hook.
Supersedes the 2026-12-07 phased task list (legacy T-IDs preserved in §12).
**Sources:** `NOMENCLATURE.md`;
`library/Airship_Technology.md` (Khoury & Gillett 1999 extraction);
`airship-equation.md`; `materials_catalogue/README.md`; `game/GAME.md`.

---

## 1. Overview

### 1.1 Scope and design-point declaration (do this first, per design)

Every design — real, paper, or in the game (`game/`, Open Airship Lab) —
must **declare one primary design point** before any QC gate is scored.
Do not mix design points in one mass/energy budget.

Declare, in writing, with values:

1. **Size class** (repo working tags only — *not* regulatory categories;
   the certifying authority's class by mass/crew/use governs the real
   vehicle):
   - `XS` micro/indoor/RC/toy — envelope volume < 100 m³
   - `S` small — 100–5,000 m³
   - `M` medium — 5,000–50,000 m³
   - `L` large — 50,000–200,000 m³
   - `XL` gigantic — > 200,000 m³
2. **Altitude class:** `ALT-0` indoor/low (< ~300 m), `ALT-1` conventional
   troposphere (~0.3–6 km), `ALT-2` high/stratospheric (> ~6 km; needs an
   explicit superpressure-or-venting strategy — a sealed sea-level envelope
   cannot span a ~65:1 expansion to 30 km).
3. **Crewed / uncrewed / tethered-only**, cargo/passenger/none, and
   pressurized gondola yes/no.
4. **Archetype:** *Conventional* (ALT-1, buoyancy-primary, fins +
   vectored thrust — the former “Scope A”), *Stratospheric/HAPS*
   (ALT-2, low speed, long endurance, solar/battery night budget — the
   former “Scope B”), or *Micro/indoor* (ALT-0). A design may note
   secondary archetypes for later variants, but gates are scored against
   the declared primary only.
5. **Structural type:** rigid / semi-rigid / non-rigid (`NOMENCLATURE.md`).
6. **Lift gas & primary energy:** helium baseline; hydrogen only with a
   safety case; hot air only for ALT-0/low-altitude cases. “Hybrid” must
   state which axis is hybrid: lift augmentation, fuel, or energy store.

> Historical correction retained (2026-12-07 plausibility review): the
> once-implied combination “30 km + 500 kg payload + 50 m/s + 2,000 km”
> describes a stratospheric platform, not a conventional airship. At 30 km
> air density is ~1.5 % of sea level, aero surfaces are weak, and the
> envelope needs ~65:1 expansion or venting. “Sea trials” do not exist for
> airships (tethered/ground/flight tests instead); rapid decompression
> applies only to a pressurized gondola; ICAO does not certify — the
> national authority (FAA, EASA, …) does.

### 1.2 Conventions (binding on all designs and the game)

- “L/D” means **fineness ratio** (length/diameter) unless explicitly
  written “lift-to-drag”. Buoyancy, not aerodynamic lift, is primary
  unless a powered-lift (dynastat/rotastat) archetype is declared.
- SI units: kg, m (altitude AMSL), m/s, m³, Pa, kW. Symbols per
  `NOMENCLATURE.md` — note its §6 collisions (book “gross lift” =
  `(ρa−ρg)V` before structure; `W₀` ≠ MEW/BEW).
- **Lift margin policy:** repo default **20 % minimum, 25 % design target**
  (net lift ÷ total mass, checked at cruise *and* maximum altitude).
  A different margin is allowed only if declared in §1.1 with a reason —
  it is a policy, not a law of nature, and micro/indoor designs may
  justify smaller margins with test evidence.
- **Evidence levels** (scale rigor with consequence — crew, size, public
  exposure — not with enthusiasm):
  - `E0` assertion/inherited assumption — never sufficient alone.
  - `E1` calculation or reduced-order simulation with inputs stated.
  - `E2` higher-fidelity analysis (FEA/CFD/6-DOF) **or** component/
    scaled-model test, independently checked.
  - `E3` full-scale test/flight data or certification-grade evidence.
  Minimums: `XS/S` uncrewed may pass most gates at E1–E2; crewed `M+`
  gates need E2+; `L/XL` or ALT-2 crewed gates need E2 with independent
  review and an authority-engagement plan (E3 for flight release).
- **Game applicability:** `[game: …]` tags name the live implementation
  (`evaluateDesign`/`simulateMission` in `game/src/physics.ts`, screens,
  warnings, tests). “Game: not yet” means the check is real-world-only
  today; the roadmap to add it is `game/GAME.md` (phase in brackets).

### 1.3 How an agent uses this hook (gate protocol)

1. Copy the sign-off template (§13) for the design. One template per
   design point — a game design, OA-01, and RL 01 each get their own.
2. For every QC item mark **Pass / Fail / N/A** with evidence:
   - **Pass** requires evidence at the item's minimum level, recorded
     (calculation sheet, simulation log, test report, game metrics
     screenshot/export, commit hash).
   - **N/A** requires a one-line justification tied to the §1.1
     declaration (e.g. “no ballonet — rigid gas cells, QC-4.02”).
   - **Fail** blocks any “design complete”, “validated”, or certification
     language for that design. Report the failure; never tune physics,
     masses, or scores to hide it.
3. Gates are sequential: do not claim a later gate while an earlier gate
   has unwaived Fails. Waivers need a named risk acceptance (who, why,
   expiry) in the sign-off — an agent cannot self-waive a safety gate.
4. Update this file only via a reviewed change (§11); per-design results
   live in the design's own sign-off/report, not by ticking boxes here
   for a fleet of hypothetical vehicles.

---

## 2. Gate map

| Gate | Name | Question it answers | Legacy |
|---|---|---|---|
| G0 | Mission & scope | What exactly is this vehicle, and what must it never be confused with? | T1.0–T1.2 |
| G1 | Buoyancy & mass | Does it lift its (honest) weight, at altitude, with margin? | T1.5–T1.6, T2.3 |
| G2 | Aero, stability & control | Does it fly where pointed, slowly and in gusts, at every size? | T1.3, T2.2, T2.4–T2.5, T2.7 |
| G3 | Propulsion, energy & thermal | Can it go, stay, and come back — incl. night, heat, and burn-off? | T1.2, T3.1, T3.6 |
| G4 | Structure, envelope & materials | Will the hull hold shape, pressure, and weather for its life? | T1.4, T2.1, T2.6, T4.5 |
| G5 | Systems, safety & operations | When something fails, disagrees, or blows — what happens next? | T3.2–T3.5, T6.x |
| G6 | Verification, build & release | Is the evidence real, reproducible, and (for the game) tested? | T4.x, T5.x, T6.x, §11 |

Size/altitude tags per item: `ALL` = every design; otherwise the listed
classes. “Game” column = where the game implements (or must implement,
per GAME.md phase) the check.

---

## 3. G0 — Mission & scope

- [ ] **QC-0.01 Design-point declaration complete** (§1.1: size/altitude
  class, crewed?, structure, lift gas, energy, archetype).
  *Applies:* ALL. *Evidence:* E0 declaration signed by designer.
  *Game:* Hangar design name + lever ranges imply the point; export/report
  must print the declaration (GAME P9). Legacy T1.0/T1.1.
- [ ] **QC-0.02 Mission brief quantified:** payload *capability* (mass
  **and** volume), range/endurance with reserve, cruise/max altitude,
  cruise speed, operating bases, weather limits, availability target.
  Numbers must be mutually consistent at altitude (no 30 km + fast +
  heavy mash-ups — §1.1). *Applies:* ALL (XS: endurance = minutes,
  weather = indoor air currents). *Evidence:* E1 mass/energy closure
  preview. *Game:* Missions contracts + Hangar cruise settings are the
  playable form. Legacy T1.1.
- [ ] **QC-0.03 Regulatory path named:** authority, vehicle category by
  *their* rules (not repo size tags), crewed/uncrewed basis, expected
  special conditions. *Applies:* ALL real designs; XS toys state the
  applicable model-aircraft/indoor rules instead. *Evidence:* E1
  (pre-application plan). *Game:* N/A beyond Help disclaimer (“not a
  certification tool”). Legacy T1.0/T5.5.
- [ ] **QC-0.04 ConOps covers the whole sortie:** launch/handling,
  climb/cruise, loiter, descent, landing, turnaround/refill, storage —
  including who/what is present at each phase. *Applies:* ALL.
  *Evidence:* E0/E1 procedure sketch. *Game:* Missions cover cruise
  only; handling phases are GAME P7. Legacy T1.0/T3.5/T6.2.
- [ ] **QC-0.05 Rejected alternatives recorded:** lift gas, structure
  type, archetype, and propulsion choices considered and rejected, with
  one-line reasons (prevents silent re-litigation and scope drift).
  *Applies:* ALL. *Game:* Help/README trade notes are the current form.

**Gate G0 pass rule:** QC-0.01–0.03 Pass (or justified N/A for pure
game/paper concepts, stating “not for construction”).

---

## 4. G1 — Buoyancy & mass

- [ ] **QC-1.01 Lift computed at altitude, not sea level:** net lift
  `V(ρa−ρg)` with ISA/off-ISA density at cruise *and* max altitude,
  gas temperature/superheat stated (AT §3.2–3.3). *Applies:* ALL.
  *Evidence:* E1 calc. *Game:* `netLiftCruise`, `netLiftSea`,
  `pressureHeight` in Hangar/Tunnel. Legacy T1.5/T2.3.
- [ ] **QC-1.02 Lift margin policy met:** margin (§1.2 default 1.20×
  min / 1.25× target) at cruise and max altitude, *including*
  contingency. *Applies:* ALL (documented deviation allowed per §1.2).
  *Game:* `liftMargin`, `passesLift`. Legacy T1.5/T2.3.
- [ ] **QC-1.03 Bottom-up mass budget closes:** every line (envelope,
  frame/fins, gondola, propulsion, energy, systems, ballast, crew,
  payload, contingency) has a value, basis, and owner; total ≤ net
  lift ÷ margin at max altitude. Statistical regressions alone do not
  pass — Ch.9 gives component allowances, not sizing formulas (AT §8.3).
  *Applies:* ALL. *Evidence:* E1 budget table (template in §13 below).
  *Game:* aggregated now; bottom-up table is GAME P1. Legacy T1.6.
- [ ] **QC-1.04 Contingency & growth honesty:** explicit contingency
  (repo default ≥20 % of estimated masses) **and** a sensitivity case
  at +30 % empty-weight growth (observed builder pitfall, AT §6.3) —
  design must state what breaks first. *Applies:* ALL. *Game:* not yet
  (GAME P1). Legacy T1.6.
- [ ] **QC-1.05 Gas purity & ageing accounted:** purity-corrected gas
  density (`ρg = k·0.169+(1−k)·1.225` for He); permeation loss over
  service interval vs lift budget; refill/purity spec.
  *Applies:* S+ (XS: leak check suffices). *Evidence:* E1/E2.
  *Game:* `permeability` data exists but is unused — GAME P2.
  Legacy T4.5/T5.6 (partially).
- [ ] **QC-1.06 Pressure height & ballonet sizing:** for non-rigid/
  semi-rigid, ballonet fraction `f ≈ 1−ρ(h_PH)/ρ₀` sized for
  `h_PH ≥ cruise + margin` (repo/game default +300 m; AT Ch.13 used
  +305 m), with venting/lift-loss allowance above PH and descent
  ballonet-reserve check. Rigid designs: gas-cell expansion/compression
  case instead. *Applies:* ALL non-rigid (S+); XS may use fixed-volume
  with stated altitude ceiling. *Game:* `requiredBallonetFraction`,
  `ballonetMarginFraction`, warnings. Legacy T1.5/T2.6.
- [ ] **QC-1.07 Weight & balance:** CG range defined and inside limits
  across fuel/ballast/payload states; CB-vs-CG vertical separation
  stated; counterweight allowance ≤ ~2.5 % of gas lift budgeted or
  CG-adjustment provision exists (AT Ch.9). *Applies:* ALL.
  *Evidence:* E1. *Game:* not yet (GAME P1/P4). Legacy T1.6/T2.4.
- [ ] **QC-1.08 Variable-mass buoyancy plan:** fuel burn, payload
  exchange, rain, and superheat swing are budgeted against ballast/
  venting/vectored thrust; usable fuel ≤ heaviness + lightness − swing
  reserve (AT Ch.13 equation). *Applies:* ALL with consumable fuel or
  outdoor ops. *Game:* `buoyancyFuelBudgetKg` et al., battery exempt.
  Legacy T2.6/T3.1 (partially).

**Gate G1 pass rule:** QC-1.01–1.04 and 1.06 Pass. A design that only
closes at sea level has not passed G1.

---

## 5. G2 — Aero, stability & control

- [ ] **QC-2.01 Geometry defined & consistent:** length, diameter,
  fineness ratio, volume, wetted/frontal/reference areas, fin areas —
  one geometry source feeding mass, aero, and CAD/game model alike
  (no divergent copies). *Applies:* ALL. *Game:* `hullGeometry`
  (prolate spheroid) drives metrics + 3D view. Legacy T1.3/T4.1.
- [ ] **QC-2.02 Drag budget decomposed:** volume-based `CdVol` split
  hull/fins/gondola/propulsion with reference areas stated; repo
  starting target `CdVol ≤ 0.05` (system, not bare hull) or a justified
  target; fineness in/near the flat optimum 4.6–5.5 or the penalty
  accepted explicitly. *Applies:* ALL; XS at low Re must state the
  Reynolds penalty instead of copying large-ship Cd (AT §4.1).
  *Game:* component budget + Re factor; tunnel polar is GAME P3.
  Legacy T1.3/T2.2/T2.5.
- [ ] **QC-2.03 Stability sense correct:** bare-hull Munk instability
  countered by fins (weathercock/pitch), pendular CB-above-CG where
  applicable; static/damping/control treated as three different
  qualities (a big fin, a damped mode, and control power are not the
  same thing). *Applies:* ALL free-flying. *Game:*
  `static/damping/controlPowerScore`. Legacy T2.4.
- [ ] **QC-2.04 Fin sizing traceable:** fin area derived from
  tail-vs-Munk balance + damping need (AT §4.3 method family), or a
  labelled heuristic with its limits stated. Undersized-for-weathercock
  + rudder correction is a legitimate configuration — if declared.
  *Applies:* ALL. *Game:* `finIndex` heuristic today (GAME P3).
  Legacy T2.4.
- [ ] **QC-2.05 Control authority at the edges:** sufficient pitch/yaw/
  heave authority at max altitude (low density), in crosswind/gust,
  and at hover/low speed — where aero surfaces fade, vectored thrust
  and/or differential thrust must carry it (declared vector ranges,
  e.g. +70°/−45° or +120°/−90°). No-hover-control designs must state
  their minimum controllable speed. *Applies:* ALL. *Evidence:* E1+
  (E2 scaled test for L+). *Game:* vectored-thrust toggle + control
  score; angle lever/free-balloon event are GAME P4. Legacy T2.4.
- [ ] **QC-2.06 Apparent mass included:** flight-dynamic/gust response
  uses physical + added mass (transverse added mass is comparable to
  displaced-air mass; omitting it overstates agility ~2×, AT §4.3).
  *Applies:* ALL analyses claiming handling qualities. *Game:*
  apparent-mass metrics reported (response sim is GAME P10).
- [ ] **QC-2.07 Gust, aeroelastic & interference cases:** fin flutter,
  fin–hull interference, hull/tail download in manoeuvres, and gust
  loads checked at size-appropriate fidelity. *Applies:* M+ (XS: tether/
  indoor check). *Evidence:* E1 (XS) → E2 (L/XL). *Game:* not yet.
  Legacy T2.2/T2.7.
- [ ] **QC-2.08 Surface finish & protuberances specified:** roughness,
  seams, gondola/propulsion installations have drag allowances, not
  just shapes. *Applies:* S+. *Game:* hull-finish selector + gondola
  frontal-area term. Legacy T2.5.

**Gate G2 pass rule:** QC-2.01–2.05 Pass at the §1.2 evidence level for
the size/crew class.

---

## 6. G3 — Propulsion, energy & thermal

- [ ] **QC-3.01 Propulsor sizing by disc loading:** thrust/power from
  actuator-disc reasoning (low disc loading = large/slow/efficient);
  chosen propeller must not claim efficiency above its Froude ideal at
  cruise; prop diameter/count/placement (incl. stern-ingestion claims)
  stated with wake/velocity assumptions. *Applies:* ALL powered.
  *Game:* `discLoadingNPerM2`, `froudeEfficiency`, warnings; sourced
  `C_T/C_P/J` maps are GAME P5 (book has none — AT §13). Legacy T1.2/T3.1.
- [ ] **QC-3.02 Cruise point at the efficient point:** engine/propeller
  sized so cruise sits near the SFC/power optimum, not at max power
  (airships cruise <20 % of top power; catalogue MCP SFC misleads,
  turbines degrade worst, AT §6.3). *Applies:* S+ powered. *Game:*
  part-power curves not yet (GAME P5) — ηp warning is the interim hook.
- [ ] **QC-3.03 Energy budget closes over the mission:** propulsion +
  electrical off-take (fans, avionics, payload — can dominate at
  loiter, AT §6.2) + thermal, with reserve; night/cloud storage for
  solar designs sized explicitly (storage mass is usually the driver,
  AT §11 — 1999 cell/battery numbers are [dated], re-source them).
  *Applies:* ALL. *Game:* `totalPowerDrawKw` (shaft + electrical load).
  Legacy T3.1.
- [ ] **QC-3.04 Fuel-burn buoyancy loop closed:** burning fuel lightens
  the ship — trim/ballast/water-recovery (piston/fuel-cell only,
  turbines excluded)/fuel-density tricks stated; He venting is
  emergency-only. *Applies:* ALL fuel-burning. *Game:* buoyancy
  budget cap (QC-1.08); water-recovery toggle is GAME P5. Legacy T3.1.
- [ ] **QC-3.05 Single-failure propulsion case:** loss of largest
  unit (or one engine for twins) still allows controlled descent/
  diversion or a declared free-ballooning procedure (AT §9.3);
  single-engine max speed vs operating wind stated. *Applies:* S+
  (XS: failure = safe descent by design). *Game:* engine-count safety
  penalty; free-balloon event GAME P4. Legacy T3.1/T3.4.
- [ ] **QC-3.06 Thermal cases closed:** superheat day/night swing
  (QC-1.08), gondola/payload temperature limits, battery thermal
  runaway mitigation, cold-soak/icing where relevant. Pressurized-
  gondola rapid-decompression case **only** if pressurized (§3 G5).
  *Applies:* ALL outdoor; XS indoor: battery/motor heat only. *Game:*
  swing reserve only (timeline GAME P2). Legacy T3.6/T2.7 (thermal part).
- [ ] **QC-3.07 Lift-gas safety case proportionate to gas:** He —
  supply/purity/asphyxiation handling; H₂ (lift *or* fuel) — flammability
  case, materials compatibility, venting/fire strategy, authority
  acceptance, *before* performance credit is taken for the ~8 % lift
  gain; hot air — burner/fire/ground handling case. *Applies:* ALL by
  gas chosen. *Game:* H₂ safety warning/penalty (no safety case possible
  in-game — by design). Legacy T1.2/T3.4.

**Gate G3 pass rule:** QC-3.01–3.04 Pass; QC-3.07 Pass for the chosen gas
(H₂ without a case = automatic G3 Fail regardless of performance).

---

## 7. G4 — Structure, envelope & materials

- [ ] **QC-4.01 Structural concept matches size:** rigid/semi-rigid/
  non-rigid choice justified for the size class (pressure-stabilised
  membranes have practical size/speed limits; frames have mass curves;
  gigantic ships meet bending/buckling/hangar limits the scaling law
  hides, `airship-equation.md` §4). *Applies:* ALL. Legacy T1.4/T2.1.
- [ ] **QC-4.02 Pressure rigidity sized:** hoop tension `pD/2`, minimum
  superpressure vs bending/thrust (kink avoidance), nose reinforcement
  vs flight dynamic pressure — labelled reconstruction where the book
  gives no numeric chart (AT §8.2). Differential pressure kept at the
  minimum safe value (envelope mass follows Δp). *Applies:* non-rigid/
  semi-rigid S+. *Game:* frame `pressurePa` thin-wall check exists;
  kink check is GAME P6. Legacy T2.6.
- [ ] **QC-4.03 Stress/buckling/fatigue cases:** limit/ultimate cases
  named (pressure, bending, gust ~0.75 g vert / 0.5 g lateral-longitudinal
  book maxima as starting points, landing, mooring, handling), margins
  vs **allowables** (MMPDS metals, CMH-17 composites, measured
  film/fabric/seam data — never catalogue estimates as allowables).
  *Applies:* ALL (XS: scaled bench/pull tests acceptable).
  *Evidence:* E1 (S) → E2 (M+) → E2+E3 reviews (L/XL).
  *Game:* thin-wall margin only, labelled estimate. Legacy T2.1.
- [ ] **QC-4.04 Envelope material system qualified:** finished laminate
  (film+fabric+coatings+seams+load tapes) areal density, biaxial
  strength, tear behaviour, He permeability, UV/ageing life, seam
  creep — as a *system*, measured (coupon/leak/UV tests scaled to size).
  Uniaxial strength alone fails this item. Aramid tear/stress-
  concentration risk and modern-fibre provenance flagged (AT §7).
  *Applies:* ALL with fabric envelopes. *Game:* catalogue sync +
  permeability use are GAME P6/P2. Legacy T1.4/T4.5.
- [ ] **QC-4.05 Ballonet/pressure hardware proven:** fans/scoops/valves
  sized by volume-change *rate* at max climb/descent (AT §3.4 worked
  example as sanity anchor), relief/venting cases bench-checked,
  ballonet slosh/trim effects stated. *Applies:* non-rigid/semi-rigid.
  *Game:* sizing fraction only. Legacy T2.6/T5.6.
- [ ] **QC-4.06 Lightning, EMI, icing & environment:** protection plan
  proportionate to outdoor crewed operations; XS indoor may N/A with
  justification. *Applies:* M+ outdoor (assess for S). Legacy T2.7.

**Gate G4 pass rule:** QC-4.01–4.04 Pass; no allowable taken from an
unlabelled estimate.

---

## 8. G5 — Systems, safety & operations

- [ ] **QC-5.01 Failure modes enumerated (FMEA-lite):** loss of thrust,
  loss of pressure control, gas leak, power loss, control-surface or
  actuator failure, sensor/autopilot failure — each with effect,
  detection, and mitigation/procedure. Free-ballooning is a procedure,
  not an improvisation (AT §9.3). *Applies:* ALL free-flying.
  *Game:* partial (warnings/gates); event sim GAME P4. Legacy T3.4.
- [ ] **QC-5.02 Navigation/guidance/communications fit for class:**
  position/attitude sensing, guidance mode for VTOL/hover vs cruise,
  telemetry + independent emergency beacon (crewed/long-range), link
  budget over the operating area. *Applies:* ALL (XS: RC link + failsafe
  per applicable rules). *Game:* N/A (no avionics model) — must stay
  visibly out of scope in Help. Legacy T3.2/T3.3.
- [ ] **QC-5.03 Ground handling engineered, not improvised:** mooring
  concept (nose-mast weathercocking default), handling wind limit
  *derived for this size/crew/system* (book figure 25 kt / 12.9 m/s is a
  modern small/medium crewed reference, not a universal constant),
  gust design case, crew numbers from a sourced reference (book gives
  none — AT §13), hangar/transport/assembly path for L/XL, public
  exclusion. Giant ships: restoring-moment scaling ∝M^(5/3) vs response
  ∝M^(−2/3) must be addressed explicitly (AT §9.2). *Applies:* ALL
  outdoor. *Game:* 12.9 m/s mission handling gate (proxy wind today;
  split winds GAME P7). Legacy T3.5/T6.1.
- [ ] **QC-5.04 Consumables & servicing closed:** lift-gas supply/
  purity/recycling, fuel/energy refill, ballast management (water
  preferred, shot emergency-only; tanks/heaters/sensors massed, AT §9.1),
  in-flight replenishment only if declared. *Applies:* S+ operational.
  *Game:* ballast mass line only. Legacy T3.5.
- [ ] **QC-5.05 Human factors by class:** crewed — oxygen above ~3,800 m
  unpressurized, egress, workload at pressure height (no ballonet trim),
  pilot training/licensing path; uncrewed — lost-link behaviour,
  geofencing/termination, public-risk case; XS — bystander/eye safety.
  *Applies:* ALL by class. Legacy T3.4/T6.2.
- [ ] **QC-5.06 Security & misuse surface stated:** command-link
  authentication for uncrewed/remote, holiday behaviour for tethered
  systems — proportionate, one paragraph minimum. *Applies:* S+ remote.

**Gate G5 pass rule:** QC-5.01 and 5.03 Pass; no crewed flight release
without 5.05.

---

## 9. G6 — Verification, build & release

*Real-vehicle items apply scaled by size/crew (§1.2 evidence levels);
game items apply to every game change. Both tracks live here so a game
design and a paper design are verified the same way in structure.*

### 9a. Analysis & test verification (real designs; game analogues in brackets)

- [ ] **QC-6.01 Requirements traceability:** every requirement ↔ QC item
  ↔ evidence method (analysis/test/inspection/demonstration) ↔ result.
  *Applies:* ALL. *Game:* test names + README model summary are the RTM
  surface. Legacy §11.
- [ ] **QC-6.02 Independent check of the big numbers:** lift margin,
  mass total, power required, and stability sense recomputed by a
  second person/method (spreadsheet vs game vs CFD). *Applies:* M+
  (XS: self-check + flight log). *Game:* unit tests with hand-checkable
  anchors. Legacy T1.6/T2.3.
- [ ] **QC-6.03 Scaled aero/structural validation where it matters:**
  wind-tunnel/CFD at representative Re/altitude, tethered tests,
  envelope coupon/leak/UV programme — updated model must still meet
  G2/G4 targets, discrepancies dispositioned. *Applies:* M+ (S: subscale
  flight). *Game:* historical-ship **backtest** is the analogue and the
  credibility gate (GAME P8) — until it exists, “validated” is banned
  vocabulary. Legacy T2.2/T4.4/T4.5.
- [ ] **QC-6.04 Build & integration proof:** envelope/frame buildable
  at stated size (seams, transport, hangar), subsystems pass integrated
  functional + failure-mode tests, interfaces documented.
  *Applies:* S+ prototypes. *Game:* N/A (build = `npm run build` QC-6.07).
  Legacy T4.1/T4.3/T5.1/T5.2.
- [ ] **QC-6.05 Flight/operations release:** envelope-expansion flight
  programme (ground → tethered → low → cruise → limits), emergency
  procedures demonstrated where safe, data recorded vs predictions,
  pre-flight checklist + go/no-go limits approved. *Applies:* all
  free-flying real designs. *Game:* mission suite must pass with the
  default design after every physics change. Legacy T5.3–T5.6/T6.3.
- [ ] **QC-6.06 Certification & commercial track (real designs only):**
  basis agreed with the authority, special conditions tracked, crew/
  maintenance/operations manuals, commercial licensing path.
  *Applies:* crewed/commercial. XS/uncrewed toys: state the applicable
  lighter regime instead of this item. Legacy T5.5/T6.1/T6.2/T6.5.

### 9b. Game-change verification (`game/` only — every physics/UI touch)

- [ ] **QC-6.07 Tests first, suite green:** new behaviour has tests
  (monotonicity, limits, anchor values); `npm test` passes; count noted
  in the commit. *Evidence:* test output. (GAME.md §2/§6.)
- [ ] **QC-6.08 Build & runtime smoke:** `npm run build` passes; dev/
  preview serves; no console errors introduced. Saves remain compatible
  (`mergeDesign` defaults for new fields).
- [ ] **QC-6.09 Docs in sync:** `game/README.md` model summary,
  `HelpScreen`, and this checklist's game tags updated in the same
  commit; new terms added to `NOMENCLATURE.md`.
- [ ] **QC-6.10 Honest labelling:** new heuristics labelled in code/UI
  with source or “heuristic — no book rule”; no certified/validated
  claims for game output; historical figures keep per-row sources.

**Gate G6 pass rule:** real design — QC-6.01–6.05 at class evidence
levels (6.06 before commercial ops); game change — QC-6.07–6.10 all Pass.

---

## 10. Risks and mitigations (formerly §8 — older citations to “checklist §8” mean this section)

| # | Risk | Impact | Mitigation (QC hook) |
|---|------|--------|----------------------|
| R1 | Gas-envelope failure (burst, leak, seam) | Catastrophic lift loss | He baseline for crewed ops; H₂ only with safety case (QC-3.07); QC-4.04 material qualification; relief/venting; redundant load paths |
| R2 | Insufficient buoyancy margin | Cannot reach altitude/carry payload | QC-1.01/1.02/1.06; margins at cruise **and** max altitude; ballast/vent plan |
| R3 | Propulsion failure | Loss of control / forced landing | QC-3.05 single-failure case; redundant thrusters/power; free-balloon procedure (QC-5.01) |
| R4 | Regulatory delay / undefined basis | Schedule slip | QC-0.03 early authority engagement; special conditions tracked (QC-6.06) |
| R5 | Material/supply cost overrun | Budget blow-out | QC-4.04 sourcing with quotes at the right evidence level; contingency (QC-1.04) |
| R6 | Weather / gust variability | Handling accidents, lost availability | QC-5.03 derived handling limits; QC-2.07 gust cases; abort thresholds |
| R7 | Helium supply, purity, cost | Reduced lift, grounded fleet | QC-1.05 purity spec; leak budget; recycling/supply plan (QC-5.04) |
| R8 | Hangar/ground infrastructure (worse at XL) | Cannot build/move/house it | QC-4.01 size-feasibility; QC-5.03 site/transport path from day one |
| R9 | Envelope ageing & permeability | Slow lift loss, grounding | QC-1.05/4.04 ageing budget, inspection intervals, repair plan |
| R10 | Certification uncertainty | Schedule risk | QC-0.03/6.06; recognized allowables (MMPDS/CMH-17) |
| R11 | Thermal/altitude control loss | Altitude excursion, payload damage | QC-1.08/3.06 superheat & thermal cases; ballonet/vent/ballast budget |
| R12 | Ground-handling accident | Damage/injury | QC-5.03 engineered handling; trained crew; public exclusion |
| R13 | Scale extrapolation error | A toy rule applied to a giant (or vice versa) | §1.1 size tags on every item; evidence scales with consequence (§1.2); Re/added-mass/size-scaling checks (QC-2.02/2.06/5.03) |
| R14 | Model overclaim (game/sim result sold as engineering truth) | Bad design decisions downstream | QC-6.03/6.10 labelling; backtest before “validated” (GAME P8); RTM (QC-6.01) |
| R15 | Fabricated or mis-copied constants | Silent, compounding error | §7 sourcing rule: primary source or labelled heuristic; OCR-flagged values in AT §13 never used numerically |

---

## 11. Open questions (formerly §9 — older citations to “checklist §9” mean this section; per design — answer in the §13 sign-off)

Retained from the previous checklist, generalised:

- Rigid, semi-rigid, or non-rigid? (Drives G4 entirely.)
- Conventional troposphere, stratospheric, or micro/indoor archetype?
  (Different vehicles; never one shared budget.)
- Crewed or uncrewed? Pressurized gondola or not?
- Helium, hydrogen, hot air — lift gas *and* fuel stated separately?
- Target payload: mass **and** volume, and whose (passengers/cargo)?
- Certification authority, basis, and expected special conditions?
- Ground infrastructure: existing hangar/mast/gas supply, or to build?
- Budget ceiling: prototype, certification, per-flight operations?
- Acceptable weather limits and availability target?
- Lift-gas supply/recycling strategy?
- Game-specific: which GAME.md phase/fidelity ceiling applies, and has
  the human answered GAME.md Q1/Q2 gates before P10 work starts?

---

## 12. Parallelization & traceability

Parallelize freely *within* a gate; gates themselves are sequential
(§1.3). Certification/authority engagement (QC-0.03) starts at G0 and
runs alongside design — it is never a Phase-6 afterthought. Material
sourcing, scaled tests, and subsystem work can proceed in parallel once
their G0–G2 inputs are frozen.

**Agent traceability rule (was §11):** define the test before accepting
the design. Every QC item needs: unique ID (above), owner, acceptance
criterion, evidence level, and result. A test-readiness review (second
checker, QC-6.02) gates each G-transition; waivers are filed in the
sign-off with named risk acceptance.

---

## 13. Sign-off template (copy per design / per game design)

```markdown
Design: <name> | Author/agent: <model, provider> | Date: <YYYY-MM-DD>
Declaration (§1.1): size <XS/S/M/L/XL>, altitude <ALT-0/1/2>,
  crewed <Y/N>, structure <rigid/semi/non>, gas <He/H2/hot-air>,
  energy <...>, archetype <conventional/stratospheric/micro>
Margin policy: <default 1.20/1.25 | deviation + reason>

Gate  Pass/Fail/N-A summary (evidence links: calc ID, test log, commit)
G0    QC-0.01 ☐ 0.02 ☐ 0.03 ☐ 0.04 ☐ 0.05 ☐
G1    QC-1.01 ☐ 1.02 ☐ 1.03 ☐ 1.04 ☐ 1.05 ☐ 1.06 ☐ 1.07 ☐ 1.08 ☐
G2    QC-2.01 ☐ 2.02 ☐ 2.03 ☐ 2.04 ☐ 2.05 ☐ 2.06 ☐ 2.07 ☐ 2.08 ☐
G3    QC-3.01 ☐ 3.02 ☐ 3.03 ☐ 3.04 ☐ 3.05 ☐ 3.06 ☐ 3.07 ☐
G4    QC-4.01 ☐ 4.02 ☐ 4.03 ☐ 4.04 ☐ 4.05 ☐ 4.06 ☐
G5    QC-5.01 ☐ 5.02 ☐ 5.03 ☐ 5.04 ☐ 5.05 ☐ 5.06 ☐
G6    QC-6.01 ☐ 6.02 ☐ 6.03 ☐ 6.04 ☐ 6.05 ☐ 6.06/N-A ☐
      (game change) QC-6.07 ☐ 6.08 ☐ 6.09 ☐ 6.10 ☐

Fails & waivers: <item, reason, risk acceptor, expiry — or "none">
Independent checker (QC-6.02): <name/method>
Claim permitted: <none | concept only | preliminary sizing | ...>
```

**Mass-budget template** (for QC-1.03; scale lines to size class —
delete inapplicable rows with reason, never silently):

| Item | Mass (kg) | Basis / notes |
|---|---:|---|
| Payload (capability) | TBD | mass **and** volume |
| Envelope (finished, incl. seams) | TBD | areal density × area (integrate by arc length) |
| Frame / fins / landing gear | TBD | concept-dependent allowances |
| Gondola / payload bay | TBD | |
| Propulsion (thrusters, drives, vectoring) | TBD | |
| Power / energy storage | TBD | battery + fuel cell + solar as declared |
| Avionics / communications | TBD | |
| Ballast / trim / counterweight | TBD | incl. §QC-1.07 allowance |
| Crew / consumables | TBD | if crewed |
| Contingency | TBD | ≥20 % default (QC-1.04), +30 % growth case stated |
| **Total** | **TBD** | ≤ net lift ÷ margin at max altitude |

---

## 14. Legacy T-ID mapping (2026-12-07 checklist → QC gates)

Existing documents (`game/GAME.md`, `VIDEOGENERATION.md`, ConceptA,
research digests) cite T-IDs and §1.1/§1.2/§9. Those references remain
valid through this table; §1.1/§1.2/§9 contexts are preserved above.

| Legacy | Now | Legacy | Now |
|---|---|---|---|
| T1.0 ConOps | QC-0.01/0.04 | T3.2 Nav/guidance | QC-5.02 |
| T1.1 Mission profile | QC-0.02 (+§1.1) | T3.3 Comms/telemetry | QC-5.02 |
| T1.2 Propulsion/lift concept | QC-0.05, 3.07 | T3.4 Safety systems | QC-5.01/5.05, 3.07 |
| T1.3 Hull geometry | QC-2.01/2.02 | T3.5 Ground support | QC-5.03/5.04 |
| T1.4 Materials/cost | QC-4.04 | T3.6 Thermal | QC-3.06 |
| T1.5 Buoyancy calcs | QC-1.01/1.02/1.06 | T4.1 CAD | QC-2.01/6.04 |
| T1.6 Mass budget | QC-1.03/1.04/1.07 | T4.2 Flight sim | QC-6.03, G2/G3 game |
| T2.1 FEA | QC-4.03 | T4.3 Suppliers | QC-4.04/6.04 |
| T2.2 CFD/wind tunnel | QC-2.02/2.07, 6.03 | T4.4 Scaled tests | QC-6.03/6.05 |
| T2.3 Buoyancy verification | QC-1.01/1.02 | T4.5 Coupon/leak/UV | QC-1.05/4.04 |
| T2.4 Stability/control | QC-2.03–2.05, 1.07 | T5.1 Envelope build | QC-6.04 |
| T2.5 Drag/finish | QC-2.02/2.08 | T5.2 Integration tests | QC-6.04 |
| T2.6 Pressure/ballonet | QC-1.06/1.08, 4.02/4.05 | T5.3 Ground/tethered tests | QC-6.05 |
| T2.7 Aeroelastic/gust/lightning | QC-2.07, 4.06 | T5.4 Flight campaign | QC-6.05 |
| T3.1 Power system | QC-3.01–3.05 | T5.5 Certification prep | QC-0.03/6.06 |
| | | T5.6 Proof/leak test | QC-4.05/6.05 |
| T6.1 Site/permits | QC-5.03/6.06 | T6.4 First flight | QC-6.05 |
| T6.2 Crew/manuals | QC-5.05/6.06 | T6.5 Post-flight/cert. | QC-6.01/6.06 |
| T6.3 Pre-flight/go-no-go | QC-6.05 | §8 Risks / §9 Open Qs / §11 RTM | §10 / §11 / §12 above (formerly-numbered aliases in headings) |

---

## 15. Document history

- **2026-12-07:** Initial checklist created; plausibility review corrected
  the 30 km mission conflict, L/D terminology, “sea trials”, “rapid
  decompression”, FAA/ICAO wording, and the margin inconsistency; added
  ConOps, mass budget, pressure/ballonet, aeroelasticity, ground support,
  thermal, coupon/leak testing, and risks R1–R12.
- **2026-12-16:** Rewritten as a scale-agnostic agent QC hook: design-point
  declaration (§1.1) generalises Scope A/B into size × altitude × crew
  classes from indoor micro to gigantic/stratospheric; gates G0–G6 with
  per-item applicability, evidence levels scaled by consequence, and
  `[game: …]` hooks into Open Airship Lab (`evaluateDesign`,
  `simulateMission`, screens, tests — GAME.md phases P1–P10 for what's not
  yet implemented); Khoury & Gillett Ch.2–13 additions (ballonet sizing,
  superheat/heaviness budget, disc loading/Froude, apparent mass,
  permeation, vectored thrust, handling limits with scale caveats);
  risks R13–R15 (scale extrapolation, model overclaim, fabricated
  constants); legacy T-ID mapping (§14) preserves citations in
  GAME.md/VIDEOGENERATION.md/ConceptA/research.

*Next step for any design: complete §1.1, copy the §13 sign-off, and score
G0 before touching geometry.*
