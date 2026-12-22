# GAME.md — Agent instructions: grow Open Airship Lab into an engineering dashboard

> **Audience:** AI agents (and humans) working on `game/` — Open Airship Lab,
> the browser-based airship design sandbox in this repo.
>
> **Mission:** improve the game **step by step, in small reviewable commits**,
> until it is a genuinely valuable **preliminary-design engineering dashboard**
> for atmospheric airships: mass-closed, traceable to sources, validated
> against historical vehicles, with sensitivities and trade plots a designer
> can reason from — while remaining playable and fast in a browser.
>
> **Hard limits (never cross these):**
> - It is **not** a certification tool, not CFD, and not FEA. Never write UI
>   copy, README text, or commit messages implying certified/validated design
>   capability. Allowed language: "reduced-order", "preliminary sizing",
>   "concept studies", "not validated against flight data" (until Phase 8
>   backtests exist, and even then only with stated residuals).
> - Never fabricate engineering data. Every constant, chart, curve or material
>   property needs a source: `library/Airship_Technology.md` (AT),
>   `NOMENCLATURE.md`, `materials_catalogue/README.md`, `checklist.md`, or a
>   new primary source recorded in the repo (see §7). If a source does not
>   exist, label the relation a **heuristic** in code, UI and tests.
> - Physics first, gamification second. If a score and the physics disagree,
>   fix the score or demote it — never tune physics to flatter a grade.
>
> **Scope — deliberately flexible (no Scope-A / Scope-B):** this game has
> **no fixed scope split** into labelled vehicle classes (no "Scope-A" vs
> "Scope-B", no preset altitude/archetype box). Any airship design may be
> modelled, provided it *declares its own design point* first — size class,
> altitude class, crewed/uncrewed, structure, lift gas, energy, archetype
> (`checklist.md` §1.1) — and is scored and gated **against that declared
> point only**. Do not add new Scope-A/B-style labels; if a future feature
> needs a regime boundary, declare the design point explicitly instead.
> Features for regimes beyond today's default design (stratospheric,
> hybrid-lift, non-spheroid hulls, …) are therefore **not excluded by
> scope** — they are gated only by modelling honesty and the Phase-10
> human-decision gate in §9 Q1, never by a scope label.

---

## 1. Read this first (in order)

1. Repo-root `AGENTS.md` — identity, git/commit, engineering-quality rules.
   Every modification is committed, authored as the actual model, with
   `Co-authored-by: MODELNAME / PROVIDERNAME`.
2. `NOMENCLATURE.md` (repo root) — terms, symbols, units, and §6 terminology
   collisions (book vs repo: gross/net/disposable lift, `W₀` vs MEW/BEW,
   `L/D` = fineness ratio unless "lift-to-drag" is written).
3. `library/Airship_Technology.md` — Khoury & Gillett (1999) extraction.
   §14 lists conflicts with earlier repo assumptions, §15 is the original
   backlog this roadmap extends, §13 lists OCR-unusable tables and things
   the book does **not** contain. Do not quote §13 items numerically.
4. `game/README.md` — current model summary, scoring, known limitations.
   **Update it in the same commit as any model change.**
5. `checklist.md` — phased design/build/certification checklist (T1.0–T6.x).
   Dashboard features should map to checklist items (cited per phase below).
6. `materials_catalogue/README.md` — envelope/structure/energy catalogue;
   material data in `game/src/data.ts` must stay consistent with it.

## 2. How agents must work in this repo

- **TDD:** write the failing test first (`game/tests/physics.test.ts`,
  Vitest), run `npm test` to see RED, implement to GREEN, keep the full
  suite green. Run `npm run build` (tsc + vite) before committing.
- **Small steps:** one phase-step per commit where practical; no unrelated
  refactors; keep the game playable at every commit (default design must
  still complete the coastal-cargo mission unless a test documents why not).
- **Physics changes ship with:** exported pure helper functions where
  sensible, new `DesignMetrics` fields, a UI surface (Hangar/Wind Tunnel/
  Missions/Help), README model-summary update, and tests for monotonicity,
  limits, and at least one hand-checkable anchor value.
