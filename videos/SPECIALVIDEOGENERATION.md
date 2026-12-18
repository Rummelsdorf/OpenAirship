# Special Video Generation — Agent Prompt (2026 Year Review)

**Purpose:** a ready-to-paste prompt for the producing agent that produces
the one-off special episode **"Airship development progress in 2026"**
(Christmas 2025 → year-end 2026, ca. 60 minutes) from the gathered
research pool in `../research/2026-year-review.md`.

**Relationship to the weekly spec:** `../VIDEOGENERATION.md` is the
**binding base spec** — read it in full at run time and follow everything
in it that this special spec does not explicitly override (factual rules,
own-stock imagery rule, mandatory wording/lettering/pacing/framing,
clean window, Script & TTS mechanics, Assembly, rights, quality-gate
items). This file only adapts what differs for a year-review special:
variables, mandatory reading, research top-up, structure and timings,
the **enhanced (stricter) media-first rule**, the **skipped repository
and history segments**, the **farewell spoken over the sources slide
(no separate farewell slide)**, output layout, and the special
quality-gate additions. Where this file and `../VIDEOGENERATION.md`
disagree, this file wins for the special episode only.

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
5. `../examples/RummelsdorfRL01/README.md` + `DESIGN.md` — own-stock
   inventory, only if RL 01 imagery is used for the title background
   (there is no repository segment in this special — see below).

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
Elsevier items obtain a publisher figure/image or the PDF this run —
under the enhanced media-first rule below, an item with neither is
dropped rather than narrated from title/abstract alone.

### Selection from the pool

- Select **36–42 items** from the 48-item featured pool (+ any top-up
  keeps) to fit `TARGET_MINUTES` at ~130–150 spoken words/minute.
  Items are arranged **chronologically** by event date across the full
  cut; topic clustering is removed — each item appears in its temporal
  order rather than grouped by theme (e.g. propulsion papers interspersed
  with design papers according to their dates). Clustered flood topics
  (station-keeping/control variants, design optimisation variants) are
  narrated as **one trend item each** with the dossier's exemplar
  references on screen, but placed at their chronological position — never
  as item-per-paper segments contiguous in thematic blocks.
- Record the selection in the episode `README.md`: items used (with
  dates), pool items dropped and why (time, chronological position,
  or — under the enhanced rule below — no image/video, PDF or abstract
  screenshot obtainable), and any top-up items added.
- **Enhanced media-first rule (special override — stricter than the
  base spec, owner direction 2026-12-17):** the special includes
  **only external items that provide at least one image or video** —
  a real photo, paper figure, product shot, or video segment of that
  item, downloaded and opened/inspected this run, shown full screen
  with credit + source on screen (target 2 stills or a slideshow/video
  per item, as in the base spec). **No text-only external items:**
  the base spec's text-only exception does not apply here (an abstract
  screenshot under the exception below counts as an image, not as a
  text-only slide). An item
  for which no image/video can be obtained is **dropped**, however
  valuable the research — its drop is recorded in the episode
  `README.md` selection record. **Exception 1 — PDF research:**
  a valuable research item with no obtainable image/video may still
  appear if a **PDF of it was legitimately obtained and opened this
  run**; it is then shown as a rendered PDF still (title page and/or
  tight figure/table crop per the base PDF-still rules: 200–300 dpi,
  legible, page/figure in the footer, access basis recorded in
  `sources.json`) with a **Ken Burns effect** — a slow pan and/or
  gentle zoom across the crop over the scene duration, always
  full-frame covering (never shrink-to-fit, never stretch; figure
  labels legible at first/middle/last sampled frames). If neither
  image/video nor PDF can be obtained, the abstract-screenshot
  exception below may still apply; otherwise the item is dropped.
  Pre-harvested `2026-YEAR-001…006` and `2026-W50-*` assets are
  link-only: local embed with credit is the default;
  publication/commit still needs licence clearance (base rights
  table). The Sceye route map (`2026-YEAR-003`) is **recreated** from
  the PR Newswire facts (labelled recreation) rather than embedded;
  the Sceye item itself qualifies via its launch/mission photos.
  **Exception 2 — published-abstract screenshots (owner direction
  2026-12-18):** a valuable research item with neither image/video nor
  an obtainable PDF may still appear if its **published abstract is
  publicly readable** on the publisher's DOI landing page. Capture a
  legible screenshot crop of the title + abstract this run (no
  cookie/consent overlays, navigation chrome or paywall UI), show it
  full screen with publisher + DOI (short form) on screen, and animate
  it with the same **Ken Burns effect** as the PDF exception (slow pan
  and/or gentle zoom, always full-frame covering, never shrink-to-fit
  or stretched; text legible at first/middle/last sampled frames).
  Record the capture URL and access basis in `sources.json`. This is
  the last resort: if an image/video, a PDF, or a readable abstract
  cannot be obtained, the item is still dropped.

