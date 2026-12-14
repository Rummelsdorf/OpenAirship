# OpenAirship Weekly — 2026-W50

- **Date range:** 2026-11-28 → 2026-12-13 (baseline backfill; normal runs are strict 7-day) | Run date: 2026-12-13 | Run by: Muse Ember 1.1 Free (OpenCode, manual agent run)
- **Candidates evaluated:** 13 | Kept: 8 | Rejected: 5 (low: 3, out-of-window: 2) | Duplicates merged: 1 (Drones paper in both OpenAlex and Crossref — counted once)

## Direct airship progress (relevance ≥ 4)
- [9] Pathfinder 1 Flies Inland to Castle Airport — LTA Research, 2026-12-08 (flight 2026-12-07) | Tier 1 | Evidence: primary source (operator's own flight-test report), full text fetched
- [10] Slipstream rudder configuration for airships: design, interference analysis, and flight validation — The Aeronautical Journal (Cambridge), 2026-11-30 | Tier 2 | Tags A/adjacent · T2.4, T1.2
- [11] Implementation of a Fuzzy Logic Controller for an Uncrewed Airship with a Slung Payload — Canadian Science Publishing (DSA), 2026-11-28 | Tier 2 | Tags A/adjacent · T3.2
- [12] Adaptive-Interval Hierarchical Reinforcement Learning Path-Planning Method for Stratospheric Airship — Drones (MDPI), 2026-12-10 | Tier 2 | B · T3.2
- [13] Unified Constraint-Embedded Dynamic Inversion for Multi-Envelope Trajectory Tracking of Unmanned Airships — arXiv, 2026-12-02 | Tier 2 | adjacent · T3.2, T2.4
- [14] STRATOS: Software-based tool for rapid airship transformation & optimized shaping — SoftwareX (Elsevier), 2026-12 | Tier 2 | A/B · T1.3, T4.1, T4.2
- [15] Airship dynamics in a tethered docking maneuver — Aerospace Science and Technology (Elsevier), 2026-12 | Tier 2 | A/adjacent · T3.5, T2.4
- [16] Multi-time scale joint estimation of SOC-SOH for stratospheric airship energy storage battery systems based on DAEKF — Chinese Journal of Aeronautics (Elsevier), 2026-12 | Tier 2 | B · T3.1

## History — "This week in airship history" (2026-W50):
- **Paul Haenlein IC-engine airship test** — 13 Dec 1872 at Brunn, 19 km/h, engine fuelled by envelope coal gas. Anniversary falls on the last day of the window. Evidence: repo calendar `AIRSHIP_HISTORY.md` (opened 2026-12-14) cross-checked against Wikipedia "Airship" history section (opened 2026-12-14). Why it matters: burning lift gas trades buoyancy for thrust — an enduring propulsion-integration/safety lesson. (Pathfinder 1, 2026-12-07, remains External item 1; it is not presented as history.)

## Papers and preprints (relevance 3)
- [12] Drones MDPI path-planning RL method, 2026-12-10 (T3.2, B)
- [13] arXiv unified constraint-inverted multi-envelope trajectory tracking, 2026-12-02 (T3.2, T2.4)
- [14] STRATOS software tool for rapid airship transformation & optimized shaping, 2026-12 (T1.3, T4.1/4.2)
- [15] Airship dynamics in tethered docking maneuver, 2026-12 (T3.5, T2.4)
- [16] DAEKF joint SOC-SOH estimation for stratospheric airship batteries, 2026-12 (T3.1)

## Adjacent enabling tech
- [10] Slipstream rudder configuration (A/adjacent, T2.4, T1.2) — yaw-moment augmentation >1, net propulsive force reduction 11%, near-zero airspeed manoeuvrability.
- [12] RL path-planning for stratospheric airship (B, T3.2).
- [14] STRATOS tool (A/B, T1.3, T4.1/4.2).

## Certification / policy
- None found in window.

## Rejected this week
| Title | Reason | Disposition |
|---|---|---|
| A lightweight rapid-action valve actuated by shape memory alloy: Application in a jet-propelled micro airship (Sensors & Actuators A, 2026-12) | Relevance 2 — micro-scale jet vehicle; speculative without abstract | rejected-low |
| Enhanced Parameterized Deep Q-network for Hybrid Charging Control in Airship-Anchored Multi-UAV Networks (arXiv, 2026-12-04) | Relevance 2 — airship is a charging-platform premise for UAV network, not airship engineering progress | rejected-low |
| The social production of the extraordinary: phantom airships 1896–1897 (Praxis Sociologique, 2026-12-02) | Relevance 1 — history/sociology, no engineering content | rejected-low |
| What is 'stratospheric airship platform' that DRDO has tested in Madhya Pradesh? (India Sentinels) | Out of window — fetched page dated 2025-05-04; surfaced by Tier-4 websearch with no visible date. Lesson recorded in sources.md | rejected-out-of-window |
| Stratospheric airship flew from US to Japan to test sky cell (Ars Technica, 2026-10) | Out of window for this baseline (month from URL/snippet; full page not fetched this run) | rejected-out-of-window |

Counts reconcile: 13 evaluated = 8 kept + 3 rejected-low + 2 rejected-out-of-window. All 13, plus 8 seeds from `OpenAirship_TODO.md`, are recorded in `research/seen.jsonl`.

## Production (video build, 2026-12-14)

- **Deliverable:** `openairship-weekly-2026-W50.mp4` — 1920x1080, 30 fps, H.264 + stereo AAC, 326.7 s (5.44 min), burned-in ASS subtitles (Nimbus Mono PS Bold) plus `subtitles.srt` sidecar, `thumbnail.png` at 25% (82 s). Final encode: `build_video.py` (slides/TTS/SRT/ASS) -> per-scene clips -> concat with two-pass loudnorm. Subtitle band is raised (ASS MarginV=115) so burned text clears the slide footer.
- **Font actually used:** Nimbus Mono PS Bold (`/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf`). Preferred Courier 10 Pitch Bold resolves via `fc-match` to a Type1 `.pfb` that Pillow cannot load (per VIDEOGENERATION.md).
- **TTS:** Piper `~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx`, `--length-scale 1.05 --sentence-silence 0.35`, per scene (`audio/s01.wav`..`s15.wav`). Narration is in `script.md` (top section) / `scenes.json`.
- **Measured QC (ffprobe/ffmpeg loudnorm on final mp4):** 1 video stream 1920x1080@30 + stereo audio; integrated loudness -14.25 LUFS, true peak -1.18 dBTP, LRA 2.8 (target I=-14:TP=-1.5:LRA=11, two-pass from raw concat measured I=-17.77). Slides visually checked (s01-s15 render assertions + image inspection of s03/s12/s14/thumbnail/subtitle frame); no overflow. No TBD/Lorem/{{ text.
- **Rights compliance:** all harvested assets 2026-W50-001..004 are `link-only`, so none is embedded or committed. Route (s03), trajectory (s07) and bar chart (s12) are labelled recreations/schematics from stated facts/captions only. Raw downloads remain only in gitignored `research/assets-local/2026-W50/`.
- **Known limitations:** (1) Items 3, 6-8 are metadata/title-level only (no abstract fetched) — narration claims no more than the titles. Elsevier dates are month-precision (2026-12). (2) Haenlein exact day/place/speed per repo calendar; cross-checked fact is the 1872 IC-engine/coal-gas flight. (3) Subtitle timings are proportional to sentence length within each Piper wav, not word-forced; spot-checked first/middle/last. Whisper transcript QC was not run. (4) Scope A vs B undecided; nothing certified; materials are typical estimates, not design allowables (stated on slides 13/15).
- **Not committed (per VIDEOGENERATION.md, needs human approval):** `frames/`, `audio/`, `clips/`, `subtitles.ass`, `thumbnail.png`, and the mp4 itself. Committed with this episode: `sources.json`, `scenes.json`, `script.md`, `README.md`, `subtitles.srt`, `build_video.py`.
