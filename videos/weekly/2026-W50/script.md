# OpenAirship Weekly - 2026-W50 - Narration script (as spoken)

Generated from `scenes.json` by `build_video.py`. The research digest follows below the divider.

## s1 - Title - OpenAirship Weekly - 2026-W50

Hello, I am Amy Medium, the narrator voice for OpenAirship Weekly, generated with the Piper text to speech model. Welcome to OpenAirship Weekly, week 50. An A I generated research summary, 28 November to 13 December 2026. Run date 13 December 2026, by Muse Ember 1.1 Free.

## s2 - Agenda - external items + repo + deep dive + history

Agenda. Eight external research items, then this repository this week, a deep dive on the slipstream rudder numbers, risks and next week, this week in airship history, and sources and caveats.

## s3 - External 1 - Pathfinder 1 Castle Airport flight (2026-12-07)

On the 7th of December 2026, Pathfinder 1 left Moffett Federal Airfield and flew east across the Carquinez Strait to Castle Airport in Merced County, California. It was the farthest the airship had travelled over land to date. In drier air, the crew practised managing humidity effects: denser air increases static lift, and also increases hull and fin aerodynamic force at a given airspeed.

## s4 - External 2 - Slipstream rudder (Aeronautical Journal, 2026-11-30)

An all-moving rudder partly immersed in the propeller slipstream is predicted to give yaw moment augmentation ratios greater than one, peaking at twenty point five five. Net longitudinal propulsive force is predicted to fall by up to eleven percent. Matched scale indoor flight tests against a bow propeller baseline showed yaw manoeuvrability at near zero airspeed, and a thirteen point seven percent reduction in mean peak horizontal acceleration during startup. Closed loop performance still remains to be assessed.

## s5 - External 3 - Fuzzy Logic Controller, slung payload (DSA, 2026-11-28)

A journal paper dated the 28th of November 2026 reports implementing a fuzzy logic controller for an uncrewed airship carrying a slung payload. Title and metadata only were fetched this run, so details beyond the title are not claimed here.

## s6 - External 4 - RL path-planning, stratospheric (Drones, 2026-12-10)

An open access journal paper dated the 10th of December 2026 proposes an adaptive interval, hierarchical reinforcement learning, path planning method for a stratospheric airship. This is scope B material: a stratospheric vehicle, not the conventional scope A airship.

## s7 - External 5 - Trajectory tracking, CBDI (arXiv, 2026-12-02)

A preprint dated the 2nd of December 2026 proposes unified, constraint embedded dynamic inversion for multi envelope trajectory tracking of unmanned airships. Its figures compare three dimensional trajectories under the proposed controller against baselines, nominally and in a transient gust test.

## s8 - External 6 - STRATOS tool (SoftwareX, 2026-12)

A December 2026 journal paper describes STRATOS, a software tool for rapid airship transformation and optimised shaping. The paper's own architecture diagram and interface screenshots are shown on screen, under a C C B Y licence. No performance numbers are claimed here.

## s9 - External 7 - Tethered docking dynamics (AST, 2026-12)

A December 2026 paper in Aerospace Science and Technology studies airship dynamics during a tethered docking manoeuvre. Its reference frame diagram is shown on screen, under a C C B Y licence.

## s10 - External 8 - Battery SOC/SOH, DAEKF (CJA, 2026-12)

A December 2026 Chinese Journal of Aeronautics paper addresses multi time scale joint estimation of battery state of charge and state of health for stratospheric airships, based on the D A E K F method. The system schematic and cell voltage results from the paper are shown on screen.

## s11 - This repository this week (committed git history only)

This repository this week, from committed git history only. The repository was initialised on the 8th of December. On the 13th of December, the weekly video generation prompt and the cropped P D F still rule were committed. Research and video working tree files from this run are uncommitted, and are not counted as committed progress. The aircraft on screen is our own R L 01 concept animation, not a real flight.

## s12 - Deep dive - slipstream rudder numbers (recreated chart)

Deep dive: the slipstream rudder numbers, recreated from the abstract. Yaw moment peaks at twenty point five five times the baseline. Predicted net propulsive force falls by up to eleven percent. Startup peak acceleration falls by thirteen point seven percent in tests. Each bar uses its own scale, so lengths are not directly comparable. The authors state closed loop performance remains to be assessed, so treat this as open loop evidence, not a flight ready controller.

## s13 - Risks and next week