### Special structure (1920×1080, 30 fps, 16:9; scale proportionally to `TARGET_MINUTES`)

| # | Segment | Time | Content |
|---|---|---|---|
| 1 | Title | ~10 s | **One spoken sentence only:** the voice introduces itself and the special (template below); window dates on screen only; no agenda follows; first item starts immediately after |
| 2 | Pathfinder 1 — the returning rigid | ~6 min | Salinas first away-landing + Castle farthest-inland (already-seen) + 2026 flight-test expansion arc; LTA design/category posts as context |
| 3 | Sceye ST1 — the stratospheric Pacific crossing | ~8 min | 30-day/≈30,000 km round trip, SoftBank direct-to-device + edge-computing demos, recreated route map, laser/FSO relay tests |
| 4 | Programmes & industry | ~7 min | DRDO 21 km test; Flying Whales (funding, CARAC, LCA60T posts); HAV (Freighter vision, WepTac JV) — business/development progress, no flight-test claims beyond sources |
| 5 | Design & aerodynamics | ~8 min | Tri-lobed hulls, Munk added-mass framework, sizing-for-flying-qualities, CFD semi-rigid full-envelope control, STRATOS tool (already-seen), shape generation |
| 6 | Envelope & materials | ~7 min | Biaxial testing, volume deformation, fatigue, heat-sealing/permeation, radiative cooling, CFRP spokes (metadata-only items stay general) |
| 7 | Guidance, control, propulsion & energy | ~10 min | Digital-twin RL, ionic-wind demo, servo-elastic control, slipstream rudder (already-seen), station-keeping trend cluster; energy: phase-change buoyancy, SOC-SOH (already-seen), reachable-set day/night; comms highlight: 103 Gbps FSO link |
| 8 | Science missions & the exotic | ~5 min | In-situ HONO measurements, CERN robotic airship, tethered rescue cabin, Mars airship trade study |
| 9 | Deep dive — the year in numbers | ~1 min (max 60 s) | One recreated chart from dossier counts (e.g. featured items by theme, or flight-milestone timeline), assumptions/labels on screen; values are counts from the dossier, labelled as such |
| 10 | Sources & farewell | ~20 s held, farewell **spoken over the sources slide(s)** | Full source list for the special (short form) + caveats shown on screen; paginate across slides if needed. **No separate farewell/closing slide:** the spoken farewell plays while the sources slide(s) are on screen, ending with the hook as the **last spoken words** while the sources remain visible: "For Science!" / "Für die Wissenschaft!" (templates below). No source/citation is ever spoken — the only speech over this segment is the farewell prose |

Segment times are indicative and scale to `TARGET_MINUTES`; the Sources
segment (11) is held runtime (farewell spoken over it) and counts toward
total duration. There is **no agenda segment** (base rule, owner
direction 2026-12-16), **no "This repository in 2026" segment** and
**no history segment** in this special (owner direction 2026-12-17 —
both override the base spec's mandatory REPO/history segments for the
special only; see "Skipped segments" below).

**Footer centre agenda word (special labels):** the base rule
applies — the footer centre shows **only the current agenda point**,
compressed to one word, for every scene of its segment (no other
labels visible, no strip). Special labels in segment order: `Intro`,
`Pathfinder`, `Sceye`, `Industry`, `Design`, `Materials`, `Guidance`,
`Science`, `Numbers`, `Sources` (visual position indicator
only; still no spoken agenda segment). The base bottom-edge
**progress bar** also applies: 10 blocks (one per label above),
widths proportional to final durations, words nowhere on the bar —
during the Sources+farewell segment the final `Sources` block fills
to full.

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

### Skipped segments (special overrides)

