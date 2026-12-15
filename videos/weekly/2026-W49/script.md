# OpenAirship Weekly - 2026-W49 - Narration script (as spoken)

Generated from `scenes.json` by `build_video.py`. The research digest summary follows below the divider.

## s1 - Title - OpenAirship Weekly - 2026-W49 (LZ 127 render background)

OpenAirship Weekly, week 49. An A I generated research summary, 30 November to 6 December 2026. Run date 15 December 2026, by Muse Ember 1.1 Free.

## s2 - Agenda - 3 external items + repo + deep dive + history (thumbnails)

Agenda. Three external research items, then this repository this week, a deep dive on differential thrust turning, risks and next week, this week in airship history, and sources and caveats.

## s3 - External 1 - Slipstream rudder (Aeronautical Journal, 2026-11-30) + schematic

An all-moving rudder partly immersed in the propeller slipstream is predicted to give yaw moment augmentation ratios greater than one, peaking at twenty point five five. Net longitudinal propulsive force is predicted to fall by up to eleven percent. Matched scale indoor flight tests against a bow propeller baseline showed yaw manoeuvrability at near zero airspeed, and a thirteen point seven percent reduction in mean peak horizontal acceleration during startup. Closed loop performance still remains to be assessed.

## s4 - External 2 - Trajectory tracking CBDI (arXiv, 2026-12-02) + Figs.2/14 slideshow

A preprint dated the 2nd of December 2026 proposes unified, constraint embedded dynamic inversion for multi envelope trajectory tracking of unmanned airships. Its figures compare three dimensional trajectories under the proposed controller against baselines, nominally and in a transient gust test.

## s5 - External 3 - Differential-thrust turning guidance (Adv. Space Research, 2026-12) + figs slideshow

A December 2026 paper in Advances in Space Research proposes a guidance method for turning a stratospheric airship by differential thrust, based on Pontryagin's maximum principle. The paper's diagrams are shown on screen: two side thrusters, T 1 and T 2, and compared trajectories labelled T R A 0 to T R A 4. This is scope B material, at title and figure level only this run, with no abstract available.

## s6 - This repository this week (no commits in window) + LZ 127 render

This repository this week, from committed git history only. There were no commits between the 30th of November and the 6th of December. The repository was initialised on the 8th of December, after this window closed, and the week 50 baseline backfill was reported on the 13th of December. Neither is counted as week 49 progress.

## s7 - Deep dive - differential-thrust turning heading histories (paper figure)

Deep dive: turning by differential thrust. The heading histories compare five trajectory variants over forty five hundred seconds. One variant, the green T R A 0 curve, overshoots to about forty degrees near twenty seven hundred seconds. The others step through plateaus near twenty eight degrees, then fifteen. Without the paper's caption, which variant is the proposed method is not claimed here. Treat this as a simulation comparison only: stratospheric turning is a slow, minutes long guidance problem.

## s8 - Risks and next week

Risks tracked in the checklist include envelope failure, insufficient buoyancy margin, propulsion failure, regulatory delay, material cost overruns, weather variability, helium supply and cost, hangar infrastructure, envelope ageing, certification uncertainty, thermal and altitude control, and ground handling accidents. Next week, watch the slipstream rudder closed loop question, and progress towards phase four to six tasks.

## s9 - History - Meusnier Academy memoir/design, Dec 1783 + PD engraving

This week in airship history, December 1783. Jean Baptiste Marie Meusnier read his memoir on the equilibrium of aerostatic machines before the French Academy of Sciences. His dirigible design combined an elongated envelope about eighty four metres long, an internal ballonet for trim, three propellers, and a boat shaped gondola. Why it matters today: pressure trim, a streamlined hull, and aft propulsion with a rudder are still the configuration our helium baseline assumes.

## s10 - Sources and caveats

Sources in short form are on screen, with full links in the episode notes. Two of this week's items were first reported in the week 50 baseline backfill, and say so in the notes. Caveats: concept phase, nothing certified, scope A versus B undecided, and materials are estimates, not design allowables.

---

# OpenAirship Weekly — 2026-W49

- **Window:** 2026-11-30 → 2026-12-06 (ISO week 49) | Run date: 2026-12-15 | Run by: Muse Ember 1.1 Free (OpenCode, manual agent run, owner-requested retrospective run for week 49)
- **Candidates evaluated (topical):** 11 | Kept (new): 1 | Rejected (new): 2 | Duplicates already in seen-store from the W50 baseline backfill (2026-11-28→12-13): 8 | Screened-out API noise: 57
- **Overlap disclosure:** items 1–2 below were first reported in the 2026-W50 baseline episode (its window covered this week); they are W49-dated and are covered again here per the owner's W49 run request. Full digest: `research/2026-W49.md`.

## External items in this episode

### 1. Slipstream rudder configuration for airships — The Aeronautical Journal, 2026-11-30 (first reported in W50 baseline)
- Link: https://doi.org/10.1017/aer.2026.10276 | Tier: 2 | Evidence: peer-reviewed, abstract via Crossref (W50 run)
- Tags: A/adjacent · T2.4, T1.2. Visual: labelled recreated schematic (publisher full text unavailable).

### 2. Unified Constraint-Embedded Dynamic Inversion for Multi-Envelope Trajectory Tracking — arXiv, 2026-12-02 (first reported in W50 baseline)
- Link: https://arxiv.org/abs/2612.04255v1 | Tier: 2 | Evidence: preprint, abstract + figure captions via arXiv (W50 run)
- Tags: adjacent · T3.2, T2.4. Visuals: Figs. 2/14 slideshow (assets 2026-W50-003/004, link-only local embed with credit).

### 3. Pontryagin Maximum Principle–Based guidance for differential thrust turning stratospheric airships — Advances in Space Research, 2026-12 (new this run)
- Link: https://doi.org/10.1016/j.asr.2026.08.060 | Tier: 2 | Evidence: peer-reviewed, title/metadata only (closed access; no abstract retrieved; publisher-CDN figures inspected)
- Tags: B · T3.2, T2.4. Visuals: gr1 differential-thrust schematic + gr2 trajectories slideshow, gr4 heading histories in deep dive (assets 2026-W49-001..003, link-only local embed with credit).

## History — "This week in airship history" (2026-W49):
- **Meusnier Academy memoir/design** — December 1783 (repo calendar: 3 Dec 1783). December 1783 Academy reading verified via Complete Dictionary of Scientific Biography (encyclopedia.com, opened 2026-12-15); design details per Wikipedia. Ballonet trim + streamlined hull + stern propulsion/rudder still underpin the checklist baseline. Visual: public-domain engraving (asset 2026-W49-004).

## Rejected / duplicates (see research/2026-W49.md for full tables)
- Rejected-low (new): CubeHAPS thermal-imaging pilot study (2026-12-02, relevance 2 — application paper); stratospheric hose for solar radiation management (relevance 1).
- Duplicates (already in seen-store from W50 baseline): Deep-Q charging (rejected), phantom airships (rejected), micro-airship valve (rejected), STRATOS / tethered docking / battery SOC-SOH (kept there; month-precision dates unplaceable in W49 vs W50).

Counts reconcile: 11 topical candidates = 1 kept (new) + 2 rejected-low (new) + 8 duplicates. New dispositions appended to `research/seen.jsonl`; new assets 2026-W49-001..004 appended to `research/assets.jsonl`.
