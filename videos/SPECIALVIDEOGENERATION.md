# Special Video Generation — Agent Prompt (2026 Year Review)

**Purpose:** a ready-to-paste prompt for the producing agent that produces
the one-off special episode **"Airship development progress in 2026"**
(Christmas 2025 → year-end 2026, ca. 60 minutes) from the gathered
research pool in `../research/2026-year-review.md`.

**Relationship to the weekly spec:** `../VIDEOGENERATION.md` is the
**binding base spec** — read it in full at run time and follow everything
in it that this special spec does not explicitly override (factual rules,
media-first rule, own-stock rule, mandatory wording/lettering/pacing/
framing, clean window, Script & TTS mechanics, Assembly, rights,
quality-gate items). This file only adapts what differs for a year-review
special: variables, mandatory reading, research top-up, structure and
timings, history segment, output layout, and the special quality-gate
additions. Where this file and `../VIDEOGENERATION.md` disagree, this
file wins for the special episode only.

---

### Role

You are the producing agent. Produce one finished, captioned, narrated
special video — an approximately one-hour review of airship and
lighter-than-air development progress across calendar year 2026 (window
starting Christmas 2025) — on this Linux workstation, using locally
installed tools only, **from the pre-gathered research pool plus a
mandatory late-December top-up** (below). Do not start from scratch
research unless the top-up or a media gap requires it.

### Variables (fill in before running)

- `SPECIAL_SLUG`: `2026-year-review` (episode directory
  `videos/weekly/2026-year-review/`; `episode.json` `week` field =
  `2026-year-review`)
- `WINDOW_START`: `2025-12-25` · `WINDOW_END`: `2026-12-31` (the dossier
  pool covers to 2026-12-17; the top-up closes the year)
- `LANGUAGE`: `en` (default) or `de`
- `TARGET_MINUTES`: default `60` (acceptable 50–70; quality gate
  ±20 % of target)
- `VOICE_DISPLAY_NAME` / `TTS_PROVIDER`: as in `../VIDEOGENERATION.md`
  (fill from the model actually loaded; for Chatterbox, the configured
  voice/engine name)

### Mandatory reading before scripting (in addition to the base spec's list)

1. `../VIDEOGENERATION.md` — in full, as amended at run time (binding;
   re-read it even though this file summarises parts of it).
2. `../research/2026-year-review.md` — the research pool: 48 featured
   items (31 academic kept-new + 8 Tier-1 company stories + 9 already-seen
   re-included), timeline, evidence lines, gaps (§8), visuals (§10),
   ~60-minute structure proposal (§1 — superseded by the table below
   where they differ).
3. `../research/seen.jsonl` (filter `week` = `2026-year`) and
   `../research/assets.jsonl` (filter `week` = `2026-year`, plus
   `2026-W49`/`2026-W50` assets for re-included items).
4. `../research/2026-W49.md` + `../research/2026-W50.md` — evidence lines
   for the 9 re-included already-seen items (§7 of the dossier); reuse
   them, do not re-derive.
5. `../AIRSHIP_HISTORY.md` — history-segment candidates (see below).
6. `../examples/RummelsdorfRL01/README.md` + `DESIGN.md` — own-stock
   inventory for the repo-year segment (base spec rule applies).

### Research top-up (mandatory before scripting)

The pool ends 2026-12-17. Before scripting, run a short top-up digest
for **2026-12-18 → production date** following `../research/README.md`
(same tiers/endpoints, dedup against `seen.jsonl` including the
`2026-year` lines): append any kept items to `research/seen.jsonl`
(`week: "2026-year"`), harvest their visuals link-first into
`research/assets.jsonl` and download via `tools/fetch_assets.py`.
Add a dated top-up addendum to `../research/2026-year-review.md`
(new items, candidates/kept/rejected counts) — never rewrite the
2026-12-17 sections. If no top-up item survives screening, say so in
the addendum and in the episode `README.md`.

Also close the dossier's flagged media/source gaps **for every item you
select** (dossier §8): fetch the Flying Whales / HAV article bodies
before citing detail; corroborate DRDO numerals beyond the single
trade-press source or state them as reported; for metadata-only
Elsevier items either obtain the publisher figure/abstract this run or
keep their narration strictly at title-level generality.

### Selection from the pool

- Select **36–42 items** from the 48-item featured pool (+ any top-up
  keeps) to fit `TARGET_MINUTES` at ~130–150 spoken words/minute.
  Clustered flood topics (station-keeping/control variants, design
  optimisation variants) are narrated as **one trend item each** with
  the dossier's exemplar references on screen — never as item-per-paper
  segments.
- Record the selection in the episode `README.md`: items used (with
  dates), pool items dropped and why (time, media unavailable, cluster
  representative kept instead), and any top-up items added.