- **No history segment.** The base spec's mandatory "This week in
  airship history" segment is **skipped entirely** in this special
  (owner direction 2026-12-17), including the 2026-anniversary ideas
  sketched in the research dossier (`../research/2026-year-review.md`
  §6). Historical context may still appear *inside* an item when a
  source itself provides it (e.g. Sceye ST1 vs. the 1929 Pacific
  crossing as framed by Ars Technica/PR Newswire) — but there is no
  dedicated history segment, no anniversary slot, and no
  `type: "history"` source entry unless an item's own narration needs
  one.
- **No "This repository in 2026" segment.** The base REPO segment
  (git-log report, own-stock-first rule) is **skipped entirely** in
  this special (owner direction 2026-12-17): no repository-progress
  narration, no `git log` report scene. Own RL 01 stock may still be
  used as title-background imagery under the base captioning rules,
  but it carries no segment of its own.

### Script & TTS (special deltas — base rules otherwise apply verbatim)

- **Prose narration only:** no spoken bullet points — narration is
  flowing prose sentences; on-screen bullets exist only for unspoken
  caveats/labels, are never read aloud, and **no on-screen bullet may
  repeat the gist of anything spoken** (if it is spoken, it gets no
  bullet — base rule, owner direction 2026-12-17). **Never
  meta-describe the visuals:** no "... is shown on screen", "as
  shown", "as you can see", "in this image/slide", "pictured here",
  "here we see", "the following slide/graphic", "see below/above"
  (German equivalents likewise) in narration or subtitles — speak
  about the subject directly (base rule).
- **Sources shown, never spoken:** no URLs, DOIs, publisher citations
  or licence names in narration. Special layout override: the Sources
  segment (row 11) is **not silent** — the farewell prose is spoken
  *over* the sources slide(s) — but still no citation is ever spoken;
  the farewell template is the only speech in that segment.
- **Farewell hook last, over the sources slide:** segment 11 ends with
  "For Science!" / "Für die Wissenschaft!" as the final spoken words,
  spoken **while the sources slide(s) remain on screen**; there is
  **no separate farewell/closing slide or card** (special override of
  the base closing-card layout). Nothing is spoken after the hook
  (base rule; ASCII fallback only per base QC-listen rule).
- At ~60 minutes, budget TTS time accordingly (~8,000–9,000 spoken
  words). Reuse per-sentence WAV caching (Chatterbox) / unchanged-text
  WAV reuse (Piper) exactly as the generator implements it; do not
  re-render unchanged sentences.

### Visual style (special deltas)

- Base full-screen media/pan/clean-window rules apply to every item.
- **Footer centre agenda word:** centre footer shows **only** the
  current segment's one-word label (above; each scene declares its
  agenda point), legible, with no other agenda labels visible;
  left = special label, right = short citation/date (shorten the
  citation before ever dropping/truncating the centre word).
- **Bottom-edge progress bar (base rule):** full-width ≈8 px bar
  below the footer on every scene, 11 agenda blocks ∝ final
  durations, completed solid / current bright-advancing / upcoming
  faint, no text, persistent through clean windows (base chrome
  exemption).
- **Overlay bullets only for unspoken content:** default overlay is
  title + credit + footer; a bullet appears only when its content is
  not spoken (caveat/disclaimer/label). If the narration speaks a
  point's gist, that point gets no on-screen bullet (base rule).
- **PDF/abstract Ken Burns (exception items only):** rendered PDF
  stills and published-abstract screenshots move with a slow Ken Burns
  pan/zoom across the tight crop for the scene duration (cover-scaled,
  frame always fully covered — vertical pans for tall crops, gentle
  zoom ≤ ~1.15×; check first/middle/last frames for label
  legibility). This is the enhanced media-first rule's PDF and
  abstract exception treatment, not a substitute for real image/video
  where those exist.
- Deep-dive chart (segment 9) is a **recreated** graphic labelled as
  such (sentence case), built from dossier counts stated in
  `../research/2026-year-review.md` — counts are of the research pool,
  not of the whole field; say so on screen.
- Title background: own RL 01 render or a cleared Pathfinder/Sceye
  still under the base credit rules (title-photo credit exception
  applies). There is no closing/farewell card — the episode ends on
  the sources slide(s) under the spoken farewell.

### Output layout (per special episode)

