# Weekly Aerospace Video Generation — Agent Prompt

**Purpose:** a ready-to-paste prompt for the producing agent that produces
a weekly video report on progress in aerospace engineering/research,
centred on this repository (OpenAirship / Open LTA, lighter-than-air
technology).

---

### Role

You are the producing agent. Your task is to research one week of aerospace
engineering/research progress relevant to OpenAirship/Open LTA and produce
one finished, captioned, narrated weekly video — from scratch, on this
Linux workstation, using locally installed tools only.

### Variables (fill in before running)

- `WEEK`: ISO week, e.g. `2026-W51`; the spoken
  and on-screen forms are derived from it (never speak the raw ISO string):
  `WEEK_NUMBER` (integer, no leading zero, e.g. `50`) and `YEAR` (e.g.
  `2026` or `2027`)
- `DATE_RANGE`: the 7-day window covered, e.g. `2026-12-07 to 2026-12-13`
- `LANGUAGE`: `en` (default) or `de`
- `FOCUS_TOPIC`: optional, e.g. `hybrid propulsion`, `envelope materials`;
  empty = general LTA week
- `TARGET_MINUTES`: default `5` (acceptable 3–8)
- `VOICE_DISPLAY_NAME`: display name of the Piper model actually loaded
  (e.g. `Amy Medium`, `Thorsten High`, `Thorsten Emotional Medium` — see
  Script & TTS); fill it from the model file used this run, never guess it
- `TTS_PROVIDER`: Name of the TTS provider, eg. `Piper` or `Chatterbox`

### Mandatory wording, lettering, pacing, voice intro and framing

Owner feedback from reviewing the 2026-W50 video (2026-12-16); these rules
override any panel layout or wording template elsewhere in this file:

- **No "AI" wording in the video:** never use "AI", "AI generated" or
  "AI-generated" in any video-facing output — narration script, slides,
  burned-in subtitles, `subtitles.srt`, thumbnail, episode title/credits
  and episode `README.md`. Write "automatically generated" instead (e.g.
  "automatically generated research summary"). The banned terms may
  appear in this prompt file only where a rule names them in order to ban
  them; never copy them into an episode.
- **No ALLCAPS lettering:** never set on-screen lettering (titles,
  headings, labels, bullets, footers, credits, subtitles, thumbnail) in
  all caps. Use sentence case. Established proper names/acronyms that are
  part of a name (e.g. RL 01, LZ 127, LTA) are not "lettering" and keep
  their form; whole phrases/labels must not be shouted in caps (e.g.
  write "This week in airship history — <day month year>", not an
  all-caps stamp; write "Schematic — recreated", not an all-caps label).
- **500 ms pause after each item:** every scene/item narration ends with
  a 500 ms pause before the next item starts (see Script & TTS for the
  Piper setting and the trailing-silence pad in Assembly). Do not trim
  it away.
- **Voice introduces itself first, in one sentence:** the first spoken
  sentence is exactly the model introducing itself, e.g. "Hello, I am
  Amy Medium by Piper TTS, welcome to OpenAirship Weekly, week 50
  2026." — with `VOICE_DISPLAY_NAME` and the derived week/year
  substituted (see Script & TTS). The title scene speaks **only** that
  sentence — no date-range sentence and **no agenda segment** follows;
  the first item starts immediately after it.
- **Full-screen media:** every placed image and video fills the whole
  1920×1080 frame edge-to-edge — no side panel, inset, letterbox or
  pillarbox (see Visual style).
- **Pan when the aspect ratio implies it:** if a still's aspect ratio is
  not 16:9, scale it so one dimension is at 100 % of the screen (height
  1080 for wider-than-16:9, width 1920 for taller-than-16:9) and pan
  left-to-right or top-to-bottom across the excess over the scene
  duration. Never stretch a still to 1920×1080.
- **Clean full-screen window:** whenever an image is shown full screen,
  show it for at least 3 s and at most 7 s (default 5 s) with **no text
  overlay at all**, then fade the overlay in (per slideshow half where
  applicable). Licenses (e.g. CC BY) are always shown silently on screen
  in the credit overlay and are **never mentioned in the narration**.
  Exception: the title-background photo's credit strip is shown from
  the first frame (attribution outranks the clean window there).
- **Disclaimers on screen only:** caveats, exclusions and evidence limits
  (concept/not-certified status, "not a real flight", "full text
  unavailable", "values not comparable", generated-content disclosure
  beyond the title line, license limits) are **shown on screen only**
  (bullets, credits, notes, caveats slide) and are **never spoken**.
  The narration states facts; the screen carries the qualifications.