- **Backward compatibility:** `App.tsx:mergeDesign` fills missing fields
  from `DEFAULT_DESIGN` — new `AirshipDesign` fields **must** have defaults
  so old `localStorage` saves load without NaNs. Never rename existing
  metric fields; add new ones.
- **Units & naming:** SI everywhere in UI (m, m², m³, kg, kW, m/s, Pa);
  symbols follow `NOMENCLATURE.md`; avoid overloaded single letters in new
  code (`ballonetRequiredFraction`, not `f`).
- **Provenance in code:** every non-trivial constant gets a comment citing
  its source (`// Ch.3: ...`, `// AT §4.2 worked example`, or
  `// heuristic: ... NO book rule — see AT §13`).
- **Performance:** the app is a single ~720 kB chunk today; do not add
  heavy dependencies. Charts should be hand-rolled SVG/canvas or tiny libs
  over new charting frameworks, and must still render at 60 fps in the
  hangar while sliders move.
- **No network/backend** without a human decision (Q8 in §9): saves stay in
  `localStorage`; historical data stays as rounded public figures with
  per-row sources in `src/data.ts`.

## 3. Current baseline (post commit `8507e5b` — verify before trusting)

Implemented, with tests (39 passing at time of writing):

| Area | State | Source |
|---|---|---|
| Atmosphere/geometry | ISA layers (third layer above 20 km; altitude search to 40 km); prolate spheroid `V=(π/6)LD²` | AT §3.3, §4.1 |
| Buoyancy/ballonet | Gas expansion to envelope-full; required ballonet for PH = cruise+300 m; pressure height reported | Ch.2/8/13 |
| Mass | Envelope×areal density×1.15, frame factor, fins, propulsion (+5% vectored), energy, systems, 2% ballast, payload | Ch.9 (partial) |
| Drag | Component CdVol budget: hull (flat optimum 4.6–5.5 + finish + Reynolds) + tail + gondola (frontal area) + engine-car interference (6%/car, Wallis 1930 via NEWRESEARCH.md) | Ch.3 |
| Gas purity | Purity mixes lifting gas with air; net lift linear in purity (97.5% ≈ −2.5% lift), slider in the Hangar | AT §3.2; NEWRESEARCH.md §3 |
| Propulsion | Shaft power ∝ drag·V/ηp; disc loading + Froude ceiling check; ηp warning >0.70 | Ch.5/13 |
| Energy/endurance | (shaft + electrical load) draw; fuel-cell endurance capped by buoyancy budget (heaviness+lightness−superheat swing, static thrust at +70°/−45°) | Ch.10/12/13 |
| Stability | Static/damping/control sub-scores + apparent (added) mass | Ch.3/4 |
| Structure/cost/safety | Structural margin = min(envelope thin-wall hoop+bending margin, frame yield-strength margin — labelled heuristic divisor); itemised cost; safety score incl. ballonet margin | Ch.7/9 |
| Missions | 4 contracts; payload/crew/lift-margin/volume/altitude/stability/structure/budget/range/energy/buoyancy gates (at mission altitude); wind >12.9 m/s fails handling | Ch.11–13 |
| Flight sim | `flight.ts` 6-DOF-lite core (buoyancy, apparent mass, Munk, fins, vectoring, reverse thrust, ballast/venting, gusts, mooring autopilot) + `world.ts` deterministic world + Flight screen (terrain/water/forests/cloud layers, hangar airport, mooring tower with docking capture and autopilot demo, 4 cameras, photo mode with shot descriptor, keyboard) | AT Ch.3–5; P10 |
| Screens | Hangar, Wind Tunnel, Missions, Compare (9 historical ships), Help | — |

Known gaps at baseline (the roadmap below closes them in order):
permeability field in `data.ts` is **unused**; envelope areal densities are
bare-laminate values, not installed totals (catalogue sync is Phase 6 —
see `materials_catalogue/README.md` finished-laminate ranges); mass budget is not shown
bottom-up; no charts (curves/sweeps); fin sizing is still an `finIndex`
heuristic; superheat is a swing reserve, not a scenario; mission wind
doubles as handling-wind proxy; no part-power SFC or propeller charts;
no validation backtest against the historical ships in Compare.