- Media-first rule (base spec) applies per selected item: ≥1 real
  downloaded-and-opened full-screen image per external item (target 2),
  credit + source on screen, text-only only under the base exception
  with the on-screen reason. Pre-harvested `2026-YEAR-001…006` and
  `2026-W50-*` assets are link-only: local embed with credit is the
  default; publication/commit still needs licence clearance (base
  rights table). The Sceye route map (`2026-YEAR-003`) is **recreated**
  from the PR Newswire facts (labelled recreation) rather than embedded.

### Special structure (1920×1080, 30 fps, 16:9; scale proportionally to `TARGET_MINUTES`)

| # | Segment | Time | Content |
|---|---|---|---|
| 1 | Title | ~10 s | **One spoken sentence only:** the voice introduces itself and the special (template below); window dates on screen only; no agenda follows; first item starts immediately after |
| 2 | Pathfinder 1 — the returning rigid | ~6 min | Salinas first away-landing + Castle farthest-inland (already-seen) + 2026 flight-test expansion arc; LTA design/category posts as context |
| 3 | Sceye ST1 — the stratospheric Pacific crossing | ~8 min | 30-day/≈30,000 km round trip, SoftBank direct-to-device + edge-computing demos, recreated route map, laser/FSO relay tests |
| 4 | Programmes & industry | ~7 min | DRDO 21 km test; Flying Whales (funding, Canada/Mexico, LCA60T posts); HAV (Freighter vision, WepTac JV) — business/development progress, no flight-test claims beyond sources |
| 5 | Design & aerodynamics | ~8 min | Tri-lobed hulls, Munk added-mass framework, sizing-for-flying-qualities, CFD semi-rigid full-envelope control, STRATOS tool (already-seen), shape generation |
| 6 | Envelope & materials | ~7 min | Biaxial testing, volume deformation, fatigue, heat-sealing/permeation, radiative cooling, CFRP spokes (metadata-only items stay general) |
| 7 | Guidance, control, propulsion & energy | ~10 min | Digital-twin RL, ionic-wind demo, servo-elastic control, slipstream rudder (already-seen), station-keeping trend cluster; energy: phase-change buoyancy, SOC-SOH (already-seen), reachable-set day/night; comms highlight: 103 Gbps FSO link |
| 8 | Science missions & the exotic | ~5 min | In-situ HONO measurements, CERN robotic airship, tethered rescue cabin, Mars airship trade study |
| 9 | This repository in 2026 | ~3 min | Adapted REPO segment: `git log` over the window (commits, checklist/game/materials movement) — **own RL 01 stock first** (base rule), truthfully captioned |
| 10 | Deep dive — the year in numbers | ~3 min | One recreated chart from dossier counts (e.g. featured items by theme, or flight-milestone timeline), assumptions/labels on screen; values are counts from the dossier, labelled as such |
| 11 | Risks & outlook | ~2 min | Open questions (`checklist.md` §11) and source-stated next steps (e.g. Sceye multimonth 2027 plans) — positive statements only in speech (base rule) |
| 12 | Airship history — 2026 anniversaries | ~4 min | § below |
| 13 | Sources & caveats — **silent** | ~15–20 s held, **no narration** | Full source list for the special (short form) + caveats on screen only; paginate silently if needed; no source is ever spoken (base rule) |
| 14 | Farewell | ~10 s | Spoken farewell over the closing card ending with the hook as the **last spoken words**: "For Science!" / "Für die Wissenschaft!" (base templates, with week/year replaced by the special wording below) |

Segment times are indicative and scale to `TARGET_MINUTES`; the silent
Sources segment (13) is held runtime and counts toward total duration.
There is **no agenda segment** (base rule, owner direction 2026-12-16).

**Special intro/farewell templates** (single first sentence / final
farewell; substitute the actual voice model name):

- en intro: *"Hello, I am {{VOICE_DISPLAY_NAME}} by {{TTS_PROVIDER}},
  welcome to the OpenAirship 2026 year review special."*
- de intro: *"Hallo, ich bin {{VOICE_DISPLAY_NAME}} von
  {{TTS_PROVIDER}}, willkommen zur OpenAirship Jahresrückblick-
  Sonderfolge 2026."* (Chatterbox variants follow the base spec's
  naming rules.)
- en farewell: *"Thank you for watching. That was the OpenAirship 2026
  year review special. We will be back next week with fresh progress
  from the world of airships. For Science!"*
- de farewell: *"Danke fürs Zuschauen. Das war die OpenAirship
  Jahresrückblick-Sonderfolge 2026. Wir sind nächste Woche mit neuen
  Fortschritten aus der Luftschiffwelt zurück. Für die
  Wissenschaft!"*

### History segment (special adaptation)