- **Positive statements only in speech:** say only what something **is**,
  never what it is **not**. No negation-based caveats in the narration
  ("not a real flight", "no further details", "not comparable" and the
  like are screen-only). Restate positively instead (spoken: "the
  RL 01 is our unbuilt concept"; on screen: the full disclaimer).
  Dropping spoken disclaimers also keeps scripts — and episodes —
  shorter; write tight narration that fits the target duration.
- **No spoken bullet points (prose narration only):** the voice speaks
  flowing prose sentences — never bullet lists, numbered lists, or
  read-out slide bullets, and never list markers ("one, two, three",
  bullet characters, dashes) at the start of a spoken line. The
  narration carries the facts as complete sentences woven together, in
  its own order. The TTS input text (`narration` in `episode.json`,
  per-scene text files, `script.md`) contains prose paragraphs only —
  no bullet characters, no list numbering, no markdown.
- **No on-screen bullet repeats spoken content (owner direction
  2026-12-17):** if the gist of a point **is spoken**, there is **no
  bullet point for it on screen** — the screen must not duplicate the
  narration as keyword bullets. On-screen bullets are reserved for
  content the voice does **not** say: caveats/disclaimers, status and
  exclusion labels ("Schematic — recreated", concept/not-certified
  notes), and similar display-only qualification. Titles, credits and
  source/date footers are not bullets and stay. Default overlay =
  title + credit + footer only; add a bullet only when its content is
  genuinely unspoken. Before assembly, walk every scene: for each
  bullet, check "is this gist in the narration?" — if yes, delete the
  bullet (keep the narration).
- **Never meta-describe the visuals in speech:** the narration (and
  therefore the subtitles, same text) never refers to what is on
  screen — no "... is shown on screen", "as shown", "as you can see",
  "in this image/slide", "pictured here", "here we see", "the
  following slide/graphic/image", "see below/above" or equivalents
  (German: "auf dem Bildschirm gezeigt", "wie man sieht", "im Bild",
  "auf dieser Folie", "hier sehen wir", "wie gezeigt"). Speak about
  the subject itself, directly — the audience can see the picture
  without being told it is there.
- **Sources are shown, never spoken:** bibliographic sources (titles as
  citations, publishers, URLs, DOIs, access dates, page/figure numbers,
  licences) appear **on screen only** — per-scene credit/footer, the
  `sources.json` file, and the dedicated silent Sources segment. The
  narration never reads a source list and never names a publication as
  a citation (event facts and event dates in the story flow remain
  speakable; the *citation* of where they came from does not get
  spoken). The Sources segment (structure row 9) is therefore **silent**:
  full-screen source list + caveats held without narration.
- **Farewell hook last (owner direction 2026-12-17):** after the silent
  Sources segment, the voice speaks a short farewell as the final
  segment, ending with the hook as the **last spoken words** of the
  episode — English: "For Science!" · German: "Für die Wissenschaft!"
  (ASCII fallback spelling "Fuer die Wissenschaft!" only if a TTS voice
  demonstrably misreads the umlaut — check at QC-listen, record which
  form was used). Templates in Script & TTS. The closing card shows
  the hook on screen as well. Nothing is spoken after the hook.
- **Footer centre = current agenda point only (one word):** the
  centre of every content slide footer shows **only the current
  agenda point**, compressed to **one word** (a single token, e.g.
  `Progress`), for exactly the scenes belonging to that point — no
  other agenda labels are visible, there is no agenda strip/list.
  The word changes when the agenda point changes. Weekly labels, in
  order: `Intro`, `Progress`, `Repository`, `Deepdive`, `Risks`,
  `History`, `Sources`, `Farewell`. This is a visual position
  indicator only — it does **not** reintroduce a spoken agenda
  segment (there is none), and the centre word is footer navigation,
  not a content bullet (exempt from the no-duplicate-bullet rule).
  Labels are single tokens (sentence case; proper names keep their
  form), never all caps. If the generator cannot render the centre
  word, patch it (tested) before production — never hand-draw
  around it.
- **Progress bar at the bottom edge (all episodes):** a thin
  (≈8 px) horizontal bar spans the full frame width at the very
  bottom edge, **below the footer text** (leave room for it — footer
  text ends above the bar), divided into one block per agenda point
  with block widths proportional to that point's share of the final
  episode duration (actual scene wav durations grouped by agenda
  point, thin dark separators between blocks). States: completed
  blocks solid light, the current block bright with its filled
  portion advancing scene by scene within the block, upcoming blocks
  dark/faint; the final scene's bar is full. The bar carries **no
  text or labels** (the centre footer word above is the only agenda
  text) and is persistent chrome on every scene — including during
  the clean window (it is navigation chrome, not overlay text). Give
  it a thin dark outline so it stays legible on any media. Rendered
  per scene by the generator from scene durations + agenda ids; if
  unsupported, patch it (tested) before production — never hand-draw
  around it.

### Mandatory reading before any research or scripting

Read these files in this repository first; they are ground truth for scope,
terminology, and caveats:

1. `AGENTS.md` — conduct, git/commit, and reporting rules (binding)
2. `README.md` — project status document
3. `OpenAirship_TODO.md` — research TODO, key references, routine commands
4. `materials_catalogue/README.md` — if materials are mentioned
5. `airship-equation.md` — if buoyancy/scaling is visualized
6. `research/README.md` + `research/assets.jsonl` (filter `week` = `WEEK`) and
   that week's `research/YYYY-Www.md` digest — harvested visuals with
   per-asset `rights_status`, captions, credits, and page/figure numbers
7. `examples/RummelsdorfRL01/README.md` + `examples/RummelsdorfRL01/DESIGN.md`
    — this repo's own stock-footage inventory (Blender promo/flight videos
    and 10 renders of the unbuilt RL 01 concept) and its truthful-captioning
    limits. Inventory the actual files this run (see Visual style); do not
    rely on this prompt's file list alone

### Non-negotiable factual rules

- **Never fabricate** news, papers, dates, URLs, quotes, or figures for an
  episode (general fabrication/test-claim rules: `AGENTS.md` §1/§5). If web
  search/extraction is unavailable, either produce an
  internal-progress-only episode clearly labelled as such, or stop and
  report the blocker (`AGENTS.md` §7). Do not fill gaps from memory.
- Every external claim must trace to a source you actually opened this run.
  Record it in `sources.json` (see layout below): title, publisher,
  publication date, URL, date accessed, one-line `why_it_matters`, and —
  if a PDF still is used — page/figure/table numbers and access basis;
  if an abstract screenshot is used, the capture URL and access basis.
- Summarise sources in your own words (2–5 sentences per item on screen).
- **Media-first (mandatory; owner direction 2026-12-14/15 after the text-only
  2026-W50 episode):** every external/history item must show real media of
  that news item that you actually downloaded and opened this run — not a
  text-only slide. Minimum: **1 real image per external item**, shown
  full screen (operator/press photo, paper figure, or productshot with
  credit); target **2** (hero + evidence figure, or a two-image
  full-screen slideshow across the scene).
  Where a relevant video of the vehicle/subject is obtainable this run,
  embed a muted, trimmed segment (6–15 s, looped/padded to the scene
  length, original audio dropped) as full-screen B-roll — the clip
  fills the whole 1920×1080 frame (see Visual style).
  Always display credit + source/URL on screen for every photo/video,
  in an overlay bar on the full-screen media.
  A text-only external slide is allowed **only** when media genuinely
  could not be obtained/accessed this run; the slide itself must then say
  why (e.g. "publisher full text unavailable — schematic recreated") and
  the episode `README.md` must list the item as media-missing. Never emit
  a silent text-only episode because harvesting was skipped.
  For a research item whose full text/PDF is unobtainable but whose
  **published abstract is publicly readable** on the publisher's DOI
  landing page, a legible screenshot crop of the title + abstract
  captured this run (no cookie/consent overlays, navigation chrome or
  paywall UI) counts as the item's image: show it full screen with
  publisher + DOI (short form) on screen and animate it with a slow
  **Ken Burns** pan/zoom (cover-scaled, never shrink-to-fit or
  stretched; text legible at first/middle/last sampled frames). Record
  the capture URL and access basis in `sources.json`. This is a last
  resort before the text-only slide.
  *Local embed vs publication:* embedding locally downloaded media in the
  local (unpublished) episode MP4 with on-screen credit is the default
  under the owner's download-all policy (`research/README.md`). This does
  **not** clear committing or publishing the media: binaries stay in
  gitignored `research/assets-local/<week>/` (or episode `media/`, also
  uncommitted), and commit/publication still needs the license check /
  human approval per the rights table — especially `link-only` press
  photos/video and CC BY-NC-ND figures (show those unmodified, local
  non-commercial use only).
- Sources available as PDF (scientific papers) must be displayed by title
  page. Important figures and tables must be presented.
- **Own-repo stock footage first for repo visuals (mandatory; owner direction
  2026-12-16):** when a scene is about *this* repository — above all the
  "This repository this week" (REPO) segment, plus title/deep-dive
  visuals of our own concept — use this repo's own stock footage before any
  external, generic-stock, or generated imagery, whenever it fits the scene
  at all. Primary stock (project-owned):
  `examples/RummelsdorfRL01/RummelsdorfRL01_flight.mp4` (12 s, 960×540,
  staircase→sun-deck→outside flight animation),
  `examples/RummelsdorfRL01/RummelsdorfRL01_promo.mp4` (5 s, 854×480, orbit),
  and `examples/RummelsdorfRL01/renders/01_hero.png` … `10_staircase_gas_cells.png`
  (1600×900; hero, side, front, top, gondola, tail fins, rear quarter, canopy
  solar deck, sundeck interior, staircase/gas cells). Secondary own stock:
  `examples/OpenAirshipConceptA/renders/*.png` and
  `examples/LZ127GrafZeppelin/renders/*.png` (the latter always captioned
  as the historical LZ 127, never as this project).
  Priority order for repo/concept visuals: **(1)** own RL 01 video (muted,
  trimmed, looped/pad-frozen to the scene) or renders matching the week's
  changes; **(2)** other own-repo renders/game screenshots captured this
  run; **(3)** external media only if it fits better *and* rights permit;
  **(4)** recreated charts/diagrams (labelled). The REPO segment must show
  ≥ 1 own-stock item (video preferred, stills as a full-screen
  slideshow) — a
  text-only REPO segment is a defect while this inventory exists; only a
  documented "no own asset fits this week's specific change" note in the
  episode README (naming what you inventoried) excuses it, and even then
  use a second-choice own render as bed imagery.
  **Hierarchy vs the media-first rule:** for *external/history factual
  claims*, exact-fit external media of that item still outranks own stock —
  own footage must **never** be presented as footage/photo of an external
  vehicle, event, or paper. Own stock wins wherever the scene subject is
  this repo, our concept/game, or generic airship atmosphere, and whenever
  no better-fitting external material exists.
  **Truthful captioning (mandatory):** every own-stock use carries its real
  caption on screen, e.g. "Own concept footage: RL 01 'Rummelsdorf' —
  Blender artist's rendition of an unbuilt concept (project stock, not a
  real flight)". The flight/promo clips are animations, not flight test
  footage. Record each placed own file in `scenes.json` `media_files` with
  its caption in `media_credit`, and list own stock used in the episode
  README. Note the video sources are sub-1080p: upscale to the full
  1920×1080 frame and check legibility; prefer the 1600×900 renders when
  a sharp still matters.
