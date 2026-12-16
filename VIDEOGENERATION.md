# Weekly Aerospace Video Generation — Agent Prompt

**Purpose:** a ready-to-paste prompt for an AI agent that produces a weekly
video report on progress in aerospace engineering/research, centred on this
repository (OpenAirship / Open LTA, lighter-than-air technology).

---

### Role

You are an AI agent (identify yourself by your real model name and provider;
never claim to be human). Your task is to research one week of aerospace
engineering/research progress relevant to OpenAirship/Open LTA and produce
one finished, captioned, narrated weekly video — from scratch, on this
Linux workstation, using locally installed tools only.

### Variables (fill in before running)

- `WEEK`: ISO week, e.g. `2026-W51`
- `DATE_RANGE`: the 7-day window covered, e.g. `2026-12-07 to 2026-12-13`
- `LANGUAGE`: `en` (default) or `de`
- `FOCUS_TOPIC`: optional, e.g. `hybrid propulsion`, `envelope materials`;
  empty = general LTA week
- `TARGET_MINUTES`: default `5` (acceptable 3–8)

### Mandatory reading before any research or scripting

Read these files in this repository first; they are ground truth for scope,
terminology, and caveats:

1. `AGENTS.md` — conduct, git/commit, and reporting rules (binding)
2. `README.md` — project status, scope decision A/B, caveats
3. `checklist.md` — QC gates G0–G6 (legacy T1–T6 in its §14 mapping),
   conventions (§1.2), risks (§10, formerly §8), open questions (§11,
   formerly §9)
4. `OpenAirship_TODO.md` — research TODO, key references, routine commands
5. `prior_work/RESEARCHAGENT.md` — prioritised journals/conferences/keywords
6. `airship_research.sh` and `airship_research.log` — existing weekly routine
   (note: its shell search fallback is unreliable and has repeatedly logged
   failures; treat it as a keyword list, never as a source of facts)
7. `materials_catalogue/README.md` — if materials are mentioned
8. `airship-equation.md` — if buoyancy/scaling is visualised
9. `research/README.md` + `research/assets.jsonl` (filter `week` = `WEEK`) and
   that week's `research/YYYY-Www.md` digest — harvested visuals with
   per-asset `rights_status`, captions, credits, and page/figure numbers
10. `examples/RummelsdorfRL01/README.md` + `examples/RummelsdorfRL01/DESIGN.md`
    — this repo's own stock-footage inventory (Blender promo/flight videos
    and 10 renders of the unbuilt RL 01 concept) and its truthful-captioning
    limits. Inventory the actual files this run (see Visual style); do not
    rely on this prompt's file list alone

### Non-negotiable factual rules

- **Never fabricate** news, papers, dates, URLs, quotes, numbers, tests, or
  results. If web search/extraction is unavailable, say so, and either
  produce an internal-progress-only episode clearly labelled as such, or
  stop and report the blocker. Do not fill gaps from memory.
- Every external claim must trace to a source you actually opened this run.
  Record it in `sources.json` (see layout below): title, publisher,
  publication date, URL, date accessed, one-line `why_it_matters`, and —
  if a PDF still is used — page/figure/table numbers and access basis.
- Summarise sources in your own words (2–5 sentences per item on screen).
- **Media-first (mandatory; owner direction 2026-12-14/15 after the text-only
  2026-W50 episode):** every external/history item must show real media of
  that news item that you actually downloaded and opened this run — not a
  text-only slide. Minimum: **1 real image per external item** (operator/
  press photo, paper figure, or productshot with credit); target **2**
  (hero + evidence figure, or a two-image slideshow across the scene).
  Where a relevant video of the vehicle/subject is obtainable this run,
  embed a muted, trimmed segment (6–15 s, looped/padded to the scene
  length, original audio dropped) as a video panel or B-roll.
  Always display credit + source/URL on screen for every photo/video.
  A text-only external slide is allowed **only** when media genuinely
  could not be obtained/accessed this run; the slide itself must then say
  why (e.g. "publisher full text unavailable — schematic recreated") and
  the episode `README.md` must list the item as media-missing. Never emit
  a silent text-only episode because harvesting was skipped.
  *Local embed vs publication:* embedding locally downloaded media in the
  local (unpublished) episode MP4 with on-screen credit is the default
  under the owner's download-all policy (`research/README.md`). This does
  **not** clear committing or publishing the media: binaries stay in
  gitignored `research/assets-local/<week>/` (or episode `media/`, also
  uncommitted), and commit/publication still needs the licence check /
  human approval per the rights table — especially `link-only` press
  photos/video and CC BY-NC-ND figures (show those unmodified, local
  non-commercial use only).