Default design after the last change: CdVol ≈0.0334, cruise ≈26.9 m/s
(power-limited), endurance buoyancy-limited ≈11.6 h, range ≈1,118 km.

## 4. What "valuable engineering dashboard" means here

A user should be able to, in the browser, without reading source code:

1. **Close a design:** mass budget sums line-by-line vs lift at cruise *and*
   max altitude with explicit contingency, and fails loudly when it doesn't.
2. **See why:** every headline number decomposes (drag components, power
   split propulsion/electrical, heaviness/lightness budget) with units.
3. **Sweep trades:** carpet/sensitivity plots (Wilson Ch.18) — e.g. payload
   vs range at fixed volume, CdVol vs fineness, power vs speed — not just
   one slider position.
4. **Stress assumptions:** hot/cold day, superheat timeline, rain, headwind
   percentile, +30% empty-weight growth — each a labelled scenario.
5. **Check against reality:** historical ships run through the *same*
   physics, with residuals shown (Phase 8).
6. **Export the design:** versioned JSON + a human-readable report mapping
   to `checklist.md` T-items, so a game design becomes an engineering note.
7. **Trace every number** to a formula in Help/README and a term in
   `NOMENCLATURE.md`.

If a feature doesn't serve one of those, it is cosmetics — deprioritise it.

---

## 5. Roadmap — steps in order

Do the steps in order; each step names its checklist (T) mapping, source,
files likely touched, and acceptance criteria. Mark steps done by updating
this file's §3 baseline in the same commit.

### Phase 0 — Foundation hygiene (do first)

- [ ] Bundle code-splitting (single ~720 kB chunk warning) — lazy-load the
  Three.js route/screens. *Acceptance:* build without chunk warning;
  `npm test` unchanged.
- [ ] Save-schema version key (`…​.v2`) with migration through
  `mergeDesign` defaults, so future fields can't silently corrupt saves.

### Phase 1 — Mass closure & weight engineering (checklist T1.6, T2.4)

*Why:* `liftMargin` exists but the budget behind it is invisible — the
single most valuable dashboard addition. Book: Ch.9 allowances (AT §8.3).

- [ ] Hangar mass-budget table (bottom-up, live): envelope, frame, fins,
      propulsion, vectoring, energy, systems, ballast, payload, contingency,
      total — with each line's basis (e.g. `area × areal density × 1.15`).
- [ ] Contingency lever (default 20%, warn at the +30% growth case from
      Ch.13); total incl. contingency must still close vs net lift at
      cruise **and** max altitude (two margin readouts, not one).
- [ ] Replace flat heuristics with Ch.9 allowances where labelled
      (suspension kg/1,000 m³, nose group, catenary/patches %, tail
      4.9–5.9 kg/m², cabin ~10.5–11 kg/m²) — keep the old label visible
      during transition and note the source change.
- [ ] CG/CB readout: estimate CB (centre of volume) and CG (mass-weighted
      longitudinal/lateral from component placement), show CG margin and
      the ≤2.5%-of-lift counterweight allowance (Ch.9). Adjustable gondola
      position lever is the honest fix mechanism — add it here or in P4.

*Acceptance:* default design shows a closing budget with both margins ≥1.20;
overloaded design fails visibly line-by-line; tests for budget summation
and contingency behaviour.

### Phase 2 — Aerostatics completion (T1.5, T2.3, T2.6)

*Why:* ballonet/perf is the airship-specific core; mostly scenario UI now.

- [ ] **Use the existing `permeability` data:** helium loss = permeability ×
      area × Δp × days → lift-loss/ageing readout and multi-day mission
      penalty (anchor: trilaminate 0.99 L/m²/day/atm, AT §7.2).
- [ ] Lift-vs-altitude chart (disposable lift vs altitude, pressure-height
      marker, superheat band) in Wind Tunnel or Hangar.
- [x] Helium-purity lever (97.5–100%, `ρg = k·0.169+(1−k)·1.225`, AT §3.2)
      — done as a Gas purity slider; impurity treated as air, net lift linear
      in purity (`gasDensityRatio` in physics.ts, 4 tests).
      and off-ISA hot/cold-day scenario selector (Ch.8).