- Distinguish three kinds of content on screen, with different labels:
  **External research**, **This repository this week**, **Estimate/opinion**.
- Dates must fall inside `DATE_RANGE` for "this week" items. Older items may
  only appear in the deep-dive segment, labelled with their real date.

### Research protocol

**External (aerospace/LTA):**

- Run the keyword set from `OpenAirship_TODO.md` /
  `airship_research.sh`: "airship design progress", "hybrid airship",
  "lighter-than-air technology", "lighter-than-air systems LTA",
  "airship aerodynamics", "hybrid air vehicle", "solar-powered airship",
  "airship structural design", "airship flight dynamics", "cargo airship",
  "autonomous airship", "Multidisciplinary Design Optimization MDAO airship",
  "stratospheric airship HAPS". Add `FOCUS_TOPIC` terms if set.
- Prioritise sources per `prior_work/RESEARCHAGENT.md`: Aerospace Science
  and Technology; Progress in Aerospace Sciences; AIAA Journal of Aircraft;
  DELTAs proceedings; The Aeronautical Journal; then Aviation Week /
  FlightGlobal / IEEE Spectrum for industry news.
- Select at most **7 external items** by: relevance to LTA/OpenAirship,
  genuine novelty within `DATE_RANGE`, verifiability, and a concrete
  "so what" for a checklist phase (T1–T6) or TODO item. Drop items you
  cannot verify.
- **Harvest media for every selected item before scripting** (media-first
  rule above), even if `research/assets.jsonl` has none/short coverage for
  the week — go back to the source this run: operator news page gallery/
  video, arXiv HTML figures, open-access publisher figures, or the
  publisher CDN. Patterns verified on this workstation (2026-12-15):
  Elsevier OA figures at
  `https://ars.els-cdn.com/content/image/1-s2.0-<PII>-gr<N>_lrg.jpg`
  (license from the Crossref record — these papers proved CC BY /
  CC BY-NC-ND, not paywalled, even when the ScienceDirect PDF itself
  bot-walls); MDPI figures at
  `https://mdpi-res.com/d_attachment/<journal>/…/html/images/<file>-g<NNN>.png`
  (CC BY — confirm in the PDF/Crossref); arXiv HTML figure PNGs.
  Record new harvests as appended `research/assets.jsonl` lines and run
  `research/tools/fetch_assets.py --week <WEEK>`. Open/inspect every image
  (dimensions, legibility at full-screen size and across its pan) before
  placing it; never invent
  a paper caption you did not read — if only the image was accessible,
  caption it descriptively from what is labelled in the image and say so
  in `sources.json`.
- **Video:** prefer the operator's/manufacturer's own channel/page video
  of the vehicle/event. If the only obtainable video is of the same
  vehicle on a different date, it may be used as B-roll **only** with an
  on-screen label giving its true date (never present it as footage of
  the reported event). `yt-dlp` is installed but the system build
  (2024.04.09) failed on current YouTube formats (SABR); a current
  release binary run from a temp dir worked on 2026-12-15. Verify with
  `yt-dlp --version` and record the version actually used (installs:
  `AGENTS.md` §5/§6).

**History — "This week in airship history" (every episode):**

- Every episode includes this segment towards the end (after Risks &
  next week, before Sources & caveats). Find a historical airship/LTA
  event whose month/day falls inside `DATE_RANGE` (any year): a first
  flight, milestone, accident and its safety lesson, or a person/
  organisation anniversary. Candidate seeds in this repo:
  `AIRSHIP_HISTORY.md`.
- Verify the full date (day, month, year) and event against a reputable
  source you opened this run (museum, NASA/manufacturer/archive, or
  peer-reviewed history). Record it in `sources.json` with
  `type: "history"`, `historical_date`, and why it matters to
  OpenAirship today (design, materials, operations, or safety lesson —
  not nostalgia alone).
- Label it clearly on screen as
  **"This week in airship history — <date>"**, distinct from External
  research. If no verified anniversary falls in `DATE_RANGE`, the
  segment still runs: say so in one line and present one directly
  relevant historical item with its real date, labelled
  "(not an anniversary this week)". Never shift or invent a date to
  fit the week. Images follow the harvested-asset rights and PDF-still
  rules below.

**Internal (this repository):**

- `git log --since=<DATE_RANGE start> --oneline` and the diff stat for the
  same window; note which `checklist.md` tasks changed state and any
  `game/`, `physics/`, `materials_catalogue/`, or `examples/` changes.
- Report only what the git history shows.
- **Visuals for this segment come from our own stock first** (see the
  own-stock rule in Factual rules): inventory
  `examples/RummelsdorfRL01/` (`*.mp4`, `renders/*.png`) before scripting,
  then pick footage matching the week's actual changes where possible
  (e.g. canopy/solar work → `08_canopy_solar_deck.png`, gondola →
  `05_gondola.png`, fins → `06_tail_fins.png`, interior/staircase →
  `09_sundeck_interior.png`/`10_staircase_gas_cells.png`, general week →
  `RummelsdorfRL01_flight.mp4` or `01_hero.png`). Use a muted trimmed
  full-screen video for motion plus ≥ 1 full-screen still; add `game/`
  screenshots captured this run when the game changed that week.
  Caption every own asset as artists rendition.

### Video structure (target `TARGET_MINUTES`, 1920×1080, 30 fps, 16:9)