Risks tracked in the checklist include envelope failure, insufficient buoyancy margin, propulsion failure, regulatory delay, material cost overruns, weather variability, helium supply and cost, hangar infrastructure, envelope ageing, certification uncertainty, thermal and altitude control, and ground handling accidents. Next week, watch the slipstream rudder closed loop question, and progress towards phase four to six tasks.

## s14 - History - Haenlein IC-engine test, 13 Dec 1872

This week in airship history, the 13th of December 1872. Paul Haenlein tested the first airship powered by an internal combustion engine at Brunn, reaching nineteen kilometres per hour. The engine ran on coal gas taken from the envelope itself. Why it matters today: burning lift gas trades buoyancy for propulsion, a safety and mass budget lesson that still shapes our helium baseline and propulsion integration work.

## s15 - Sources and caveats

Sources in short form are on screen, with full links in the episode notes. Caveats: concept phase, nothing certified, scope A versus B undecided, and materials are estimates, not design allowables.

---
# OpenAirship Weekly — 2026-W50

- **Window:** 2026-11-28 → 2026-12-13 (baseline backfill; normal runs are strict 7-day) | Run date: 2026-12-13 | Run by: Muse Ember 1.1 Free (OpenCode, manual agent run)
- **Candidates evaluated:** 13 | Kept: 8 | Rejected: 5 (low: 3, out-of-window: 2) | Duplicates merged: 1 (Drones paper in both OpenAlex and Crossref — counted once)

## Direct airship progress (relevance ≥ 4)

### [9] Pathfinder 1 Flies Inland to Castle Airport — LTA Research, 2026-12-08 (flight 2026-12-07)
- Link: https://ltaresearch.com/updates/pathfinder-1-flies-inland-to-castle-airport | Tier: 1 | Evidence: primary source (operator's own flight-test report), full text fetched
- Tags: A · checklist T5.3, T5.4, T2.3
- Evidence: "On December 7th, 2026, Pathfinder 1 left Moffett Federal Airfield and flew east across the Carquinez Strait to Castle Airport in Merced County, California. It was the farthest the airship has traveled over land to date" — humidity effects crew practised managing: denser (drier) air increases static lift because the helium envelope displaces heavier air, and increases hull/fin aerodynamic force at a given airspeed.
- Your notes: _(agent leaves blank)_

### [10] Slipstream rudder configuration for airships: design, interference analysis, and flight validation — The Aeronautical Journal (Cambridge), 2026-11-30
- Link: https://doi.org/10.1017/aer.2026.10276 | DOI: 10.1017/aer.2026.10276 | Tier: 2 | Evidence: peer-reviewed, abstract fetched via Crossref
- Tags: A/adjacent · checklist T2.4 (stability & control), T1.2 (propulsion integration)
- Evidence (abstract): an all-moving rudder partially immersed in the propeller slipstream is predicted to give yaw-moment augmentation ratios "greater than one … peaking at 20.55", with an up-to-11% net longitudinal propulsive force reduction predicted; matched-scale indoor flight tests vs a bow-propeller baseline showed yaw manoeuvrability at near-zero airspeed and "a 13.7% reduction in mean peak horizontal acceleration during startup". Authors state closed-loop performance remains to be assessed.
- Also reported: —
- Your notes: _(agent leaves blank)_

### [11] Implementation of a Fuzzy Logic Controller for an Uncrewed Airship with a Slung Payload — Canadian Science Publishing (DSA), 2026-11-28
- Link: https://doi.org/10.1139/dsa-2026-0037 | Tier: 2 | Evidence: peer-reviewed (title/metadata via OpenAlex; abstract not fetched this run)
- Tags: A/adjacent · checklist T3.2 (navigation/guidance), T1.5? 
- Evidence: title-level only this run — see Link before citing details.
- Your notes: _(agent leaves blank)_

### [12] Adaptive-Interval Hierarchical Reinforcement Learning Path-Planning Method for Stratospheric Airship — Drones (MDPI), 2026-12-10
- Link: https://doi.org/10.3390/drones10120920 | Tier: 2 | Evidence: peer-reviewed open access (title/metadata via Crossref + OpenAlex)
- Tags: B · checklist T3.2 (navigation/guidance), §1.1 option B inputs
- Your notes: _(agent leaves blank)_

### [13] Unified Constraint-Embedded Dynamic Inversion for Multi-Envelope Trajectory Tracking of Unmanned Airships — arXiv, 2026-12-02
- Link: https://arxiv.org/abs/2612.04255v1 | Tier: 2 | Evidence: preprint (abstract fetched via arXiv API)
- Tags: adjacent · checklist T3.2, T2.4
- Your notes: _(agent leaves blank)_