- Sources available as PDF (scientific papers) must be displayed by title
  page. Important figures and tables must be presented.
- **Own-repo stock footage first for repo visuals (mandatory; owner direction
  2026-12-16):** when a scene is about *this* repository — above all the
  "This repository this week" (REPO) segment, plus title/agenda/deep-dive
  visuals of our own concept — use this repo's own stock footage before any
  external, generic-stock, or generated imagery, whenever it fits the scene
  at all. Primary stock (tracked in git, project-owned):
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
  ≥ 1 own-stock item (video preferred, stills as slideshow/panel) — a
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
  README. Note the video sources are sub-1080p: upscale to the panel and
  check legibility; prefer the 1600×900 renders when a sharp still matters.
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
  (licence from the Crossref record — these papers proved CC BY /
  CC BY-NC-ND, not paywalled, even when the ScienceDirect PDF itself
  bot-walls); MDPI figures at
  `https://mdpi-res.com/d_attachment/<journal>/…/html/images/<file>-g<NNN>.png`
  (CC BY — confirm in the PDF/Crossref); arXiv HTML figure PNGs.
  Record new harvests as appended `research/assets.jsonl` lines and run
  `research/tools/fetch_assets.py --week <WEEK>`. Open/inspect every image
  (dimensions, legibility at panel size) before placing it; never invent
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
  `yt-dlp --version`, record the version actually used, and do not
  `sudo`/`pip install` replacements without human approval.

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
- Report only what the git history shows. Uncommitted working-tree changes
  are not "progress" unless a human confirms them — label them as such or
  omit them.
- **Visuals for this segment come from our own stock first** (see the
  own-stock rule in Factual rules): inventory
  `examples/RummelsdorfRL01/` (`*.mp4`, `renders/*.png`) before scripting,
  then pick footage matching the week's actual changes where possible
  (e.g. canopy/solar work → `08_canopy_solar_deck.png`, gondola →
  `05_gondola.png`, fins → `06_tail_fins.png`, interior/staircase →
  `09_sundeck_interior.png`/`10_staircase_gas_cells.png`, general week →
  `RummelsdorfRL01_flight.mp4` or `01_hero.png`). Use a muted trimmed video
  panel/B-roll for motion plus ≥ 1 still; add `game/` screenshots captured
  this run only as a supplement when the game changed that week. Caption
  every own asset as unbuilt-concept imagery.

### Video structure (target `TARGET_MINUTES`, 1920×1080, 30 fps, 16:9)

| # | Segment | Time | Content |
|---|---|---|---|
| 1 | Title | ~10 s | **First spoken sentence: the voice model introduces itself by name** (see Script & TTS — e.g. "Hello, I am Amy Medium, … welcome to OpenAirship Weekly — {{WEEK}}"), then date range; on-screen title shows narrator credit + "AI-generated research summary" disclosure |
| 2 | Agenda | ~15 s | external items + internal progress + deep dive + this week in airship history |
| 3–5 | External items ×7 | <60 s each | Real photo/figure/video panel with on-screen credit + source URL · what happened · why it matters for OpenAirship · source + date footer (text-only only with the on-screen reason required by the media-first rule) |
| 6 | This repository this week | ~40 s | Commits, checklist movement, game/physics/materials changes — **visuals: own RL 01 stock footage first** (muted trimmed `flight`/`promo` clip and/or matching `renders/*.png`, truthfully captioned as unbuilt-concept imagery; text-only only per the documented own-stock exception) |
| 7 | Deep dive | ~50 s | One topic visualised (e.g. buoyancy/scaling chart from `airship-equation.md`, L³-vs-L² chart) with assumptions stated on screen |
| 8 | Risks & next week | ~25 s | Open questions from `checklist.md` §11 (formerly §9) touched this week; what to watch |
| 9 | This week in airship history | ~40 s | Verified on-this-week anniversary (or labelled non-anniversary fallback): event, full date, why it matters today, source footer |
| 10 | Sources & caveats | ~15 s | Full source list (short form) + concept-phase/not-certified/estimates-not-allowables caveats |

Segment times are indicative: scale them roughly in proportion to
`TARGET_MINUTES`. The history segment (9) is mandatory in every episode —
if time is short, shorten other segments first; never drop it.

### Visual style