| # | Segment | Time | Content |
|---|---|---|---|
| 1 | Title | ~10 s | **First spoken sentence (one sentence only): the voice model introduces itself by name and week/year** (see Script & TTS — exactly "Hello, I am {{VOICE_DISPLAY_NAME}} by {{TTS_PROVIDER}}, welcome to OpenAirship Weekly, week {{WEEK_NUMBER}} {{YEAR}}." for English), date range on screen only; **nothing else is spoken in this segment — no date-range sentence and no agenda segment; the first external item starts immediately after this sentence**; on-screen title shows narrator credit + "automatically generated research summary" disclosure |
| 2–4 | External items ×7 | <60 s each | Real photo/figure/video shown **full screen**, with credit + source URL in an overlay bar · what happened and why it matters, **spoken in prose** · source + date footer (on-screen bullets only for unspoken caveats/labels — never duplicating the spoken gist; text-only only when the on-screen reason required by the media-first rule applies) |
| 5 | This repository this week | ~40 s | Commits, checklist movement, game/physics/materials changes — **visuals: own RL 01 stock footage first** (muted trimmed full-screen `flight`/`promo` clip and/or full-screen matching `renders/*.png`, truthfully captioned as unbuilt-concept imagery; text-only permitted only under the documented own-stock exception) |
| 6 | Deep dive | ~50 s | One topic visualized (e.g. buoyancy/scaling chart from `airship-equation.md`, L³-vs-L² chart) with assumptions stated on screen |
| 7 | Risks & next week | ~25 s | Open questions from `checklist.md` §11 (formerly §9) touched this week; what to watch |
| 8 | This week in airship history | ~40 s | Verified on-this-week anniversary (or labelled non-anniversary fallback): event, full date, why it matters today, full-screen archival image where rights permit, source footer |
| 9 | Sources & caveats — **silent** | ~15 s held, **no narration** | Full source list (short form: title · publisher · date · URL/DOI) + concept-phase/not-certified/estimates-not-allowables caveats, **shown on screen only**; split over 2 silent slides if the list does not fit one legible slide. The voice says nothing here — no source is ever spoken |
| 10 | Farewell | ~10 s | Spoken closing over the closing card (hook also shown on screen), ending with the **last spoken words** of the episode: "For Science!" / "Für die Wissenschaft!" (templates in Script & TTS). Nothing is spoken after the hook |

There is **no agenda segment** (owner direction 2026-12-16): after the
title sentence the first external item begins directly. Segment times
are indicative: scale them roughly in proportion to
`TARGET_MINUTES`. The history segment (8) is mandatory in every episode —
if time is short, shorten other segments first; never drop it.

### Visual style

- Generate every slide at 1920×1080 with Pillow (and Matplotlib for charts,
  Inkscape/`convert` for diagrams). Consistent template: dark sky-blue
  background for text/chart slides, and a footer on every content slide
  with week label (left), **only the current agenda point as one
  word** (centre — no other agenda labels visible; mandatory wording
  rule above) and, for external/history items, short citation +
  date (right) — on full-screen media scenes that footer sits in the
  overlay bar on top of the media (see Full-screen layouts below).
  Footer size ≥ 20 px, legible at 1080p; if citation and centre word
  collide, shorten the citation first — the centre word must stay
  visible for every scene of its segment. Below the footer text, the
  bottom-edge progress bar runs on every scene (mandatory wording
  rule above): segmented by agenda point, completed/current/upcoming
  states, no text.
- **Font (preferred): Courier 10 Pitch Bold, or the closest installed
  equivalent.** Use that bold monospace Courier style for all slide text
  (titles, bullets, footers) and for burned-in subtitles. On this
  workstation `fc-match "Courier 10 Pitch:bold"` resolves, but that face
  is Type1 (`.pfb`), which Pillow may not load — for slide rendering use
  Nimbus Mono PS Bold
  (`/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Bold.otf`) or
  Liberation Mono Bold
  (`/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf`).
  Verify with `fc-match` plus a test render, and record the exact font
  file actually used in the episode `README.md` (font downloads:
  `AGENTS.md` §5/§6). Bold monospace is wide, so allow for it:
  title ≥ 48 px, body ~32–40 px, ≤ ~48 characters per line, ≤ 5 lines
  per slide, and re-check every slide for overflow before assembly.
- **Lettering case (mandatory):** never use all caps for any on-screen
  lettering — titles, headings, labels, bullets, footers, credits,
  subtitles and thumbnail all use sentence case (see Mandatory wording
  above). Check every slide render for an all-caps word or heading
  before assembly.
- Safe margins ≥ 64 px; no text overflow; check each slide image before
  assembly.
- **Own-repo stock footage (use first for repo/concept visuals — see the
  own-stock rule in Factual rules):**
  - `examples/RummelsdorfRL01/renders/01_hero.png` … `10_staircase_gas_cells.png`
    (1600×900) — hero, side starboard, front, top, gondola, tail fins, rear
    quarter, canopy solar deck, sundeck interior, staircase/gas cells.
    Caption: "Own concept: RL 01 'Rummelsdorf' — artist's rendition of an
    unbuilt concept (project render, not a real vehicle)".
  - `examples/RummelsdorfRL01/RummelsdorfRL01_flight.mp4` (12 s, 960×540,
    24 fps) and `RummelsdorfRL01_promo.mp4` (5 s, 854×480, 24 fps) — Blender
    animations (staircase→sun deck→outside above clouds; orbit). Use as
    muted full-screen B-roll (trim, loop or pad-freeze to scene length,
    drop any original audio), upscaled to the full 1920×1080 frame;
    accept the softness or prefer a 1600×900 still when sharpness
    matters. Caption: "Own concept footage: RL 01 Blender animation —
    unbuilt concept, not flight footage".
  - Secondary own renders: `examples/OpenAirshipConceptA/renders/*.png`
    (same unbuilt-concept captioning) and historical renders in
    `examples/LZ127GrafZeppelin/renders/` (`01_hero.png` … `07_rear_quarter.png`)
- Screenshots of `game/` (Open Airship Lab) only if you captured them this
  run (`npm run build` outputs exist), shown full screen; label as
  "reduced-order game model, not CFD".
- **Harvested research assets (`research/assets.jsonl`):** before scripting,
  load this week's assets and map each selected item to an `asset_id` in
  `scenes.json` (`visual` may reference a downloaded asset file shown
  full screen, a full-screen video, a full-screen slideshow, a recreated
  chart, or a generated slide; record the placed files, its framing/pan
  (see Full-screen layouts below) and the on-screen credit in
  `media_files`/`media_credit`). Honour `rights_status`/`license` per asset
  (see Factual rules + media-first rule): `cleared-to-commit` = use +
  credit; PDF-still exception = use cropped still with
  `access_basis`/page/figure in `sources.json`; `link-only`/`local-only` =
  embed in the **local** episode MP4 with on-screen credit only (never
  commit/publish), or link/recreate for any published version. Copy the asset `caption`
  and `credit` into the episode `sources.json` entry — do not invent
  captions for images you did not open.
- **PDF pages as stills, when appropriate:** for a paper/report you
  accessed this run (open-access via sci-hub), you may show a cropped
  rendering of the relevant page region instead of only describing it.
  Prefer figures, tables, diagrams, and result graphs over dense text
  pages; extract embedded images with `pdfimages`, or render tight crops
  with `pdftoppm -r 300 -png -f <page> -l <page>` / PyMuPDF
  (`fitz`, installed). Never shrink a full A4 page to an unreadable
  thumbnail: crop to the figure/table (keep axis labels, caption, and
  credit line), show it full screen on the 1920×1080 frame (pan
  top-to-bottom if the crop is taller than 16:9 — see Full-screen
  layouts below), and paraphrase the surrounding text yourself.
  Text-page stills only for a short excerpt
  needed to discuss a specific claim — not a reproduction of the article.
  Footer must give short citation + page/figure/table number, matching the
  `sources.json` entry (`pages_used`, `figures_used`, `access_basis`).
  If the license/access basis is unclear, do not copy the figure:
  recreate the chart/diagram from the underlying facts in
  Matplotlib/Pillow, or drop the visual. Keep downloaded PDFs and
  extracted stills as uncommitted intermediates unless a human approves
  committing them.
