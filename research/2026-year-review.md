# Special Research Dossier — Airship Development Progress 2026

> **Status: RESEARCH ONLY.** No video has been produced (by owner direction,
> 2026-12-17). The owner will first make changes to `../VIDEOGENERATION.md`;
> the episode structure below is a *planning proposal* only and must be
> re-checked against the final `VIDEOGENERATION.md` before any script/video run.

- **Window:** 2025-12-25 (Christmas 2025) → 2026-12-17 (today; year not yet complete) | **Run date:** 2026-12-17 | **Run by:** Muse Ember 1.1 Free (OpenCode, manual agent run)
- **Purpose:** gather the year's airship/LTA development progress into one research pool for a ca. 60-minute special episode ("Airship development progress in 2026").
- **Counts (reconciled):**
  - Academic APIs, raw hits: **2,205** → **1,803 unique** after cross-API dedup (**402 duplicates merged**; OpenAlex + Crossref + arXiv). Title-topical screen (`airship|lighter-than-air|aerostat|blimp|buoyant|dirigible` in title): **168**.
  - Of the 168: **31 kept-new** (featured below), **9 already in seen-store** from the 2026-W49/W50 digests (re-included for year scope, §7 — not re-appended), **128 rejected-low** (appendix, §9; full per-item dispositions appended to `seen.jsonl`, week `2026-year`).
  - Tier-1 company/official stories evaluated: **8 kept-new** (LTA Salinas; Sceye ST1 (Ars Technica + PR Newswire = one story); DRDO HAPS Oct; HAV ×2; Flying Whales ×3) + 1 already-seen re-included (LTA Castle, §7). Zero-yield Tier-1 checks recorded in §8.
  - **Featured pool: 48 items** ≈ 60 min at ~1.2 min/item average including intro/history/outro — the eventual cut selects; this dossier is the pool, not the script. No narration/script text is written here.
- **Sources checked:** LTA Research Updates (Tier 1, full 2026 post list + Salinas/Castle pages fetched) · Hybrid Air Vehicles News (Tier 1 index fetched; items to 2026-05-29 enumerated) · Flying Whales Actualités pp.1–4 (Tier 1) · Sceye via PR Newswire + Ars Technica (Tier 1/press, full text fetched) · India Sentinels DRDO (trade press, full text fetched) · Zeppelin Luftschifftechnik press page (zero dated 2026 items found — §8) · OpenAlex `title.search` (airship phrases: 113 topical unique) · Crossref bibliographic (airship 97 hits topical-screened in; "hybrid airship" query returned 96,009 total — unusable broad, relied on title screen) · arXiv (4 topical) · SpaceNews not re-scanned (weekly cadence; gap noted §8) · Tier-4 websearch **broken/spammy in this run** (locale noise) — direct page fetches used instead; nothing taken from snippets.
- **Evidence rule:** relevance ≥4 items were verified against full text or abstract (OpenAlex abstract fetched by DOI; 24/32 featured DOIs have abstracts — the 8 Elsevier metadata-only items are flagged and capped at relevance 3). Month-precision dates are shown as `YYYY-MM`; no day invented.
- **Tags:** regime descriptors only (`stratospheric`, `conventional-rigid`, `conventional-hybrid`, `adjacent`), per the flexible-scope rule — no Scope-A/B labels.

## 1. Proposed ca. 60-minute structure (planning only — pending `VIDEOGENERATION.md` edits)