```
videos/weekly/2026-year-review/
  episode.json     # week: "2026-year-review", window_label: "25 Dec 2025 – 31 Dec 2026"
                   # framing: "fullscreen"; each scene declares its agenda point
                   # (rendered as the only centre-footer word); final scene(s): Sources slide(s) with
                   # the farewell narration spoken over them (no separate farewell slide)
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
Sources+farewell scene(s) — a scene whose visual is the sources
slide(s) with farewell narration over it, held long enough for the
full list to be legible (≥ ~15 s; paginate the list across scenes or
slideshow halves if one slide is illegible); footer centre agenda
word rendering (only the current segment's one-word label per scene)
and bottom-edge segmented progress bar rendering (11 blocks ∝ final
durations, per-scene states); final-MP4 filename
(expects `openairship-weekly-2026-year-review.mp4` — rename after
assembly or patch); intro/farewell are ordinary narration scenes
(no hard-coded weekly template may override the special templates).

### Quality gate — additions to the base gate

All base-spec gate items apply unchanged. Additionally:

- [ ] Duration within `TARGET_MINUTES` (60) ±20 % by `ffprobe`,
      including the Sources+farewell hold.
- [ ] **Enhanced media-first:** every external item in the cut has
      ≥1 real image/video **or** qualifies via the PDF exception
      (legitimately obtained PDF, tight rendered still with Ken Burns
      pan/zoom, page/figure + access basis recorded) **or** via the
      abstract-screenshot exception (legible published-abstract crop,
      publisher + DOI on screen, Ken Burns pan/zoom, capture URL +
      access basis recorded) — verified per item from the final MP4
      frames; **zero un-excepted text-only external items** (the base
      text-only exception is overridden here), and every pool item
      dropped for lack of media is named in the episode `README.md`
      selection record.
- [ ] Selection record in episode `README.md` lists every pool item
      used/dropped/clustered and the top-up outcome (items found or
      explicit zero-yield statement with window).
- [ ] Top-up window (to 2026-12-31) covered: late-December items either
      included or their absence stated; no item dated after
      `WINDOW_END`, and pre-window items (e.g. the Dec 2025 Pathfinder
      certificate) labelled with their real date if used as context.
- [ ] Prose-only narration verified (no spoken bullet points), **no
      on-screen bullet duplicates spoken gist** (every remaining bullet
      is unspoken caveat/label content), and **no meta visual
      narration** (grep narration/subtitles for "shown on screen",
      "as shown", "as you can see", "in this image/slide", "pictured",
      "here we see", "following slide/graphic", "see below/above" +
      German equivalents — zero hits); the full source list is legible
      **on screen during the spoken farewell** (no citation spoken
      anywhere — the farewell template is the only speech over the
      sources slide(s)), there is **no separate farewell/closing
      slide**, and the final spoken words are exactly the farewell
      hook ("For Science!" / "Für die Wissenschaft!") with the sources
      still visible — last subtitle line equals the hook sentence,
      nothing spoken after it.
- [ ] Every numeral quoted on screen traces to an opened source this
      run (DRDO corroboration or "reported" framing; metadata-only
      papers contribute no numbers); recreated chart/map labelled
      "recreated" with its dossier/PR source named on screen.
- [ ] **Skipped segments absent:** no history segment and no
      repository/"This repository in 2026" segment anywhere in the
      special (special overrides of the base mandatory segments);
      any historical context appears only inside an item's own
      sourced narration.
- [ ] **Footer centre agenda word:** centre footer shows **only**
      the current segment's label as exactly one word (`Intro`,
      `Pathfinder`, `Sceye`, `Industry`, `Design`, `Materials`,
      `Guidance`, `Science`, `Numbers`, `Sources`), legible,
      with no other agenda labels visible — verified on extracted
      frames from the first, a middle, and the Sources segment
      (farewell-over-sources scene centre = `Sources` only).
- [ ] **Bottom-edge progress bar:** 10 blocks (one per special agenda
      label) ∝ final segment durations on every scene — completed
      solid, current bright and advancing per scene, upcoming faint,
      no text, present through clean windows, full at the final
      frame — verified on extracted first/middle/final frames; never
      collides with footer text.

### Final report

Follow `AGENTS.md` §8 plus the base spec's video-specific additions,
and add: item count selected vs pool (and cluster groupings), top-up
yield, per-item media verification (image/video vs PDF/abstract
Ken-Burns exception vs dropped-for-media), sources-on-screen-during-farewell
verification (no separate farewell slide, no citation spoken),
farewell-hook verification (exact final spoken words + language form
used, umlaut vs ASCII), and the final MP4 filename after rename.