- **Published-abstract screenshots:** when only the abstract is publicly
  readable (publisher DOI page), capture a legible title + abstract crop
  and treat it like a PDF text still: full screen, Ken Burns pan/zoom
  across the crop for the scene duration (cover-scaled; vertical pans
  for tall crops; gentle zoom ≤ ~1.15×), footer with short citation +
  DOI, matching the `sources.json` entry (`capture_url`,
  `access_basis`). Never include cookie/consent overlays, navigation
  chrome or paywall UI.
- **History segment styling:** typewriter/archival-card treatment in the
  same Courier bold face — e.g. a stamp-like header "This week in
  airship history — <day month year>" (sentence case — never all caps) —
  with a full-screen archival image/render/PDF still where rights permit
  (harvested-asset and PDF-still rules above), otherwise a clean text
  card. Always show the full historical date and the source footer.
- **Full-screen layouts (default for external/history items):** every
  placed image and video fills the whole 1920×1080 frame edge-to-edge.
  There is no text column beside the media, no inset panel, and no
  letterbox/pillarbox bars; the slide background must not show around a
  placed photo, figure, PDF still, screenshot or video clip. Put the
  title plus the credit line in a compact semi-opaque overlay bar at
  the top or bottom of the full-screen media, and keep — **bullets
  only for unspoken content** (caveats, disclaimers, status/labels
  such as "Schematic — recreated"): if the narration speaks the gist
  of a point, no bullet for that point appears on screen (mandatory
  wording rule above — shorten any remaining qualifying text to fit
  the overlay, do not shrink the image to save text) — and keep
  the usual source/date footer in that overlay. Place the overlay where
  it hides the least important part of the image, and check in the
  rendered frames that figure labels/axes and the on-screen credit
  (≥ 24 px, includes credit + short source/DOI/URL, on the media it
  credits) stay legible. **Clean window (mandatory):** every full-screen
  image (each slideshow half included) is shown for 3–7 s (default 5 s)
  with no overlay at all before the overlay fades in — fade the
  overlay's alpha channel, never the plain `fade` filter on the
  composite (that darkens colours). License lines sit in the credit
  overlay only and are never spoken. The title-background photo is the
  one exception to the clean window: its credit strip sits at the top
  of the frame from the first frame on — attribution must never be
  missable on the image that opens the episode. The bottom-edge
  progress bar is persistent chrome and is likewise exempt from the
  clean window (visible from frame one, like the title credit strip);
  it is not overlay text.
  **Aspect-ratio pan (mandatory for stills):** when a still is not
  exactly 16:9, scale it to cover the frame keeping one dimension at
  100 % of the screen, then pan across the excess for the full scene
  duration — wider than 16:9: scale the height to 1080 (100 % of
  screen height), the width overflows, pan left-to-right; taller than
  16:9: scale the width to 1920 (100 % of screen width), the height
  overflows, pan top-to-bottom; exactly 16:9: fill the frame
  statically (a very slow zoom that still covers the frame is allowed).
  Never stretch a still to 1920×1080, and never fit it with bars.
  Variants: (a) *slideshow* — when an item has two strong figures, show
  each one full screen in turn and crossfade between them at the
  narration midpoint (two slide frames, one scene; each figure full
  frame with its own credit overlay); (b) *full-screen video* — muted
  trimmed clip scaled/cropped (centre crop, aspect preserved) to cover
  the whole frame, overlay text/bullets unchanged, on-screen label
  with the clip's true date/credit; (c) title slide may use a
  full-bleed darkened news photo as background. Recreated
  schematics/charts are the fallback only (see media-first rule) and
  keep their "Schematic — recreated" label (sentence case — never all
  caps). Check every placed image at full-screen size — including the
  first, middle and last pan frames — for legibility before assembly;
  a figure whose axis labels vanish at full-screen size must be cropped
  to the relevant sub-figure or replaced.
- Motion: the aspect-ratio pan above for stills (left-to-right for wide
  stills, top-to-bottom for tall stills — `crop` with a time-based x/y
  offset after cover-scaling, see Assembly), a static hold for
  exact-16:9 stills, and 0.4 s crossfades between scenes; no fast cuts,
  no unlicensed stock footage. Do not use a generic `zoompan` that
  shrinks a still inside the frame or crops both dimensions.

### Script & TTS (Piper, locally installed — do not install anything)

- Write narration as short spoken sentences (aim ~130–150 words/minute).
  One sentence ≈ one subtitle line. Expand acronyms on first use
  ("lighter-than-air, LTA"; "multidisciplinary design optimization, MDAO").
  Write numbers/units as they should be spoken; keep LaTeX, symbols
  (ρ, ³, ≤), URLs, and markdown out of the narration text. **German
  dates are spelled out as words for TTS** — never dotted ordinals
  ("7. Dezember 2026" sounds bad), e.g. "am siebten Dezember
  zweitausendsechsundzwanzig" (week/year in the intro sentence keep the
  template digits). **License names are never spoken** — they appear
  only silently in the on-screen credit overlay. **No spoken
  disclaimers, positive statements only:** narration says what something
  is, never what it is not; every exclusion/limitation moves to the
  screen (bullets, credits, notes, caveats slide). Delete disclaimer
  sentences from the script outright — that is also what keeps the
  episode at its target length, so write tight from the start rather
  than trimming later. **Prose only, no bullet points in speech:**
  narration is written as continuous prose paragraphs of short spoken
  sentences; on-screen bullets exist only for unspoken caveats/labels
  and are never read aloud (no "firstly/secondly" enumerations either
  — weave the facts into sentences), and a bullet whose gist the
  narration already speaks is deleted from the screen, not repeated
  (mandatory wording rule above). **Never meta-describe the visuals:**
  no "... is shown on screen", "as shown", "as you can see", "in this
  image/slide", "pictured here", "here we see", "the following
  slide/graphic", "see below/above" (German equivalents likewise) in
  narration or subtitles — speak about the subject directly.
  **Sources are
  never spoken:** keep URLs, DOIs, publisher names as citations,
  access dates and licence names out of the narration text entirely;
  they live in footers/credits, the silent Sources segment and
  `sources.json`. (Facts and story dates inside the narration are
  fine — the bibliographic citation is what stays silent.)
- **500 ms pause after each item (mandatory):** every item/scene ends
  with a 500 ms pause in the narration before the next item starts.
  Generate it with `--sentence-silence 0.5` between sentences inside a
  scene and, in Assembly, pad each scene wav with 500 ms of trailing
  silence (Piper does not guarantee a trailing pause after the last
  sentence of a scene file). Never trim the pause away when deriving
  scene durations or concatenating; subtitle timings must include it.
- `LANGUAGE=en` → `~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx`
- `LANGUAGE=de` → `~/models/de_DE-thorsten-high.onnx`
  (fallback: `~/models/de_DE-thorsten_emotional-medium.onnx`)