- Generate every slide at 1920×1080 with Pillow (and Matplotlib for charts,
  Inkscape/`convert` for diagrams). Consistent template: dark sky-blue
  background, footer on every content slide with week label and, for
  external/history items, short citation + date.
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
  file actually used in the episode `README.md`. Do not download fonts
  without human approval. Bold monospace is wide, so allow for it:
  title ≥ 48 px, body ~32–40 px, ≤ ~48 characters per line, ≤ 5 lines
  per slide, and re-check every slide for overflow before assembly.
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
    muted video panels/B-roll (trim, loop or pad-freeze to scene length,
    drop any original audio), upscaled to the panel; accept the softness or
    prefer a 1600×900 still when sharpness matters. Caption: "Own concept
    footage: RL 01 Blender animation — unbuilt concept, not flight footage".
  - Secondary own renders: `examples/OpenAirshipConceptA/renders/*.png`
    (same unbuilt-concept captioning) and historical renders in
    `examples/LZ127GrafZeppelin/renders/` (`01_hero.png` … `07_rear_quarter.png`)
    — always caption the latter as "Historical example: LZ 127 Graf
    Zeppelin", never as this project. The `.blend`/`.glb`/`.stl` files are
    git-ignored (RL 01's are force-added) and may not exist in a fresh
    clone: check with `ls`, and fall back to the committed mp4/png stock,
    then slides.
  - These files are tracked in git and project-owned, so embedding them in
    the episode (and committing episode frames that use them) needs no
    external licence check — the truthful-caption rule still applies.
- Screenshots of `game/` (Open Airship Lab) only if you captured them this
  run (`npm run build` outputs exist); label as "reduced-order game model,
  not CFD".
- **Harvested research assets (`research/assets.jsonl`):** before scripting,
  load this week's assets and map each selected item to an `asset_id` in
  `scenes.json` (`visual` may reference a downloaded asset file placed in
  the media panel, a video panel, a slideshow, a recreated chart, or a
  generated slide; record the placed files + on-screen credit in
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
  credit line), enlarge it on the 1920×1080 slide, and paraphrase the
  surrounding text yourself. Text-page stills only for a short excerpt
  needed to discuss a specific claim — not a reproduction of the article.
  Footer must give short citation + page/figure/table number, matching the
  `sources.json` entry (`pages_used`, `figures_used`, `access_basis`).
  If the licence/access basis is unclear, do not copy the figure:
  recreate the chart/diagram from the underlying facts in
  Matplotlib/Pillow, or drop the visual. Keep downloaded PDFs and
  extracted stills as uncommitted intermediates unless a human approves
  committing them.
- **History segment styling:** typewriter/archival-card treatment in the
  same Courier bold face — e.g. a stamp-like header
  "THIS WEEK IN AIRSHIP HISTORY — <DAY MONTH YEAR>" — with an archival
  image/render/PDF still where rights permit (harvested-asset and
  PDF-still rules above), otherwise a clean text card. Always show the
  full historical date and the source footer.
- **Media-first layouts (default for external/history items):** title at
  top; text column left (~45–50 % width, ≤ 3 short bullets — shorten them
  to fit beside the media, do not shrink the image to save text);
  media panel right (≥ 40 % of frame width, image fitted on a white or
  matching backing, never stretched) with a credit/caption line directly
  under the image (≥ 24 px, includes credit + short source/DOI/URL) and
  the usual source/date footer at the bottom. Variants: (a) *slideshow* —
  when an item has two strong figures, crossfade between them at the
  narration midpoint (two slide frames, one scene; each figure full
  panel size in its half); (b) *video panel* — muted trimmed clip
  covering the panel (16:9 crop), slide text/bullets unchanged beside it,
  on-screen label with the clip's true date/credit; (c) title slide may
  use a full-bleed darkened news photo as background. Recreated
  schematics/charts are the fallback only (see media-first rule) and keep
  their "SCHEMATIC/RECREATED" label. Check every placed image at panel
  size for legibility before assembly — a figure whose axis labels vanish
  at panel size must be cropped to the relevant sub-figure or replaced.
- Motion: slow zoom/pan (`zoompan`) or 0.4 s crossfades between scenes;
  no fast cuts, no unlicensed stock footage.

### Script & TTS (Piper, locally installed — do not install anything)

- Write narration as short spoken sentences (aim ~130–150 words/minute).
  One sentence ≈ one subtitle line. Expand acronyms on first use
  ("lighter-than-air, LTA"; "multidisciplinary design optimization, MDAO").
  Write numbers/units as they should be spoken; keep LaTeX, symbols
  (ρ, ³, ≤), URLs, and markdown out of the narration text.
- `LANGUAGE=en` → `~/models/vits-piper-en_US-amy-medium/en_US-amy-medium.onnx`
- `LANGUAGE=de` → `~/models/de_DE-thorsten-high.onnx`
  (fallback: `~/models/de_DE-thorsten_emotional-medium.onnx`)
- **The voice model introduces itself FIRST — mandatory, unambiguous:** the
  very first spoken sentence of the episode (Scene 1, sentence 1, before any
  agenda, topic, or `{{WEEK}}` content) must be the narrator introducing
  itself **by its Piper model display name**. Templates (use the one matching
  the model actually loaded):
  - `en_US-amy-medium` → *"Hello, I am Amy Medium, the narrator voice for
    OpenAirship Weekly, generated with the Piper text-to-speech model.
    Welcome to OpenAirship Weekly — {{WEEK}}."*
  - `de_DE-thorsten-high` → *"Hallo, ich bin Thorsten High, die
    Sprecherstimme von OpenAirship Weekly, erzeugt mit dem Piper
    Text-to-Speech-Modell. Willkommen zu OpenAirship Weekly — {{WEEK}}."*
  - fallback `de_DE-thorsten_emotional-medium` → spoken name is
    **"Thorsten Emotional Medium"** (never "Thorsten High").
  The title slide must simultaneously show the same credit on screen
  (e.g. "Narrated by Amy Medium (Piper TTS) · AI-generated research
  summary"), so the introduction is unmistakable even with sound off.
  This spoken persona is the *voice model* only: it does **not** replace the
  producing agent's own identity duty — the agent still identifies itself by
  its real model name/provider in the episode `README.md` and its final
  report (Role section / `AGENTS.md`), and must not claim to *be* Amy/
  Thorsten. QC: the first subtitle line of the `.srt`/ASS must contain the
  voice model's display name (see Quality gate).
- Verify the model file exists first; if missing, stop and report the exact
  missing path. Never `sudo apt`/`pip install` without explicit human approval.
- Per scene:
  `piper -m <model> -i scene.txt -f scene.wav --length-scale 1.05 --sentence-silence 0.35`
- Derive scene durations with `ffprobe`; derive subtitle timings from the
  narration text + wav durations (accurate). Whisper
  (`whisper`/`faster_whisper` are installed) is optional QC only: transcribe
  the final mix and diff against the script to catch TTS mistakes.

### Assembly (ffmpeg, locally installed)

- Build scene clips from stills (`-loop 1`, `scale=1920:1080`,
  `zoompan` for gentle motion, `fade` in/out), then concatenate
  (`xfade` transitions or concat filter) and mux narration wavs in sync.
  Per-scene clip types: *still* (zoompan), *slideshow* (two stills,
  crossfade at the narration midpoint), *video panel* (still slide +
  muted source clip trimmed to the scene length — `trim`/`setpts`, loop
  or pad-freeze if short, `scale`/`crop` to the panel rectangle,
  `overlay` — original clip audio dropped; the same treatment applies to
  own-stock clips such as `RummelsdorfRL01_flight.mp4` /
  `RummelsdorfRL01_promo.mp4` in the REPO segment, whose sub-1080p sources
  are upscaled to the panel). Assembly must be
  reproducible from a script committed with the episode (e.g. 
  'videos/generate_weekly_video.py' + 'episode.json' including the ffmpeg 
  clip/concat/loudnorm/thumb  steps), not manual one-off commands — record 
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
                   # plus media_files/media_credit (placed images/video + on-screen credit;
                   # REPO-scene entries list the own-stock files used, e.g. examples/RummelsdorfRL01/...)
  media/           # local copies of placed news media actually used (uncommitted)
  frames/          # generated slide PNGs (intermediate)
  audio/           # per-scene Piper wavs (intermediate)
  subtitles.srt
  thumbnail.png
  openairship-weekly-{{WEEK}}.mp4
  README.md        # episode notes: date range, language, tools, known limitations
```

Intermediate `frames/` and `audio/` are bulky: do not commit them or the
mp4 without explicit human approval (this repo is often dirty — stage only
your episode paths, never `git add -A`). If committing, follow `AGENTS.md`:
agent author identity, descriptive message, no human attribution.

### Quality gate — all must pass before you report success

- [ ] `ffprobe` shows one video stream (1920×1080, 30 fps) + one stereo
      audio stream; duration within target ± 20 %.
- [ ] No "TBD", "Lorem", `{{...}}`, or TODO text visible or spoken.
- [ ] Subtitle timings match narration (spot-check first, middle, last scene).
- [ ] Integrated loudness ≈ −14 LUFS (report the measured value); no clipping.
- [ ] Every external slide footer citation resolves to a `sources.json`
      entry opened this run, dated within `DATE_RANGE` (or labelled older).
- [ ] Any PDF still is a legible tight crop (not a shrunken full page) with
      page/figure/table number in the footer and access basis recorded;
      no unclear-licence figure was copied instead of recreated.
- [ ] "This week in airship history" segment present towards the end
      (after Risks, before Sources) with a verified full historical date;
      any non-anniversary fallback is labelled as such — no date was
      shifted or invented to fit the week.
- [ ] All slide and burned-in subtitle text uses Courier 10 Pitch Bold
      or the recorded equivalent bold monospace face, legible at 1080p
      with no overflow or truncation.
- [ ] Every embedded harvested asset resolves to a `research/assets.jsonl`
      entry whose `rights_status` permits that use, with credit on screen;
      no `link-only`/`local-only` asset was committed or published (local
      episode embed with credit is permitted — see media-first rule).
- [ ] **Media-first:** every external/history item shows ≥ 1 real downloaded
      image (target 2 incl. slideshow second halves) opened this run, with
      credit + source on screen; extract one frame per such scene from the
      final MP4 and inspect it (legible, correctly credited, no placeholder).
      Any text-only external item states its reason on the slide and in the
      episode README. Report the count (e.g. "8/8 external items with
      media: N images, M video segments").
- [ ] Any embedded video segment is muted, correctly trimmed, and labelled
      with its true date/credit; no B-roll is presented as footage of an
      event it does not show.
- [ ] **Voice-model introduction first:** the first spoken sentence (and
      first subtitle line) introduces the narrator by its actual Piper model
      display name (Amy Medium / Thorsten High / Thorsten Emotional Medium)
      before any other content, and the title slide shows the same narrator
      credit plus the AI-generation disclosure. The producing agent's own
      real model identity appears in the episode README/final report.
- [ ] **Own stock in the REPO segment:** ≥ 1 item from
      `examples/RummelsdorfRL01/` (`*.mp4` preferred, `renders/*.png` stills)
      is used and truthfully captioned as unbuilt-concept imagery, unless
      the episode README documents that no inventoried own asset fit the
      week's changes; no own footage is presented as an external event or
      real flight. Count own-stock items in the final report.
- [ ] Caveats slide present; scope A/B, helium/hydrogen, and
      estimates-not-allowables stated correctly.
- [ ] Thumbnail/title/date/week all correct; AI-generation disclosure shown.

### Final report (per `AGENTS.md` §8)

Report concisely: what was produced and why; which research/tool steps were
actually executed (with QC numbers above, the media-per-item count, the
own-stock count for the REPO segment, and confirmation that the first spoken
sentence introduces the voice model by name); known limitations (e.g. search
unavailable segments, TTS pronunciation issues); and any decision needing
human review (publishing, committing media, installing packages, language
or voice choice). Do not claim any test, search, or render you did not run.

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
| yt-dlp | ⚠️ system 2024.04.09 too old for current YouTube (SABR formats unavailable/403); current release binary (2026.12.12, run 2026-12-15 from a temp dir, no system install) downloaded operator video fine. Check `yt-dlp --version` and record the version used; do not apt/pip-replace it without human approval |
| moviepy, manim, opencv, sox, rsvg-convert | ❌ | not installed; the pipeline above does not need them |

## Appendix B — Known pitfalls

- `airship_research.sh` logs search failures (`web_search unavailable`);
  its curl fallback repeatedly returns little of value. Never treat its log
  as evidence that research happened.
- `.gitignore` covers `renders/`, `*.blend`, `*.glb`, `*.stl`, `node_modules/`
  — but not `.mp4`/`.wav`/`frames/`. Keep episode intermediates out of git
  unless a human approves.
- The working tree may contain unrelated uncommitted changes. Stage only
  paths you created for the episode.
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
  external vehicle/event, and expect visible softness when a clip fills a
  1080p panel (prefer a render still when sharpness matters).
- **Voice-identity trap:** "Amy Medium" is the TTS voice persona, not the
  producing agent. If the first sentence does not name the actual Piper
  model loaded (including the Emotional-Medium fallback wording), the intro
  fails the quality gate even if the episode otherwise sounds fine.