- [ ] Superheat as a **scenario timeline** (takeoff/cruise/landing values,
      day/night), replacing the single 8 °C swing reserve — keep the reserve
      as the default scenario.
- [ ] Venting-above-PH warning made quantitative: descent ballonet-reserve
      check (Ch.8 pitfall).

*Acceptance:* charts match `evaluateDesign` numbers at sampled altitudes
(test the sampler function, not pixels); purity 97.5% costs ~2.5% lift.

### Phase 3 — Aerodynamics v2 (T1.3, T2.2, T2.5)

- [ ] Fin sizing from Munk-vs-tail balance: tail lift needed to counter
      `M=½ρU²V(k₂−k₁)sin2α` at arm `lt`, with the “slightly undersized fin +
      rudder correction” rule (AT §4.3) — replace/augment the `finIndex`
      heuristic and show both, labelled.
- [x] CdVol *at test speed* in the Wind Tunnel (`evaluateWindTunnel`
      recomputes the hull Reynolds factor at tunnel speed).
- [ ] Drag polar chart: power-vs-speed curve (P ∝ V³ legibility).
- [ ] CdVol-vs-fineness curve chart with the flat 4.6–5.5 optimum shaded
      (data from `hullBaseCdVol`, which already exists).
- [ ] *Gated:* hull-shape options beyond the spheroid (lenticular etc.)
      only as scored traps with Ch.14 penalties — requires 3D model work;
      do not add a shape you cannot render honestly.

*Acceptance:* tunnel Cd at 10/30/50 m/s differs only via the documented
Reynolds factor; fin-size readout recommends an area and explains delta
vs slider value.

### Phase 4 — Stability & control v2 (T2.4, T2.7)