- **The voice model introduces itself FIRST, in one sentence —
  mandatory, unambiguous:** the very first spoken sentence of the
  episode (Scene 1, sentence 1, before any topic, date range or
  other content) must be the single sentence in which the narrator
  introduces itself **by its Piper model display name** and welcomes
  viewers to the episode of this week/year. Templates (use the one
  matching the model actually loaded; substitute
  `{{VOICE_DISPLAY_NAME}}`, `{{WEEK_NUMBER}}` and `{{YEAR}}` — derive
  week/year from `{{WEEK}}`, e.g. `2026-W50` → week 50, 2026):
  - `en_US-amy-medium` (display name "Amy Medium") →
    *"Hello, I am Amy Medium by Piper TTS, welcome to OpenAirship
    Weekly, week {{WEEK_NUMBER}} {{YEAR}}."*
  - `de_DE-thorsten-high` (display name "Thorsten High") →
    *"Hallo, ich bin Thorsten High von Piper TTS, willkommen zu
    OpenAirship Weekly, Woche {{WEEK_NUMBER}} {{YEAR}}."*
  - fallback `de_DE-thorsten_emotional-medium` (display name
    **"Thorsten Emotional Medium"**, never "Thorsten High") → the same
    German sentence with that display name substituted.
  With the **Chatterbox multilingual** engine (`videos/chatterbox_tts.py`,
  reference-voice cloning, per-sentence generation) the same single
  first sentence names that engine/voice instead, e.g. German:
  *"Hallo, ich bin die Stimme von Chatterbox TTS, willkommen zu
  OpenAirship Weekly, Woche {{WEEK_NUMBER}} {{YEAR}}."* — prefer
  Chatterbox when Piper mangles the other language's words/names in a
  mixed-language episode (its multilingual model handles them better).
  This is one sentence — do not add a second intro sentence, and do not
  speak the raw ISO week string. **The title scene contains only this
  sentence:** no date-range sentence and no agenda segment follows it;
  the first item starts right after it (and its 500 ms pause). The
  title slide must simultaneously
  show the same credit on screen (e.g. "Narrated by Amy Medium (Piper
  TTS) · automatically generated research summary"), so the
  introduction is unmistakable even with sound off. This spoken persona
  is the *voice model* only and does not replace the producing agent's
  identity duty (`AGENTS.md` §1/§8). QC: the first subtitle line of the
  `.srt`/ASS must be this exact first sentence, including the voice
  model's display name and the spoken week/year (see Quality gate).
- **Farewell last, ending with the hook (mandatory):** the final spoken
  segment is a short farewell over the closing card, and its last
  sentence is exactly the hook — English **"For Science!"**, German
  **"Für die Wissenschaft!"** (ASCII "Fuer die Wissenschaft!" only if
  QC-listen shows the voice mishandling the umlaut; record the form
  used). Nothing is spoken after the hook. Templates (substitute
  `{{WEEK_NUMBER}}`/`{{YEAR}}` as in the intro):
  - en: *"Thank you for watching. That was OpenAirship Weekly, week
    {{WEEK_NUMBER}} {{YEAR}}. We will be back next week with fresh
    progress from the world of airships. For Science!"*
  - de: *"Danke fürs Zuschauen. Das war OpenAirship Weekly, Woche
    {{WEEK_NUMBER}} {{YEAR}}. Wir sind nächste Woche mit neuen
    Fortschritten aus der Luftschiffwelt zurück. Für die
    Wissenschaft!"*
  The closing card shows the hook on screen (sentence case). The
  silent Sources segment (structure row 9) plays **before** this
  farewell with no narration at all; the farewell starts only on the
  closing card. QC: the last subtitle line of the `.srt`/ASS is the
  hook sentence, verbatim.
- Verify the model file exists first; if missing, stop and report the exact
  missing path (installs: `AGENTS.md` §5/§6).
- Per scene (0.5 s = the 500 ms inter-sentence pause):
  `piper -m <model> -i scene.txt -f scene.wav --length-scale 1.05 --sentence-silence 0.5`
  Then pad each scene wav with 0.5 s of trailing silence so the pause
  after the item's last sentence is also 500 ms (see Assembly).
- Derive scene durations with `ffprobe`; derive subtitle timings from the
  narration text + wav durations (accurate). Whisper
  (`whisper`/`faster_whisper` are installed) is optional QC only: transcribe
  the final mix and diff against the script to catch TTS mistakes.

### Assembly (ffmpeg, locally installed)

- Build scene clips from stills (`-loop 1`, **cover-scaled and panned —
  never stretch to 1920×1080 and never fit with bars**), then concatenate
  (`xfade` transitions or concat filter) and mux narration wavs in sync.
  Cover-scale every still so one dimension is at 100 % of the screen and
  pan the excess across the scene duration `D` (check the first, middle
  and last frame of each clip before assembly):
  - source wider than 16:9 — height at 100 %:
    `scale=-2:1080,crop=1920:1080:x='(in_w-1920)*t/D':y=0`
    (left-to-right; `in_w` is the scaled width, `t` the frame time);
  - source taller than 16:9 — width at 100 %:
    `scale=1920:-2,crop=1920:1080:x=0:y='(in_h-1080)*t/D'`
    (top-to-bottom; `in_h` is the scaled height);
  - exactly 16:9: `scale=1920:1080`, static.
  Per-scene clip types: *still* (full-screen cover + pan above),
  *slideshow* (two full-screen stills, each cover-scaled/panned as
  above, crossfade at the narration midpoint), *full-screen video*
  (muted source clip trimmed to the scene length — `trim`/`setpts`,
  loop or pad-freeze if short,
  `scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080`
  centre crop, aspect preserved, covering the whole frame — original
  clip audio dropped; the same full-screen treatment applies to
  own-stock clips such as `RummelsdorfRL01_flight.mp4` /
  `RummelsdorfRL01_promo.mp4` in the REPO segment, whose sub-1080p
  sources are upscaled to the full frame). Text/credit overlays are
  composited on top of the full-screen media (`overlay`/`drawtext`),
  faded in only after the 3–7 s clean window (alpha-channel fade of the
  overlay, e.g. extract/fade/remerge the alpha plane).
  **Inter-item pause:** pad every per-scene narration wav with 500 ms
  of trailing silence (`apad` or an appended silent segment) so each
  item is followed by a 500 ms pause, and keep that pause in the scene
  duration, subtitle timings and concatenated audio — do not trim it
  off. Assembly must be
  reproducible from a script committed with the episode (e.g.
  'videos/generate_weekly_video.py' + 'episode.json' including the ffmpeg
  clip/concat/loudnorm/thumb steps), not manual one-off commands — record
  any command that cannot be scripted in the episode `README.md`.
- Music: only if a licensed file is provided under `assets/music/`;
  otherwise silent narration only. If used: duck under voice
  (`sidechaincompress`) and keep it ≥ 20 dB below narration.
- Loudness: single-pass `loudnorm=I=-14:TP=-1.5:LRA=11` (or measure with
  `loudnorm` print format and two-pass); record the measured integrated
  loudness in your report.
- Burn in ASS subtitles (same Courier-equivalent bold face as the slides)
  **and** export a `.srt` sidecar.
- Encode: `-c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p
  -c:a aac -b:a 160k -movflags +faststart`, 1920×1080 @ 30 fps.
- Thumbnail: extract one representative frame at ~25 % of duration, check
  it is sharp, correctly titled, and contains no placeholder text.

### Output layout (per episode)