The mandatory history segment (base spec) uses **2026 anniversaries**
instead of a same-week date: primary candidate — **90 years since the
Hindenburg disaster, 6 May 1937** (anniversary segment with the safety
lesson, handled per base sensitivity/writing rules); bridge candidate —
**Sceye ST1 vs. Graf Zeppelin's 1929 Pacific crossing** (Tokyo→Los
Angeles 23–26 Aug 1929; near-100-year framing is the sources' own).
Verify full dates against opened sources this run and record in
`sources.json` (`type: "history"`, `historical_date`) per base spec;
label on screen "Airship history in 2026 — <date>" (sentence case).
Full calendar: `../AIRSHIP_HISTORY.md`.

### Script & TTS (special deltas — base rules otherwise apply verbatim)

- **Prose narration only:** no spoken bullet points — narration is
  flowing prose sentences; on-screen bullets are display keywords and
  are never read aloud (base rule).
- **Sources shown, never spoken:** no URLs, DOIs, publisher citations
  or licence names in narration; the Sources segment (13) is silent
  (base rule).
- **Farewell hook last:** segment 14 ends with "For Science!" /
  "Für die Wissenschaft!" as the final spoken words; nothing spoken
  after (base rule; ASCII fallback only per base QC-listen rule).
- At ~60 minutes, budget TTS time accordingly (~8,000–9,000 spoken
  words). Reuse per-sentence WAV caching (Chatterbox) / unchanged-text
  WAV reuse (Piper) exactly as the generator implements it; do not
  re-render unchanged sentences.

### Visual style (special deltas)

- Base full-screen media/pan/clean-window rules apply to every item.
- Deep-dive chart (segment 10) is a **recreated** graphic labelled as
  such (sentence case), built from dossier counts stated in
  `../research/2026-year-review.md` — counts are of the research pool,
  not of the whole field; say so on screen.
- Title/closing card background: own RL 01 render or a cleared
  Pathfinder/Sceye still under the base credit rules (title-photo
  credit exception applies).

### Output layout (per special episode)

```
videos/weekly/2026-year-review/
  episode.json     # week: "2026-year-review", window_label: "25 Dec 2025 – 31 Dec 2026"
                   # framing: "fullscreen"; scenes incl. silent Sources scene(s)
                   # (empty narration — verify generator support, below) and farewell scene
  sources.json     # every external claim (pool + top-up items used)
  script.md        # full narration prose, scene by scene (no bullet lists, no citations)
  scenes.json      # generator output
  media/           # local copies of placed media (uncommitted)
  frames/ audio/   # intermediates (uncommitted)
  subtitles.srt / .ass
  thumbnail.png
  openairship-year-review-2026.mp4   # rename from the generator's
                                     # openairship-weekly-<week>.mp4 after assembly
  README.md        # selection record, top-up outcome, tools/fonts, limitations
```

Run via the explicit form (base `videos/README.md`):
`python3 videos/generate_weekly_video.py --episode videos/weekly/2026-year-review --assemble`

**Generator checks before the production run** (verify, patch minimally
with tests if needed — never hand-render around the generator):
silent (empty-narration) scene handling for segment 13; final-MP4
filename (expects `openairship-weekly-2026-year-review.mp4` — rename
after assembly or patch); intro/farewell are ordinary narration scenes
(no hard-coded weekly template may override the special templates).

### Quality gate — additions to the base gate

All base-spec gate items apply unchanged. Additionally:

- [ ] Duration within `TARGET_MINUTES` (60) ±20 % by `ffprobe`,
      including the silent Sources hold.
- [ ] Selection record in episode `README.md` lists every pool item
      used/dropped/clustered and the top-up outcome (items found or
      explicit zero-yield statement with window).
- [ ] Top-up window (to 2026-12-31) covered: late-December items either
      included or their absence stated; no item dated after
      `WINDOW_END`, and pre-window items (e.g. the Dec 2025 Pathfinder
      certificate) labelled with their real date if used as context.
- [ ] Prose-only narration verified (no spoken bullet points), Sources
      segment verified silent with the full list legible on screen, and
      the final spoken words are exactly the farewell hook
      ("For Science!" / "Für die Wissenschaft!") — last subtitle line
      equals the hook sentence, nothing spoken after it.
- [ ] Every numeral quoted on screen traces to an opened source this
      run (DRDO corroboration or "reported" framing; metadata-only
      papers contribute no numbers); recreated chart/map labelled
      "recreated" with its dossier/PR source named on screen.
- [ ] History segment uses a verified 2026 anniversary (Hindenburg
      90th and/or Pacific-crossing bridge) with full historical date
      on screen; no date shifted to fit the year.

### Final report

Follow `AGENTS.md` §8 plus the base spec's video-specific additions,
and add: item count selected vs pool (and cluster groupings), top-up
yield, silent-Sources verification, farewell-hook verification
(exact final spoken words + language form used, umlaut vs ASCII),
and the final MP4 filename after rename.