| Block | Content pool | ~Min |
|---|---|---:|
| 1. Intro / the year in one flight path | Christmas 2025 → Dec 2026 framing; Pathfinder cert prelude (§5) | 2 |
| 2. Flight hardware — crewed-scale demonstrator | Pathfinder 1: Salinas first away landing, Castle farthest inland (already-seen), design explainer posts as context | 7 |
| 3. Flight hardware — stratospheric round trip | Sceye ST1 trans-Pacific (the year's flagship flight) | 8 |
| 4. Flight hardware & programmes | DRDO 21 km test; HAV (Freighter vision, WepTac JV); Flying Whales (€40M, CARAC, 30-propeller LCA60T posts) | 7 |
| 5. Design, aerodynamics & tools | Tri-lobed hulls, Munk added-mass framework, sizing for flying qualities, CFD semi-rigid, STRATOS (§7) | 8 |
| 6. Envelope & materials | Biaxial envelope testing, volume deformation, fatigue, heat-sealing/permeation, radiative cooling, CFRP spokes | 7 |
| 7. Guidance, control & energy | Digital-twin RL, ionic-wind demo, servo-elastic control, slipstream rudder (§7), FSO 103 Gbps link, phase-change buoyancy, SOC-SOH (§7) | 10 |
| 8. Science missions & the exotic | In-situ HONO measurements, CERN robotic airship, tethered rescue cabin, Mars airship trade study | 5 |
| 9. History segment | §6 candidates (90 years since Hindenburg; Sceye vs 1929 Pacific crossing) | 4 |
| 10. Outlook / close | What's next per sources (Sceye multimonth 2027 plans, Pathfinder envelope expansion) | 2 |
| **Total** | | **60** |

## 2. Timeline — year highlights

| Date | Event | § |
|---|---|---|
| 2025-12-30 | Stratospheric telecom airship: intelligent control + energy management (journal) | 4.7 |
| 2026-01 | CFRP spoke assembly for semi-rigid stratospheric airships; phase-change buoyancy-control test; ionic-wind propulsion demo on semi-rigid airship (AIAA) | 4.5, 4.7, 4.1 |
| 2026-02 | Skewed tri-lobed hull CFD; envelope volume deformation (measure+model); AS700 lightning-protection validation study | 4.2, 4.5, 5 |
| 2026-03 | Servo-elastic flexible-airship control; CFD full-envelope semi-rigid control; stratospheric battery SOC-SOH (already-seen §7) | 4.4 |
| 2026-04 | **103.125 Gbps bidirectional airship-to-ground FSO link sustained 216 min** (420 m, 1,395 m slant) | 4.7 |
| 2026-05 | Envelope composite fatigue (temperature); ground inflation/lifting simulation; radiative-cooling envelopes; Mars airship feasibility | 4.5, 4.8 |
| 2026-06 | AIAA pair: distributed electroaerodynamic propulsion optimisation; Eternaus Explorer H₂ airship CFD. Sizing-for-flying-qualities methodology (J. Aircraft) | 4.3 |
| 2026-06-18 / 08-20 | LTA posts: rigid/semi-rigid/blimp explainer; "What is Pathfinder 1 designed to do?" (context items, not flight news) | 3 |
| 2026-07 | Low-Poisson envelope materials; stratospheric early-warning systems paper (appendix) | 4.5 |
| 2026-08-28 | Geometry-sensitive Munk added-mass framework | 4.3 |
| 2026-09-07 / 09-09 | HAV×WepTac surveillance JV; **Sceye ST1 returns after ~30,000 km / 30 days** | 3 |
| 2026-09 | Envelope shape-generation algorithm; reachable-set day/night energy estimation | 4.2, 4.7 |
| 2026-10-06 | **DRDO HAPS flight test to 21 km** (alias §3) | 3 |
| 2026-10-19 | Ars Technica Sceye ST1 long-form (SoftBank demo detail) | 3 |
| 2026-10-26 | Flying Whales: €40M European support + CARAC capital entry; LCA60T 4 MW hybrid-electric post | 3 |
| 2026-10-27 | **Pathfinder 1 first landing away from home (Salinas)** | 3 |
| 2026-10-30 | Balanced-lift wing-assisted hybrid for wind-turbine logistics (appendix-adjacent) | 4.4 |
| 2026-11-09 | HAV Airlander Freighter vision post | 3 |
| 2026-11-30 | Slipstream rudder flight validation (already-seen §7) | 4.4 |
| 2026-12-04 | Flying Whales tech posts: LCA60T gondola design; piloting a 200 m airship with 30 electric propellers | 3 |
| 2026-12-07 | Pathfinder 1 farthest inland flight to Castle Airport (already-seen §7) | 3 |
| 2026-12-15 | Tethered LTA rescue cabin — design + field validation (very fresh; verify before citing detail) | 4.8 |

## 3. Flight hardware & company progress (Tier 1 / primary)

### [5] Pathfinder 1 flies the coast to Salinas — LTA Research, 2026-10-27
- Link: https://ltaresearch.com/updates/pathfinder-1-flies-the-coast-to-salinas | Tier: 1 | Evidence: primary (operator flight-test post), full text fetched
- Evidence: first landing away from Moffett; longest over-water stretch; crew collected data in moist ocean-air conditions not seen over the Bay.
- Also reported: LTA context posts 2026-06-18 (airship categories explainer) and 2026-08-20 ("What is Pathfinder 1 designed to do?") — useful narration context, also on the fetched Updates index.
- Visuals: `2026-YEAR-001` (link-only, downloaded locally).

### [5] Sceye ST1 — record trans-Pacific stratospheric round trip — PR Newswire/Sceye 2026-09-09; Ars Technica 2026-10-19
- Links: https://www.prnewswire.com/news-releases/sceyes-stratospheric-platform-re-enters-united-states-after-record-breaking-roundtrip-stratospheric-flight-between-us-and-japan-302872972.html · https://arstechnica.com/gadgets/2026/10/trans-pacific-journey-tested-stratospheric-cell-tower-concept-in-japan | Tier: 1 + quality press | Evidence: primary release + independent long-form, both full text fetched
- Evidence (PR): launched 2026-08-09 New Mexico→Japan (13 days), >7 days in Japanese airspace, 16.5–17 km, station-seeking radius as low as 5 km, ~30,000 km / 30 days round trip, returned 2026-09-05; direct-to-device LTE demo with SoftBank (voice/text/data/video, emergency alerts, drone C2), onboard edge computing 68 ms avg round-trip (>40% latency cut vs cloud). Ars adds: auto-navigation waypoint chaining, weather station-keeping behaviour, laser ranging/FSO relay tests, SoftBank indoor/beach/forest throughput tests, next multimonth–year missions planned from 2027.
- Visuals: `2026-YEAR-002` launch photo, `2026-YEAR-003` flight-path map (both link-only).

### [4] DRDO HAPS — India 21 km stratospheric airship test — India Sentinels, 2026-10-06
- Link: https://www.indiasentinels.com/defence-industry/drdo/drdos-haps-india-tests-indigenous-high-altitude-airship-that-could-fill-the-gap-between-drones-and-satellites-7639 | Tier: 1-ish (trade press reporting defence-ministry statement) | Evidence: full text fetched; single-source trade press — corroborate with PIB/MoD before asserting numerals on screen
- Evidence: ADRDE platform reached ~21 km AMSL, held ~20 km >30 min, recovered with data; builds on 2025-05-03 maiden trial (17 km, 62 min). No endurance/induction timeline given.
- Visuals: `2026-YEAR-004` (link-only; article image subject unverified).

### [4] Flying Whales — €40M European support; CARAC capital entry — 2026-10-26
- Links: https://www.flying-whales.com/soutien-europeen-flying-whales-40-millions/ · https://www.flying-whales.com/investissement-carac-flying-whales/ | Tier: 1 | Evidence: operator news index fetched 2026-12-17 (headlines/dates); article bodies not opened this run — fetch before citing amounts/conditions on screen
- Evidence: index headlines dated 26.10.26 announce both items; same index shows Canada FLYING CARE partnership, Mexico MoU (2026-10-25), Blue Water Shipping alliance (2026-06-18), Mines Paris partnership (2026-07-23), digital-continuity/design-to-production post (2026-08-26) — programme momentum, no first-flight claim.

### [3] Flying Whales — LCA60T engineering posts (gondola; 30 electric propellers; 4 MW hybrid-electric) — 2026-10-26 / 2026-12-04
- Links: https://www.flying-whales.com/piloter-dirigeable-200-metres-30-propulseurs/ · https://www.flying-whales.com/gondole-dirigeable-conception-lca60t/ · https://www.flying-whales.com/turbogenerateur-hybride-electrique-lca60t/ | Tier: 1 | Evidence: headlines/index fetched; bodies not opened — title-level only this run
- Evidence: operator publishing design explainers for the 200 m LCA60T (30 electric thrusters, 4 MW embedded system integration). Treat as design-communication, not validation.

### [3] HAV 2026 — WepTac JV (surveillance) + Airlander Freighter vision — HAV News, 2026-09-07 / 2026-11-09
- Links: https://www.hybridairvehicles.com/news/overview/news/hav-signs-joint-venture-with-us-defence-organisation/ · https://www.hybridairvehicles.com/news/overview/blog/airlander-freighter-a-vision-shaped-by-today/ | Tier: 1 | Evidence: news index fetched (headlines/dates); bodies not opened
- Evidence: index shows a US surveillance-aircraft JV with WepTac A.G. (2026-09-07), a Spain collaboration exploration with Defentia (2026-07-30), and the Freighter freight-challenges vision post (2026-11-09). No 2026 flight-test item appeared in the enumerated index (to 2026-05-29). Note for narration framing: the JV item is defence-surveillance business news — report factually, keep repo NMAL framing for any *use* claims.
- Visuals: `2026-YEAR-005` (link-only).

## 4. Papers & preprints (featured; grouped by theme)

Evidence strength: *abstract* = OpenAlex abstract fetched by DOI this run; *title-only* = abstract unavailable (Elsevier) — fetch before citing detail. All DOIs resolve via https://doi.org/&lt;doi&gt;.

### 4.1 Propulsion

- **[4] Ionic wind propulsion demonstrated on a semi-rigid airship** — AIAA, 2026-01 · DOI 10.2514/6.2026-115341 · Evidence: abstract. Corona-discharge ionic propulsion (no moving parts) flown on an LTA proof-of-concept; low thrust/power is offset by buoyant lift at low speed/long duration. Novelty segment candidate.
- **[3] Aerodynamic interference of envelope on contra-rotating propellers** — Drones, 2026-01-28 · DOI 10.3390/drones10020095 · Evidence: abstract (CFD). Envelope proximity causes thrust/efficiency loss and fatigue-relevant unsteady loads; layout guidance for stratospheric CRP placement.
- **[3] Distributed electroaerodynamic propulsion layout optimisation** — AIAA, 2026-06-04 · DOI 10.2514/6.2026-4047 · Evidence: abstract. Bayesian optimisation (RANS + GP surrogate) over thruster position on a low-altitude envelope; longitudinal position dominant; pressure drag on nacelle wall identified.
- **[3] Eternaus Explorer hydrogen airship — analytical + CFD at sea level** — AIAA, 2026-06-04 · DOI 10.2514/6.2026-4045 · Evidence: abstract. 100 m × 16.9 m prestressed-aluminium super-rigid H₂ concept boundary-layer study. (Cluster with above: AIAA 2026 propulsion/hydrogen session pair.)

### 4.2 Hull geometry & design methods

- **[4] Skewed tri-lobed hulls** — The Aeronautical Journal, 2026-02 · DOI 10.1017/aer.2025.10115 · Evidence: abstract (validated OpenFOAM). Same-volume side-lobe skew (up/down/fore/aft) vs middle lobe; aerodynamic efficiency effects quantified.
- **[4] Airship sizing for flying qualities — automated methodology** — J. Aircraft, 2026-06-17 · DOI 10.2514/1.c038971 · Evidence: abstract. Extends volume/mass sizing algorithms with flying-qualities-driven sizing for unmanned low- and high-altitude designs.
- **[3] Novel envelope shape-generation algorithm for LTA systems** — Aerospace Science & Technology, 2026-09-14 · DOI 10.1016/j.ast.2026.113797 · Evidence: **title-only** (no abstract retrievable).
- *Grouped exemplar (rejected-low, §9): multi-objective RL design-optimisation variants (e.g. DOI 10.3390/aerospace13060504, 2026-05-28) — abstract not fetched; fetch before any use.*

### 4.3 Aerodynamics & flight dynamics

- **[4] Geometry-sensitive Munk-type added-mass framework** — Aerospace, 2026-08-28 · DOI 10.3390/aerospace13090775 · Evidence: abstract. Classical Munk ellipsoidal added-mass limits for slender hulls; contour-based generalisation preserving the ellipsoidal limit. Directly relevant to repo `NOMENCLATURE.md`/game added-mass modelling.
- **[3] CFD-based coupled aero-dynamic modelling + full-envelope control (semi-rigid)** — Drones, 2026-03-26 · DOI 10.3390/drones10040241 · Evidence: abstract. CFD aero database over wide α/β → 6-DOF model → gain-scheduled autonomous control.
- *Grouped exemplar (rejected-low): nonlinear longitudinal dynamics of hybrid airship incl. apparent mass — IEEE SPACE, 2026-07 · DOI 10.1109/space70111.2026.11741668 · Evidence: title-level only. (Added-mass thread with the Munk item above.)*

### 4.4 Guidance, control & flexible structures

- **[3] Servo-elastic control of flexible airship with vectored propellers** — Aerospace, 2026-03-15 · DOI 10.3390/aerospace13030275 · Evidence: abstract. FSI deformation moves actuators → force errors; composite tracking + elastic-suppression control.
- **[3] RL control of hybrid airship on high-fidelity digital twin** — AIAA, 2026-01-08 · DOI 10.2514/6.2026-2401 · Evidence: abstract. 6-DOF twin (hull aero + rotor + actuator dynamics); learned policy <3.5 m RMS tracking on unseen missions (simulation claim).
- **[3] Disturbance-resilient path-following (curvature-aware LOS + super-twisting)** — Drones, 2026-01-09 · DOI 10.3390/drones10010047 · Evidence: abstract. ESO + barrier-Lyapunov constraint handling for unmanned airships in wind/noise.
- **[3] Guiding vector-field path-following for underactuated stratospheric airship** — JGCD, 2026-11-23 · DOI 10.2514/1.g010119 · Evidence: abstract. 6-DOF model → implicit-path vector field → backstepping controller with zero-dynamics proof.
- **[4] Slipstream rudder — flight validation** — *already-seen, §7*.

### 4.5 Envelope materials & structures

- **[4] Biaxial constitutive relation & strength criterion for stratospheric envelope** — Aerospace, 2026-02-03 · DOI 10.3390/aerospace13020147 · Evidence: abstract. Modified cruciform biaxial specimen (double-layer heat-sealed loading arms) + DIC; orthotropic nonlinear behaviour of the load-bearing layer.
- **[4] Volume deformation of airship with orthotropic material (calc/sim/measure)** — Materials & Design, 2026-02-12 · DOI 10.1016/j.matdes.2026.115646 · Evidence: abstract. Three theoretical models + FE membrane + non-contact 3D reconstruction of a scaled airship under overpressure.
- **[3] Tension–tension fatigue of envelope composites vs temperature** — Composite Structures, 2026-05-12 · DOI 10.1016/j.compstruct.2026.120456 · Evidence: **title-only**.
- **[3] Heat-sealing influence on envelope permeation performance** — Springer chapter, 2026-10-10 · DOI 10.1007/978-981-92-6141-3_52 · Evidence: title-level. (Helium-barrier process thread.)
- **[3] Assembly method for large CFRP spokes (semi-rigid stratospheric)** — AST, 2026-01 (month) · DOI 10.1016/j.ast.2025.110673 · Evidence: **title-only**.
- *Grouped exemplar (rejected-low): low-Poisson's-ratio envelope materials — structural design & mechanics — 2026-07-08 · DOI 10.1360/sspma-2025-0613 · Evidence: title-level only.*
- **[3] Passive radiative cooling of stratospheric envelopes (microporous coatings)** — Advances in Space Research, 2026-05-29 · DOI 10.1016/j.asr.2026.05.085 · Evidence: **title-only**.

### 4.6 Aerostatics & thermal

- **[3] Phase-change experimental system for buoyancy control — development & test** — Int. J. Refrigeration, 2026-01 (month) · DOI 10.1016/j.ijrefrig.2025.10.014 · Evidence: **title-only** (title claims performance test — verify before any number on screen).
- **[3] Ground inflation & lifting of a non-formed stratospheric airship (simulation)** — AST, 2026-05-25 · DOI 10.1016/j.ast.2026.112689 · Evidence: **title-only**.
- **[3] Intelligent control & energy management for stratospheric telecom airships (18–25 km)** — 2025-12-30 · DOI 10.15587/1729-4061.2025.346938 · Evidence: abstract. STM32 + LoRa telemetry + dynamics model prototype (in-window Christmas-week item).

### 4.7 Energy, communications & trajectory

- **[4] Sustained 103.125 Gbps bidirectional FSO airship-to-ground link, 216 min** — Optics Letters, 2026-04-07 · DOI 10.1364/ol.587688 · Evidence: abstract. 420 m altitude, 1,395 m slant (Ningbo coast), dual-polarisation QPSK; station-keeping attitude jitter is the core problem solved. Strong segment candidate.
- **[3] Fast reachable-set estimation under day–night energy constraints** — Aerospace, 2026-09-30 · DOI 10.3390/aerospace13100891 · Evidence: abstract. Coupled wind + battery-SOC trajectory ensembles (RK4 + alpha shapes) for safety volumes.
- **[3] Stratospheric airship energy-system capacity sizing & feasibility** — J. Intelligent & Robotic Systems, 2026-10-08 · DOI 10.1007/s42401-026-00550-6 · Evidence: **title-only**.
- **[grouped] Station-keeping / coverage / circumnavigation control flood** — exemplars (all disposition `rejected-low`, grouped — §9): TD-MPC station-keeping (2026-01-01, DOI 10.1109/taes.2026.3722785), MPC under predicted wind (2026-09-01, DOI 10.1088/1742-6596/3308/1/012007), thermal-aware DRL station-keeping (2026-10-25, DOI 10.2514/1.c039022). Evidence: title-level. ~40 further near-variant papers likewise grouped — the year's dominant academic theme; narrate as one trend, not 40 segments.

### 4.8 Science missions, rescue & exotic

- **[3] In-situ airship measurements of nitrate photolysis / HONO source** — GRL, 2026-06-12 · DOI 10.1029/2026gl121977 · Evidence: abstract. Tethered airship vertical profiles (Nanjing): photolysis aloft ≈1.8× surface, materially feeding surface HONO via mixing. Airship-as-science-platform proof point.
- **[3] Robotic airship measuring CERN LHC stray magnetic field** — Frontiers in Robotics & AI, 2026-10-16 · DOI 10.3389/frobt.2026.1926428 · Evidence: abstract. GPS-denied cavern flight for field mapping near fragile detectors. Audience-friendly segment.
- **[3] Tethered LTA cabin for emergency rescue — design & field validation** — Aerospace, 2026-12-15 · DOI 10.3390/aerospace13121187 · Evidence: abstract (2 days old at run date — re-verify before scripting). Annular He envelope + stabilising balloon + 4 thrusters + multi-point mooring; workshop finding: knotting cuts cord strength ~49% → sewn terminations + 2× margin.
- **[3] Airship feasibility & trade-offs for Martian exploration** — AST, 2026-05-30 · DOI 10.1016/j.ast.2026.112717 · Evidence: abstract. Distributed electric propulsion + solar endurance scaled to Mars atmosphere; months-scale monitoring rationale.

## 5. Certification / policy

- **[4] Cargo airship site selection under emerging EASA standards (GIS multi-criteria)** — Aviation, 2026-09-22 · DOI 10.3846/aviation.2026.28122 · Evidence: abstract. Aligns site choice to forthcoming EASA NPA 2025-04 / SC-GAS constraints — the year's closest thing to a certification-framework paper found.
- **[3] Manned airship lightning protection & airworthiness validation (AS700)** — 2026-02-01 · DOI 10.16615/j.cnki.1674-8190.2026.01.08 · Evidence: abstract (EN via OpenAlex; Chinese journal). Lightning channel design + compliance verification method for a crewed design.
- **Prelude (out-of-window, context only):** LTA Pathfinder 1 Exhibition Airworthiness Certificate, posted 2026-12-10 — *2025*, i.e. 15 days before the window opens; usable as a Christmas-2025 framing beat if labelled with its real date, per house rules. No FAA/EASA primary certification news item was found in-window this run (see gaps, §8).

## 6. History-segment candidates (for the mandatory history slot)

- **90 years since the Hindenburg disaster** (6 May 1937 → May 2026; repo calendar `../AIRSHIP_HISTORY.md` DOY 126). Anniversary framing for a safety-progress beat — pair with §5 certification items. Handle per house sensitivity rules.
- **Sceye ST1 vs Graf Zeppelin's 1929 Pacific crossing** — Ars/PR frame ST1 (≈97 years later) as the first stratospheric round-trip Pacific airship flight; Graf Zeppelin's Tokyo→Los Angeles leg was 23–26 Aug 1929 (repo calendar DOY 238). Same late-August seasonal window, different century — natural history-segment bridge.
- **Pathfinder 1 at Salinas** — LTA's own post notes Salinas Municipal Airport's WWII Army Air Field anti-submarine patrol history; a self-contained local-history beat with a primary source already fetched (no extra licence risk beyond the post's photo).
- Note: 2026 also marks 50 years since the Airship Industries/Dunlop SK-600 era developments — *not* verified this run; do not use without sourcing.

## 7. Already-seen items re-included for year scope (W49/W50 digests; not re-appended)

| Item | Date | Rel. | Digest |
|---|---|---:|---|
| Pathfinder 1 → Castle Airport (farthest inland) | 2026-12-07 | 5 | 2026-W50 |
| Slipstream rudder: interference + flight validation (yaw ratio peak 20.55; −13.7% startup accel) | 2026-11-30 | 4 | 2026-W50 |
| STRATOS airship shaping tool (SoftwareX) | 2026-12 (month) | 3 | 2026-W50 |
| Tethered docking dynamics (AST) | 2026-12 (month) | 3 | 2026-W50 |
| Stratospheric battery SOC-SOH joint estimation DAEKF (CJA) | 2026-12 (month) | 3 | 2026-W50 |
| Adaptive-interval hierarchical RL path planning (Drones) | 2026-12-10 | 3 | 2026-W50 |
| CBDI multi-envelope trajectory tracking (arXiv:2612.04255) | 2026-12-02 | 3 | 2026-W50 |
| Fuzzy-logic controller, uncrewed airship + slung payload (DSA) | 2026-11-28 | 3 | 2026-W50 |
| Pontryagin differential-thrust guidance (ASR) | 2026-08-20 (OpenAlex day date; journal month-precision in W49) | 3 | 2026-W49 |

Evidence lines for these live in `2026-W49.md` / `2026-W50.md` — reuse, do not re-derive.

## 8. Gaps, zero-yield checks & honesty notes

- **Zeppelin NT:** press page fetched — no dated 2026 press release surfaced (seasonal flight operations only). Recorded as zero-yield, not as "nothing happened".
- **Kelluu / Goodyear:** kelluu.de returned a parked-domain/impressum redirect; goodyear.com returned HTTP 403. No 2026 item taken from either.
- **HAV Jan–Apr 2026:** news index enumerated only to 2026-05-29 ("load more"); earlier 2026 items not enumerated this run.
- **Flying Whales Jan–early-Apr 2026:** Actualités p.5 not fetched (enumeration starts 2026-04-22 on p.4).
- **Tier-4 websearch failed** (Bing/Mojeek locale spam, incl. via CLI `--engine bing`); all Tier-1 facts above come from direct fetches of operator/press pages.
- **8 featured DOIs are metadata-only** (Elsevier abstracts absent from OpenAlex and Semantic Scholar): CFRP spokes, phase-change buoyancy, envelope fatigue, ground inflation, radiative cooling, shape generation, energy-capacity sizing + (appendix) envelope Δp prediction. Their relevance is capped at 3 and no numeric claim from them may reach narration without a publisher fetch.
- **Crossref "hybrid airship" bibliographic query is unusable at year scale** (96,009 hits); the topical screen relied on OpenAlex `title.search` + title filtering of Crossref "airship"/"stratospheric airship" passes. A full-text year sweep would likely add adjacent items — this dossier claims *title-screened* completeness, not exhaustive full-text coverage.
- **Window ends 2026-12-17**, ~2 weeks before year-end: late-December items (incl. any Pathfinder Christmas flights) are not yet covered. Re-run a short top-up digest for 2026-12-18→31 before locking the script.
- **DRDO item is single-source trade press** (ministry statement via India Sentinels) — corroboration advised before on-screen numerals.
- **Sceye figures are operator-reported** (PR) with independent Ars Technica corroboration of the mission narrative; treat range/duration as company-reported.

## 9. Appendix — rejected this run (128 topical, `rejected-low` in seen-store)

Recorded per-item in `research/seen.jsonl` (`week: 2026-year`, relevance 2). Dominant groups at title screen:

- **Stratospheric station-keeping / circumnavigation / coverage / formation control variants** (RL/MPC/backstepping permutations, ~40 titles) — grouped under §4.7 cluster; exemplars kept.
- **Airship-assisted communications networking** (6G/HSR/mmWave resource allocation, ~15) — platform-as-premise, low airship-engineering content.
- **Multi-airship coordination/localisation** variants (~10) — grouped, low individual novelty.
- **Planetary Zenodo cluster** (Titan airship computed studies, 2026-11-16, ×6 near-duplicate deposits, DOI prefix 10.5281/zenodo.24286xxx; full DOIs per-item in seen-store) — self-published computed studies, relevance ≤2; Mars AST item (§4.8) covers the peer-reviewed version of this beat.
- **History/sociology/culture** (phantom airships already rejected W50; CargoLifter-hangar tourism chapter 2026-01-21; Italia-expedition support history 2025-12-29) — no engineering progress content; history-slot candidates handled in §6 only with sourcing.
- **Micro/indoor scale** (SMA valve already rejected W50; indoor docking MPC kept out as out-of-scope for a development-progress narrative) and **single-parameter RL design variants** — grouped under §4.2/§4.4 exemplars.
- API noise screened before the 168 (1,635 unique non-topical) is not recorded per-item, consistent with W49 practice.

## 10. Visuals harvested

Per runbook link-first policy; all 6 assets downloaded locally via `tools/fetch_assets.py --week 2026-year` (gitignored `research/assets-local/2026-year/`, download log `download-log-20261217T142617Z.json`). **All are `link-only`** — none cleared for publication embedding without licence/permission; recreate or link per segment. Reusable earlier assets: `2026-W50-001..013` (Pathfinder/STRATOS/docking/SOC-SOH figures, local stills already downloaded).

| Asset | Item | Type | Rights |
|---|---|---|---|
| 2026-YEAR-001 | Pathfinder 1 descent at Salinas (LTA) | photo | link-only |
| 2026-YEAR-002 | Sceye ST1 launch 2026-08-09 (Sceye/PRN) | photo | link-only |
| 2026-YEAR-003 | Sceye ST1 Pacific route map 2026-09-01 (via Ars) | map | link-only — recreate from PR facts preferred |
| 2026-YEAR-004 | DRDO HAPS article image (India Sentinels) | photo | link-only, subject unverified |
| 2026-YEAR-005 | Airlander ISR image (HAV) | photo | link-only |
| 2026-YEAR-006 | Flying Whales €40M post image | photo | link-only |

Zero assets recorded for paper items not opened in full this run (abstracts only) — never invented figure numbers/captions/dimensions, per runbook.

## Your notes

_(blank — owner decisions pending: final `VIDEOGENERATION.md` format/length rules, segment selection from the 48-item pool, any items to exclude/add, late-December top-up run.)_