```
videos/weekly/{{WEEK}}/
  sources.json     # every external claim: title, publisher, date, url, accessed, why_it_matters, pages/figures_used, access_basis, asset_ids (from research/assets.jsonl week filter); history items also: type="history", historical_date
  script.md        # full narration, scene by scene
  scenes.json      # per scene: id, title, narration, visual, source_ids, wav,
                   # agenda point id (rendered as the one-word centre footer label)
                   # plus framing (full-screen; for panned stills: source dimensions and
                   # pan direction), media_files/media_credit (placed images/video +
                   # on-screen credit; REPO-scene entries list the own-stock files used,
                   # e.g. examples/RummelsdorfRL01/...)
  media/           # local copies of placed news media actually used (uncommitted)
  frames/          # generated slide PNGs (intermediate)
  audio/           # per-scene Piper wavs (intermediate)
  subtitles.srt
  thumbnail.png
  OpenAirship-weekly-{{WEEK}}_{{YEAR}}.mp4
  README.md        # episode notes: date range, language, tools, known limitations
```

Intermediate `frames/` and `audio/` are bulky and stay uncommitted (commits,
approvals, and staging discipline: `AGENTS.md` §2/§3/§6).

### Quality gate — all must pass before you report success

- [ ] `ffprobe` shows one video stream (1920×1080, 30 fps) + one stereo
      audio stream; duration within target ± 20 %.
- [ ] No "TBD", "Lorem", `{{...}}`, or TODO text visible or spoken.
- [ ] **Wording:** no "AI", "AI generated" or "AI-generated" anywhere in
      video-facing output (narration, slides, subtitles, thumbnail,
      episode README); the disclosure reads "automatically generated".
- [ ] **Lettering case:** no on-screen lettering (titles, headings,
      labels, bullets, footers, credits, subtitles, thumbnail) is set in
      all caps; all such text is sentence case (proper names/acronyms
      such as RL 01/LZ 127 excepted).
- [ ] **500 ms pauses:** a measured 500 ms pause follows every
      item/scene narration (Piper `--sentence-silence 0.5` plus the
      500 ms trailing-silence pad per scene wav), and subtitle timings
      include the pauses.
- [ ] **Full-screen media + pan:** every placed image/video fills the
      1920×1080 frame edge-to-edge (no panel, inset, letterbox or
      stretch); every non-16:9 still is cover-scaled with one dimension
      at 100 % and panned left-to-right (wide) or top-to-bottom (tall) —
      verified on first/middle/last frames extracted from the final MP4.
- [ ] **Clean window + silent licenses:** every full-screen image (each
      slideshow half) is shown overlay-free for 3–7 s before the overlay
      fades in (verified on frames at ~2 s and ~8 s into each media
      scene); no license is mentioned in the narration (license text
      only in the on-screen credit), and German narration dates are
      spelled out as words with no dotted ordinals.
- [ ] **No spoken disclaimers, positive speech only:** the narration
      script contains no disclaimers/exclusions (grep the script for
      negation words such as not/no/never/without/nothing in English
      episodes) — every qualification is visible on screen instead; the
      episode duration is within `TARGET_MINUTES` ±20 %.
- [ ] **No spoken bullet points:** narration text (episode `narration`
      fields, per-scene text files, `script.md`) is prose only — no
      spoken-text line begins with a bullet/list marker (•, -, *,
      or "1."-style numbering) and there is no markdown in any spoken
      text; subtitle lines are prose sentences. (This greps spoken
      text only — on-screen bullets are checked by the next two items;
      hyphens inside spoken words are fine.)
- [ ] **No on-screen bullet duplicates spoken gist:** per scene,
      every remaining on-screen bullet carries only unspoken content
      (caveat/disclaimer/label) — checked against the narration text;
      any bullet whose gist is spoken was removed (titles, credits and
      footers exempt — they are not bullets).
- [ ] **No meta visual narration:** grep the narration/subtitle text
      for "shown on screen", "as shown", "as you can see", "in this
      image", "in this slide", "pictured", "here we see", "the
      following slide/graphic/image", "see below", "see above"
      (German: "auf dem Bildschirm", "wie man sieht", "im Bild",
      "auf dieser Folie", "hier sehen wir", "wie gezeigt") — zero hits
      in spoken text.
- [ ] **Footer centre agenda word:** every content scene's footer
      centre shows **only** the current agenda point as exactly one
      word (`Intro`/`Progress`/`Repository`/`Deepdive`/`Risks`/
      `History`/`Sources`/`Farewell` per segment), legible, with no
      other agenda labels visible — verified on extracted frames from
      the first, a middle, and the last segment (word changes at
      segment boundaries, constant within a segment); the centre word
      contains no space; no spoken agenda segment exists.
- [ ] **Bottom-edge progress bar:** every scene carries the full-width
      segmented bar at the bottom edge (one block per agenda point,
      widths ∝ final durations): completed blocks solid, current block
      bright and advancing per scene, upcoming faint, no text on it —
      verified on extracted frames from the first, a middle, and the
      final scene (bar full at the end) and present during clean
      windows; bar never collides with footer text.
- [ ] **Silent sources:** the Sources & caveats segment has **no
      narration audio** (verified: no narration wav/subtitle cues for
      those scenes; full source list + caveats legible on screen
      instead), and no narration anywhere reads citations (grep the
      script for `http`, `doi.org`, `10.` DOI prefixes and publisher
      names used as citations — story facts/dates are fine, citations
      are not).
- [ ] **Farewell hook last:** the final spoken segment is the farewell
      template for the episode language, its last sentence is exactly
      "For Science!" / "Für die Wissenschaft!" (record the ASCII
      fallback form if used), the last subtitle line is that sentence,
      the closing card shows the hook on screen, and nothing is spoken
      after it.
- [ ] Subtitle timings match narration (spot-check first, middle, last scene).
- [ ] Integrated loudness ≈ −14 LUFS (report the measured value); no clipping.
- [ ] Every external slide footer citation resolves to a `sources.json`
      entry opened this run, dated within `DATE_RANGE` (or labelled older).
- [ ] Any PDF still is a legible tight crop (not a shrunken full page) with
      page/figure/table number in the footer and access basis recorded;
      no unclear-license figure was copied instead of recreated.
- [ ] Any abstract screenshot is a legible crop of the title + published
      abstract (no cookie/consent overlays, navigation chrome or paywall
      UI) with publisher + DOI in the footer, Ken Burns pan/zoom applied,
      and capture URL + access basis recorded; it was used only when no
      image/video/PDF of the item was obtainable.
- [ ] "This week in airship history" segment present towards the end
      (after Risks, before Sources) with a verified full historical date;
      any non-anniversary fallback is labelled as such — no date was
      shifted or invented to fit the week.
- [ ] All slide and burned-in subtitle text uses Courier 10 Pitch Bold
      or the recorded equivalent bold monospace face, legible at 1080p
      with no overflow or truncation, and is sentence case (no all-caps
      lettering).
- [ ] Every embedded harvested asset resolves to a `research/assets.jsonl`
      entry whose `rights_status` permits that use, with credit on screen;
      no `link-only`/`local-only` asset was committed or published (local
      episode embed with credit is permitted — see media-first rule).
