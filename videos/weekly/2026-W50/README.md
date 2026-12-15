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

## Production (video build, 2026-12-14; media-first rebuild 2026-12-15)

- **Deliverable (v2):** `openairship-weekly-2026-W50.mp4` — 1920x1080, 30 fps, H.264 + stereo AAC, 334.0 s (5.57 min), burned-in ASS subtitles (Nimbus Mono PS Bold) plus `subtitles.srt` sidecar, `thumbnail.png` at 25% (83 s). Rebuilt at owner direction ("include more images and videos of the news items") after v1 shipped as 15 text slides. Reproduce with: `python3 videos/generate_weekly_video.py --week 2026-W50 --assemble` (slides/TTS/SRT/ASS -> per-scene clips -> concat -> two-pass loudnorm -> final encode + thumbnail; config: `episode.json` in this directory, engine: `videos/generate_weekly_video.py`). v1 backup kept outside the repo during the rebuild.
- **Media (v2):** 6 of 8 external items show real downloaded media of the item (s03 Pathfinder video+photo, s06 Drones Fig. 15, s07 arXiv Figs. 2+14 slideshow, s08 STRATOS framework+GUI slideshow, s09 docking diagram, s10 battery schematic+results slideshow), plus the history engraving (s14), LZ 127 render (s11), Pathfinder photo background (s01) and a 4-thumbnail agenda strip (s02) — 10 unique stills placed + 1 muted video segment (s03, LTA Research 2025 flight of the same airship, labelled with its true date on screen; no Dec-2026 Castle-flight video exists on the operator channel). Items 2 (slipstream rudder — publisher full text unavailable, abstract only) and 3 (fuzzy logic — publisher site bot-walled despite CC BY OA) are the two documented exceptions: labelled recreated schematics with the reason on the slide. New harvests are registered as `research/assets.jsonl` 2026-W50-005..013 and downloaded to gitignored `research/assets-local/2026-W50/` (episode copies in uncommitted `media/`). Elsevier figures were taken from the publisher CDN (`ars.els-cdn.com …gr<N>_lrg.jpg`); all three Elsevier papers are CC-licensed OA per Crossref (STRATOS/docking CC BY 4.0, battery CC BY-NC-ND 4.0 shown unmodified), MDPI Figs. CC BY 4.0.
- **Font actually used:** Nimbus Mono PS Bold (`/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf`). Preferred Courier 10 Pitch Bold resolves via `fc-match` to a Type1 `.pfb` that Pillow cannot load (per VIDEOGENERATION.md).
- **TTS:** Piper `~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx`, `--length-scale 1.05 --sentence-silence 0.35`, per scene (`audio/s01.wav`..`s15.wav`). v2 reuses unchanged v1 wavs and re-renders only changed narration (s08, s09, s10, s13). Narration is in `script.md` (top section) / `scenes.json`.
- **Measured QC (ffprobe/ffmpeg loudnorm on final v2 mp4):** 1 video stream 1920x1080@30 + 1 stereo audio stream; duration 334.0 s; integrated loudness **-14.98 LUFS**, true peak -4.13 dBTP, LRA 2.1 (loudnorm target I=-14:TP=-1.8:LRA=11 two-pass; normalization fell back to dynamic because the raw narration peaks at +0.11 dBTP, so integrated lands ~1 LUFS under target with conservative peak headroom — no clipping). QC performed: every slide rendered with overflow assertions and visually inspected (s01-s15 + slideshow b-frames); frames extracted from the *final* mp4 at s01/s03 (x3, confirming video motion + panel registration)/s06/s07 (both slideshow halves)/s08/s09/s10/s14 and the thumbnail — all legible, credited, no placeholder/TBD text. Lesson applied: no zoompan under the s03 video overlay (static base; panel geometry must stay registered).
- **Rights compliance (v2):** `cleared-to-commit` licences are credited on screen (MDPI CC BY 4.0, Elsevier CC BY 4.0, battery CC BY-NC-ND 4.0 unmodified local use, Haenlein public domain, LZ 127 repo render). `link-only` items (Pathfinder photo 001, arXiv Figs. 2/4, LTA video 005) are embedded only in this local MP4 with on-screen credit per owner direction/readme download-all policy — **not committed and not cleared for publication**. Binaries live only in gitignored `research/assets-local/` and uncommitted episode `media/`. Route (s03) and bars (s12) remain labelled recreations; s04/s05 schematics are labelled recreations.
- **Known limitations:** (1) Items 2-3 remain schematic-only (see Media above); item 3's abstract was still not fetched (publisher bot-wall), items 6-8 narration claims no more than titles/figure labels — Elsevier figure *captions* were not retrieved (ScienceDirect PDF bot-walled), so on-screen captions for those are descriptive from in-image labels only, recorded in `sources.json`/`assets.jsonl`. (2) STRATOS GUI screenshot text is small at panel size (panel labels a-e legible; fine detail is not). (3) Pathfinder video panel is 2025 B-roll of the same airship, labelled as such — not footage of the 2026-12-07 Castle flight. (4) Haenlein exact day/place/speed per repo calendar; cross-checked fact is the 1872 IC-engine/coal-gas flight. (5) Subtitle timings are proportional to sentence length within each Piper wav, not word-forced; spot-checked in final-mp4 frames (s03/s07). Whisper QC attempted on s08.wav but the installed faster-whisper stack errored (`httpx2` decoder TypeError) — transcript QC not completed. (6) Scope A vs B undecided; nothing certified; materials are typical estimates, not design allowables (slides 13/15). (7) `research/` (incl. the new assets.jsonl lines and digest addendum) remains uncommitted as before — pending human review, consistent with v1.
- **Not committed (per VIDEOGENERATION.md, needs human approval):** `frames/`, `audio/`, `clips/`, `media/`, `subtitles.ass`, `thumbnail.png`, the mp4 itself, and `research/` files. Committed with this episode: `episode.json`, `sources.json`, `scenes.json`, `script.md`, `README.md`, `subtitles.srt`, plus `VIDEOGENERATION.md` (media-first rule). Generator: `videos/generate_weekly_video.py`.