### [14] STRATOS: Software-based tool for rapid airship transformation & optimized shaping — SoftwareX (Elsevier), 2026-12
- Link: https://doi.org/10.1016/j.softx.2026.103036 | Tier: 2 | Evidence: peer-reviewed (title/metadata only; Crossref record carries no abstract)
- Tags: A/B · checklist T1.3 (hull geometry), T4.1 (CAD), T4.2 (simulation)
- Your notes: _(agent leaves blank)_

### [15] Airship dynamics in a tethered docking maneuver — Aerospace Science and Technology (Elsevier), 2026-12
- Link: https://doi.org/10.1016/j.ast.2026.113305 | Tier: 2 | Evidence: peer-reviewed (title/metadata only; Crossref record carries no abstract)
- Tags: A/adjacent · checklist T3.5 (ground support/mooring), T2.4
- Your notes: _(agent leaves blank)_

### [16] Multi-time scale joint estimation of SOC-SOH for stratospheric airship energy storage battery systems based on DAEKF — Chinese Journal of Aeronautics (Elsevier), 2026-12
- Link: https://doi.org/10.1016/j.cja.2026.104173 | Tier: 2 | Evidence: peer-reviewed (title/metadata only this run — DAEKF)
- Tags: B · checklist T3.1 (power system / batteries)
- Your notes: _(agent leaves blank)_

## History — "This week in airship history" (2026-W50):
- **Pathfinder 1 Castle Airport flight** — 2026-12-07 (flew east across the Carquinez Strait to Castle Airport, Merced County, CA; farthest land-to-airport distance for an airship). Verified primary source: LTA Research post, 2026-12-08. Why it matters: demonstrates a real flight test of the new airship (Pathfinder 1) achieving the longest overland run to date — a milestone for OpenAirship/Open LTA.

## Papers and preprints (relevance 3)
- [12] Drones MDPI path-planning RL method, 2026-12-10 (T3.2, B)
- [13] arXiv unified constraint-inverted multi-envelope trajectory tracking, 2026-12-02 (T3.2, T2.4)
- [14] STRATOS software tool for rapid airship transformation & optimized shaping, 2026-12 (T1.3, T4.1, T4.2)
- [15] Airship dynamics in tethered docking maneuver, 2026-12 (T3.5, T2.4)
- [16] DAEKF joint SOC-SOH estimation for stratospheric airship batteries, 2026-12 (T3.1)

## Adjacent enabling tech
- [10] Slipstream rudder configuration (A/adjacent, T2.4, T1.2) — yaw-moment augmentation >1, net propulsive force reduction 11%, near-zero airspeed manoeuvrability.
- [12] RL path-planning for stratospheric airship (B, T3.2).
- [14] STRATOS tool (A/B, T1.3, T4.1/4.2).

## Certification / policy
- None found in window.

## Appendix — rejected this week
| Title | Reason | Disposition |
|---|---|---|
| A lightweight rapid-action valve actuated by shape memory alloy: Application in a jet-propelled micro airship (Sensors & Actuators A, 2026-12) | Relevance 2 — micro-scale jet vehicle; speculative without abstract | rejected-low |
| Enhanced Parameterized Deep Q-network for Hybrid Charging Control in Airship-Anchored Multi-UAV Networks (arXiv, 2026-12-04) | Relevance 2 — airship is a charging-platform premise for UAV network, not airship engineering progress | rejected-low |
| The social production of the extraordinary: phantom airships 1896–1897 (Praxis Sociologique, 2026-12-02) | Relevance 1 — history/sociology, no engineering content | rejected-low |
| What is 'stratospheric airship platform' that DRDO has tested in Madhya Pradesh? (India Sentinels) | Out of window — fetched page dated 2025-05-04; surfaced by Tier-4 websearch with no visible date. Lesson recorded in sources.md | rejected-out-of-window |
| Stratospheric airship flew from US to Japan to test sky cell (Ars Technica, 2026-10) | Out of window for this baseline (month from URL/snippet; full page not fetched this run) | rejected-out-of-window |

Counts reconcile: 13 evaluated = 8 kept + 3 rejected-low + 2 rejected-out-of-window. All 13, plus 8 seeds from `OpenAirship_TODO.md`, are recorded in `research/seen.jsonl`.