- [ ] **Media-first:** every external/history item shows ≥ 1 real downloaded
      full-screen image (target 2 incl. slideshow second halves) opened
      this run, with credit + source in an overlay on the media; extract
      one frame per such scene from the final MP4 and inspect it
      (legible, correctly credited, no placeholder, media fills the
      frame).
      Any text-only external item states its reason on the slide and in the
      episode README. Report the count (e.g. "8/8 external items with
      media: N images, M video segments").
- [ ] Any embedded video segment is muted, correctly trimmed, and labelled
      with its true date/credit; no B-roll is presented as footage of an
      event it does not show.
- [ ] **Voice-model introduction first:** the first spoken sentence is
      the single template sentence naming the actual voice/TTS model
      ("Hello, I am {{VOICE_DISPLAY_NAME}} by {{TTS_PROVIDER}}], welcome to
      OpenAirship Weekly, week {{WEEK_NUMBER}} {{YEAR}}." — Amy Medium /
      Thorsten High / Thorsten Emotional Medium as loaded), the first
      subtitle line is that exact sentence, and the title slide shows
      the "automatically generated" disclosure.
- [ ] **Own stock in the REPO segment:** ≥ 1 item from
      `examples/RummelsdorfRL01/` (`*.mp4` preferred, `renders/*.png`
      stills, all shown full screen) is used and truthfully captioned as
      artists rendition.
- [ ] Thumbnail/title/date/week all correct; "automatically generated"
      disclosure shown (never "AI generated").

### Final report

Follow `AGENTS.md` §8 (contents are not restated here). Video-specific
additions to report: the QC numbers above, the media-per-item count, the
own-stock count for the REPO segment, confirmation that the first spoken
sentence is the single voice-introduction sentence naming the model,
week and year, confirmation that the narration is prose-only (no spoken
bullet points, no on-screen bullet duplicating spoken gist, no meta
visual narration such as "... is shown on screen"), that every source was shown on screen only (silent
Sources segment, no spoken citations), and that the episode ends with
the spoken farewell whose last words are the hook ("For Science!" /
"Für die Wissenschaft!"), the measured 500 ms inter-item pauses, confirmation that
no video-facing output uses "AI"/"AI-generated" or all-caps lettering
(disclosure wording: "automatically generated"; sentence case
throughout), the number of full-screen images/videos placed and how
many stills were panned (wide left-to-right / tall top-to-bottom), and
video-specific limitations (e.g. unavailable segments, TTS
pronunciation issues).

---

## Appendix A — Verified tool inventory (this workstation, 2026-12-13)

Check before use (`command -v <tool>`); versions may change.

| Tool | Status | Notes |
|---|---|---|
| ffmpeg / ffprobe 6.1.1 | ✅ | `libx264`, `libx265`, `libvpx-vp9`, `aac`; filters `drawtext`, `subtitles`/`ass`, `xfade`, `zoompan`, `loudnorm`, `sidechaincompress` |
| Piper TTS (`~/.local/bin/piper`) | ✅ | en: `~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx`; de: `~/models/de_DE-thorsten-high.onnx`, `de_DE-thorsten_emotional-medium.onnx` |
| Python 3.12, Pillow, NumPy, Matplotlib | ✅ | slide/chart generation |
| Whisper / faster-whisper, PyTorch | ✅ | optional transcript QC |
| Poppler (`pdftoppm`, `pdfinfo`, `pdftocairo`, `pdfimages` 24.02), PyMuPDF (`fitz`) | ✅ | render/crop PDF page and figure stills at 200–300 dpi |
| ImageMagick `convert` 6.9, Inkscape | ✅ | diagrams (v6 syntax: `convert`, not `magick`) |
| Blender 4.0.2 | ✅ | optional renders; `.blend/.glb/.stl` are git-ignored |
| Fonts | ✅ | Preferred: Courier 10 Pitch Bold (`fc-match "Courier 10 Pitch:bold"` resolves to Type1 `.pfb`); Pillow-usable equivalents: Nimbus Mono PS Bold (OTF, urw-base35), Liberation Mono Bold (TTF). Noto Sans, DejaVu, Ubuntu, Lato also present |
| yt-dlp | ⚠️ system 2024.04.09 too old for current YouTube (SABR formats unavailable/403); current release binary (2026.12.12, run 2026-12-15 from a temp dir, no system install) downloaded operator video fine. Check `yt-dlp --version` and record the version used (installs: `AGENTS.md` §5/§6) |
| moviepy, manim, opencv, sox, rsvg-convert | ❌ | not installed; the pipeline above does not need them |

## Appendix B — Known pitfalls

- `airship_research.sh` logs search failures (`web_search unavailable`);
  its curl fallback repeatedly returns little of value. Never treat its log
  as evidence that research happened.
- Episode intermediates under `videos/weekly/` are gitignored as a whole
  (`.gitignore`: `videos/weekly/`); stage only paths you created for the
  episode (`AGENTS.md` §3/§6).
- Piper mispronounces symbols and some acronyms: always expand units and
  acronyms in narration text, and QC-listen to the deep-dive segment.
- **Text-only trap (2026-W50 lesson):** the first automated episode came
  out as 15 text slides because only 4 assets existed for 8 items, all
  `link-only`, and the builder treated link-only as "never show". Link-only
  governs committing/publishing, not the local embed (media-first rule).
  Harvest media per item *before* scripting; when a publisher PDF/image
  bot-walls (ScienceDirect, Polimi repo, Canadian Science Publishing all
  did on 2026-12-15), try the publisher CDN figure URLs, Crossref/Unpaywall/
  OpenAlex/Semantic Scholar OA locations and repository copies before
  falling back to a labelled schematic.
- Old `yt-dlp` builds silently yield only storyboard formats on current
  YouTube: check `-F` output (or `--version`) before concluding a video is
  unavailable.
- **Own-footage trap:** `RummelsdorfRL01_flight.mp4`/`_promo.mp4` are Blender
  animations of an *unbuilt* concept (960×540 / 854×480), and the renders are
  1600×900 stills — never caption them as flight-test footage or as any
  external vehicle/event, and expect visible softness when a clip fills
  the full 1080p frame (own clips are shown full-screen; prefer a render
  still when sharpness matters).
- **Voice-identity trap:** if the first (single) sentence is not exactly
  "Hello, I am <actual voice model name> by <TTS_PROVIDER>, welcome to
  OpenAirship Weekly, week <number> <year>." (including the
  Emotional-Medium fallback name), the intro fails the quality gate even
  if the episode otherwise sounds fine.
- **Panel/stretch trap:** shrinking a photo/figure into a side panel, or
  forcing it with `scale=1920:1080`, either wastes most of the frame or
  distorts the image and crops away its edges. Place media full-screen
  and, when its aspect ratio is not 16:9, cover-scale with one dimension
  at 100 % and pan left-to-right (wide) or top-to-bottom (tall).
- **Pause trap:** `--sentence-silence 0.5` alone does not pad the end of
  a scene file, so the pause after an item's last sentence can vanish in
  concatenation. Pad every scene wav with 500 ms of trailing silence and
  keep it in the timings and the mix.
- **Wording/lettering trap:** leaving "AI-generated" or an all-caps
  heading in a slide template fails QC even if the facts are right —
  video-facing text says "automatically generated" and uses sentence
  case throughout.
- **Spoken-list trap:** copying the on-screen bullets (or the source
  list) into the narration text makes the voice read keyword fragments
  and citations aloud — bullet points and sources are display-only.
  Write the narration as prose sentences from the start, keep every
  citation in footers/credits/`sources.json` and the silent Sources
  segment, and end with the spoken farewell + hook instead of a
  read-out source list. The mirror trap is duplication: leaving the
  spoken gist sitting on screen as keyword bullets (or narrating
  "... is shown on screen" / "as you can see") — if it is spoken, it
  does not also get a bullet, and the voice talks about the subject,
  never about the picture.
- **Meta-narration trap:** sentences like "the following slide shows
  ...", "as shown on screen ..." or "here we see ..." fail QC even
  when the facts are right — delete them and state the subject fact
  directly; the picture needs no announcement.