- [ ] Pendulum estimate: period from CB–CG separation + apparent mass
      (Cook's worked modes as sanity anchors, AT §5 table).
- [ ] Vector-angle lever (book ranges +70/−45 or +120/−90) feeding the
      heaviness/lightness authority instead of fixed angles.
- [ ] Tunnel control test: commanded elevator/rudder deflection with the
      ~0.3 rad flap-stall cap (AT §5) shown as saturation.
- [ ] Free-ballooning mission event: total-power-loss scenario button —
      drift at wind speed, ballast-dump to neutral, landing gate
      (AT §9.3 procedure). Deterministic, no RNG client-side surprises.

*Acceptance:* no-vector design cannot pass a hover/low-speed gate;
free-balloon scenario passes only if ballast budget ≥ heaviness.

### Phase 5 — Propulsion & energy v2 (T1.2, T3.1, T3.6)

- [ ] Propeller working: disc loading already reported — add advance-ratio
      `J` and a sourced `C_T/C_P` representation. **No book charts exist**
      (AT §13): use published propeller data or a labelled blade-element
      approximation with citations in `research/`; never invent a chart.
- [ ] Part-power behaviour: cruise at SFC/power optimum, not max power
      (Ch.13: catalogue SFC at MCP misleads; turbines >4× at low power).
      Model as power-fraction-vs-draw curve per energy type, sourced.
- [ ] Solar-electric sizing, **modern data** (Ch.16 physics, 1999 numbers
      [dated]): projected area `A_p`, flux by altitude/air-mass, night
      storage fraction, cell efficiency from current datasheets recorded
      in `materials_catalogue/`. Solar as an optional/redundant layer
      where the design's declared point (§1.1) calls for it.
- [ ] CODAG-style split (efficient cruise unit + boost unit) as an engine
      configuration option once part-power curves exist.
- [ ] Water-recovery credit (fuel-cell/piston, humidity-dependent,
      turbines excluded — Ch.10/13) as an explicit toggle with assumptions.

*Acceptance:* ηp slider is replaced or bounded by the prop model (user can
no longer pick 0.85 into a warning void); night fraction visibly eats
storage mass in a solar scenario.

### Phase 6 — Structure & materials v2 (T2.1, T2.6, T4.5)

- [ ] Kink-pressure check: `p_min` (bending) and nose Δp~q both reported
      vs frame `pressurePa`, labelled *reconstruction* (book gives no
      numeric superpressure-vs-speed chart, AT §8.2/§13).
- [ ] Load cases: 0.75 g vertical / 0.5 g side-longitudinal (Ch.7) as
      named check rows next to the thin-wall margin.
- [ ] Sync `data.ts` envelope materials with `materials_catalogue/`:
      installed areal density by volume (0.35–0.52 kg/m²), permeation,
      weathering life → cost/life trade visible (PVF 15–20 yr vs neoprene
      ~3 yr, AT §7.2). Vectran/UHMWPE stay **[not book-verified]**.
- [ ] Fin mass from Ch.9 kg/m² guidance (see P1) and envelope area by
      arc-length integration note (the `ds` vs `dx` trap, AT §8.3).

### Phase 7 — Missions & operations v2 (T3.4, T3.5, T5.4, T6.x)

- [ ] Split mission wind into **surface/handling wind** and **en-route
      headwind** (fixes today's proxy); handling gate moves to a
      take-off/landing phase with the 25 kt limit.
- [ ] Weather scenarios per mission: rain heaviness scaled by envelope
      area (never copy Skyship kg), superheat timeline (P2), gust factor.
- [ ] Design-checks panel mapped to checklist T-numbers (T1.5 lift margin,
      T2.6 ballonet, T3.5 handling…) so a game design reads as an
      engineering checklist in progress.
- [ ] Crew/handling-crew numbers only from a sourced non-book reference —
      currently a **gap** (AT §13); flag, don't invent.

### Phase 8 — Validation dashboard (T2.2 verification, T4.4)

*The credibility step. Do not skip ahead of P8 for “real dashboard” claims.*

- [ ] Backtest harness: build `AirshipDesign` objects for the nine
      historical ships from `HISTORICAL_AIRSHIPS` (+ documented assumptions
      for missing fields), run `evaluateDesign`, tabulate predicted vs
      published speed/range/lift with residuals and per-ship notes.
- [ ] Calibration pass: adjust only labelled heuristic constants, with
      before/after residuals in the commit message; freeze golden tests.
- [ ] Uncertainty display: ±contingency band on range/mass (P1 lever) —
      tornado/sensitivity list of the top-5 drivers per design.

*Acceptance:* Compare screen (or a new Validation screen) shows residuals;
README limitation “not validated” is revised only to the exact extent
backtested, with numbers.

### Phase 9 — Exploration & export (T4.1, T1.1)

- [ ] Carpet plots (Ch.18/Wilson): parameter sweeps vs gross weight/lift —
      payload–range at fixed volume, cost-vs-range — as charts over the
      existing pure `evaluateDesign` (sweep = pure function calls in tests).
- [ ] Constrained presets/optimiser-lite: “max payload at range ≥ X” style
      search over existing levers (bounded grids, no magic AG).
- [ ] Export: design JSON (versioned), printable Markdown report (inputs,
      budget, checks, assumptions), and geometry summary (L/D/V/area)
      consistent with `examples/*/manifest` conventions for STL/GLB handoff.
- [ ] Shareable design via URL hash (in addition to localStorage saves).

### Phase 10 — Gated advanced (human decision required first, §9 Q1)

- [ ] Linearised 6-DOF-lite flight model (Cook Ch.4 + apparent mass,
      fuel-burn mass variation handled explicitly) — replaces score proxies
      in a *separate* “flight sim” screen; scores stay for the sandbox.
- [x] Offline promo render pipeline for photo-mode descriptors (Blender):
      `tools/render_gallery.sh` regenerates each world from its seed, renders
      stills and orbit animations; stylised, not photoreal (see
      `tools/README.md`).
- [ ] CFD data import (external Cd vs α/β CSV → tunnel comparison) and/or
      STL export button; the game never runs CFD itself.
- [ ] Hybrid lift fraction (dynastat Cat-B powered lift) and/or
      stratospheric-regime mode (dart hull, superpressure, solar night
      storage) — allowed by the flexible-scope rule (top of this file)
      when a design declares that point; still gated by the human
      decision in §9 Q1 (fidelity ceiling), not by any scope label.

---

## 6. Definition of done (every step)

- [ ] Tests written first; `npm test` green (note count in commit body).
- [ ] `npm run build` green; preview smoke-checked (HTTP 200) if UI changed.
- [ ] `game/README.md` model summary updated; `HelpScreen` text updated if
      user-visible behaviour changed.
- [ ] New constants sourced or labelled heuristic (code comment + UI hint).
- [ ] `NOMENCLATURE.md` updated if new terms/symbols/metrics were introduced.
- [ ] This file's §3 baseline updated when a roadmap step completes.
- [ ] Commit authored per repo `AGENTS.md` with `Co-authored-by:` trailer;
      untracked `library/` downloads etc. never swept into game commits —
      stage explicit paths only.

## 7. Data sourcing rules

- Preferred sources in order: repo docs (`checklist.md`, `materials_catalogue/`,
  `research/` digests with `research/seen.jsonl` discipline) → primary
  standards/datasheets (MMPDS, CMH-17, manufacturer data) →
  `library/Airship_Technology.md` (respecting its §13 OCR limits) →
  peer-reviewed/journal PDFs already in `library/`.
- New external data gets recorded (source, date, units, applicability)
  in `materials_catalogue/` or `research/` **before** it enters `data.ts`.
- Historical figures stay rounded public specs with per-row `source` in
  `data.ts` (existing convention) — never silently “improve” them.

## 8. Non-goals (unless a human explicitly re-scopes)

- Certification, airworthiness claims, or regulator submission workflows.
- Running CFD/FEA in the browser; photorealistic rendering milestones.
- Multiplayer/accounts/cloud saves; monetisation.
- Hydrogen lift-gas as a default-safe option (book gives no safety data;
  repo keeps He baseline + H₂ warning).
- Rewriting the stack (framework, language, 3D engine) mid-roadmap.

## 9. Open questions for the human (agent: assume the defaults, flag gates)

These were open when this file was written. **Defaults apply until a human
answers**; where a default says “gate”, do not start that phase without an
answer recorded here (edit this section and commit the decision).

| # | Question | Recommended default | Gate |
|---|---|---|---|
| Q1 | Target user & fidelity ceiling: students/hobbyists, or engineers doing preliminary sizing? How far toward CFD/6-DOF? | **Answered 2026-12-19 (human request):** proceed with the flight-simulator track — 6-DOF-lite with apparent mass, Munk moment, fins, vectoring, ballast/venting, deterministic gusts; procedural 3D world; mooring-tower docking training. Hobbyist-first UI, engineering-honest numbers underneath. | P10 |
| Q2 | Vehicle scope / operating regime? | **Flexible — decided, no Scope-A/Scope-B split.** Each design declares its own point (`checklist.md` §1.1) and is scored against that declaration; do not introduce scope labels | — |
| Q3 | May UI ever say “validated”? | Only quantified backtest language from P8, with residuals | P8 claims |
| Q4 | Calibration tolerance: may heuristics be tuned to match historical ships? | Yes, in P8 only, residuals published, constants labelled | P8 |
| Q5 | Budget/effort for sourced data (prop charts, supplier datasheets, handling-crew reference)? | Use repo/library sources first; external fetch only via `research/` process | P5, P7 |
| Q6 | Export priority: JSON, printable report, STL/GLB handoff, URL sharing? | JSON + Markdown report first (smallest code), URL second, geometry third | P9 |
| Q7 | Keep gamified grade/stars? | Keep, but label “heuristic score” and never let it override pass/fail physics gates | — |
| Q8 | Stay fully local/offline (localStorage only)? | Yes until explicitly re-scoped | any backend work |
| Q9 | Which is the first roadmap step you want executed? | **P1 mass-budget table first** (pure UI over existing metrics, highest value/risk ratio), then P2 permeability | scheduling |

## 10. Provenance

- Baseline §3 verified against `game/README.md` and commit `8507e5b`
  (2026-12-16). Roadmap sources: `library/Airship_Technology.md` §§2–15,
  `NOMENCLATURE.md`, `checklist.md` T-items, repo `README.md` scope notes.
- This file is an instruction to future agents, not user documentation;
  keep it current or delete stale steps — do not let it become fiction.
